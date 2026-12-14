# LRT-7 — EPIC 7: Centralização estratégica de modelos (models.yaml explícito, Multi-Gateway e Pool .env)

**Tipo:** Epic  
**Status no Jira:** To Do  
**Projeto:** LRT (learning-repository-template)  
**Governança:** Issue-as-a-Prompt (Luciano Teixeira × frota de bots Agents2AI)

---

## Conteúdo do Prompt Canônico

## 🏛️ \[PROMPT DE ARQUITETURA\] — LRT-7: EPIC 7: Centralização estratégica de modelos (models.yaml explícito, Multi-Gateway e Pool .env)

**Liderança:** Luciano Teixeira | Suporte de Execução: frota de bots Agents2AI

### 1. Visão do Domínio & Caso de Negócio

Eliminar a dispersão e os hardcodes de modelos em arquivos Python (`model_router.py`, `synthesizer.py`, `figures.py`, `whisper_config.py` e `run-pipeline.ps1`), adotando um catálogo declarativo explícito versionado (`models.yaml`, padrão LiteLLM/Continue) reconciliado com a política FinOps da frota (`model-routing-finops.md`, `AKIT-67`), suporte nativo aos gateways locais/Docker (`OmniRoute`, `NineRouter`, `FreeLLM`) + provedores diretos (`Gemini AI Studio`, `OpenRouter :free`, `Ollama`), e pool de chaves (`GEMINI_API_KEYS` / `GEMINI_API_KEY`) concentrado exclusivamente no `.env` de cada repositório.

### 2. Diretrizes Arquiteturais & Não-Funcionais

* **Catálogo explícito `models.yaml`:** IDs explícitos de modelos/combos e papéis (`executor-free`, `executor-low-cost`, `thinking`, `reviewer`) versionados no pacote (`src/knowledge_extractor/models.yaml`) com override opcional `./models.yaml` na raiz; zero IDs literais de LLMs em código `.py`.
* **Segredos, URLs locais e Pool de Chaves exclusivamente no `.env`:** `GEMINI_API_KEY` e pool `GEMINI_API_KEYS` (suportando chaves mistas `AQ.*` e `AIza*` com round-robin e cooldown por slot anônimo), `OMNIROUTE_BASE_URL`/`OMNIROUTE_API_KEY`, `NINEROUTER_BASE_URL`/`NINEROUTER_API_KEY`, `FREELLM_BASE_URL`/`FREELLM_API_KEY`, `OPENROUTER_API_KEY` e `OLLAMA_BASE_URL`.
* **Guardrails padrão (Zero-Paid & Strict Privacy):** `allow_paid: false` (`SYNTH_MAX_COST_USD=0.00`) e `privacy: strict` (`SYNTH_PRIVACY=strict`, negando `;allow_training` e enviando `data_collection: "deny"` por padrão no OpenRouter).
* **Escopo estrito:** implementação e validação 100% concentradas no `learning-repository-template` (derivados só serão atualizados sob demanda).

### 3. Metas de Entrega do Épico (Gates Sequenciais)

* `LRT-51` (+ `LRT-54` absorvida): `ADR-001` e `SPEC-LRT-10` (arquitetura do `models.yaml` explícito, multi-gateway e pool `.env`) — To Do
* `LRT-63`: Carregamento determinístico de `<KE_HOME>/.env` na CLI, `pyyaml>=6.0` explícito e higiene de `uv.lock` — To Do
* `LRT-61` + `LRT-57`: Manifesto `models.yaml` explícito + trava `privacy: strict` e `allow_paid: false` — To Do
* `LRT-52` + `LRT-59`: Resolvedor único Multi-Gateway (`gemini`, `omniroute`, `ninerouter`, `freellm`, `openrouter`, `ollama`) unificando síntese, figuras e Whisper — To Do
* `LRT-55` + `LRT-60`: Pool `.env` `GEMINI_API_KEYS` (`AQ.*`/`AIza*`), circuit breaker `401` e pré-flight "Plano Efetivo de Modelos" — To Do
* `LRT-53` + `LRT-58`: Saneamento consolidado do `.env.example` e remoção do `-m base` forçado em `tools/run-pipeline.ps1` — To Do
* `LRT-56`: Propagação aos cursos derivados — *Backlog / Sob Demanda (fora do ciclo atual)*
