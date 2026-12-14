# LRT-2 — EPIC 2: knowledge-extractor: extração multimodal (áudio, vídeo, PDF)

**Tipo:** Epic  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)

---

## Conteúdo do Prompt Canônico

## 🏛️ \[PROMPT DE ARQUITETURA\] — EPIC 2: knowledge-extractor: extração multimodal (áudio, vídeo, PDF)

**Liderança:** Luciano Teixeira | Suporte de Execução: frota de bots Agents2AI

### 1. Visão do Domínio & Caso de Negócio

Transformar mídias (MP4/áudio) e PDFs em transcrições e notas técnicas em pt-BR, com frames-chave, figuras WebP, detecção real de idioma e configuração única do Whisper.

### 2. Diretrizes Arquiteturais & Não-Funcionais

* Testes offline (sem rede, Whisper real ou LLM real).
* Nota final sempre em pt-BR, qualquer que seja o idioma de origem (SPEC-LRT-01).
* **Evidência no repositório:** PRs #1, #3, #7, #12, #13, #14, #21, #24.

### 3. Metas de Entrega do Épico

* LRT-19: Sincronizar knowledge-extractor v1.2 multimodal — Done
* LRT-20: Chunking automático para mídias longas (>1h) — Done
* LRT-21: Suporte a cursos internacionais com detecção de audio_language — Done
* LRT-22: Idioma: detecção real por chunk e nota sempre em pt-BR (LRT-01) — Done
* LRT-23: Whisper: configuração única e padrões por GPU/CPU (LRT-04) — Done
* LRT-24: PDF → nota pt-BR (LRT-06) — Done
* LRT-25: Extractor v1.3: fatiador de vídeos, captura de código, issues-as-a-prompt e vínculo Jira — Done
* LRT-26: Validar presença de ffmpeg e ffprobe no PATH antes da transcrição — Done
* LRT-27: OCR para PDF escaneado (B-13) — To Do
* LRT-28: Módulo text-to-speech: audiobook pt-BR das notas (B-14, spec LRT-08) — To Do
