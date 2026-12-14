# LRT-50 — Migrar derivados da cópia em tools/ para dependência git com tag (B-15)

**Tipo:** Tarefa  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-6 (EPIC 6: Pacote versionado e propagação para os repos derivados)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  
**routing_tier:** executores-baratos  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-50: Migrar derivados da cópia em tools/ para dependência git com tag (B-15)

**Papéis:** Executor: agente executor (VS Code + 9router) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

PROPAGACAO.md: repos que ainda têm a cópia em tools/ são pulados pelo propagate.yml; a migração inicial é manual. B-15 pede bump por tag com PR em cada derivado.

### 2. Escopo Técnico & Arquivos

* repos em .github/derived-repos.txt

### 3. Passos de Execução do Agente

1. Publicar tag.
2. Migrar derivados para dependência git.
3. Configurar DERIVED_REPOS_TOKEN.

### 4. Definition of Done (DoD)

* Derivados instalando knowledge-extractor por tag.

**Evidências (repositório learning-repository-template):**

* docs/PROPAGACAO.md
* BACKLOG B-15
