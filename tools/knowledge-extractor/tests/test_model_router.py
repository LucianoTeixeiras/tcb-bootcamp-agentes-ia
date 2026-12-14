"""LRT-07: rodízio ponderado, filtro multimodal, fallback, cooldown, política e privacidade (offline)."""

from __future__ import annotations

import json
import random

import httpx
import pytest

from knowledge_extractor import figures as fg
from knowledge_extractor import model_router as mr
from knowledge_extractor import synthesizer as sy
from knowledge_extractor import whisper_config as wc
from knowledge_extractor.mermaid_fixer import sanitize_markdown

CHAIN = (
    "gemini:gemini-2.5-flash:45,openrouter:z-ai/glm-5.3-flash:25,"
    "openrouter:nvidia/nemotron-3.5-super-vl:free:20;allow_training,"
    "gemini:gemini-3.5-flash-lite:5,openrouter:dots-studio/dots-3-note-preview:free:5,"
    "openrouter:google/gemma-4-31b-it:free:0"
)


@pytest.fixture(autouse=True)
def _env(monkeypatch, tmp_path):
    # fmt: off
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-SEGREDO-123")  # gitleaks:allow
    # fmt: on
    monkeypatch.setenv("SYNTH_HEALTH_FILE", str(tmp_path / ".cache/model_health.json"))
    for k in (
        "KE_HOME",
        "GEMINI_API_KEY",
        "GEMINI_API_KEYS",
        "SYNTH_MODELS",
        "SYNTH_TEXT_MODELS",
        "FIGURE_MODELS",
        "GEMINI_MODEL",
        "SYNTH_SEED",
        "SYNTH_STRATEGY",
        "SYNTH_PRIVACY",
        "SYNTH_ALLOW_PAID",
        "SYNTH_MAX_COST_USD",
        "OMNIROUTE_BASE_URL",
        "OMNIROUTE_API_KEY",
        "NINEROUTER_BASE_URL",
        "NINEROUTER_API_KEY",
        "FREELLM_BASE_URL",
        "FREELLM_API_KEY",
    ):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.chdir(tmp_path)


class Http:
    """Cliente httpx falso: responde por modelo com uma fila de (status, corpo)."""

    def __init__(self, script: dict[str, list[tuple[int, dict]]]):
        self.script, self.requests = script, []

    def post(self, url, json, headers, timeout):
        self.requests.append({"url": url, "json": json, "headers": headers})
        status, body = self.script[json["model"]].pop(0)
        return httpx.Response(status, json=body, request=httpx.Request("POST", url))


def ok(text="# Nota", tin=100, tout=50):
    return 200, {
        "choices": [{"message": {"content": text}}],
        "usage": {"prompt_tokens": tin, "completion_tokens": tout},
    }


def router(chain, http=None, health=None, seed=1, strategy="weighted", max_cost_usd=1.0, **kw):
    return mr.ModelRouter(mr.parse_models(chain) if isinstance(chain, str) else chain, http=http,
                          health=health, seed=seed, retries=2, backoff_s=0, sleep=lambda s: None,
                          strategy=strategy, max_cost_usd=max_cost_usd, **kw)  # fmt: skip


def test_parse_format_ids_com_dois_pontos():
    specs = mr.parse_models(CHAIN)
    assert [(s.provider, s.model, s.weight) for s in specs] == [
        ("gemini", "gemini-2.5-flash", 45),
        ("openrouter", "z-ai/glm-5.3-flash", 25),
        ("openrouter", "nvidia/nemotron-3.5-super-vl:free", 20),
        ("gemini", "gemini-3.5-flash-lite", 5),
        ("openrouter", "dots-studio/dots-3-note-preview:free", 5),
        ("openrouter", "google/gemma-4-31b-it:free", 0),
    ]
    s = mr.parse_models("openrouter:x/y:free;allow_training", vision_default=False)[0]
    assert (s.model, s.weight, s.allow_training, s.vision) == (
        "x/y:free",
        1,
        True,
        False,
    )
    with pytest.raises(ValueError):
        mr.parse_models("desconhecido:qwen:3")


def test_sorteio_ponderado_com_seed():
    from collections import Counter

    specs = mr.parse_models(CHAIN)
    a = [s.key for s in mr.weighted_order(specs, random.Random(7))]
    b = [s.key for s in mr.weighted_order(specs, random.Random(7))]
    assert (
        a == b and a[-1] == "openrouter:google/gemma-4-31b-it:free"
    )  # peso 0 sempre por último
    firsts = Counter(
        mr.weighted_order(specs, random.Random(i))[0].model for i in range(3000)
    )
    assert 0.39 < firsts["gemini-2.5-flash"] / 3000 < 0.51
    assert 0.15 < firsts["nvidia/nemotron-3.5-super-vl:free"] / 3000 < 0.25
    assert 0.20 < firsts["z-ai/glm-5.3-flash"] / 3000 < 0.30
    assert firsts["google/gemma-4-31b-it:free"] == 0


def test_filtro_multimodal(monkeypatch):
    monkeypatch.setenv("SYNTH_MODELS", "openrouter:a/vl:free:10")
    monkeypatch.setenv(
        "SYNTH_TEXT_MODELS", "openrouter:nvidia/nemotron-3.5-lightning:free:90"
    )
    r = mr.ModelRouter(seed=3, http=None)
    assert [s.model for s in r.candidates(needs_vision=True)] == ["a/vl:free"]
    assert {s.model for s in r.candidates(needs_vision=False)} == {
        "a/vl:free",
        "nvidia/nemotron-3.5-lightning:free",
    }


def test_fallback_429_vai_ao_proximo_e_chave_nao_vaza(capsys):
    http = Http(
        {"m/a": [(429, {"error": {"message": "rate limited"}})] * 2, "m/b": [ok()]}
    )
    res = router("openrouter:m/a:1,openrouter:m/b:0", http=http).synthesize(
        "sys", "user"
    )
    assert (res.model, res.content, res.tokens_in, res.tokens_out) == (
        "m/b",
        "# Nota",
        100,
        50,
    )
    assert [(a["model"], a["status"]) for a in res.attempts] == [
        ("openrouter:m/a", 429), ("openrouter:m/a", 429), ("openrouter:m/b", "ok")]  # fmt: skip
    assert "SEGREDO" not in capsys.readouterr().out
    assert http.requests[0]["headers"]["Authorization"] == "Bearer sk-or-SEGREDO-123"


def test_cooldown_persistido(tmp_path):
    hp = tmp_path / "h.json"
    health = mr.ModelHealth(hp, cooldown_min=10, threshold=1)
    http = Http({"m/a": [(503, {})] * 2, "m/b": [ok(), ok()]})
    r = router("openrouter:m/a:1,openrouter:m/b:0", http=http, health=health)
    r.synthesize("s", "u")
    assert json.loads(hp.read_text())["openrouter:m/a"]["cooldown_until"] > 0
    fresh = mr.ModelHealth(hp, cooldown_min=10)  # nova execução lê o arquivo
    r2 = router("openrouter:m/a:1,openrouter:m/b:0", http=http, health=fresh)
    assert [s.model for s in r2.candidates(False)] == ["m/b"]
    assert len(r2.synthesize("s", "u").attempts) == 1


def test_404_politica_desativa_com_mensagem(capsys):
    body = {
        "error": {
            "message": "No endpoints found matching your data policy (Free model training)"
        }
    }
    http = Http({"m/vl:free": [(404, body)], "m/b": [ok()]})
    r = router("openrouter:m/vl:free:9,openrouter:m/b:0", http=http)
    res = r.synthesize("s", "u")
    assert res.model == "m/b" and len(http.requests) == 2  # 404 não é repetido
    out = capsys.readouterr().out.replace("\n", " ")
    assert "openrouter.ai/settings/privacy" in out and "allow_training" in out
    assert not r.health.available("openrouter:m/vl:free")


def test_privacidade_deny_por_padrao_allow_so_marcado(tmp_path):
    img = tmp_path / "f.png"
    img.write_bytes(b"\x89PNG fake")
    http = Http({"m/a": [ok()], "m/b": [ok()]})
    router("openrouter:m/a:1", http=http).synthesize(
        "s", "u", [("00:10", img, "image/png")]
    )
    router("openrouter:m/b:1;allow_training", http=http).synthesize("s", "u")
    a, b = (r["json"] for r in http.requests)
    assert a["provider"]["data_collection"] == "deny"
    assert b["provider"]["data_collection"] == "allow"
    kinds = [c["type"] for c in a["messages"][1]["content"]]
    assert kinds == ["text", "text", "image_url"]
    assert a["messages"][1]["content"][2]["image_url"]["url"].startswith(
        "data:image/png;base64,"
    )


def test_meta_json_da_nota(tmp_path, monkeypatch):
    module = tmp_path / "05-mod"
    (module / "materiais/transcricoes").mkdir(parents=True)
    t = module / "materiais/transcricoes/aula-05-lesson-5.md"
    t.write_text(
        "Hoje falamos de memória de longo prazo em agentes. " * 20, encoding="utf-8"
    )
    monkeypatch.setenv("SYNTH_MODELS", "openrouter:m/a:free:1,openrouter:m/b:free:0")
    http = Http(
        {
            "m/a:free": [(429, {})] * 2,
            "m/b:free": [ok('# Nota\n\n```mermaid\ngraph TD\n  A["x<br/>y"] --> B\n```\n')],
        }
    )
    s = sy.LectureSynthesizer(api_key="sua_gemini", provider="auto")
    s._model_router = mr.ModelRouter(
        http=http, seed=1, backoff_s=0, sleep=lambda x: None
    )
    monkeypatch.setattr(s, "is_ollama_available", lambda: False)
    note = s.process_file(t, module)
    meta = json.loads(note.with_suffix(".meta.json").read_text())["synthesis"]
    assert (meta["provider"], meta["model"], meta["tokens_in"], meta["tokens_out"]) == (
        "openrouter",
        "m/b:free",
        100,
        50,
    )
    assert len(meta["attempts"]) == 3 and "latency_s" in meta
    body = note.read_text()
    assert "<br" not in body and "%%{init" in body  # pós-processador LRT-02 sempre roda


def test_sanitize_remove_br_em_rotulos():
    md = "```mermaid\nsequenceDiagram\n  A->>B: oi<br/>tchau\n```\n"
    out, n = sanitize_markdown(md)
    assert n == 1 and "<br" not in out and "oi tchau" in out


def test_system_prompt_sem_nameerror():
    # regressão do NameError: name 'init' (f-string com %%{init: ...}%%); o init é injetado no pós-processamento
    p = sy.build_system_prompt("m", has_vision=True, source_language="en")
    assert "%%{init}%%" in p  # texto literal, sem interpolação


def _ok(cost):
    return (
        200,
        {"choices": [{"message": {"content": "# Nota"}}], "usage": {"cost": cost}},
    )


def test_teto_de_custo_pula_pagos(monkeypatch):
    chain = "openrouter:z-ai/glm-5.3-flash:10,openrouter:nvidia/nemotron-3.5-super-vl:free:0;allow_training"
    http = Http(
        {
            "z-ai/glm-5.3-flash": [_ok(0.6), _ok(0.6)],
            "nvidia/nemotron-3.5-super-vl:free": [_ok(0)],
        }
    )
    r = router(chain, http=http, max_cost_usd=1.0)
    assert r.synthesize("s", "u").model == "z-ai/glm-5.3-flash"
    assert r.synthesize("s", "u").model == "z-ai/glm-5.3-flash"  # 0.6 < 1.0
    assert abs(r.spent_usd - 1.2) < 1e-9
    res = r.synthesize("s", "u")  # 1.2 >= 1.0 → pago pulado
    assert res.model == "nvidia/nemotron-3.5-super-vl:free"
    assert {
        "model": "openrouter:z-ai/glm-5.3-flash",
        "try": 0,
        "status": "teto_custo",
    } in res.attempts
    assert http.requests[0]["json"]["usage"] == {"include": True}
    assert http.requests[0]["json"]["provider"]["data_collection"] == "deny"


def test_teto_zero_e_env(monkeypatch):
    chain = "openrouter:z-ai/glm-5.3-flash:10,gemini:gemini-2.5-flash:0"
    r = router(chain, max_cost_usd=None)
    # Padrão da SPEC-LRT-10 é custo zero bloqueado (0.0)
    assert r.max_cost_usd == 0.0
    spec = mr.parse_models(chain)
    assert spec[0].paid and not spec[1].paid
    assert not r.budget_ok(spec[0]) and r.budget_ok(spec[1])
    assert not mr.parse_models("openrouter:x/y:free")[0].paid

    monkeypatch.setenv("SYNTH_ALLOW_PAID", "true")
    monkeypatch.setenv("SYNTH_MAX_COST_USD", "1.0")
    assert router(chain, max_cost_usd=None).max_cost_usd == 1.0


def test_strategy_priority_padrao_preserva_ordem_do_catalogo():
    r = mr.ModelRouter(http=None)
    assert r.strategy == "priority"
    cands = r.candidates(needs_vision=True)
    assert cands[0].provider == "gemini"
    assert [c.key for c in cands] == [
        "gemini:gemini-3.5-flash",
        "gemini:gemini-3.5-flash-lite",
        "omniroute:auto/best-vision",
        "freellm:qwen3-vl-235b-a22b-instruct",
        "freellm:qwen3.5-omni-flash",
        "freellm:glm-5v-turbo",
        "freellm:auto",
        "openrouter:google/gemma-4-26b-a4b-it:free",
    ]


def test_gemini_model_env_e_promovido_na_cadeia(monkeypatch):
    monkeypatch.setenv("GEMINI_MODEL", "gemini-custom-test")
    chain = mr.load_chain(task="synthesis")
    assert chain[0].provider == "gemini"
    assert chain[0].model == "gemini-custom-test"

    chain_cli = mr.load_chain(task="synthesis", gemini_model="gemini-cli-priority")
    assert chain_cli[0].model == "gemini-cli-priority"


@pytest.mark.parametrize(
    ("provider", "url_env", "key_env", "base_url", "model_name"),
    [
        ("omniroute", "OMNIROUTE_BASE_URL", "OMNIROUTE_API_KEY", "http://localhost:20129/v1", "auto/best-fast"),
        ("ninerouter", "NINEROUTER_BASE_URL", "NINEROUTER_API_KEY", "http://localhost:20128/v1", "auto"),
        ("freellm", "FREELLM_BASE_URL", "FREELLM_API_KEY", "http://localhost:3001/v1", "glm-5.3-flash"),
    ],
)
def test_openai_compatible_gateways_payload_limpo(
    monkeypatch, tmp_path, provider, url_env, key_env, base_url, model_name
):
    monkeypatch.setenv(url_env, base_url)
    monkeypatch.setenv(key_env, "gw-token-123")
    img = tmp_path / "f.jpg"
    img.write_bytes(b"\xff\xd8\xff\xe0")
    http = Http({model_name: [ok("# Texto"), ok("# Visao")]})
    r = mr.ModelRouter(
        chain=[mr.ModelSpec(provider=provider, model=model_name, vision=True)],
        http=http,
        retries=1,
    )

    res_txt = r.synthesize("sys", "user", providers=(provider,))
    res_vis = r.synthesize(
        "sys", "user", [("00:05", img, "image/jpeg")], providers=(provider,)
    )
    assert res_txt.provider == provider and res_txt.content == "# Texto"
    assert res_vis.content == "# Visao"

    req_txt, req_vis = http.requests
    assert req_txt["url"] == f"{base_url}/chat/completions"
    assert req_txt["headers"]["Authorization"] == "Bearer gw-token-123"
    # Jamais injeta campos proprietários do OpenRouter em gateways locais
    assert "provider" not in req_txt["json"]
    assert "usage" not in req_txt["json"]
    assert req_txt["json"]["messages"][1]["content"] == "user"

    assert "provider" not in req_vis["json"]
    assert [c["type"] for c in req_vis["json"]["messages"][1]["content"]] == [
        "text",
        "text",
        "image_url",
    ]


def test_synthesizer_sem_deepseek_legado():
    assert not hasattr(sy.LectureSynthesizer, "synthesize_with_deepseek")
    with pytest.raises(ValueError, match="SYNTHESIS_PROVIDER inválido"):
        sy.LectureSynthesizer(provider="deepseek")


def test_figures_e_whisper_leem_models_yaml(monkeypatch, tmp_path):
    assert fg.build_candidate_models() == [
        "gemini-3.5-flash-lite",
        "gemini-3.5-flash",
    ]
    assert fg.build_candidate_models("gemini-custom-vlm")[0] == "gemini-custom-vlm"

    kf = tmp_path / "frame_00_10.jpg"
    kf.write_bytes(b"\xff\xd8\xff\xe0")
    payload = json.dumps(
        {"figuras": [{"frame": 1, "slug": "arq-vlm", "legenda": "Arquitetura"}]}
    )
    http = Http({"auto/best-vision": [ok(payload)]})
    r = mr.ModelRouter(
        chain=[mr.ModelSpec(provider="omniroute", model="auto/best-vision", vision=True)],
        http=http,
    )
    # Não precisa client Gemini quando router VLM Multi-Gateway é fornecido
    monkeypatch.setenv("OMNIROUTE_BASE_URL", "http://localhost:20129/v1")
    chosen = fg.select_figures(None, None, [kf], "Aula Teste", router=r)
    assert len(chosen) == 1 and chosen[0]["slug"] == "arq-vlm"

    assert wc.DEFAULT_MODEL_GPU == "large-v3"
    assert wc.DEFAULT_MODEL_CPU == "small"


def test_gemini_key_pool_env_aceita_aq_e_aiza_sem_vazar(monkeypatch):
    monkeypatch.setenv(
        "GEMINI_API_KEYS",
        ' "AQ.Ab8RN6SegredoFake1" , sua_gemini_api_key_aqui , AIzaSySegredoFake2 , AQ.Ab8RN6SegredoFake1 ',
    )
    pool = mr.GeminiKeyPool.from_env()
    assert [s.slot_id for s in pool.slots] == ["slot-1", "slot-2"]
    assert pool.slots[0].secret == "AQ.Ab8RN6SegredoFake1"
    assert pool.slots[1].secret == "AIzaSySegredoFake2"
    # Segredo nunca aparece no repr()
    rep = repr(pool.slots)
    assert "SegredoFake" not in rep and "AQ.Ab8" not in rep and "AIzaSy" not in rep


def test_gemini_pool_round_robin_e_failover_429_sem_vazar(monkeypatch, capsys):
    monkeypatch.setenv("GEMINI_API_KEYS", "AQ.Ab8RN6ChaveConta1,AIzaSyChaveConta2")
    calls: list[tuple[str, bool, str]] = []

    class FakeModels:
        def __init__(self, key: str, vx: bool):
            self.key, self.vx = key, vx

        def generate_content(self, model, contents):
            calls.append((self.key, self.vx, model))
            if self.key == "AQ.Ab8RN6ChaveConta1":
                raise RuntimeError("429 RESOURCE_EXHAUSTED")
            return type(
                "Resp",
                (),
                {
                    "text": "# Nota Pool",
                    "usage_metadata": type(
                        "U", (), {"prompt_token_count": 40, "candidates_token_count": 20}
                    )(),
                },
            )()

    def fake_factory(api_key: str, vertexai: bool):
        return type("Cli", (), {"models": FakeModels(api_key, vertexai)})()

    r = mr.ModelRouter(
        chain=[mr.ModelSpec(provider="gemini", model="gemini-3.5-flash", vision=True)],
        gemini_client_factory=fake_factory,
        sleep=lambda s: None,
        backoff_s=0,
    )
    res = r.synthesize("sys", "user", providers=("gemini",))
    meta = res.meta()
    assert res.content == "# Nota Pool"
    assert meta["key_slot"] == "slot-2"
    assert [a["key_slot"] for a in meta["attempts"]] == ["slot-1", "slot-2"]
    assert calls == [
        ("AQ.Ab8RN6ChaveConta1", False, "gemini-3.5-flash"),
        ("AIzaSyChaveConta2", False, "gemini-3.5-flash"),
    ]
    out = capsys.readouterr().out
    meta_txt = json.dumps(meta)
    for leaked in ("ChaveConta1", "ChaveConta2", "AQ.Ab8", "AIzaSy"):
        assert leaked not in out and leaked not in meta_txt


def test_aq_key_faz_fallback_vertexai_e_401_desativa_provedor(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEYS", "AQ.Ab8RN6ChaveVertex")
    seen_vx: list[tuple[str, bool]] = []

    def factory_ok_vertex(api_key: str, vertexai: bool):
        def gen(model, contents):
            seen_vx.append((model, vertexai))
            if not vertexai:
                raise RuntimeError("401 UNAUTHENTICATED: API key not valid")
            return type("Resp", (), {"text": "# Nota Vertex", "usage_metadata": None})()

        return type("Cli", (), {"models": type("M", (), {"generate_content": staticmethod(gen)})()})()

    r_ok = mr.ModelRouter(
        chain=[mr.ModelSpec("gemini", "gemini-3.5-flash", vision=True)],
        gemini_client_factory=factory_ok_vertex,
        sleep=lambda s: None,
    )
    assert r_ok.synthesize("s", "u", providers=("gemini",)).content == "# Nota Vertex"
    assert seen_vx == [("gemini-3.5-flash", False), ("gemini-3.5-flash", True)]

    # Quando 401 persiste mesmo com vertexai=True, o provedor inteiro é desativado sem chamar o 2º modelo gemini
    called_models: list[str] = []

    def factory_all_401(api_key: str, vertexai: bool):
        def gen(model, contents):
            called_models.append(model)
            raise RuntimeError("401 UNAUTHENTICATED")

        return type("Cli", (), {"models": type("M", (), {"generate_content": staticmethod(gen)})()})()

    http = Http({"m/fallback:free": [ok("# Via OpenRouter")]})
    r_fail = mr.ModelRouter(
        chain=[
            mr.ModelSpec("gemini", "gemini-3.5-flash", vision=True),
            mr.ModelSpec("gemini", "gemini-3.5-flash-lite", vision=True),
            mr.ModelSpec("openrouter", "m/fallback:free", vision=True),
        ],
        gemini_client_factory=factory_all_401,
        http=http,
        max_cost_usd=0.0,
    )
    res = r_fail.synthesize("s", "u")
    assert res.provider == "openrouter"
    # O segundo modelo gemini NÃO foi chamado após 401 desativar o provedor
    assert called_models == ["gemini-3.5-flash", "gemini-3.5-flash"]
    assert "gemini" in r_fail.disabled_providers


def test_401_openrouter_desativa_provedor_sem_repetir_outro_modelo(monkeypatch):
    http = Http(
        {
            "m/um:free": [(401, {"error": {"message": "invalid api key"}})],
            "m/dois:free": [ok("# Nao deve ser chamado")],
            "auto/best-fast": [ok("# OmniRoute OK")],
        }
    )
    monkeypatch.setenv("OMNIROUTE_BASE_URL", "http://localhost:20129/v1")
    r = mr.ModelRouter(
        chain=[
            mr.ModelSpec("openrouter", "m/um:free", vision=True),
            mr.ModelSpec("openrouter", "m/dois:free", vision=True),
            mr.ModelSpec("omniroute", "auto/best-fast", vision=True),
        ],
        http=http,
    )
    res = r.synthesize("s", "u")
    assert res.provider == "omniroute" and res.content == "# OmniRoute OK"
    assert [req["json"]["model"] for req in http.requests] == [
        "m/um:free",
        "auto/best-fast",
    ]


def test_preflight_pula_sem_chave_e_gateway_offline_com_paridade_banner(monkeypatch, capsys):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    # fmt: off
    monkeypatch.setenv("GEMINI_API_KEYS", "AIzaSyValida123456")  # gitleaks:allow
    # fmt: on
    monkeypatch.setenv("OMNIROUTE_BASE_URL", "http://localhost:20129/v1")
    monkeypatch.setenv("FREELLM_BASE_URL", "http://localhost:3001/v1")

    class ProbeHttp:
        def __init__(self):
            self.probed: list[tuple[str, float]] = []

        def get(self, url, headers, timeout):
            self.probed.append((url, timeout))
            if "20129" in url:
                raise httpx.ConnectError("Connection refused")
            return httpx.Response(200, json={"data": []}, request=httpx.Request("GET", url))

    probe = ProbeHttp()
    r = mr.ModelRouter(
        chain=[
            mr.ModelSpec("gemini", "gemini-3.5-flash", vision=True),
            mr.ModelSpec("omniroute", "auto/best-vision", vision=True),
            mr.ModelSpec("freellm", "auto", vision=False),
            mr.ModelSpec("openrouter", "qwen/qwen3-coder:free", vision=False),
        ],
        http=probe,
    )
    report = r.preflight(needs_vision=False, print_banner=True)
    out = capsys.readouterr().out
    assert report["gemini_slots"] == 1
    assert report["active"] == ["gemini:gemini-3.5-flash", "freellm:auto"]
    # Paridade 1:1 com candidates()
    assert [c.key for c in r.candidates(needs_vision=False)] == report["active"]
    assert "omniroute" in report["skipped_providers"]
    assert "openrouter" in report["skipped_providers"]
    assert "Plano Efetivo de Modelos" in out
    assert all(timeout == 1.5 for _, timeout in probe.probed)
