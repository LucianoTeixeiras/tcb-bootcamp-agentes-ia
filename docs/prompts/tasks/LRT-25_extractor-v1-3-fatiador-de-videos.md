# LRT-25 — Extractor v1.3: fatiador de vídeos, captura de código, issues-as-a-prompt e vínculo Jira

**Tipo:** Tarefa  
**Status no Jira:** Done  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-2 (EPIC 2: knowledge-extractor: extração multimodal (áudio, vídeo, PDF))  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-25: Extractor v1.3: fatiador de vídeos, captura de código, issues-as-a-prompt e vínculo Jira

**Papéis:** Executor: agente executor (VS Code + 9router) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

slice-video rápido (30–35 min), fusão de código de lab, gerador de issues-as-a-prompt no padrão ta-na-lista e mapeamento físico Jira sob demanda; opções 'S' e 'J' no menu. Também trouxe correções no synthesizer (cascata Gemini → DeepSeek-V3 → Ollama e gemini-3.5-flash-lite como padrão).

### 2. Escopo Técnico & Arquivos

* video_slicer.py
* prompt_factory.py
* jira_mapper.py
* pipeline.py

### 3. Passos de Execução do Agente

1. Implementar v1.3.

### 4. Definition of Done (DoD)

* Merge na main.

**Evidências (repositório learning-repository-template):**

* 596205a
* [PR #21](https://github.com/LucianoTeixeiras/learning-repository-template/pull/21)
