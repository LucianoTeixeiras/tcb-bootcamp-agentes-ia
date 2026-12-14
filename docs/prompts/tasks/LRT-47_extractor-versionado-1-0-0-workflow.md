# LRT-47 — Extractor versionado (1.0.0) + workflow de propagação (B-01, B-15)

**Tipo:** Tarefa  
**Status no Jira:** Done  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-6 (EPIC 6: Pacote versionado e propagação para os repos derivados)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-47: Extractor versionado (1.0.0) + workflow de propagação (B-01, B-15)

**Papéis:** Executor: agente executor (VS Code + 9router) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

Pacote 1.0.0 instalável via uv git dep (#subdirectory=tools/knowledge-extractor), CHANGELOG, docs/PROPAGACAO.md e propagate.yml. O CHANGELOG diz '[1.0.0] — ainda sem tag' e a API de tags do repo não retornou nenhuma tag. O secret DERIVED_REPOS_TOKEN é descrito como 'não criado' no PR #18 e 'configurar à mão' em PROPAGACAO.md.

### 2. Escopo Técnico & Arquivos

* tools/knowledge-extractor/pyproject.toml
* CHANGELOG.md
* docs/PROPAGACAO.md
* .github/workflows/propagate.yml

### 3. Passos de Execução do Agente

1. Empacotar 1.0.0.
2. Criar propagate.yml.

### 4. Definition of Done (DoD)

* Pacote instalável.
* Tag v1.0.0 publicada (pendente).

**Evidências (repositório learning-repository-template):**

* ee4fbcf
* [PR #18](https://github.com/LucianoTeixeiras/learning-repository-template/pull/18)
* BACKLOG B-01 e B-15
