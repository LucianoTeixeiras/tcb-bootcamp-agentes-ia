# LRT-61 — models.yaml: catálogo estratégico explícito de modelos, provedores e tarefas

**Tipo:** Tarefa  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-7 (EPIC 7: Centralização estratégica de modelos (models.yaml explícito, Multi-Gateway e Pool .env))  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  
**routing_tier:** pensativos  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-61: models.yaml: catálogo estratégico explícito de modelos, provedores e tarefas

**Papéis:** Executor: agente executor (`spec-executor` / Antigravity / IDE) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

Substituir `DEFAULT_SYNTH_MODELS` (`model_router.py:36-41`) e `FALLBACK_MODELS` (`figures.py:45`) por um manifesto declarativo explícito `models.yaml` empacotado em `src/knowledge_extractor/models.yaml`, com override opcional `./models.yaml` na raiz do repositório. O YAML declara os provedores (`gemini`, `omniroute`, `ninerouter`, `freellm`, `openrouter`, `ollama`) referenciando apenas os nomes das variáveis do `.env` (jamais chaves) e lista explicitamente os modelos/combos validados por tarefa (`transcription`, `synthesis_multimodal`, `synthesis_text`, `figure_curation`) com seu `role` FinOps (`AKIT-67`), `vision`, `cost` e estratégia determinística `priority` por padrão.

### 2. Escopo Técnico & Arquivos

* `tools/knowledge-extractor/src/knowledge_extractor/models.yaml`
* `tools/knowledge-extractor/src/knowledge_extractor/model_catalog.py`
* `tools/knowledge-extractor/tests/test_model_catalog.py`

### 3. Passos de Execução do Agente

1. Criar `src/knowledge_extractor/models.yaml` contendo `policy` (`strategy: priority`, `privacy: strict`, `allow_paid: false`), `providers` (`gemini`, `omniroute`, `ninerouter`, `freellm`, `openrouter`, `ollama`) e `tasks` com modelos explícitos gratuitos/AI Studio (`gemini-3.5-flash`, `gemini-3.5-flash-lite`, `auto/best-vision` e `auto/best-fast` do OmniRoute, combos do NineRouter, `auto` / `glm-5.3-flash` do FreeLLM, `:free` do OpenRouter e `qwen2.5:7b-instruct` do Ollama).
2. Implementar loader tipado (`model_catalog.py`) com validação de schema, resolução de override `<KE_HOME>/models.yaml` sobre o `models.yaml` embutido no pacote e garantia de inclusão do `.yaml` no wheel `uv_build`.
3. Criar suíte de testes unitários offline (`test_model_catalog.py`) validando parsing, precedência de override na raiz e rejeição de entradas malformadas.

### 4. Definition of Done (DoD)

* `models.yaml` versionado sem segredos, carregado via `importlib.resources` / caminho do pacote e sobrescritível por `<KE_HOME>/models.yaml`.
* `uv run pytest -q` e `uv run ruff check .` verdes.
* Trailer de idempotência obrigatório no commit/PR: `Task-Done: LRT-61@v1`.
* Escopo restrito ao `learning-repository-template` (nenhum repositório derivado alterado diretamente).

**Evidências (repositório learning-repository-template):**

* `tools/knowledge-extractor/src/knowledge_extractor/model_router.py:36-41`
* `tools/knowledge-extractor/src/knowledge_extractor/figures.py:45`
