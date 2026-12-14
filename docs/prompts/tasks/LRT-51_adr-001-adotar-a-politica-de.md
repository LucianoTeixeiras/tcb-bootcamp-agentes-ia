# LRT-51 — ADR-001 e SPEC-LRT-10: catálogo explícito models.yaml, multi-gateway e pool de chaves no .env

**Tipo:** Tarefa  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-7 (EPIC 7: Centralização estratégica de modelos (models.yaml explícito, Multi-Gateway e Pool .env))  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  
**routing_tier:** pensativos  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-51: ADR-001 e SPEC-LRT-10: catálogo explícito models.yaml, multi-gateway e pool de chaves no .env

**Papéis:** Executor: agente executor (`spec-executor` / Antigravity / IDE) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

`docs/adrs/` ainda não existe na `main` (embora citado em `README.md` e `SPEC-LRT-04`), e a `SPEC-LRT-07` acoplou o roteador a 2 provedores (`gemini` e `openrouter`) com modelos hardcoded em `model_router.py` (incluindo `gemini-2.5-flash`, já indisponível para chaves novas, `glm-5.3-flash` pago e `nemotron...:allow_training`). Esta atividade formaliza o `ADR-001` e a `SPEC-LRT-10`, absorvendo também a `LRT-54`.

### 2. Escopo Técnico & Arquivos

* `docs/adrs/README.md`
* `docs/adrs/ADR-001-catalogo-estrategico-e-roteamento-de-modelos.md`
* `docs/specs/SPEC-LRT-10-catalogo-estrategico-modelos.md`
* `docs/specs/SPEC-LRT-07-rodizio-modelos.md`
* `docs/specs/README.md`
* `docs/specs/BACKLOG.md`

### 3. Passos de Execução do Agente

1. Criar `docs/adrs/README.md` e `docs/adrs/ADR-001-catalogo-estrategico-e-roteamento-de-modelos.md` documentando: `models.yaml` explícito versionado + override opcional na raiz, segredos/URLs e pool `GEMINI_API_KEYS` exclusivamente no `.env`, suporte aos 6 provedores (`gemini`, `omniroute`, `ninerouter`, `freellm`, `openrouter`, `ollama`), cascata determinística por padrão (`strategy: priority`), `privacy: strict` e `allow_paid: false`.
2. Escrever `docs/specs/SPEC-LRT-10-catalogo-estrategico-modelos.md` especificando schema completo do `models.yaml`, contrato `CLI > .env > ./models.yaml > pacote/models.yaml`, pool misto `AQ.*`/`AIza*` no `.env`, circuit breaker `401` e pré-flight.
3. Atualizar `SPEC-LRT-07` apontando evolução para `SPEC-LRT-10`, indexar em `docs/specs/README.md` e fechar o item `B-08` em `docs/specs/BACKLOG.md`.

### 4. Definition of Done (DoD)

* `docs/adrs/ADR-001-catalogo-estrategico-e-roteamento-de-modelos.md` e `docs/specs/SPEC-LRT-10-catalogo-estrategico-modelos.md` criados com diagramas Mermaid válidos.
* `SPEC-LRT-07` e `BACKLOG.md` (`B-08`) atualizados (cumprindo `LRT-54`).
* Trailer de idempotência obrigatório no commit/PR: `Task-Done: LRT-51@v1`.
* Escopo restrito ao `learning-repository-template` (nenhum repositório derivado alterado diretamente).

**Evidências (repositório learning-repository-template):**

* `README.md:48` e `docs/specs/SPEC-LRT-04-alinhar-docs-env.md` (item A5)
* `.agent-kit/content/policies/model-routing-finops.md` (`AKIT-67`)
* `docs/specs/BACKLOG.md` (`B-08`)
