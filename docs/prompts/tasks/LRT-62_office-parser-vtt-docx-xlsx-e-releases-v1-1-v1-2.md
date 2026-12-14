# LRT-62 — Extractor v1.2.0: office_parser nativo (.vtt/.docx/.xlsx) e migração para runner nos derivados

**Tipo:** Tarefa  
**Status no Jira:** Done  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-2 (EPIC 2: knowledge-extractor: extração multimodal (áudio, vídeo, PDF))  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  
**routing_tier:** executores-baratos  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-62: Extractor v1.2.0: office_parser nativo (.vtt/.docx/.xlsx) e migração para runner nos derivados

**Papéis:** Executor: agente executor (`spec-executor` / Antigravity / IDE) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

Registro de paridade histórica para as entregas já mergeadas na `main` nos PRs #41 (`99a412e`, tag `v1.1.0`), #43 (`3deb42a`, `office_parser.py` 100% stdlib para `.vtt`, `.docx` e `.xlsx` + documentação do layout real `knowledge-extractor-runner` nos derivados e ajuste de `propagate.yml`) e #44 (`081bc5d`, tag `v1.2.0`).

### 2. Escopo Técnico & Arquivos

* `tools/knowledge-extractor/src/knowledge_extractor/office_parser.py`
* `tools/knowledge-extractor/tests/test_office_parser.py`
* `tools/knowledge-extractor/src/knowledge_extractor/pipeline.py`
* `tools/knowledge-extractor/src/knowledge_extractor/cli.py`
* `tools/knowledge-extractor/src/knowledge_extractor/catalog_sync.py`
* `docs/PROPAGACAO.md`
* `.github/workflows/propagate.yml`

### 3. Passos de Execução do Agente

1. Portar e endurecer `office_parser.py` (tratamento de BOM em VTT, lock files `~$*`, ZIP/CRC corrompido via `OfficeParseError` e colisão case-insensitive).
2. Documentar migração para `knowledge-extractor-runner` em `docs/PROPAGACAO.md` e publicar releases `v1.1.0` e `v1.2.0`.

### 4. Definition of Done (DoD)

* PRs #41, #43 e #44 mergeados na `main` com CI verde e tag `v1.2.0` publicada.
* Trailer de idempotência obrigatório no commit/PR: `Task-Done: LRT-62@v1`.
* Escopo restrito ao `learning-repository-template` (nenhum repositório derivado alterado diretamente).

**Evidências (repositório learning-repository-template):**

* Commits `99a412e` (PR #41), `3deb42a` (PR #43) e `081bc5d` (PR #44)
