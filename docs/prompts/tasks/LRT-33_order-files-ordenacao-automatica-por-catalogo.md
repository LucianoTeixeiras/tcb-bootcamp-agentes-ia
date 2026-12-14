# LRT-33 — order-files: ordenação automática por catálogo/ementa

**Tipo:** Tarefa  
**Status no Jira:** Done  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-3 (EPIC 3: Orquestrador e pipeline: normalização, ordenação e ciclo de módulos)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-33: order-files: ordenação automática por catálogo/ementa

**Papéis:** Executor: agente executor (VS Code + 9router) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

Ordenador determinístico (PDF, MP4, áudio e transcrições) guiado por docs/ementa-disciplinas.md ou portal/ordem.txt, com fallback --by-mtime; comando order-files, integração na Etapa 1 e no menu.

### 2. Escopo Técnico & Arquivos

* file_orderer.py
* cli.py
* pipeline.py

### 3. Passos de Execução do Agente

1. Implementar order-files.

### 4. Definition of Done (DoD)

* 4 testes novos; 153 passed (conforme PR).

**Evidências (repositório learning-repository-template):**

* 8981319
* [PR #28](https://github.com/LucianoTeixeiras/learning-repository-template/pull/28)
