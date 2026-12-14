# LRT-22 — Idioma: detecção real por chunk e nota sempre em pt-BR (LRT-01)

**Tipo:** Tarefa  
**Status no Jira:** Done  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-2 (EPIC 2: knowledge-extractor: extração multimodal (áudio, vídeo, PDF))  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-22: Idioma: detecção real por chunk e nota sempre em pt-BR (LRT-01)

**Papéis:** Executor: agente executor (VS Code + 9router) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

Detecção real do idioma por chunk, .meta.json com idioma, saída sempre em pt-BR, keep_terms e validação pós-síntese check_ptbr.

### 2. Escopo Técnico & Arquivos

* language.py (novo)
* audio_transcriber.py
* course_config.py
* synthesizer.py

### 3. Passos de Execução do Agente

1. Implementar SPEC-LRT-01 rev.2.

### 4. Definition of Done (DoD)

* Testes de idioma com mocks verdes.

**Evidências (repositório learning-repository-template):**

* e419df2
* [PR #12](https://github.com/LucianoTeixeiras/learning-repository-template/pull/12)
* docs/specs/SPEC-LRT-01-idioma-e-traducao.md
