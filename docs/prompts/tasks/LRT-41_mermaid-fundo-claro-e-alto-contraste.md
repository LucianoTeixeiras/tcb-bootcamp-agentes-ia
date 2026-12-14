# LRT-41 — Mermaid: fundo claro e alto contraste em todos os diagramas (SPEC-LRT-02)

**Tipo:** Tarefa  
**Status no Jira:** Done  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-5 (EPIC 5: Qualidade das notas, diagramas e CI)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-41: Mermaid: fundo claro e alto contraste em todos os diagramas (SPEC-LRT-02)

**Papéis:** Executor: agente executor (VS Code + 9router) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

Acessibilidade visual e paleta única de alto contraste em todos os tipos de diagrama; corrige também o NameError do %%{init}%%.

### 2. Escopo Técnico & Arquivos

* mermaid_theme.py
* mermaid_fixer.py

### 3. Passos de Execução do Agente

1. Aplicar tema claro.

### 4. Definition of Done (DoD)

* test_mermaid_theme verde.

**Evidências (repositório learning-repository-template):**

* e01e512 [PR #8](https://github.com/LucianoTeixeiras/learning-repository-template/pull/8)
* 01351fc [PR #10](https://github.com/LucianoTeixeiras/learning-repository-template/pull/10)
