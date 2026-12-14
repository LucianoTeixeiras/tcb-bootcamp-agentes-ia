# LRT-59 — Substituir código morto synthesize_with_deepseek por driver OpenAI-compatible para OmniRoute, NineRouter e FreeLLM

**Tipo:** Tarefa  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-7 (EPIC 7: Centralização estratégica de modelos (models.yaml explícito, Multi-Gateway e Pool .env))  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  
**routing_tier:** executores-baratos  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-59: Substituir código morto synthesize_with_deepseek por driver OpenAI-compatible para OmniRoute, NineRouter e FreeLLM

**Papéis:** Executor: agente executor (`spec-executor` / Antigravity / IDE) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

`synthesize_with_deepseek` (`synthesizer.py:547`) é código morto e `ModelRouter` hoje só aceita `gemini` e `openrouter`. Precisamos remover o método órfão e adicionar no `ModelRouter` o driver genérico `call_openai_compatible` para os gateways `omniroute` (`OMNIROUTE_BASE_URL` / `OMNIROUTE_API_KEY`), `ninerouter` (`NINEROUTER_BASE_URL` / `NINEROUTER_API_KEY`) e `freellm` (`FREELLM_BASE_URL` / `FREELLM_API_KEY`), sem injetar campos proprietários do OpenRouter (`provider.data_collection` / `usage.include`).

### 2. Escopo Técnico & Arquivos

* `tools/knowledge-extractor/src/knowledge_extractor/model_router.py`
* `tools/knowledge-extractor/src/knowledge_extractor/synthesizer.py`
* `tools/knowledge-extractor/src/knowledge_extractor/cli.py`
* `tools/knowledge-extractor/src/knowledge_extractor/pipeline.py`
* `tools/knowledge-extractor/tests/test_model_router.py`

### 3. Passos de Execução do Agente

1. Implementar `call_openai_compatible` em `model_router.py` suportando texto e visão (`image_url` base64) contra `<BASE_URL>/chat/completions` com `Authorization: Bearer <API_KEY>` para `omniroute`, `ninerouter` e `freellm`.
2. Remover `synthesize_with_deepseek` e referências órfãs `DEEPSEEK_*`, atualizando as opções `--provider` da CLI e do menu interativo para aceitar `auto`, `gemini`, `omniroute`, `ninerouter`, `freellm`, `openrouter` e `ollama`.
3. Adicionar testes offline (`httpx` mock) verificando payload limpo (sem `provider.data_collection`) para `omniroute`, `ninerouter` e `freellm`, mantendo `data_collection` exclusivo do `openrouter`.

### 4. Definition of Done (DoD)

* Código morto `synthesize_with_deepseek` removido e gateways `omniroute`, `ninerouter` e `freellm` testados offline (texto e multimodal).
* `uv run pytest -q` e `uv run ruff check .` verdes.
* Trailer de idempotência obrigatório no commit/PR: `Task-Done: LRT-59@v1`.
* Escopo restrito ao `learning-repository-template` (nenhum repositório derivado alterado diretamente).

**Evidências (repositório learning-repository-template):**

* `tools/knowledge-extractor/src/knowledge_extractor/synthesizer.py:547-604` e `:983-988`
* `tools/knowledge-extractor/src/knowledge_extractor/model_router.py:43` e `:277-300`
