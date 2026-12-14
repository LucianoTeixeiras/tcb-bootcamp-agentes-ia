# LRT-16 — Proteções de conteúdo de terceiros: wallet Oracle e PDFs em raw/ (B-04, B-06)

**Tipo:** Tarefa  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-1 (EPIC 1: Template canônico, estrutura e documentação)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  
**routing_tier:** executores-free  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-16: Proteções de conteúdo de terceiros: wallet Oracle e PDFs em raw/ (B-04, B-06)

**Papéis:** Executor: agente executor (VS Code + 9router) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

B-04 (Alta): faltam no .gitignore os padrões de wallet Oracle e bancos (Wallet_*/, *.sso, *.p12, tnsnames.ora, *.sqlite...). B-06 (Média): decidir se modules/**/materiais/raw/*.pdf entra no .gitignore. O .gitignore atual da main não tem esses padrões.

### 2. Escopo Técnico & Arquivos

* .gitignore

### 3. Passos de Execução do Agente

1. Adicionar padrões de wallet Oracle/bancos (B-04).
2. Decidir com o Luciano a política de PDFs (B-06).

### 4. Definition of Done (DoD)

* Padrões presentes no .gitignore.
* Decisão de B-06 registrada.

**Evidências (repositório learning-repository-template):**

* docs/specs/BACKLOG.md B-04 e B-06
* .gitignore (main)
