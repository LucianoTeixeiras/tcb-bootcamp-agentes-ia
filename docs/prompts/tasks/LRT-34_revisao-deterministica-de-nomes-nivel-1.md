# LRT-34 — Revisão determinística de nomes nível 1 (kebab-case, aula_NN, catálogo)

**Tipo:** Tarefa  
**Status no Jira:** Done  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-3 (EPIC 3: Orquestrador e pipeline: normalização, ordenação e ciclo de módulos)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-34: Revisão determinística de nomes nível 1 (kebab-case, aula_NN, catálogo)

**Papéis:** Executor: agente executor (VS Code + 9router) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

slugify converte _ em -, detecção de ..._aula_NN e enriquecimento de nomes genéricos pelo catálogo.

### 2. Escopo Técnico & Arquivos

* file_normalizer.py
* file_orderer.py

### 3. Passos de Execução do Agente

1. Implementar nível 1.

### 4. Definition of Done (DoD)

* 155 passed, ruff limpo (conforme PR).

**Evidências (repositório learning-repository-template):**

* 0cb7f6b
* [PR #30](https://github.com/LucianoTeixeiras/learning-repository-template/pull/30)
