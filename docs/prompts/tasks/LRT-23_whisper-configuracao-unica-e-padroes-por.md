# LRT-23 — Whisper: configuração única e padrões por GPU/CPU (LRT-04)

**Tipo:** Tarefa  
**Status no Jira:** Done  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-2 (EPIC 2: knowledge-extractor: extração multimodal (áudio, vídeo, PDF))  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-23: Whisper: configuração única e padrões por GPU/CPU (LRT-04)

**Papéis:** Executor: agente executor (VS Code + 9router) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

Módulo whisper_config.resolve_whisper_config() com precedência CLI > .env > padrão, auto GPU/CPU e depreciação de WHISPER_MODEL. Observação: a parte documental original da SPEC-LRT-04 (neutralizar 'MBA Full Cycle') continua pendente no .env.example (linha 2) — ver LRT-57.

### 2. Escopo Técnico & Arquivos

* whisper_config.py
* .env.example

### 3. Passos de Execução do Agente

1. Implementar rev.2 da SPEC-LRT-04.

### 4. Definition of Done (DoD)

* test_whisper_config verde.

**Evidências (repositório learning-repository-template):**

* 70ae6c1
* [PR #13](https://github.com/LucianoTeixeiras/learning-repository-template/pull/13)
* docs/specs/SPEC-LRT-04-alinhar-docs-env.md
