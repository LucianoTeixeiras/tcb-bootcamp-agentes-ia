# LRT-43 — Métricas de qualidade das notas, camadas 1 e 2 (SPEC-LRT-09)

**Tipo:** Tarefa  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-5 (EPIC 5: Qualidade das notas, diagramas e CI)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  
**routing_tier:** executores-baratos  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-43: Métricas de qualidade das notas, camadas 1 e 2 (SPEC-LRT-09)

**Papéis:** Executor: agente executor (VS Code + 9router) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

A SPEC-LRT-09 foi escrita ([PR #19](https://github.com/LucianoTeixeiras/learning-repository-template/pull/19)), mas não há quality.py na main e check-notes não tem --min-score (o --min-score existente é do order-files, confiança de casamento com o catálogo).

### 2. Escopo Técnico & Arquivos

* quality.py (novo)
* cli.py (check-notes --min-score)
* model_router.py (fator de qualidade)

### 3. Passos de Execução do Agente

1. Implementar SPEC-LRT-09.

### 4. Definition of Done (DoD)

* Critérios de aceite 1–8 da spec.

**Evidências (repositório learning-repository-template):**

* b022c96
* [PR #19](https://github.com/LucianoTeixeiras/learning-repository-template/pull/19)
* docs/specs/SPEC-LRT-09-metricas-qualidade-notas.md (Status: Proposta)
