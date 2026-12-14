# LRT-64 — Documentar template de CI para derivados consumidores e remoção de propagate.yml em PROPAGACAO.md

**Tipo:** Tarefa  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-6 (EPIC 6: Pacote versionado e propagação para os repos derivados)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  
**routing_tier:** executores-baratos  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-64: Documentar template de CI para derivados consumidores e remoção de propagate.yml em PROPAGACAO.md

**Papéis:** Executor: agente executor (`spec-executor` / Antigravity / IDE) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

A auditoria pós-migração para `knowledge-extractor-runner` revelou que os repositórios derivados criados pelo template herdam `.github/workflows/ci.yml` (que exige `src/`, `tests/`, grupo `dev` e tenta clonar o template privado sem token) e `.github/workflows/propagate.yml` (exclusivo do template). Sem instrução e template de CI de consumidor em `docs/PROPAGACAO.md`, o GitHub Actions do derivado quebra imediatamente após a migração da seção 1.2. Esta task atua exclusivamente na documentação e templates do `learning-repository-template` (derivados só serão atualizados sob demanda).

### 2. Escopo Técnico & Arquivos

* `docs/PROPAGACAO.md`
* `docs/templates/derived-ci.yml`

### 3. Passos de Execução do Agente

1. Criar template canônico `docs/templates/derived-ci.yml` voltado a repositórios derivados consumidores (executando `gitleaks` e validação estrutural leve de `course.yaml`/notas Markdown sem exigir `src/` ou `tests/` do extractor).
2. Atualizar o passo a passo da seção `1.2` de `docs/PROPAGACAO.md` incluindo a substituição de `.github/workflows/ci.yml` por `derived-ci.yml` e `git rm .github/workflows/propagate.yml` durante a migração sob demanda.

### 4. Definition of Done (DoD)

* `docs/templates/derived-ci.yml` criado com sintaxe YAML válida.
* Roteiro `1.2` de `docs/PROPAGACAO.md` atualizado cobrindo `ci.yml` e remoção de `propagate.yml` nos derivados.
* Trailer de idempotência obrigatório no commit/PR: `Task-Done: LRT-64@v1`.
* Escopo restrito ao `learning-repository-template` (nenhum repositório derivado alterado diretamente).

**Evidências (repositório learning-repository-template):**

* `docs/PROPAGACAO.md:41-70` e `:86`
* `.github/workflows/ci.yml` e `.github/workflows/propagate.yml`
