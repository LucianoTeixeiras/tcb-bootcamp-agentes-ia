# LRT-56 — Propagar release do catálogo estratégico de modelos aos derivados (SOB DEMANDA / FORA DO CICLO ATUAL)

**Tipo:** Tarefa  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-7 (EPIC 7: Centralização estratégica de modelos (models.yaml explícito, Multi-Gateway e Pool .env))  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  
**routing_tier:** executores-baratos  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-56: Propagar release do catálogo estratégico de modelos aos derivados (SOB DEMANDA / FORA DO CICLO ATUAL)

**Papéis:** Executor: agente executor (`spec-executor` / Antigravity / IDE) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

**Diretriz explícita de escopo (Luciano, 12/12/2026):** neste ciclo todo o esforço concentra-se exclusivamente na auditoria e implementação do repositório canônico `learning-repository-template`. Os repositórios derivados NÃO serão alterados agora; receberão a nova versão apenas sob demanda (ou via bump de tag após fechamento e homologação completa do `EPIC 7` no template).

### 2. Escopo Técnico & Arquivos

* `tools/knowledge-extractor/pyproject.toml`
* `tools/knowledge-extractor/CHANGELOG.md`

### 3. Passos de Execução do Agente

1. Aguardar conclusão e aprovação de todas as PRs do `EPIC 7` no `learning-repository-template` e publicação de nova tag `v1.3.0`.
2. Executar atualização em repositórios derivados apenas quando explicitamente demandado pelo Luciano.

### 4. Definition of Done (DoD)

* Nenhum repositório derivado modificado sem acionamento explícito sob demanda.
* Trailer de idempotência obrigatório no commit/PR: `Task-Done: LRT-56@v1`.
* Escopo restrito ao `learning-repository-template` (nenhum repositório derivado alterado diretamente).

**Evidências (repositório learning-repository-template):**

* `docs/PROPAGACAO.md`
* `.github/derived-repos.txt`
