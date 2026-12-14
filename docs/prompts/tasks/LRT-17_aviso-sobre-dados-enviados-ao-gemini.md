# LRT-17 — Aviso sobre dados enviados ao Gemini no modo auto (B-05)

**Tipo:** Tarefa  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-1 (EPIC 1: Template canônico, estrutura e documentação)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  
**routing_tier:** executores-free  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-17: Aviso sobre dados enviados ao Gemini no modo auto (B-05)

**Papéis:** Executor: agente executor (VS Code + 9router) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

B-05 (Alta): documentar no README e no .env.example que com SYNTHESIS_PROVIDER=auto/gemini a transcrição e os frames vão para a API do Google e que no Free Tier podem ser usados para melhorar produtos; recomendar ollama para material sensível.

### 2. Escopo Técnico & Arquivos

* README.md
* .env.example

### 3. Passos de Execução do Agente

1. Adicionar o aviso.
2. Avaliar aviso único em runtime.

### 4. Definition of Done (DoD)

* Aviso presente nos dois arquivos.

**Evidências (repositório learning-repository-template):**

* docs/specs/BACKLOG.md B-05
