# LRT-42 — CI: pytest + ruff + gitleaks no GitHub Actions

**Tipo:** Tarefa  
**Status no Jira:** Done  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-5 (EPIC 5: Qualidade das notas, diagramas e CI)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-42: CI: pytest + ruff + gitleaks no GitHub Actions

**Papéis:** Executor: agente executor (VS Code + 9router) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

CI com pytest e ruff no knowledge-extractor e gitleaks. Pendências do B-03: markdownlint-cli2 e proteção do main (não verificadas).

### 2. Escopo Técnico & Arquivos

* .github/workflows/ci.yml

### 3. Passos de Execução do Agente

1. Criar CI e zerar ruff.

### 4. Definition of Done (DoD)

* CI verde.

**Evidências (repositório learning-repository-template):**

* 8416ad1
* [PR #17](https://github.com/LucianoTeixeiras/learning-repository-template/pull/17)
* BACKLOG B-03
