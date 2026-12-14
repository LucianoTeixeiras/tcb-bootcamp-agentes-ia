# LRT-65 — Implementar SPEC-LRT-11 no file_orderer.py: empates de duração, prefixos ocupados e colisão de grupo

**Tipo:** Tarefa  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-3 (EPIC 3: Orquestrador e pipeline: normalização, ordenação e ciclo de módulos)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  
**routing_tier:** executores-baratos  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-65: Implementar SPEC-LRT-11 no file_orderer.py: empates de duração, prefixos ocupados e colisão de grupo

**Papéis:** Executor: agente executor (`spec-executor` / Antigravity / IDE) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

Implementar integralmente a especificação já aprovada em `docs/specs/SPEC-LRT-11-orderer-empates-e-colisoes.md` (pós-revisão do PR #36): impedir atribuição silenciosa por mtime em empate de duração sem transcrição, respeitar prefixos já ocupados na Camada 1 e validar colisão atômica do grupo inteiro (mídia + transcrição + `.meta.json` + nota) antes de renomear.

### 2. Escopo Técnico & Arquivos

* `tools/knowledge-extractor/src/knowledge_extractor/file_orderer.py`
* `tools/knowledge-extractor/tests/test_file_orderer.py`
* `tools/knowledge-extractor/CHANGELOG.md`
* `docs/specs/SPEC-LRT-11-orderer-empates-e-colisoes.md`

### 3. Passos de Execução do Agente

1. Em `file_orderer.py` (Camada 4), enviar empates de duração sem desempate por transcrição para `unmatched` com motivo explícito `empate de duração: <prefixos>`.
2. Na Camada 1, se `generic_prefix in claimed`, pular a Camada 1 em vez de gerar sufixo `-2`.
3. No bloco `--apply`, verificar previamente todos os destinos do grupo (mídia, transcrições, `.meta.json` e nota); se qualquer destino existir, pular o grupo inteiro.
4. Adicionar todos os testes offline listados na `SPEC-LRT-11` em `test_file_orderer.py` e atualizar `CHANGELOG.md`.

### 4. Definition of Done (DoD)

* `uv run pytest -q` e `uv run ruff check .` verdes em `tools/knowledge-extractor` cobrindo os 7 cenários da `SPEC-LRT-11`.
* Status da `SPEC-LRT-11` atualizado para implementada.
* Trailer de idempotência obrigatório no commit/PR: `Task-Done: LRT-65@v1`.
* Escopo restrito ao `learning-repository-template` (nenhum repositório derivado alterado diretamente).

**Evidências (repositório learning-repository-template):**

* `docs/specs/SPEC-LRT-11-orderer-empates-e-colisoes.md`
* `tools/knowledge-extractor/src/knowledge_extractor/file_orderer.py`
