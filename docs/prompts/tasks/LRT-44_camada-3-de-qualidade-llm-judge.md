# LRT-44 — Camada 3 de qualidade: LLM-judge por amostragem (B-16)

**Tipo:** Tarefa  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-5 (EPIC 5: Qualidade das notas, diagramas e CI)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  
**routing_tier:** revisores  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-44: Camada 3 de qualidade: LLM-judge por amostragem (B-16)

**Papéis:** Executor: agente executor (VS Code + 9router) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

B-16 (Média): avaliar ~10% das notas (e todas abaixo de 70) com modelo diferente do autor, rubrica fixa, custo limitado por SYNTH_MAX_COST_USD.

### 2. Escopo Técnico & Arquivos

* quality.py

### 3. Passos de Execução do Agente

1. Especificar e implementar camada 3.

### 4. Definition of Done (DoD)

* Resultado no .meta.json.

**Evidências (repositório learning-repository-template):**

* docs/specs/BACKLOG.md B-16
