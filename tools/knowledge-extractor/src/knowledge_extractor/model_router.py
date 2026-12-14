"""Resolvedor Multi-Gateway e cadeias de modelos de síntese/figuras sobre models.yaml (SPEC-LRT-10 / LRT-52 + LRT-59).

Formato de override avançado via SYNTH_MODELS / SYNTH_TEXT_MODELS / FIGURE_MODELS:

    provedor:id-do-modelo[:peso][;flag;flag]

- provedor = 1º campo (gemini, omniroute, ninerouter, freellm, openrouter, ollama); o id pode conter ':' (ex.: x/y:free).
- peso = último campo, se for inteiro >= 0 (padrão 1). Usado em strategy=weighted.
- flags: allow_training, vision, text.
"""

from __future__ import annotations

import base64
import json
import logging
import os
import random
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from rich.console import Console

from knowledge_extractor.errors import PROGRAMMING_ERRORS, describe
from knowledge_extractor.model_catalog import (
    VALID_STRATEGIES,
    ModelCatalog,
    TaskModelEntry,
    filter_task_entries,
    load_catalog,
    resolve_cost_policy,
    resolve_privacy,
)
from knowledge_extractor.paths import cache_dir

console = Console(highlight=False)
log = logging.getLogger(__name__)

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENAI_COMPAT_PROVIDERS: tuple[str, ...] = ("omniroute", "ninerouter", "freellm")
PROVIDERS: tuple[str, ...] = (
    "gemini",
    "omniroute",
    "ninerouter",
    "freellm",
    "openrouter",
    "ollama",
)
HEALTH_FILE_NAME = "model_health.json"  # em <KE_HOME>/.cache/ (ver paths.ke_home)


@dataclass(frozen=True)
class ModelSpec:
    provider: str
    model: str
    weight: int = 1
    vision: bool = True
    allow_training: bool = False
    paid_override: bool | None = None

    @property
    def paid(self) -> bool:
        """Indica se a rota envolve cobrança (manifesto ou OpenRouter sem ':free')."""
        if self.paid_override is not None:
            return self.paid_override
        return self.provider == "openrouter" and not self.model.endswith(":free")

    @property
    def key(self) -> str:
        return f"{self.provider}:{self.model}"


def parse_models(raw: str, vision_default: bool = True) -> list[ModelSpec]:
    specs: list[ModelSpec] = []
    for entry in (e.strip() for e in (raw or "").split(",")):
        if not entry:
            continue
        head, *flags = [p.strip() for p in entry.split(";")]
        provider, sep, rest = head.partition(":")
        provider = provider.strip().lower()
        if not sep or not rest or provider not in PROVIDERS:
            raise ValueError(
                f"Entrada de modelo inválida: '{entry}' (use provedor:modelo[:peso], provedor ∈ {PROVIDERS})"
            )
        model, weight = rest, 1
        base, _, last = rest.rpartition(":")
        if base and last.isdigit():
            model, weight = base, int(last)
        flagset = {f.lower() for f in flags if f}
        unknown = flagset - {"allow_training", "vision", "text"}
        if unknown:
            raise ValueError(f"Flag desconhecida em '{entry}': {sorted(unknown)}")
        vision = vision_default
        if "vision" in flagset:
            vision = True
        if "text" in flagset:
            vision = False
        specs.append(
            ModelSpec(provider, model, weight, vision, "allow_training" in flagset)
        )
    return specs


def _entry_to_spec(entry: TaskModelEntry) -> ModelSpec:
    return ModelSpec(
        provider=entry.provider,
        model=entry.model,
        weight=entry.weight,
        vision=entry.vision,
        allow_training=entry.allow_training,
        paid_override=entry.paid,
    )


def _filter_specs(
    specs: list[ModelSpec], *, privacy: str, allow_paid: bool
) -> list[ModelSpec]:
    kept: list[ModelSpec] = []
    for spec in specs:
        if privacy == "strict" and spec.allow_training:
            continue
        if not allow_paid and spec.paid:
            continue
        kept.append(spec)
    return kept


def load_chain(
    task: str = "synthesis",
    *,
    gemini_model: str | None = None,
    course_privacy: str | None = None,
    catalog: ModelCatalog | None = None,
) -> list[ModelSpec]:
    """Monta a cadeia de modelos a partir de models.yaml, respeitando CLI > .env > models.yaml."""
    cat = catalog or load_catalog()
    privacy = resolve_privacy(cat, course_privacy=course_privacy)
    allow_paid, _ = resolve_cost_policy(cat)

    if task == "figure_curation":
        raw_fig = os.getenv("FIGURE_MODELS", "").strip()
        if raw_fig:
            chain = _filter_specs(
                parse_models(raw_fig, vision_default=True),
                privacy=privacy,
                allow_paid=allow_paid,
            )
        else:
            active_fig, _ = filter_task_entries(
                cat.figure_curation, privacy=privacy, allow_paid=allow_paid
            )
            chain = [_entry_to_spec(e) for e in active_fig]
    elif task == "synthesis":
        raw_vis = os.getenv("SYNTH_MODELS", "").strip()
        raw_txt = os.getenv("SYNTH_TEXT_MODELS", "").strip()
        if raw_vis:
            chain = _filter_specs(
                parse_models(raw_vis, vision_default=True),
                privacy=privacy,
                allow_paid=allow_paid,
            )
        else:
            active_vis, _ = filter_task_entries(
                cat.synthesis_vision, privacy=privacy, allow_paid=allow_paid
            )
            chain = [_entry_to_spec(e) for e in active_vis]

        if raw_txt:
            chain += _filter_specs(
                parse_models(raw_txt, vision_default=False),
                privacy=privacy,
                allow_paid=allow_paid,
            )
        elif not raw_vis:
            active_txt, _ = filter_task_entries(
                cat.synthesis_text, privacy=privacy, allow_paid=allow_paid
            )
            chain += [_entry_to_spec(e) for e in active_txt]
    else:
        raise ValueError(f"Tarefa desconhecida em load_chain: '{task}'")

    explicit_gm = (gemini_model or os.getenv("GEMINI_MODEL", "")).strip()
    if explicit_gm:
        gm_spec = ModelSpec(
            provider="gemini",
            model=explicit_gm,
            weight=50,
            vision=True,
            allow_training=False,
            paid_override=False,
        )
        chain = [gm_spec, *chain]

    seen: set[str] = set()
    return [s for s in chain if not (s.key in seen or seen.add(s.key))]


def weighted_order(specs: list[ModelSpec], rng: random.Random) -> list[ModelSpec]:
    """Sorteio ponderado sem reposição; peso 0 vai ao fim, na ordem da config."""
    pool = [s for s in specs if s.weight > 0]
    order: list[ModelSpec] = []
    while pool:
        pick = rng.choices(pool, weights=[s.weight for s in pool])[0]
        order.append(pick)
        pool.remove(pick)
    return order + [s for s in specs if s.weight == 0]


class ModelHealth:
    """Circuit breaker: cooldown persistido (429/503 repetidos) + desativação na execução (403/404)."""

    def __init__(
        self,
        path: Path | None = None,
        cooldown_min: float | None = None,
        threshold: int = 2,
    ) -> None:
        self.path = Path(
            path or os.getenv("SYNTH_HEALTH_FILE") or (cache_dir() / HEALTH_FILE_NAME)
        )
        self.cooldown_s = 60 * float(
            cooldown_min
            if cooldown_min is not None
            else os.getenv("SYNTH_COOLDOWN_MIN", "10")
        )
        self.threshold = threshold
        self.disabled: dict[str, str] = {}
        self.state: dict[str, dict] = {}
        try:
            self.state = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.state = {}

    def _save(self) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(self.state, indent=2), encoding="utf-8")
        except OSError:
            pass

    def available(self, key: str, now: float | None = None) -> bool:
        if key in self.disabled:
            return False
        return float(self.state.get(key, {}).get("cooldown_until", 0)) <= (
            now or time.time()
        )

    def record_transient(self, key: str, now: float | None = None) -> bool:
        """Conta falha transitória; retorna True se o modelo entrou em cooldown."""
        now = now or time.time()
        st = self.state.setdefault(key, {})
        st["failures"] = int(st.get("failures", 0)) + 1
        tripped = st["failures"] >= self.threshold
        if tripped:
            st["cooldown_until"] = now + self.cooldown_s
            st["failures"] = 0
        self._save()
        return tripped

    def record_success(self, key: str) -> None:
        if key in self.state:
            self.state.pop(key)
            self._save()

    def disable(self, key: str, reason: str) -> None:
        self.disabled[key] = reason


class ModelCallError(Exception):
    def __init__(self, status: int | None, message: str) -> None:
        super().__init__(f"{status or 'erro'}: {message}")
        self.status = status
        self.message = message


_PLACEHOLDER_PREFIXES: tuple[str, ...] = ("sua_", "your_", "changeme", "replace_")
_PLACEHOLDER_EXACT: frozenset[str] = frozenset({"xxx", "none", "null"})


def is_placeholder_key(val: str | None) -> bool:
    """True para string vazia ou placeholder (jamais bloqueia por prefixo AQ.* / AIza*)."""
    cleaned = (val or "").strip().strip('"').strip("'").strip()
    if not cleaned:
        return True
    low = cleaned.lower()
    if low in _PLACEHOLDER_EXACT:
        return True
    if low.startswith(_PLACEHOLDER_PREFIXES):
        return True
    return cleaned.startswith("<") and cleaned.endswith(">")


def _sanitize_secret_text(text: str, secrets_to_mask: tuple[str, ...] = ()) -> str:
    out = str(text)
    for sec in secrets_to_mask:
        if sec and len(sec) >= 6:
            out = out.replace(sec, "[REDACTED]")
    return out


@dataclass
class GeminiKeySlot:
    """Slot anônimo para rotação de chaves Gemini no .env (segredo nunca vai para repr/logs)."""

    slot_id: str
    secret: str = field(repr=False)
    vertexai: bool = False
    disabled_reason: str | None = None


class GeminiKeyPool:
    """Pool de chaves Gemini concentrado exclusivamente no .env (GEMINI_API_KEYS -> GEMINI_API_KEY)."""

    def __init__(self, slots: list[GeminiKeySlot] | None = None) -> None:
        self.slots: list[GeminiKeySlot] = list(slots or [])
        self._cursor: int = 0

    @classmethod
    def from_env(cls, api_key: str | None = None) -> GeminiKeyPool:
        raw_pool = os.getenv("GEMINI_API_KEYS", "")
        candidates: list[str] = []
        for item in raw_pool.split(","):
            cleaned = item.strip().strip('"').strip("'").strip()
            if not is_placeholder_key(cleaned):
                candidates.append(cleaned)
        if not candidates:
            single = (api_key or os.getenv("GEMINI_API_KEY", "")).strip().strip('"').strip("'")
            if not is_placeholder_key(single):
                candidates.append(single)

        seen: set[str] = set()
        slots: list[GeminiKeySlot] = []
        for key in candidates:
            if key in seen:
                continue
            seen.add(key)
            slots.append(GeminiKeySlot(slot_id=f"slot-{len(slots) + 1}", secret=key))
        return cls(slots)

    def available_slots(self, health: ModelHealth | None = None) -> list[GeminiKeySlot]:
        return [
            s
            for s in self.slots
            if not s.disabled_reason
            and (health is None or health.available(f"gemini-key:{s.slot_id}"))
        ]

    def next_slots(self, health: ModelHealth | None = None) -> list[GeminiKeySlot]:
        avail = self.available_slots(health)
        if not avail:
            return []
        idx = self._cursor % len(avail)
        self._cursor = (self._cursor + 1) % max(len(self.slots), 1)
        return avail[idx:] + avail[:idx]

    def disable_slot(self, slot_id: str, reason: str) -> None:
        for slot in self.slots:
            if slot.slot_id == slot_id:
                slot.disabled_reason = reason
                break

    def has_any_active(self, health: ModelHealth | None = None) -> bool:
        return bool(self.available_slots(health))


def _default_gemini_client_factory(api_key: str, vertexai: bool = False) -> Any:
    """Instancia genai.Client com api_key explícita, evitando captura indevida de GOOGLE_API_KEY."""
    from google import genai

    return genai.Client(api_key=api_key, vertexai=vertexai)


@dataclass
class SynthResult:
    content: str
    provider: str
    model: str
    attempts: list[dict] = field(default_factory=list)
    latency_s: float = 0.0
    tokens_in: int | None = None
    tokens_out: int | None = None
    key_slot: str | None = None

    def meta(self) -> dict:
        data = {
            "provider": self.provider,
            "model": self.model,
            "attempts": self.attempts,
            "latency_s": round(self.latency_s, 2),
            "tokens_in": self.tokens_in,
            "tokens_out": self.tokens_out,
        }
        if self.key_slot is not None:
            data["key_slot"] = self.key_slot
        return data


def _status_of(exc: Exception) -> int | None:
    for attr in ("status", "code", "status_code"):
        v = getattr(exc, attr, None)
        if isinstance(v, int):
            return v
    txt = str(exc).upper()
    for code, marks in (
        (401, ("401", "UNAUTHENTICATED")),
        (429, ("429", "RESOURCE_EXHAUSTED")),
        (503, ("503", "UNAVAILABLE", "OVERLOADED")),
        (404, ("404", "NOT_FOUND")),
        (403, ("403", "PERMISSION_DENIED")),
    ):
        if any(m in txt for m in marks):
            return code
    return None


def _is_timeout(exc: Exception) -> bool:
    return (
        "timeout" in type(exc).__name__.lower()
        or "DEADLINE" in str(exc).upper()
        or "TIMED OUT" in str(exc).upper()
    )


def _policy_message(spec: ModelSpec, status: int, msg: str) -> str:
    low = msg.lower()
    if (
        spec.provider == "openrouter"
        and status == 404
        and ("data policy" in low or "training" in low)
    ):
        return (
            f"{spec.key}: nenhum endpoint aceita data_collection=deny (o provedor exige coletar dados p/ treino). "
            "Para usá-lo, libere a coleta em openrouter.ai/settings/privacy E marque o modelo com ';allow_training' "
            "em SYNTH_MODELS — ciente de que o conteúdo do curso poderá ser retido. Modelo desativado nesta execução."
        )
    return f"{spec.key}: HTTP {status} ({msg[:200]}). Modelo desativado nesta execução."


# ---------------------------------------------------------------- provedores

Images = list[tuple[str | None, Path, str]]  # (rótulo, caminho, mime)


def call_gemini(
    client: Any,
    spec: ModelSpec,
    sys_prompt: str,
    user_text: str,
    images: Images,
    timeout: float,
) -> tuple[str, int | None, int | None]:
    if client is None:
        raise ModelCallError(None, "GEMINI_API_KEY ausente")
    from google.genai import types

    _GEMINI_SUPPORTED_MIMES = {
        "image/png",
        "image/jpeg",
        "image/webp",
        "image/heic",
        "image/heif",
    }
    parts: list[Any] = [types.Part.from_text(text=f"{sys_prompt}\n\n{user_text}")]
    for i, (label, path, mime) in enumerate(images, start=1):
        if label:
            parts.append(types.Part.from_text(text=f"[Frame {i:02d} — {label}]"))
        raw_bytes = path.read_bytes()
        eff_mime = mime
        if mime.lower() not in _GEMINI_SUPPORTED_MIMES:
            try:
                import io

                from PIL import Image

                with Image.open(io.BytesIO(raw_bytes)) as img:
                    buf = io.BytesIO()
                    img.convert("RGB").save(buf, format="PNG")
                    raw_bytes = buf.getvalue()
                    eff_mime = "image/png"
            except (OSError, ValueError):
                raw_bytes = b""
        if raw_bytes:
            parts.append(types.Part.from_bytes(data=raw_bytes, mime_type=eff_mime))
    resp = client.models.generate_content(
        model=spec.model, contents=[types.Content(role="user", parts=parts)]
    )
    text = (getattr(resp, "text", None) or "").strip()
    if not text:
        raise ModelCallError(None, "resposta vazia")
    um = getattr(resp, "usage_metadata", None)
    return (
        text,
        getattr(um, "prompt_token_count", None),
        getattr(um, "candidates_token_count", None),
    )


def _multimodal_blocks(user_text: str, images: Images) -> list[dict]:
    content: list[dict] = [{"type": "text", "text": user_text}]
    for i, (label, path, mime) in enumerate(images, start=1):
        if label:
            content.append({"type": "text", "text": f"[Frame {i:02d} — {label}]"})
        b64 = base64.b64encode(path.read_bytes()).decode("ascii")
        content.append(
            {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}}
        )
    return content


def openrouter_payload(
    spec: ModelSpec, sys_prompt: str, user_text: str, images: Images
) -> dict:
    return {
        "model": spec.model,
        "messages": [
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": _multimodal_blocks(user_text, images)},
        ],
        "temperature": 0.3,
        # Privacidade: nunca liberar coleta implicitamente.
        "provider": {"data_collection": "allow" if spec.allow_training else "deny"},
        # Pede o custo real (usage.cost, US$) para o teto SYNTH_MAX_COST_USD.
        "usage": {"include": True},
    }


def openai_compatible_payload(
    spec: ModelSpec, sys_prompt: str, user_text: str, images: Images
) -> dict:
    """Payload OpenAI Chat Completions limpo (sem extensões proprietárias do OpenRouter)."""
    user_content: str | list[dict] = (
        _multimodal_blocks(user_text, images) if images else user_text
    )
    return {
        "model": spec.model,
        "messages": [
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": user_content},
        ],
        "temperature": 0.3,
    }


def _post_chat_completions(
    http: Any,
    url: str,
    payload: dict,
    headers: dict[str, str],
    timeout: float,
    cost_sink: list[float] | None = None,
) -> tuple[str, int | None, int | None]:
    import httpx

    client = http or httpx.Client()
    try:
        r = client.post(url, json=payload, headers=headers, timeout=timeout)
    finally:
        if http is None:
            client.close()
    if r.status_code >= 400:
        try:
            err_obj = r.json().get("error", {})
            msg = err_obj.get("message", "") if isinstance(err_obj, dict) else str(err_obj)
            msg = msg or r.text
        except ValueError:
            msg = r.text
        raise ModelCallError(
            r.status_code, msg
        )  # só a mensagem do servidor; nunca headers/chave
    data = r.json()
    if data.get("error"):
        err = data["error"]
        raise ModelCallError(
            err.get("code") if isinstance(err, dict) and isinstance(err.get("code"), int) else None,
            str(err.get("message", err) if isinstance(err, dict) else err),
        )
    text = ((data.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
    if not text.strip():
        raise ModelCallError(None, "resposta vazia")
    usage = data.get("usage") or {}
    if cost_sink is not None:
        try:
            cost_sink.append(float(usage.get("cost") or 0.0))
        except (TypeError, ValueError):
            cost_sink.append(0.0)
    return text.strip(), usage.get("prompt_tokens"), usage.get("completion_tokens")


def call_openrouter(
    http: Any,
    spec: ModelSpec,
    sys_prompt: str,
    user_text: str,
    images: Images,
    timeout: float,
    cost_sink: list[float] | None = None,
) -> tuple[str, int | None, int | None]:
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not key:
        raise ModelCallError(None, "OPENROUTER_API_KEY ausente")
    payload = openrouter_payload(spec, sys_prompt, user_text, images)
    headers = {"Authorization": f"Bearer {key}", "X-Title": "knowledge-extractor"}
    return _post_chat_completions(
        http, OPENROUTER_URL, payload, headers, timeout, cost_sink=cost_sink
    )


def call_openai_compatible(
    http: Any,
    spec: ModelSpec,
    sys_prompt: str,
    user_text: str,
    images: Images,
    timeout: float,
    *,
    base_url_env: str,
    api_key_env: str | None = None,
    default_base_url: str | None = None,
) -> tuple[str, int | None, int | None]:
    base_url = (os.getenv(base_url_env, "") or (default_base_url or "")).strip().rstrip("/")
    if not base_url:
        raise ModelCallError(None, f"{base_url_env} ausente")
    key = os.getenv(api_key_env, "").strip() if api_key_env else ""
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    payload = openai_compatible_payload(spec, sys_prompt, user_text, images)
    return _post_chat_completions(
        http, f"{base_url}/chat/completions", payload, headers, timeout
    )


# ---------------------------------------------------------------- roteador


class ModelRouter:
    def __init__(
        self,
        chain: list[ModelSpec] | None = None,
        gemini_client: Any = None,
        http: Any = None,
        health: ModelHealth | None = None,
        seed: int | str | None = None,
        retries: int | None = None,
        backoff_s: float | None = None,
        timeout_s: float | None = None,
        sleep: Callable[[float], None] = time.sleep,
        max_cost_usd: float | None = None,
        strategy: str | None = None,
        task: str = "synthesis",
        gemini_model: str | None = None,
        course_privacy: str | None = None,
        catalog: ModelCatalog | None = None,
        key_pool: GeminiKeyPool | None = None,
        gemini_client_factory: Callable[[str, bool], Any] | None = None,
    ) -> None:
        self.catalog = catalog or load_catalog()
        resolved_strategy = (
            strategy or os.getenv("SYNTH_STRATEGY") or self.catalog.defaults.strategy
        ).strip().lower()
        if resolved_strategy not in VALID_STRATEGIES:
            raise ValueError(
                f"Estratégia inválida: '{resolved_strategy}' (use {VALID_STRATEGIES})"
            )
        self.strategy = resolved_strategy
        self.chain = (
            chain
            if chain is not None
            else load_chain(
                task=task,
                gemini_model=gemini_model,
                course_privacy=course_privacy,
                catalog=self.catalog,
            )
        )
        self.gemini_client = gemini_client
        self.key_pool = key_pool if key_pool is not None else GeminiKeyPool.from_env()
        self.gemini_client_factory = (
            gemini_client_factory or _default_gemini_client_factory
        )
        self._slot_clients: dict[tuple[str, bool], Any] = {}
        self.http = http
        self.health = health or ModelHealth(
            cooldown_min=self.catalog.defaults.cooldown_minutes
            if not os.getenv("SYNTH_COOLDOWN_MIN")
            else None
        )
        seed = seed if seed is not None else os.getenv("SYNTH_SEED") or None
        self.rng = random.Random(
            int(seed) if isinstance(seed, str) and seed.isdigit() else seed
        )
        self.retries = (
            retries
            if retries is not None
            else int(os.getenv("SYNTH_RETRIES", str(self.catalog.defaults.retries)))
        )
        self.backoff_s = (
            backoff_s
            if backoff_s is not None
            else float(
                os.getenv("SYNTH_BACKOFF_S", str(self.catalog.defaults.backoff_seconds))
            )
        )
        self.timeout_s = (
            timeout_s
            if timeout_s is not None
            else float(os.getenv("SYNTH_TIMEOUT_S", "300"))
        )
        self.sleep = sleep
        if max_cost_usd is not None:
            self.max_cost_usd = float(max_cost_usd)
        else:
            self.max_cost_usd = resolve_cost_policy(self.catalog)[1]
        self._costs: list[float] = []
        self.disabled_providers: dict[str, str] = {}

    @property
    def spent_usd(self) -> float:
        """Gasto acumulado com modelos pagos nesta execução (usage.cost)."""
        return sum(self._costs)

    def budget_ok(self, spec: ModelSpec) -> bool:
        return not spec.paid or self.spent_usd < self.max_cost_usd

    def candidates(
        self, needs_vision: bool, providers: tuple[str, ...] = PROVIDERS
    ) -> list[ModelSpec]:
        pool = [
            s
            for s in self.chain
            if s.provider in providers
            and s.provider not in self.disabled_providers
            and (s.vision or not needs_vision)
        ]
        ordered = (
            weighted_order(pool, self.rng)
            if self.strategy == "weighted"
            else list(pool)
        )
        return [s for s in ordered if self.health.available(s.key)]

    def _client_for_slot(
        self, slot: GeminiKeySlot, *, vertexai_override: bool | None = None
    ) -> Any:
        vx = slot.vertexai if vertexai_override is None else vertexai_override
        cache_key = (slot.slot_id, vx)
        if cache_key not in self._slot_clients:
            self._slot_clients[cache_key] = self.gemini_client_factory(slot.secret, vx)
        return self._slot_clients[cache_key]

    def _probe_local_gateway(
        self, url: str, headers: dict[str, str], timeout: float
    ) -> str | None:
        """Retorna None se saudável; senão motivo curto ('401 UNAUTHENTICATED' ou 'offline (...)')."""
        import httpx

        client = self.http or httpx.Client()
        try:
            r = client.get(url, headers=headers, timeout=timeout)
        except (httpx.HTTPError, OSError):
            return f"offline ({url})"
        finally:
            if self.http is None:
                client.close()
        if r.status_code == 401:
            return "401 UNAUTHENTICATED"
        if r.status_code >= 500:
            return f"HTTP {r.status_code} ({url})"
        return None

    def preflight(
        self,
        *,
        providers: tuple[str, ...] = PROVIDERS,
        needs_vision: bool = False,
        print_banner: bool = True,
        run_healthchecks: bool = True,
    ) -> dict[str, Any]:
        """Verifica chaves, saúde dos gateways locais (1.5s) e imprime o Plano Efetivo de Modelos."""
        timeout = self.catalog.defaults.preflight_timeout_seconds
        seen_providers = list(
            dict.fromkeys(s.provider for s in self.chain if s.provider in providers)
        )
        for prov in seen_providers:
            if prov == "gemini":
                if self.gemini_client is None and not self.key_pool.has_any_active(self.health):
                    self.disabled_providers[prov] = "GEMINI_API_KEY / GEMINI_API_KEYS ausente"
            elif prov == "openrouter":
                if is_placeholder_key(os.getenv("OPENROUTER_API_KEY", "")):
                    self.disabled_providers[prov] = "OPENROUTER_API_KEY ausente"
            elif prov in OPENAI_COMPAT_PROVIDERS:
                cfg = self.catalog.providers[prov]
                base_url = os.getenv(cfg.base_url_env or "", "").strip().rstrip("/")
                if not base_url:
                    self.disabled_providers[prov] = f"{cfg.base_url_env} ausente"
                elif run_healthchecks and cfg.local_healthcheck:
                    key = os.getenv(cfg.api_key_env or "", "").strip()
                    headers = {"Authorization": f"Bearer {key}"} if key else {}
                    err = self._probe_local_gateway(f"{base_url}/models", headers, timeout)
                    if err:
                        self.disabled_providers[prov] = err
            elif prov == "ollama" and run_healthchecks:
                cfg = self.catalog.providers["ollama"]
                if cfg.local_healthcheck:
                    base_url = (
                        os.getenv(cfg.base_url_env or "OLLAMA_BASE_URL", "")
                        or (cfg.default_base_url or "http://localhost:11434")
                    ).strip().rstrip("/")
                    err = self._probe_local_gateway(f"{base_url}/api/tags", {}, timeout)
                    if err:
                        self.disabled_providers[prov] = err

        active = [s.key for s in self.candidates(needs_vision=needs_vision, providers=providers)]
        slots_count = len(self.key_pool.available_slots(self.health))
        if print_banner:
            summary_chain = " → ".join(active) if active else "(nenhum modelo cloud ativo)"
            slots_info = f" · pool Gemini: {slots_count} slot(s)" if "gemini" in seen_providers and slots_count else ""
            console.print(
                f"[cyan]📋 Plano Efetivo de Modelos ({self.strategy}{slots_info}):[/cyan] {summary_chain}"
            )
            for prov, reason in self.disabled_providers.items():
                if prov in seen_providers:
                    console.print(f"[dim]   ⏭ {prov} pulado: {reason}[/dim]")
        return {
            "active": active,
            "skipped_providers": dict(self.disabled_providers),
            "gemini_slots": slots_count,
        }

    def _call(self, spec: ModelSpec, sys_prompt: str, user_text: str, images: Images):
        if spec.provider == "gemini":
            return call_gemini(
                self.gemini_client, spec, sys_prompt, user_text, images, self.timeout_s
            )
        if spec.provider == "openrouter":
            return call_openrouter(
                self.http, spec, sys_prompt, user_text, images, self.timeout_s, self._costs
            )
        if spec.provider in OPENAI_COMPAT_PROVIDERS:
            prov_cfg = self.catalog.providers[spec.provider]
            return call_openai_compatible(
                self.http,
                spec,
                sys_prompt,
                user_text,
                images,
                self.timeout_s,
                base_url_env=prov_cfg.base_url_env or f"{spec.provider.upper()}_BASE_URL",
                api_key_env=prov_cfg.api_key_env,
                default_base_url=prov_cfg.default_base_url,
            )
        raise ModelCallError(None, f"Provedor não suportado no roteador cloud: {spec.provider}")

    def _synthesize_gemini_pool(
        self,
        spec: ModelSpec,
        sys_prompt: str,
        user_text: str,
        images: Images,
        attempts: list[dict],
        t_all: float,
    ) -> SynthResult | None:
        """Executa tentativa do modelo Gemini rotacionando entre os slots disponíveis do .env."""
        slots = self.key_pool.next_slots(self.health)
        if not slots:
            self.disabled_providers["gemini"] = "GEMINI_API_KEY / GEMINI_API_KEYS ausente"
            attempts.append({"model": spec.key, "try": 0, "status": "sem_chave"})
            return None

        multi_slot = len(slots) > 1
        for slot in slots:
            max_tries = 1 if multi_slot else self.retries
            for n in range(1, max_tries + 1):
                t0 = time.perf_counter()
                rec: dict[str, Any] = {"model": spec.key, "try": n, "key_slot": slot.slot_id}
                try:
                    client = self._client_for_slot(slot)
                    text, tin, tout = call_gemini(
                        client, spec, sys_prompt, user_text, images, self.timeout_s
                    )
                    rec.update(status="ok", latency_s=round(time.perf_counter() - t0, 2))
                    attempts.append(rec)
                    self.health.record_success(spec.key)
                    self.health.record_success(f"gemini-key:{slot.slot_id}")
                    return SynthResult(
                        text,
                        spec.provider,
                        spec.model,
                        attempts,
                        time.perf_counter() - t_all,
                        tin,
                        tout,
                        key_slot=slot.slot_id,
                    )
                except Exception as exc:
                    if isinstance(exc, PROGRAMMING_ERRORS):
                        log.error("Erro de programação ao chamar %s: %s", spec.key, describe(exc))
                        raise
                    status = getattr(exc, "status", None) if isinstance(exc, ModelCallError) else _status_of(exc)
                    safe_msg = _sanitize_secret_text(
                        getattr(exc, "message", str(exc)), (slot.secret,)
                    )
                    log.warning(
                        "%s [%s] tentativa %d falhou: %s",
                        spec.key,
                        slot.slot_id,
                        n,
                        _sanitize_secret_text(describe(exc), (slot.secret,)),
                    )
                    rec.update(
                        status=status or ("timeout" if _is_timeout(exc) else "erro"),
                        latency_s=round(time.perf_counter() - t0, 2),
                    )
                    attempts.append(rec)

                    if status == 401:
                        # Fallback único vertexai=False -> True para chaves modernas AQ.*
                        if slot.secret.startswith("AQ.") and not slot.vertexai:
                            t_vx = time.perf_counter()
                            rec_vx: dict[str, Any] = {
                                "model": spec.key,
                                "try": n + 1,
                                "key_slot": slot.slot_id,
                            }
                            try:
                                vx_client = self._client_for_slot(slot, vertexai_override=True)
                                text, tin, tout = call_gemini(
                                    vx_client, spec, sys_prompt, user_text, images, self.timeout_s
                                )
                                slot.vertexai = True
                                rec_vx.update(status="ok", latency_s=round(time.perf_counter() - t_vx, 2))
                                attempts.append(rec_vx)
                                self.health.record_success(spec.key)
                                return SynthResult(
                                    text,
                                    spec.provider,
                                    spec.model,
                                    attempts,
                                    time.perf_counter() - t_all,
                                    tin,
                                    tout,
                                    key_slot=slot.slot_id,
                                )
                            except Exception as exc_vx:
                                if isinstance(exc_vx, PROGRAMMING_ERRORS):
                                    raise
                                st_vx = (
                                    getattr(exc_vx, "status", None)
                                    if isinstance(exc_vx, ModelCallError)
                                    else _status_of(exc_vx)
                                )
                                rec_vx.update(
                                    status=st_vx or ("timeout" if _is_timeout(exc_vx) else "erro"),
                                    latency_s=round(time.perf_counter() - t_vx, 2),
                                )
                                attempts.append(rec_vx)

                        self.key_pool.disable_slot(slot.slot_id, "401 UNAUTHENTICATED")
                        console.print(
                            f"[bold yellow]⛔ gemini [{slot.slot_id}]: HTTP 401 UNAUTHENTICATED — slot desativado nesta execução.[/bold yellow]"
                        )
                        if not self.key_pool.has_any_active(self.health):
                            self.disabled_providers["gemini"] = "401 UNAUTHENTICATED"
                            return None
                        break

                    if status in (403, 404):
                        reason = _policy_message(spec, status, safe_msg)
                        self.health.disable(spec.key, reason)
                        console.print(f"[bold yellow]⛔ {reason}[/bold yellow]")
                        return None

                    if status in (429, 503) or _is_timeout(exc):
                        if not multi_slot and n < max_tries:
                            console.print(
                                f"[yellow]⏳ {spec.key} [{slot.slot_id}]: {rec['status']} (tentativa {n}/{max_tries}) — aguardando {self.backoff_s * n:.0f}s[/yellow]"
                            )
                            self.sleep(self.backoff_s * n)
                            continue
                        if multi_slot:
                            self.health.record_transient(f"gemini-key:{slot.slot_id}")
                            console.print(
                                f"[yellow]🔁 {spec.key} [{slot.slot_id}] retornou {rec['status']} — alternando para o próximo slot do .env...[/yellow]"
                            )
                        elif self.health.record_transient(spec.key):
                            console.print(
                                f"[yellow]🧊 {spec.key} em cooldown por {self.health.cooldown_s / 60:.0f} min.[/yellow]"
                            )
                        break

                    console.print(
                        f"[yellow]⚠ {spec.key} [{slot.slot_id}] falhou ({type(exc).__name__}: {safe_msg[:200]}).[/yellow]"
                    )
                    break
        return None

    def synthesize(
        self,
        sys_prompt: str,
        user_text: str,
        images: Images | None = None,
        providers: tuple[str, ...] = PROVIDERS,
    ) -> SynthResult:
        images = images or []
        order = self.candidates(bool(images), providers)
        if not order:
            raise RuntimeError(
                "Nenhum modelo disponível na cadeia (filtro de visão, cooldown ou desativados)."
            )
        attempts: list[dict] = []
        t_all = time.perf_counter()
        for spec in order:
            if spec.provider in self.disabled_providers or not self.health.available(spec.key):
                continue
            if not self.budget_ok(spec):
                console.print(
                    f"[yellow]💰 {spec.key} pulado: teto SYNTH_MAX_COST_USD="
                    f"{self.max_cost_usd:.2f} atingido (gasto {self.spent_usd:.4f}).[/yellow]"
                )
                attempts.append({"model": spec.key, "try": 0, "status": "teto_custo"})
                continue

            if spec.provider == "gemini" and self.gemini_client is None:
                res = self._synthesize_gemini_pool(
                    spec, sys_prompt, user_text, images, attempts, t_all
                )
                if res is not None:
                    return res
                console.print("[yellow]🔄 Próximo modelo da cadeia...[/yellow]")
                continue

            for n in range(1, self.retries + 1):
                t0 = time.perf_counter()
                rec = {"model": spec.key, "try": n}
                try:
                    text, tin, tout = self._call(spec, sys_prompt, user_text, images)
                except Exception as exc:  # SDKs/HTTP de provedores lançam tipos variados; tudo é logado e vira tentativa
                    if isinstance(exc, PROGRAMMING_ERRORS):
                        log.error(
                            "Erro de programação ao chamar %s: %s",
                            spec.key,
                            describe(exc),
                        )
                        raise
                    log.warning(
                        "%s tentativa %d falhou: %s", spec.key, n, describe(exc)
                    )
                    status = (
                        getattr(exc, "status", None)
                        if isinstance(exc, ModelCallError)
                        else _status_of(exc)
                    )
                    rec.update(
                        status=status or ("timeout" if _is_timeout(exc) else "erro"),
                        latency_s=round(time.perf_counter() - t0, 2),
                    )
                    attempts.append(rec)
                    msg = getattr(exc, "message", str(exc))
                    if status == 401:
                        self.disabled_providers[spec.provider] = "401 UNAUTHENTICATED"
                        console.print(
                            f"[bold yellow]⛔ {spec.provider}: HTTP 401 UNAUTHENTICATED ({msg[:160]}). Provedor desativado nesta execução.[/bold yellow]"
                        )
                        break
                    if status in (403, 404):
                        reason = _policy_message(spec, status, msg)
                        self.health.disable(spec.key, reason)
                        console.print(f"[bold yellow]⛔ {reason}[/bold yellow]")
                        break
                    if status in (429, 503) or _is_timeout(exc):
                        if n < self.retries:
                            console.print(
                                f"[yellow]⏳ {spec.key}: {rec['status']} (tentativa {n}/{self.retries}) — aguardando {self.backoff_s * n:.0f}s[/yellow]"
                            )
                            self.sleep(self.backoff_s * n)
                            continue
                        if self.health.record_transient(spec.key):
                            console.print(
                                f"[yellow]🧊 {spec.key} em cooldown por {self.health.cooldown_s / 60:.0f} min.[/yellow]"
                            )
                        break
                    console.print(
                        f"[yellow]⚠ {spec.key} falhou ({type(exc).__name__}: {msg[:200]}).[/yellow]"
                    )
                    break
                rec.update(status="ok", latency_s=round(time.perf_counter() - t0, 2))
                attempts.append(rec)
                self.health.record_success(spec.key)
                return SynthResult(
                    text,
                    spec.provider,
                    spec.model,
                    attempts,
                    time.perf_counter() - t_all,
                    tin,
                    tout,
                )
            console.print("[yellow]🔄 Próximo modelo da cadeia...[/yellow]")
        err = RuntimeError(
            "Todos os modelos da cadeia falharam: "
            + ", ".join(f"{a['model']}={a['status']}" for a in attempts)
        )
        err.attempts = attempts  # type: ignore[attr-defined]
        raise err
