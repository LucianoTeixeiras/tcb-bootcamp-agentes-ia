# LRT-26 — Validar presença de ffmpeg e ffprobe no PATH antes da transcrição

**Tipo:** Tarefa  
**Status no Jira:** Done  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-2 (EPIC 2: knowledge-extractor: extração multimodal (áudio, vídeo, PDF))  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-26: Validar presença de ffmpeg e ffprobe no PATH antes da transcrição

**Papéis:** Executor: agente executor (VS Code + 9router) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

Pré-verificação via shutil.which para ffmpeg/ffprobe, com mensagem orientativa em vez de FileNotFoundError.

### 2. Escopo Técnico & Arquivos

* audio_transcriber.py

### 3. Passos de Execução do Agente

1. Adicionar pré-verificação e 3 testes.

### 4. Definition of Done (DoD)

* Testes verdes.

**Evidências (repositório learning-repository-template):**

* 50fc8d1
* [PR #24](https://github.com/LucianoTeixeiras/learning-repository-template/pull/24)
