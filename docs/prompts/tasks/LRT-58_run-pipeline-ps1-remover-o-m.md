# LRT-58 — run-pipeline.ps1: remover -m base forçado, suportar novos provedores e corrigir bloco de ajuda

**Tipo:** Tarefa  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-7 (EPIC 7: Centralização estratégica de modelos (models.yaml explícito, Multi-Gateway e Pool .env))  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  
**routing_tier:** executores-baratos  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-58: run-pipeline.ps1: remover -m base forçado, suportar novos provedores e corrigir bloco de ajuda

**Papéis:** Executor: agente executor (`spec-executor` / Antigravity / IDE) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

`tools/run-pipeline.ps1:65` define `[string]$ModelSize = 'base'` e sempre injeta `-m base` na linha 156, anulando `WHISPER_MODEL_SIZE` do `.env` e a seleção automática `large-v3` (GPU) / `small` (CPU) de `whisper_config.py` (e do `models.yaml`). Além disso, `ValidateSet` de `-Provider` na linha 66 só aceita `auto/ollama/gemini` e o bloco `.EXAMPLE` (linhas 48-53) tem caracteres de tabulação corrompidos.

### 2. Escopo Técnico & Arquivos

* `tools/run-pipeline.ps1`

### 3. Passos de Execução do Agente

1. Mudar default de `$ModelSize` para string vazia `""` e só repassar `-m $ModelSize` quando informado explicitamente pelo usuário.
2. Expandir `ValidateSet` de `-Provider` para incluir `omniroute`, `ninerouter`, `freellm` e `openrouter`, e corrigir o bloco `.EXAMPLE` do cabeçalho PowerShell.

### 4. Definition of Done (DoD)

* Executar `run-pipeline.ps1` sem `-ModelSize` não passa `-m` na linha de comando e respeita `.env` / auto GPU-CPU.
* Trailer de idempotência obrigatório no commit/PR: `Task-Done: LRT-58@v1`.
* Escopo restrito ao `learning-repository-template` (nenhum repositório derivado alterado diretamente).

**Evidências (repositório learning-repository-template):**

* `tools/run-pipeline.ps1:48-70` e `:156-161`
* `tools/knowledge-extractor/src/knowledge_extractor/whisper_config.py:147-155`
