# LRT-52 — Resolvedor único Multi-Gateway consumindo models.yaml (síntese, figuras e Whisper, zero IDs em .py)

**Tipo:** Tarefa  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-7 (EPIC 7: Centralização estratégica de modelos (models.yaml explícito, Multi-Gateway e Pool .env))  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  
**routing_tier:** executores-baratos  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-52: Resolvedor único Multi-Gateway consumindo models.yaml (síntese, figuras e Whisper, zero IDs em .py)

**Papéis:** Executor: agente executor (`spec-executor` / Antigravity / IDE) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

Unificar `model_router.py`, `synthesizer.py`, `figures.py` e `whisper_config.py` sobre o catálogo `models.yaml` (`LRT-61`), removendo todos os IDs literais de modelos do código Python e respeitando precedência estrita `CLI > .env > ./models.yaml > pacote/models.yaml` (fazendo `GEMINI_MODEL` e `--gemini-model` afetarem de fato a cadeia resolvida, e unificando a curadoria de figuras no roteador).

### 2. Escopo Técnico & Arquivos

* `tools/knowledge-extractor/src/knowledge_extractor/model_router.py`
* `tools/knowledge-extractor/src/knowledge_extractor/synthesizer.py`
* `tools/knowledge-extractor/src/knowledge_extractor/figures.py`
* `tools/knowledge-extractor/src/knowledge_extractor/whisper_config.py`
* `tools/knowledge-extractor/tests/test_model_router.py`

### 3. Passos de Execução do Agente

1. Refatorar `ModelRouter` para montar a cadeia de cada tarefa (`synthesis_multimodal`, `synthesis_text`, `figure_curation`) a partir de `model_catalog.py`, usando ordem determinística `priority` por padrão (e `weighted_order` apenas se `strategy=weighted`).
2. Honrar overrides explícitos de CLI (`--gemini-model`, `--ollama-model`, `--provider`) e `.env` (`GEMINI_MODEL`, `SYNTH_MODELS`, `SYNTH_TEXT_MODELS`).
3. Adaptar `figures.py` para consumir a tarefa `figure_curation` via `ModelRouter` (suportando tanto Gemini quanto gateways VLM OpenAI-compatible) e `whisper_config.py` para ler `gpu_default`/`cpu_default` de `transcription` no `models.yaml`.
4. Validar via teste automatizado que nenhum ID literal de modelo LLM permanece hardcoded nos módulos `.py` de `src/knowledge_extractor/`.

### 4. Definition of Done (DoD)

* Zero IDs de modelos LLM hardcoded em `src/knowledge_extractor/*.py`.
* Curadoria de figuras, Whisper e síntese operando pelo catálogo unificado com testes offline verdes.
* Trailer de idempotência obrigatório no commit/PR: `Task-Done: LRT-52@v1`.
* Escopo restrito ao `learning-repository-template` (nenhum repositório derivado alterado diretamente).

**Evidências (repositório learning-repository-template):**

* `tools/knowledge-extractor/src/knowledge_extractor/model_router.py:36-41`
* `tools/knowledge-extractor/src/knowledge_extractor/figures.py:45`
* `tools/knowledge-extractor/src/knowledge_extractor/synthesizer.py:275-277` e `:877-883`
