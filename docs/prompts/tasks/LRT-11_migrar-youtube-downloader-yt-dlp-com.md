# LRT-11 — Migrar youtube-downloader (yt-dlp) com blindagem WSL2

**Tipo:** Tarefa  
**Status no Jira:** Done  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-1 (EPIC 1: Template canônico, estrutura e documentação)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-11: Migrar youtube-downloader (yt-dlp) com blindagem WSL2

**Papéis:** Executor: agente executor (VS Code + 9router) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

Ferramenta de download de vídeos/playlists do YouTube isolada em tools/youtube-downloader/, com guarda que bloqueia execução fora do WSL2, .gitattributes (LF para *.sh) e regras de .gitignore para cookies e downloads.

### 2. Escopo Técnico & Arquivos

* tools/youtube-downloader/
* .gitattributes
* .gitignore
* docs/PROPAGACAO.md (seção 5, propagação sob demanda)

### 3. Passos de Execução do Agente

1. Migrar a ferramenta.
2. Adicionar blindagem WSL2.
3. Documentar propagação sob demanda.

### 4. Definition of Done (DoD)

* bash -n e --help OK (conforme PR).

**Evidências (repositório learning-repository-template):**

* d56ee20
* [PR #22](https://github.com/LucianoTeixeiras/learning-repository-template/pull/22)
