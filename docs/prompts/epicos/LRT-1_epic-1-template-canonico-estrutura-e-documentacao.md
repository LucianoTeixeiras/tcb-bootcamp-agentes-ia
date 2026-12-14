# LRT-1 — EPIC 1: Template canônico, estrutura e documentação

**Tipo:** Epic  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)

---

## Conteúdo do Prompt Canônico

## 🏛️ \[PROMPT DE ARQUITETURA\] — EPIC 1: Template canônico, estrutura e documentação

**Liderança:** Luciano Teixeira | Suporte de Execução: frota de bots Agents2AI

### 1. Visão do Domínio & Caso de Negócio

Repositório-modelo para estudos e formações técnicas (AI-First), com course.yaml como fonte única de verdade, scaffold determinístico de módulos e o knowledge-extractor em tools/. Este épico reúne a fundação do template, a documentação de execução e a governança de agentes e de privacidade dos repos derivados.

### 2. Diretrizes Arquiteturais & Não-Funcionais

* Fonte única de verdade: course.yaml.
* Commits e push são revisados por Luciano Teixeira; uma spec por branch e por PR.
* Repos derivados devem ser privados (conteúdo de terceiros).
* **Evidência no repositório:** Commit inicial 4a0f167 (2026-10-24); PRs #2, #9, #22, #23, #25.

### 3. Metas de Entrega do Épico

* LRT-8: Template canônico de repositório de estudos com knowledge-extractor e course.yaml — Done
* LRT-9: Guia de execução completo do template e manual da ferramenta — Done
* LRT-10: Specs LRT-01 a LRT-05, backlog e SPEC-LRT-09 — Done
* LRT-11: Migrar youtube-downloader (yt-dlp) com blindagem WSL2 — Done
* LRT-12: README: criação via gh CLI e checklist de onboarding — Done
* LRT-13: Padrão de trilhas multi-nível e --prune-examples (B-09) — Done
* LRT-14: Repos derivados privados por padrão (SPEC-LRT-03) — To Do
* LRT-15: AGENTS.md no padrão agent-kit + regras para agentes (B-02) — To Do
* LRT-16: Proteções de conteúdo de terceiros: wallet Oracle e PDFs em raw/ (B-04, B-06) — To Do
* LRT-17: Aviso sobre dados enviados ao Gemini no modo auto (B-05) — To Do
* LRT-18: Modelo de 'fonte' genérico no course.yaml (B-10) — To Do
