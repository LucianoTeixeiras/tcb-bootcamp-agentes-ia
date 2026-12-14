"""LRT-53 + LRT-58: alinhamento do .env.example, zero duplicatas e higienização de run-pipeline.ps1."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def test_env_example_sem_chaves_duplicadas():
    env_text = (ROOT / ".env.example").read_text(encoding="utf-8")
    keys = re.findall(r"^([A-Z0-9_]+)=", env_text, flags=re.MULTILINE)
    assert len(keys) == len(set(keys)), f"Variáveis duplicadas em .env.example: {keys}"


def test_env_example_multi_gateway_pool_e_guardrails():
    env_text = (ROOT / ".env.example").read_text(encoding="utf-8")
    required_active = (
        "GEMINI_API_KEY=",
        "FREELLM_BASE_URL=http://localhost:3001/v1",
        "FREELLM_API_KEY=",
        "NINEROUTER_BASE_URL=http://localhost:20128/v1",
        "NINEROUTER_API_KEY=",
        "OMNIROUTE_BASE_URL=http://localhost:20129/v1",
        "OMNIROUTE_API_KEY=",
        "OPENROUTER_API_KEY=",
        "OLLAMA_BASE_URL=",
        "SYNTHESIS_PROVIDER=auto",
        "SYNTH_STRATEGY=priority",
        "SYNTH_PRIVACY=strict",
        "SYNTH_ALLOW_PAID=false",
        "SYNTH_MAX_COST_USD=0.00",
        "WHISPER_MODEL_SIZE=",
        "PDF_PART_CHARS=",
        "PDF_MAX_IMAGES=",
    )
    for item in required_active:
        assert item in env_text, f"Esperado '{item}' em .env.example"

    assert "GEMINI_API_KEYS=" in env_text
    assert "allow_training" not in [
        line.strip()
        for line in env_text.splitlines()
        if line.strip().startswith("SYNTH_MODELS=")
    ]


def test_env_example_sem_termos_legados_ou_vazamento():
    env_text = (ROOT / ".env.example").read_text(encoding="utf-8")
    for forbidden in (
        "MBA Full Cycle",
        "UNIPDS",
        "SEU SISTEMA",
        "DEEPSEEK_API_KEY=",
        "POSTGRES_",
        "FIREBASE_",
    ):
        assert forbidden not in env_text


def test_run_pipeline_ps1_sem_m_base_forcado_e_com_novos_provedores():
    ps1 = (ROOT / "tools" / "run-pipeline.ps1").read_text(encoding="utf-8")
    assert '[string]$ModelSize = "base"' not in ps1
    assert '[string]$ModelSize = ""' in ps1
    assert "if ($ModelSize) { $cliArgs += @(\"-m\", $ModelSize) }" in ps1
    for prov in ("omniroute", "ninerouter", "freellm", "openrouter"):
        assert f'"{prov}"' in ps1
    assert ".\\tools\\run-pipeline.ps1" in ps1
    assert ".	ools" not in ps1
