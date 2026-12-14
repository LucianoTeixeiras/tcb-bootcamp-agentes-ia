# LRT-20 — Chunking automático para mídias longas (>1h)

**Tipo:** Tarefa  
**Status no Jira:** Done  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-2 (EPIC 2: knowledge-extractor: extração multimodal (áudio, vídeo, PDF))  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-20: Chunking automático para mídias longas (>1h)

**Papéis:** Executor: agente executor (VS Code + 9router) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

Divisão automática em blocos de 30 min para mídias acima de 1 h e amostragem proporcional de frames.

### 2. Escopo Técnico & Arquivos

* audio_transcriber.py
* video_frames.py

### 3. Passos de Execução do Agente

1. Implementar chunking e amostragem.

### 4. Definition of Done (DoD)

* Merge na main.

**Evidências (repositório learning-repository-template):**

* 686bb27
* [PR #3](https://github.com/LucianoTeixeiras/learning-repository-template/pull/3)
