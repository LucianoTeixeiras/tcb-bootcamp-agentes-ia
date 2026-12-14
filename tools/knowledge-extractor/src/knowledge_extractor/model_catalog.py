"""Loader tipado e guardrails do catálogo explícito de modelos (SPEC-LRT-10 / LRT-61 + LRT-57)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from importlib import resources
from pathlib import Path
from typing import Any

import yaml

from knowledge_extractor.paths import ke_home

VALID_STRATEGIES: tuple[str, ...] = ("priority", "weighted")
VALID_PRIVACY: tuple[str, ...] = ("strict", "allow-training")
TASK_CHAIN_KEYS: tuple[str, ...] = ("synthesis_vision", "synthesis_text", "figure_curation")
TRUE_VALUES: frozenset[str] = frozenset({"1", "true", "yes", "on", "sim"})
FALSE_VALUES: frozenset[str] = frozenset({"0", "false", "no", "off", "nao", "não"})


class ModelCatalogError(ValueError):
    """Erro de schema ou validação no catálogo models.yaml ou em políticas derivadas."""


@dataclass(frozen=True)
class CatalogDefaults:
    strategy: str
    privacy: str
    allow_paid: bool
    max_cost_usd: float
    cooldown_minutes: int
    retries: int
    backoff_seconds: int
    preflight_timeout_seconds: float


@dataclass(frozen=True)
class ProviderConfig:
    name: str
    driver: str
    api_key_env: str | None = None
    api_keys_pool_env: str | None = None
    base_url_env: str | None = None
    default_base_url: str | None = None
    model_override_env: str | None = None
    local_healthcheck: bool = False


@dataclass(frozen=True)
class TaskModelEntry:
    provider: str
    model: str
    role: str
    vision: bool
    paid: bool
    allow_training: bool
    weight: int = 1


@dataclass(frozen=True)
class TranscriptionDefaults:
    gpu_model: str
    cpu_model: str
    gpu_compute_type: str
    cpu_compute_type: str


@dataclass(frozen=True)
class ModelCatalog:
    version: int
    defaults: CatalogDefaults
    roles: dict[str, str]
    providers: dict[str, ProviderConfig]
    synthesis_vision: tuple[TaskModelEntry, ...]
    synthesis_text: tuple[TaskModelEntry, ...]
    figure_curation: tuple[TaskModelEntry, ...]
    transcription: TranscriptionDefaults


def load_packaged_yaml() -> dict[str, Any]:
    """Lê o manifesto models.yaml embarcado no pacote via importlib.resources."""
    raw = resources.files("knowledge_extractor").joinpath("models.yaml").read_text(
        encoding="utf-8"
    )
    data = yaml.safe_load(raw)
    if not isinstance(data, dict):
        raise ModelCatalogError("models.yaml embutido inválido: esperado mapeamento YAML na raiz.")
    return data


def _merge_catalog_dicts(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """Mescla override por seção de topo (defaults, roles, providers, tasks)."""
    merged = dict(base)
    for key, val in override.items():
        if key in ("defaults", "roles", "providers", "tasks") and isinstance(val, dict):
            base_sec = merged.get(key)
            if isinstance(base_sec, dict):
                sec = dict(base_sec)
                sec.update(val)
                merged[key] = sec
            else:
                merged[key] = dict(val)
        else:
            merged[key] = val
    return merged


def _require_dict(obj: Any, field: str) -> dict[str, Any]:
    if not isinstance(obj, dict):
        raise ModelCatalogError(f"Campo '{field}' deve ser um mapeamento YAML.")
    return obj


def _require_non_empty_str(obj: Any, field: str) -> str:
    if not isinstance(obj, str) or not obj.strip():
        raise ModelCatalogError(f"Campo '{field}' deve ser uma string não vazia.")
    return obj.strip()


def _parse_defaults(raw: dict[str, Any]) -> CatalogDefaults:
    d = _require_dict(raw.get("defaults"), "defaults")
    strategy = _require_non_empty_str(d.get("strategy", "priority"), "defaults.strategy").lower()
    if strategy not in VALID_STRATEGIES:
        raise ModelCatalogError(
            f"defaults.strategy inválida: '{strategy}' (esperado: {VALID_STRATEGIES})."
        )
    privacy = _require_non_empty_str(d.get("privacy", "strict"), "defaults.privacy").lower()
    if privacy not in VALID_PRIVACY:
        raise ModelCatalogError(
            f"defaults.privacy inválida: '{privacy}' (esperado: {VALID_PRIVACY})."
        )
    allow_paid = d.get("allow_paid", False)
    if not isinstance(allow_paid, bool):
        raise ModelCatalogError("defaults.allow_paid deve ser booleano.")
    try:
        max_cost_usd = float(d.get("max_cost_usd", 0.0))
        cooldown_minutes = int(d.get("cooldown_minutes", 10))
        retries = int(d.get("retries", 2))
        backoff_seconds = int(d.get("backoff_seconds", 3))
        preflight_timeout = float(d.get("preflight_timeout_seconds", 1.5))
    except (TypeError, ValueError) as exc:
        raise ModelCatalogError(f"Valor numérico inválido em 'defaults': {exc}") from exc
    if max_cost_usd < 0 or cooldown_minutes < 0 or retries < 0 or backoff_seconds < 0 or preflight_timeout <= 0:
        raise ModelCatalogError("Valores numéricos em 'defaults' não podem ser negativos (e timeout > 0).")
    return CatalogDefaults(
        strategy=strategy,
        privacy=privacy,
        allow_paid=allow_paid,
        max_cost_usd=max_cost_usd,
        cooldown_minutes=cooldown_minutes,
        retries=retries,
        backoff_seconds=backoff_seconds,
        preflight_timeout_seconds=preflight_timeout,
    )


def _parse_roles(raw: dict[str, Any]) -> dict[str, str]:
    r_dict = _require_dict(raw.get("roles"), "roles")
    if not r_dict:
        raise ModelCatalogError("Seção 'roles' não pode ser vazia.")
    roles: dict[str, str] = {}
    for role_name, meta in r_dict.items():
        name = _require_non_empty_str(role_name, "roles.<chave>")
        if isinstance(meta, dict):
            desc = _require_non_empty_str(meta.get("description", name), f"roles.{name}.description")
        else:
            desc = _require_non_empty_str(meta, f"roles.{name}")
        roles[name] = desc
    return roles


def _parse_providers(raw: dict[str, Any]) -> dict[str, ProviderConfig]:
    p_dict = _require_dict(raw.get("providers"), "providers")
    if not p_dict:
        raise ModelCatalogError("Seção 'providers' não pode ser vazia.")
    providers: dict[str, ProviderConfig] = {}
    for pname, meta in p_dict.items():
        name = _require_non_empty_str(pname, "providers.<chave>").lower()
        cfg = _require_dict(meta, f"providers.{name}")
        driver = _require_non_empty_str(cfg.get("driver"), f"providers.{name}.driver")
        providers[name] = ProviderConfig(
            name=name,
            driver=driver,
            api_key_env=cfg.get("api_key_env"),
            api_keys_pool_env=cfg.get("api_keys_pool_env"),
            base_url_env=cfg.get("base_url_env"),
            default_base_url=cfg.get("default_base_url"),
            model_override_env=cfg.get("model_override_env"),
            local_healthcheck=bool(cfg.get("local_healthcheck", False)),
        )
    return providers


def _parse_task_entries(
    raw_list: Any,
    task_name: str,
    providers: dict[str, ProviderConfig],
    roles: dict[str, str],
) -> tuple[TaskModelEntry, ...]:
    if not isinstance(raw_list, list):
        raise ModelCatalogError(f"tasks.{task_name} deve ser uma lista.")
    entries: list[TaskModelEntry] = []
    for idx, item in enumerate(raw_list):
        ctx = f"tasks.{task_name}[{idx}]"
        entry = _require_dict(item, ctx)
        provider = _require_non_empty_str(entry.get("provider"), f"{ctx}.provider").lower()
        if provider not in providers:
            raise ModelCatalogError(
                f"{ctx}.provider '{provider}' desconhecido (declarados: {sorted(providers)})."
            )
        model = _require_non_empty_str(entry.get("model"), f"{ctx}.model")
        role = _require_non_empty_str(entry.get("role"), f"{ctx}.role")
        if role not in roles:
            raise ModelCatalogError(
                f"{ctx}.role '{role}' desconhecido (declarados: {sorted(roles)})."
            )
        vision = entry.get("vision")
        paid = entry.get("paid", False)
        allow_training = entry.get("allow_training", False)
        if not isinstance(vision, bool) or not isinstance(paid, bool) or not isinstance(allow_training, bool):
            raise ModelCatalogError(f"{ctx}: vision, paid e allow_training devem ser booleanos.")
        try:
            weight = int(entry.get("weight", 1))
        except (TypeError, ValueError) as exc:
            raise ModelCatalogError(f"{ctx}.weight deve ser inteiro >= 0.") from exc
        if weight < 0:
            raise ModelCatalogError(f"{ctx}.weight não pode ser negativo.")
        entries.append(
            TaskModelEntry(
                provider=provider,
                model=model,
                role=role,
                vision=vision,
                paid=paid,
                allow_training=allow_training,
                weight=weight,
            )
        )
    return tuple(entries)


def _parse_transcription(raw_tasks: dict[str, Any]) -> TranscriptionDefaults:
    tr = _require_dict(raw_tasks.get("transcription"), "tasks.transcription")
    return TranscriptionDefaults(
        gpu_model=_require_non_empty_str(tr.get("gpu_model"), "tasks.transcription.gpu_model"),
        cpu_model=_require_non_empty_str(tr.get("cpu_model"), "tasks.transcription.cpu_model"),
        gpu_compute_type=_require_non_empty_str(
            tr.get("gpu_compute_type", "float16"), "tasks.transcription.gpu_compute_type"
        ),
        cpu_compute_type=_require_non_empty_str(
            tr.get("cpu_compute_type", "int8"), "tasks.transcription.cpu_compute_type"
        ),
    )


def parse_catalog_dict(raw: dict[str, Any]) -> ModelCatalog:
    """Valida e converte um dicionário YAML em ModelCatalog tipado."""
    if not isinstance(raw, dict):
        raise ModelCatalogError("Catálogo models.yaml inválido: raiz deve ser mapeamento YAML.")
    version = raw.get("version")
    if version != 1:
        raise ModelCatalogError(f"Versão de models.yaml não suportada: {version!r} (esperado: 1).")

    defaults = _parse_defaults(raw)
    roles = _parse_roles(raw)
    providers = _parse_providers(raw)
    raw_tasks = _require_dict(raw.get("tasks"), "tasks")

    synthesis_vision = _parse_task_entries(
        raw_tasks.get("synthesis_vision"), "synthesis_vision", providers, roles
    )
    if not synthesis_vision:
        raise ModelCatalogError("tasks.synthesis_vision não pode ser vazia.")
    synthesis_text = _parse_task_entries(
        raw_tasks.get("synthesis_text"), "synthesis_text", providers, roles
    )
    figure_curation = _parse_task_entries(
        raw_tasks.get("figure_curation"), "figure_curation", providers, roles
    )
    transcription = _parse_transcription(raw_tasks)

    return ModelCatalog(
        version=version,
        defaults=defaults,
        roles=roles,
        providers=providers,
        synthesis_vision=synthesis_vision,
        synthesis_text=synthesis_text,
        figure_curation=figure_curation,
        transcription=transcription,
    )


def load_catalog(home_dir: Path | None = None) -> ModelCatalog:
    """Carrega models.yaml embutido com merge opcional de <KE_HOME>/models.yaml."""
    base_data = load_packaged_yaml()
    override_path = ke_home(home_dir) / "models.yaml"
    if override_path.is_file():
        try:
            override_raw = yaml.safe_load(override_path.read_text(encoding="utf-8"))
        except yaml.YAMLError as exc:
            raise ModelCatalogError(
                f"Erro de sintaxe YAML em {override_path}: {exc}"
            ) from exc
        if override_raw is not None:
            if not isinstance(override_raw, dict):
                raise ModelCatalogError(
                    f"Override {override_path} inválido: esperado mapeamento YAML na raiz."
                )
            base_data = _merge_catalog_dicts(base_data, override_raw)
    return parse_catalog_dict(base_data)


def resolve_privacy(catalog: ModelCatalog, *, course_privacy: str | None = None) -> str:
    """Resolve política de privacidade: SYNTH_PRIVACY (env) > course.yaml > defaults.privacy."""
    env_val = os.getenv("SYNTH_PRIVACY", "").strip().lower()
    if env_val:
        if env_val not in VALID_PRIVACY:
            raise ModelCatalogError(
                f"SYNTH_PRIVACY inválida: '{env_val}' (use 'strict' ou 'allow-training')."
            )
        return env_val
    if course_privacy is not None and str(course_privacy).strip():
        cp = str(course_privacy).strip().lower()
        if cp not in VALID_PRIVACY:
            raise ModelCatalogError(
                f"course.privacy inválida: '{cp}' (use 'strict' ou 'allow-training')."
            )
        return cp
    return catalog.defaults.privacy


def resolve_cost_policy(catalog: ModelCatalog) -> tuple[bool, float]:
    """Resolve trava de modelos pagos: (allow_paid, max_cost_usd). Padrão: (False, 0.0)."""
    env_allow = os.getenv("SYNTH_ALLOW_PAID", "").strip().lower()
    if env_allow:
        if env_allow in TRUE_VALUES:
            allow_paid = True
        elif env_allow in FALSE_VALUES:
            allow_paid = False
        else:
            raise ModelCatalogError(
                f"SYNTH_ALLOW_PAID inválida: '{env_allow}' (use 'true' ou 'false')."
            )
    else:
        allow_paid = catalog.defaults.allow_paid

    env_max = os.getenv("SYNTH_MAX_COST_USD", "").strip()
    if env_max:
        try:
            max_cost = float(env_max)
        except ValueError as exc:
            raise ModelCatalogError(f"SYNTH_MAX_COST_USD inválida: '{env_max}'.") from exc
        if max_cost < 0:
            raise ModelCatalogError("SYNTH_MAX_COST_USD não pode ser negativa.")
    else:
        max_cost = catalog.defaults.max_cost_usd

    if not allow_paid:
        return False, 0.0
    return True, max_cost


def filter_task_entries(
    entries: tuple[TaskModelEntry, ...] | list[TaskModelEntry],
    *,
    privacy: str,
    allow_paid: bool,
) -> tuple[list[TaskModelEntry], list[tuple[TaskModelEntry, str]]]:
    """Filtra entradas conforme travas privacy/allow_paid, retornando (ativas, descartadas)."""
    if privacy not in VALID_PRIVACY:
        raise ModelCatalogError(f"Política privacy inválida: '{privacy}'.")
    active: list[TaskModelEntry] = []
    discarded: list[tuple[TaskModelEntry, str]] = []
    for entry in entries:
        if privacy == "strict" and entry.allow_training:
            discarded.append((entry, "privacy=strict (allow_training bloqueado)"))
            continue
        if not allow_paid and entry.paid:
            discarded.append((entry, "allow_paid=false (modelo pago bloqueado)"))
            continue
        active.append(entry)
    return active, discarded
