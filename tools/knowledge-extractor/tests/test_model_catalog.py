"""LRT-61 + LRT-57: manifesto models.yaml explícito, override de raiz e travas privacy/cost."""

from __future__ import annotations

import copy

import pytest

from knowledge_extractor import model_catalog as mc


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch):
    for var in ("KE_HOME", "SYNTH_PRIVACY", "SYNTH_ALLOW_PAID", "SYNTH_MAX_COST_USD"):
        monkeypatch.delenv(var, raising=False)


def test_carrega_catalogo_embutido_com_defaults_seguros(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    cat = mc.load_catalog()

    assert cat.version == 1
    assert cat.defaults.strategy == "priority"
    assert cat.defaults.privacy == "strict"
    assert cat.defaults.allow_paid is False
    assert cat.defaults.max_cost_usd == 0.0
    assert set(cat.providers) == {
        "gemini",
        "omniroute",
        "ninerouter",
        "freellm",
        "openrouter",
        "ollama",
    }
    assert set(cat.roles) == {"executor-free", "executor-low-cost", "thinking", "reviewer"}
    assert len(cat.synthesis_vision) >= 1
    assert len(cat.synthesis_text) >= 1
    assert len(cat.figure_curation) >= 1
    assert cat.transcription.gpu_model == "large-v3"
    assert cat.transcription.cpu_model == "small"

    # Padrão canônico do template não contém rotas pagas nem com cessão para treino
    for chain in (cat.synthesis_vision, cat.synthesis_text, cat.figure_curation):
        assert all(not entry.paid for entry in chain)
        assert all(not entry.allow_training for entry in chain)


def test_override_parcial_em_ke_home_preserva_outras_secoes(tmp_path, monkeypatch):
    (tmp_path / "course.yaml").write_text("course: {}\n", encoding="utf-8")
    (tmp_path / "models.yaml").write_text(
        """
tasks:
  figure_curation:
    - provider: ollama
      model: qwen2.5:7b-instruct
      role: executor-free
      vision: false
      paid: false
      allow_training: false
      weight: 100
""".lstrip(),
        encoding="utf-8",
    )
    monkeypatch.chdir(tmp_path)

    base = mc.load_catalog(home_dir=tmp_path / "outro_vazio")
    cat = mc.load_catalog()

    assert len(cat.figure_curation) == 1
    assert cat.figure_curation[0].provider == "ollama"
    assert cat.figure_curation[0].model == "qwen2.5:7b-instruct"
    # Demais seções seguem preservadas do manifesto embarcado
    assert cat.synthesis_vision == base.synthesis_vision
    assert cat.providers == base.providers


@pytest.mark.parametrize(
    "mutator",
    [
        lambda d: d.__setitem__("version", 2),
        lambda d: d["defaults"].__setitem__("privacy", "open-bar"),
        lambda d: d["tasks"].__setitem__("synthesis_vision", []),
        lambda d: d["tasks"]["synthesis_vision"][0].__setitem__("provider", "desconhecido"),
        lambda d: d["tasks"]["synthesis_vision"][0].__setitem__("role", "arquiteto-inexistente"),
    ],
)
def test_schema_invalido_levanta_model_catalog_error(mutator):
    raw = copy.deepcopy(mc.load_packaged_yaml())
    mutator(raw)
    with pytest.raises(mc.ModelCatalogError):
        mc.parse_catalog_dict(raw)


def test_resolve_privacy_respeita_precedencia(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    cat = mc.load_catalog()

    assert mc.resolve_privacy(cat) == "strict"
    assert mc.resolve_privacy(cat, course_privacy="allow-training") == "allow-training"

    monkeypatch.setenv("SYNTH_PRIVACY", "strict")
    assert mc.resolve_privacy(cat, course_privacy="allow-training") == "strict"

    monkeypatch.setenv("SYNTH_PRIVACY", "invalido")
    with pytest.raises(mc.ModelCatalogError):
        mc.resolve_privacy(cat)


def test_resolve_cost_policy_respeita_trava_zero_padrao(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    cat = mc.load_catalog()

    assert mc.resolve_cost_policy(cat) == (False, 0.0)

    # Sem SYNTH_ALLOW_PAID=true, o teto permanece bloqueado em 0.0
    monkeypatch.setenv("SYNTH_MAX_COST_USD", "1.50")
    assert mc.resolve_cost_policy(cat) == (False, 0.0)

    monkeypatch.setenv("SYNTH_ALLOW_PAID", "true")
    monkeypatch.setenv("SYNTH_MAX_COST_USD", "0.50")
    assert mc.resolve_cost_policy(cat) == (True, 0.5)


def test_filter_task_entries_bloqueia_treino_e_pago_por_padrao():
    entries = (
        mc.TaskModelEntry("gemini", "gemini-3.5-flash", "executor-low-cost", True, False, False, 45),
        mc.TaskModelEntry("openrouter", "paid/model", "thinking", True, True, False, 25),
        mc.TaskModelEntry("openrouter", "train/model:free", "executor-free", True, False, True, 20),
    )

    active, discarded = mc.filter_task_entries(entries, privacy="strict", allow_paid=False)
    assert [e.model for e in active] == ["gemini-3.5-flash"]
    assert [(e.model, reason) for e, reason in discarded] == [
        ("paid/model", "allow_paid=false (modelo pago bloqueado)"),
        ("train/model:free", "privacy=strict (allow_training bloqueado)"),
    ]

    active_all, discarded_none = mc.filter_task_entries(
        entries, privacy="allow-training", allow_paid=True
    )
    assert len(active_all) == 3
    assert discarded_none == []


def test_zero_ids_de_llm_hardcoded_em_src_python():
    from pathlib import Path

    src_dir = Path(mc.__file__).resolve().parent
    forbidden_fragments = (
        "gemini-2.5-flash",
        "gemini-3.5-flash",
        "gemini-2.0-flash",
        "glm-5.3-flash",
        "nemotron-3.5",
        "gemma-4-31b",
        "gemma-4-26b",
        "dots-3-note-preview",
        "qwen2.5:7b-instruct",
        "qwen3.6-plus",
        "deepseek-chat",
        "auto/best-vision",
        "auto/best-fast",
    )
    for py_file in sorted(src_dir.glob("*.py")):
        text = py_file.read_text(encoding="utf-8")
        for frag in forbidden_fragments:
            assert frag not in text, (
                f"ID de modelo '{frag}' hardcoded em {py_file.name} (deve residir apenas em models.yaml)"
            )
