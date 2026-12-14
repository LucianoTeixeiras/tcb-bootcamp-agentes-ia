# LRT-55 — Pool Gemini no .env (GEMINI_API_KEYS AQ.* + AIza*) e circuit breaker 401 por slot/provedor

**Tipo:** Tarefa  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Épico Pai:** LRT-7 (EPIC 7: Centralização estratégica de modelos (models.yaml explícito, Multi-Gateway e Pool .env))  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)  
**routing_tier:** executores-baratos  

---

## Conteúdo do Prompt Canônico

## 📋 \[ISSUE-AS-A-PROMPT\] — LRT-55: Pool Gemini no .env (GEMINI_API_KEYS AQ.* + AIza*) e circuit breaker 401 por slot/provedor

**Papéis:** Executor: agente executor (`spec-executor` / Antigravity / IDE) | Arquiteto / Revisor: **Luciano Teixeira**

### 1. Contexto & Objetivo

Concentrar o pool de chaves Gemini exclusivamente no `.env` (`GEMINI_API_KEYS=k1,k2,k3` com fallback para `GEMINI_API_KEY`), aceitando chaves mistas nos formatos `AQ.*` e `AIza*`, passando `api_key` explicitamente ao `genai.Client` (evitando captura indevida de `GOOGLE_API_KEY` pelo SDK `google-genai`), aplicando round-robin + cooldown individual por slot anônimo (`slot-1`, `slot-2`...) e tratando `401 UNAUTHENTICATED` como desativação imediata do slot/provedor (com 1 tentativa `vertexai=True` apenas para chaves `AQ.*` antes de desativar o slot na sessão).

### 2. Escopo Técnico & Arquivos

* `tools/knowledge-extractor/src/knowledge_extractor/model_router.py`
* `tools/knowledge-extractor/src/knowledge_extractor/synthesizer.py`
* `tools/knowledge-extractor/tests/test_model_router.py`

### 3. Passos de Execução do Agente

1. Ler e sanitizar `GEMINI_API_KEYS` (lista separada por vírgula) + `GEMINI_API_KEY` exclusivamente do `.env`/ambiente, descartando vazios e placeholders (`sua_gemini...`, `your_...`) sem bloquear prefixos `AQ.*` nem `AIza*`.
2. Gerenciar rotação round-robin entre os slots de chave, registrando no `.meta.json` e no `model_health.json` apenas identificador anônimo (`slot-N`), jamais prefixo ou valor da chave.
3. Reconhecer `401` / `UNAUTHENTICATED` em `_status_of()`: para chave `AQ.*`, tentar 1 vez `vertexai=True` caso `vertexai=False` retorne `401`; persistindo `401`, desativar imediatamente aquele slot (ou o provedor inteiro nos demais provedores) pelo resto da execução sem gastar retries em outros modelos com a mesma credencial inválida.
4. Cobrir com testes offline: pool misto `AQ.*` + `AIza*`, failover `429` da Conta 1 para Conta 2, `401` desativando provedor sem repetir em outro modelo e zero vazamento de segredo em logs/meta.

### 4. Definition of Done (DoD)

* `401` não repete tentativas inúteis na mesma chave/provedor; pool `GEMINI_API_KEYS` no `.env` alterna entre múltiplas contas.
* Nenhum caractere de chave aparece em stdout, logs, `.meta.json` ou `model_health.json`.
* Trailer de idempotência obrigatório no commit/PR: `Task-Done: LRT-55@v1`.
* Escopo restrito ao `learning-repository-template` (nenhum repositório derivado alterado diretamente).

**Evidências (repositório learning-repository-template):**

* `tools/knowledge-extractor/src/knowledge_extractor/model_router.py:205-215` e `:467-496`
* `google-genai 3.9.0` (`_api_client.py:130-145` e `:779-802`)
