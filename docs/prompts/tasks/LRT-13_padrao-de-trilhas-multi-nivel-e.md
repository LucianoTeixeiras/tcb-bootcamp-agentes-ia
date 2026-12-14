# LRT-13 — Padrão de trilhas multi-nível e --prune-examples (B-09)

**Tipo:** Tarefa  
**Status no Jira:** Done  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-1 (EPIC 1: Template canônico, estrutura e documentação)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-13: Padrão de trilhas multi-nível e --prune-examples (B-09)

**Papéis:** Executor: agente executor (VS Code + 9router) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

Consolidar melhorias da trilha rocketseat-ia-para-devs: padrão de trilhas multi-nível no README e flag opt-in --prune-examples no scaffold-modules (remove módulos de exemplo só se vazios e fora do course.yaml). Atende ao B-09 do BACKLOG.

### 2. Escopo Técnico & Arquivos

* course.yaml
* README.md
* scaffold-modules --prune-examples

### 3. Passos de Execução do Agente

1. Documentar trilhas multi-nível.
2. Adicionar --prune-examples com testes.

### 4. Definition of Done (DoD)

* Flag presente na CLI (scaffold-modules).
* 3 testes unitários (conforme PR).

**Evidências (repositório learning-repository-template):**

* a2fb4ed
* [PR #25](https://github.com/LucianoTeixeiras/learning-repository-template/pull/25)
* BACKLOG B-09
