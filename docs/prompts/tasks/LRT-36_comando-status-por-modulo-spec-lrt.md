# LRT-36 — Comando status por módulo (SPEC-LRT-05)

**Tipo:** Tarefa  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-3 (EPIC 3: Orquestrador e pipeline: normalização, ordenação e ciclo de módulos)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  
**routing_tier:** executores-baratos  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-36: Comando status por módulo (SPEC-LRT-05)

**Papéis:** Executor: agente executor (VS Code + 9router) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

SPEC-LRT-05 com status 'Proposta'. Não existe comando status na CLI da main (comandos atuais: normalize-files, order-files, audit-log, transcribe, extract-pdf, process-module, synthesize, fix-mermaid, check-notes, sync-catalog, attach-figures, pipeline, scaffold-modules, slice-video, generate-tasks, jira-link).

### 2. Escopo Técnico & Arquivos

* status.py (novo)
* cli.py
* synthesizer.py (note_filename_for)

### 3. Passos de Execução do Agente

1. Implementar SPEC-LRT-05.

### 4. Definition of Done (DoD)

* status --json e --strict conforme spec; testes offline.

**Evidências (repositório learning-repository-template):**

* docs/specs/SPEC-LRT-05-status-por-modulo.md (Status: Proposta)
* cli.py (main)
