# LRT-53 — Consolidar e sanear .env.example (Multi-Gateway, pool GEMINI_API_KEYS no .env, zero duplicatas e guia operacional)

**Tipo:** Tarefa  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-7 (EPIC 7: Centralização estratégica de modelos (models.yaml explícito, Multi-Gateway e Pool .env))  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  
**routing_tier:** executores-baratos  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-53: Consolidar e sanear .env.example (Multi-Gateway, pool GEMINI_API_KEYS no .env, zero duplicatas e guia operacional)

**Papéis:** Executor: agente executor (`spec-executor` / Antigravity / IDE) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

O `.env.example` atual (173 linhas) declara `GEMINI_API_KEY` e `GEMINI_MODEL` duas vezes com valores conflitantes (linhas 23 e 97, fazendo `gemini-2.5-flash` sobrescrever `gemini-3.5-flash-lite`), duplica a seção `4b. PDF → nota`, traz `SYNTH_MODELS` ativo com modelo pago (`SYNTH_MAX_COST_USD=1.00`) e `;allow_training`, instrui caminho obsoleto (`dentro de tools/knowledge-extractor/`), mantém cabeçalho `MBA Full Cycle` e não inclui `FREELLM_*`, `NINEROUTER_*`, `OMNIROUTE_*` nem `GEMINI_API_KEYS`.

### 2. Escopo Técnico & Arquivos

* `.env.example`
* `README.md`
* `tools/knowledge-extractor/README.md`
* `tools/knowledge-extractor/tests/test_env_alignment.py`

### 3. Passos de Execução do Agente

1. Reescrever `.env.example` combinando: (a) cabeçalho neutro e instrução estrita de `.env` na raiz do repositório; (b) seção de Gateways Locais (`FREELLM_BASE_URL=http://localhost:3001/v1`, `NINEROUTER_BASE_URL=http://localhost:20128/v1`, `OMNIROUTE_BASE_URL=http://localhost:20129/v1`, `OLLAMA_BASE_URL=http://127.0.0.1:11434`); (c) seção de Chaves e Pool no `.env` (`GEMINI_API_KEY=`, `# GEMINI_API_KEYS=`, `OMNIROUTE_API_KEY=`, `NINEROUTER_API_KEY=`, `FREELLM_API_KEY=`, `OPENROUTER_API_KEY=`); (d) seção de Política e Overrides (`SYNTHESIS_PROVIDER=auto`, `SYNTH_PRIVACY=strict`, `SYNTH_MAX_COST_USD=0.00`, `# GEMINI_MODEL=`, `# SYNTH_MODELS=`, `# SYNTH_TEXT_MODELS=`, `# SYNTH_SEED=`); (e) documentação didática preservada e neutralizada de Ollama SLMs, `WHISPER_*`, `PDF_*` (sem duplicata) e `KE_HOME`/`METRICS_LOG`, sem variáveis de laboratórios específicos (`POSTGRES/FIREBASE/MCP`).
2. Alinhar `README.md` raiz e `tools/knowledge-extractor/README.md` com o novo `.env.example` e `models.yaml`.
3. Criar `tests/test_env_alignment.py` garantindo zero chaves duplicadas em `.env.example`, paridade com `os.getenv` do código e ausência de termos legados (`MBA Full Cycle`, `UNIPDS`, `SEU SISTEMA`).

### 4. Definition of Done (DoD)

* Zero variáveis duplicadas em `.env.example` e `test_env_alignment.py` 100% verde.
* Pool `GEMINI_API_KEYS` e gateways `FREELLM_*`, `NINEROUTER_*`, `OMNIROUTE_*` documentados com clareza.
* Trailer de idempotência obrigatório no commit/PR: `Task-Done: LRT-53@v1`.
* Escopo restrito ao `learning-repository-template` (nenhum repositório derivado alterado diretamente).

**Evidências (repositório learning-repository-template):**

* `.env.example:2`, `:4`, `:22-23`, `:93-97`, `:109`, `:121` e `:150-163`
* `docs/specs/SPEC-LRT-04-alinhar-docs-env.md`
