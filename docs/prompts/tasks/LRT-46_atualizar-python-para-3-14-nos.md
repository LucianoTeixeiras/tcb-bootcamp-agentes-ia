# LRT-46 — Atualizar Python para 3.14 nos projetos e no CI

**Tipo:** Tarefa  
**Status no Jira:** Done  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-5 (EPIC 5: Qualidade das notas, diagramas e CI)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-46: Atualizar Python para 3.14 nos projetos e no CI

**Papéis:** Executor: agente executor (VS Code + 9router) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

PR #37 aberto (criado 2026-12-05): Python 3.12 → 3.14 em .python-version, pyproject, uv.lock e ci.yml; 155 passed (conforme PR).

### 2. Escopo Técnico & Arquivos

* tools/*/.python-version
* pyproject.toml
* .github/workflows/ci.yml

### 3. Passos de Execução do Agente

1. Revisar e decidir merge do PR #37.

### 4. Definition of Done (DoD)

* PR #37 mergeado ou fechado por decisão do Luciano.

**Evidências (repositório learning-repository-template):**

* [PR #37](https://github.com/LucianoTeixeiras/learning-repository-template/pull/37) (mergeado na `main` em `f20e166`)
