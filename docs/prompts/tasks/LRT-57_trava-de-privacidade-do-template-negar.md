# LRT-57 — Trava de privacidade e custo zero por padrão (privacy=strict e allow_paid=false)

**Tipo:** Tarefa  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-7 (EPIC 7: Centralização estratégica de modelos (models.yaml explícito, Multi-Gateway e Pool .env))  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  
**routing_tier:** pensativos  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-57: Trava de privacidade e custo zero por padrão (privacy=strict e allow_paid=false)

**Papéis:** Executor: agente executor (`spec-executor` / Antigravity / IDE) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

Na `main` (`v1.2.0`), `DEFAULT_SYNTH_MODELS` inclui rota `;allow_training` (`data_collection: allow`) e modelo pago no OpenRouter com `SYNTH_MAX_COST_USD=1.00`, causando envio silencioso a endpoints de treino e consumo acidental de créditos quando o Gemini falha. O padrão do template passa a ser `privacy: strict` (`SYNTH_PRIVACY=strict`, negando treino e descartando rotas `allow_training`) e `allow_paid: false` (`SYNTH_MAX_COST_USD=0.00`).

### 2. Escopo Técnico & Arquivos

* `tools/knowledge-extractor/src/knowledge_extractor/models.yaml`
* `tools/knowledge-extractor/src/knowledge_extractor/model_catalog.py`
* `tools/knowledge-extractor/src/knowledge_extractor/model_router.py`
* `tools/knowledge-extractor/tests/test_model_router.py`

### 3. Passos de Execução do Agente

1. Implementar resolução de `SYNTH_PRIVACY` (`strict` padrão vs `allow-training` explícito) e `course.privacy` opcional no `course.yaml`.
2. Em modo `strict`, filtrar/descartar com log explícito qualquer rota marcada `allow_training: true` e forçar `provider.data_collection = 'deny'` nas chamadas OpenRouter.
3. Fixar teto padrão `SYNTH_MAX_COST_USD=0.00` (`allow_paid: false`), pulando modelos `cost: paid` salvo liberação explícita no `.env`.
4. Cobrir com testes offline o bloqueio padrão de treino e de modelos pagos, além da liberação opt-in.

### 4. Definition of Done (DoD)

* Sem configuração extra no `.env`, nenhuma rota `allow_training` nem modelo pago é invocado.
* `uv run pytest -q` e `uv run ruff check .` verdes.
* Trailer de idempotência obrigatório no commit/PR: `Task-Done: LRT-57@v1`.
* Escopo restrito ao `learning-repository-template` (nenhum repositório derivado alterado diretamente).

**Evidências (repositório learning-repository-template):**

* `tools/knowledge-extractor/src/knowledge_extractor/model_router.py:38-40`, `:296` e `:393`
