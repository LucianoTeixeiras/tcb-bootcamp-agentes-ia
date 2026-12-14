# LRT-60 — Pré-flight 'Plano Efetivo de Modelos' com healthcheck rápido dos gateways locais antes da síntese

**Tipo:** Tarefa  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-7 (EPIC 7: Centralização estratégica de modelos (models.yaml explícito, Multi-Gateway e Pool .env))  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  
**routing_tier:** executores-baratos  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-60: Pré-flight 'Plano Efetivo de Modelos' com healthcheck rápido dos gateways locais antes da síntese

**Papéis:** Executor: agente executor (`spec-executor` / Antigravity / IDE) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

Hoje `print_mode()` (`synthesizer.py:345`) anuncia uma cascata fictícia diferente do `ModelRouter`, e gateways locais desligados (como `NineRouter` na porta `20128` ou `FreeLLM` Docker parado) só falhariam no meio da aula. O pré-flight deve validar chaves presentes no `.env`, executar *healthcheck* curto (`timeout=1.5s` em `GET /models` ou `/api/tags`) nos gateways locais configurados e imprimir o **Plano Efetivo de Modelos** exatamente igual à ordem que será tentada.

### 2. Escopo Técnico & Arquivos

* `tools/knowledge-extractor/src/knowledge_extractor/model_router.py`
* `tools/knowledge-extractor/src/knowledge_extractor/synthesizer.py`
* `tools/knowledge-extractor/src/knowledge_extractor/cli.py`
* `tools/knowledge-extractor/src/knowledge_extractor/pipeline.py`
* `tools/knowledge-extractor/tests/test_model_router.py`

### 3. Passos de Execução do Agente

1. Implementar rotina de pré-flight no `ModelRouter`: descartar provedores cuja `*_API_KEY` esteja ausente no `.env` e sondar com timeout curto (`1.5s`) `omniroute`, `ninerouter`, `freellm` e `ollama` quando presentes na cadeia.
2. Unificar `print_mode()` / `mode_label()` com o pré-flight do `ModelRouter`, exibindo a cadeia efetiva por tarefa, quantidade de slots ativos no pool `GEMINI_API_KEYS`, origem da configuração (`CLI`, `.env` ou `models.yaml`) e motivo conciso dos provedores pulados (ex.: `ninerouter: offline`, `openrouter: sem chave`).
3. Adicionar testes offline verificando paridade entre o plano anunciado no pré-flight e `attempts` gravado no `.meta.json`, além do skip rápido em `ConnectError`/`ConnectTimeout`.

### 4. Definition of Done (DoD)

* Banner de pré-flight reflete 100% os modelos efetivamente candidatos na sessão.
* Gateways locais offline são pulados no pré-flight em `<= 1.5s` sem travar o lote.
* Trailer de idempotência obrigatório no commit/PR: `Task-Done: LRT-60@v1`.
* Escopo restrito ao `learning-repository-template` (nenhum repositório derivado alterado diretamente).

**Evidências (repositório learning-repository-template):**

* `tools/knowledge-extractor/src/knowledge_extractor/synthesizer.py:336-347`
* `tools/knowledge-extractor/src/knowledge_extractor/pipeline.py:318`
