# LRT-35 — orderer: sugerir nomes via metadados (ffprobe/PDF), duração da ementa e transcrição

**Tipo:** Tarefa  
**Status no Jira:** Done  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-3 (EPIC 3: Orquestrador e pipeline: normalização, ordenação e ciclo de módulos)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-35: orderer: sugerir nomes via metadados (ffprobe/PDF), duração da ementa e transcrição

**Papéis:** Executor: agente executor (VS Code + 9router) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

PR #36 aberto (criado 2026-12-05): vídeos baixados por extensão de navegador chegam com o título do curso repetido; o PR extrai metadados (ffprobe, pypdf), lê duração da ementa e bloqueia falsos positivos.

### 2. Escopo Técnico & Arquivos

* file_orderer.py
* cli.py
* tools/knowledge-extractor/README.md

### 3. Passos de Execução do Agente

1. Revisar e decidir merge do PR #36.

### 4. Definition of Done (DoD)

* PR #36 mergeado ou fechado por decisão do Luciano.

**Evidências (repositório learning-repository-template):**

* [PR #36](https://github.com/LucianoTeixeiras/learning-repository-template/pull/36) (mergeado na `main` em `ba94a09`)
