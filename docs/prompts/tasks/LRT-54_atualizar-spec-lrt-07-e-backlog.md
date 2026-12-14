# LRT-54 — Atualizar SPEC-LRT-07 e BACKLOG B-08 (absorvida pela LRT-51)

**Tipo:** Tarefa  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-7 (EPIC 7: Centralização estratégica de modelos (models.yaml explícito, Multi-Gateway e Pool .env))  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  
**routing_tier:** pensativos  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-54: Atualizar SPEC-LRT-07 e BACKLOG B-08 (absorvida pela LRT-51)

**Papéis:** Executor: agente executor (`spec-executor` / Antigravity / IDE) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

Task absorvida integralmente pela `LRT-51` (Gate 1): ao publicar o `ADR-001` e a `SPEC-LRT-10`, a `LRT-51` atualiza o status da `SPEC-LRT-07` e encerra o item `B-08` no `docs/specs/BACKLOG.md`. Mantida vinculada para rastreabilidade histórica.

### 2. Escopo Técnico & Arquivos

* `docs/specs/SPEC-LRT-07-rodizio-modelos.md`
* `docs/specs/BACKLOG.md`

### 3. Passos de Execução do Agente

1. Executar e validar em conjunto no PR da `LRT-51`, transicionando `LRT-54` junto com `LRT-51`.

### 4. Definition of Done (DoD)

* Critérios atendidos pela entrega da `LRT-51`.
* Trailer de idempotência obrigatório no commit/PR: `Task-Done: LRT-54@v1`.
* Escopo restrito ao `learning-repository-template` (nenhum repositório derivado alterado diretamente).

**Evidências (repositório learning-repository-template):**

* `docs/specs/BACKLOG.md:14` (`B-08`)
* `tools/knowledge-extractor/src/knowledge_extractor/figures.py:45`
