# ADR-001 — Adotar catálogo declarativo explícito (`models.yaml`), roteamento Multi-Gateway e pool de chaves no `.env`

| Campo | Valor |
|-------|-------|
| **Status** | Aceita (Luciano Teixeira, 2026-12-12) |
| **Data** | 2026-12-12 |
| **Decisores** | Luciano Teixeira (aceite) · Antigravity / Arquitetura Agents2AI (proposta) |
| **Jira** | `LRT-51` (absorve `LRT-54` · épico `LRT-7`) |
| **Relacionados** | [SPEC-LRT-10](../specs/SPEC-LRT-10-catalogo-estrategico-modelos.md), [SPEC-LRT-07](../specs/SPEC-LRT-07-rodizio-modelos.md), [SPEC-LRT-04](../specs/SPEC-LRT-04-alinhar-docs-env.md), `.agent-kit/content/policies/model-routing-finops.md` (`AKIT-67`) |

## Contexto (2026-12-12)

A auditoria técnica realizada sobre a `main` (`v1.2.0`, commit `081bc5d`) e sobre a operação real nos repositórios derivados evidenciou seis problemas arquiteturais acoplados:

1. **IDs de modelos hardcoded e obsoletos em código Python:**
   - `tools/knowledge-extractor/src/knowledge_extractor/model_router.py:36-43` fixa `DEFAULT_SYNTH_MODELS` em código com `gemini:gemini-2.5-flash:45` (modelo descontinuado para novas contas do Google AI Studio com erro `404 NOT_FOUND`), `openrouter:z-ai/glm-5.3-flash:25` (rota paga) e `openrouter:nvidia/nemotron-3.5-super-vl:free:20;allow_training` (rota que autoriza coleta/treino de dados por padrão), além de restringir `PROVIDERS = ("gemini", "openrouter")` e ignorar `GEMINI_MODEL` definido no `.env`.
   - `figures.py:45` mantém uma segunda tupla isolada `FALLBACK_MODELS = ("gemini-3.5-flash-lite", "gemini-3.5-flash")`, fora do `ModelRouter` e do circuit breaker.
   - `synthesizer.py:547-604` preserva código morto inalcançável (`synthesize_with_deepseek`).
   - `tools/run-pipeline.ps1:65` força `[string]$ModelSize = "base"`, anulando a detecção automática GPU/CPU (`large-v3` / `small`) de `whisper_config.py:50-51`.
2. **Conflitos e vazamento de configuração no `.env.example`:**
   - `.env.example` (173 linhas) declara `GEMINI_API_KEY` e `GEMINI_MODEL` duas vezes com valores conflitantes (`gemini-3.5-flash-lite` na linha 23 contra `gemini-2.5-flash` na linha 97, vencendo a última), duplica a seção `4b. PDF`, ativa `SYNTH_MAX_COST_USD=1.00` e rotas `;allow_training` por padrão e orienta caminho incorreto do `.env`.
3. **Ausência de suporte nativo aos gateways locais/Docker da frota:**
   - O ecossistema local passou a operar roteadores e agregadores compatíveis com OpenAI (`OmniRoute` em `:20129/v1`, `NineRouter` em `:20128/v1` e `FreeLLM` em container Docker em `:3001/v1`), além de `Google AI Studio`, `OpenRouter (:free)` e `Ollama` (`:11434`). Enviar extensões proprietárias do OpenRouter (`provider.data_collection`, `usage.include`) para gateways locais causa rejeição de schema ou comportamento indefinido.
4. **Mudança no formato das chaves Google AI Studio (`AQ.*` e `AIza*`) e pool multi-conta:**
   - O Google AI Studio passou a emitir chaves `AQ.*` (~53 caracteres, além do formato clássico `AIza*` de ~39 caracteres); o Vertex AI Express Mode também emite chaves `AQ.*`.
   - O SDK `google-genai` (`_api_client.py:130-145`) prioriza `GOOGLE_API_KEY` do sistema operacional sobre `GEMINI_API_KEY` quando `api_key` não é passado explicitamente ao `genai.Client`.
   - `model_router._status_of()` trata `429, 503, 404, 403`, mas ignora `401 UNAUTHENTICATED`, repetindo chamadas fadadas ao fracasso em múltiplos modelos do mesmo provedor.
   - A operação dispõe de múltiplas chaves gratuitas do Google AI Studio em contas distintas (`AQ.*` e `AIza*`), cujo aproveitamento coordenado multiplica quotas Free Tier (RPM/TPM/RPD) — com a restrição operacional aprovada de **concentrar o pool de chaves exclusivamente no `.env`** de cada repositório neste ciclo.
5. **Reconciliação com a política FinOps da frota (`AKIT-67`):**
   - `.agent-kit/content/policies/model-routing-finops.md` determina segregação por função operacional (`executores-free`, `executores-baratos`, `pensativos`, `revisores`), preferência por rotas gratuitas/locais para processamento em lote, validação determinística obrigatória e desacoplamento total entre política versionada e segredos/endpoints locais.

## Decisão

1. **Adotar manifesto declarativo explícito `models.yaml` como fonte única da verdade (SSOT) de modelos:**
   - O pacote `knowledge-extractor` passa a embarcar `src/knowledge_extractor/models.yaml` (incluído no artefato de build `uv_build`), aceitando override opcional `<KE_HOME>/models.yaml` na raiz do repositório consumidor.
   - O manifesto declara explicitamente metadados de provedores (apenas nomes das variáveis de ambiente esperadas, nunca segredos ou URLs privadas), papéis operacionais FinOps (`executor-free`, `executor-low-cost`, `thinking`, `reviewer`) e cadeias explícitas de modelos por tarefa: `synthesis_vision`, `synthesis_text`, `figure_curation` e `transcription`.
   - Fica proibido manter IDs literais de modelos LLM hardcoded em arquivos Python (`src/knowledge_extractor/*.py`).
2. **Estabelecer precedência única e determinística de configuração:**
   - Toda resolução de modelo obedece à ordem **`CLI > .env > <KE_HOME>/models.yaml > pacote/models.yaml`**.
   - `load_repo_dotenv()` carrega deterministicamente `<KE_HOME>/.env` (`override=False`) logo na entrada da CLI, eliminando a dependência da localização física do `.venv`.
3. **Concentrar segredos, URLs locais e o pool de chaves Gemini exclusivamente no `.env`:**
   - Variáveis padronizadas por provedor no `.env`:
     - `GEMINI_API_KEY` e pool opcional `GEMINI_API_KEYS` (lista separada por vírgulas);
     - `OMNIROUTE_BASE_URL` / `OMNIROUTE_API_KEY`;
     - `NINEROUTER_BASE_URL` / `NINEROUTER_API_KEY`;
     - `FREELLM_BASE_URL` / `FREELLM_API_KEY`;
     - `OPENROUTER_API_KEY`;
     - `OLLAMA_BASE_URL` / `OLLAMA_MODEL`.
   - O pool `GEMINI_API_KEYS` opera **exclusivamente a partir do `.env`** (com fallback automático para `GEMINI_API_KEY` quando `GEMINI_API_KEYS` estiver vazio), aceitando chaves mistas `AQ.*` e `AIza*`, aplicando rotação *round-robin* entre contas e *cooldown* individual por slot anônimo (`slot-1`, `slot-2`, ...), sem jamais gravar prefixos ou fragmentos da chave em logs, `.meta.json` ou `model_health.json`.
4. **Unificar os 6 provedores sob drivers dedicados e limpos:**
   - `gemini`: SDK `google-genai` com passagem explícita de `api_key=...` (neutralizando captura acidental de `GOOGLE_API_KEY`). Nunca valida chave por prefixo `AIza`; para chaves `AQ.*`, tenta `vertexai=False` e executa fallback único `vertexai=True` caso receba `401` no endpoint Developer.
   - `omniroute`, `ninerouter` e `freellm`: driver compartilhado `OpenAICompatible` (`POST {BASE_URL}/chat/completions` com `httpx`), enviando payload OpenAI padrão **sem** campos proprietários do OpenRouter (`provider.data_collection`, `usage.include`). O código morto `synthesize_with_deepseek` é removido.
   - `openrouter`: driver OpenAI-compatible com cabeçalhos de atribuição e política explícita `provider.data_collection`.
   - `ollama`: driver HTTP local (`/api/chat`) para operação 100% offline/SLM.
5. **Adotar cascata determinística por prioridade (`strategy: priority`) como padrão:**
   - Em vez de sorteio aleatório a cada aula, o roteador percorre por padrão a ordem declarada no catálogo (`strategy: priority`), saltando modelos sem credencial, incompatíveis com a modalidade (`vision` vs `text`) ou em *cooldown*. O modo ponderado legado (`strategy: weighted` / `SYNTH_STRATEGY=weighted`) permanece suportado como opt-in para experimentos comparativos.
6. **Ativar travas `privacy: strict` e `allow_paid: false` por padrão no template:**
   - `allow_paid: false` (`SYNTH_ALLOW_PAID=false`, `SYNTH_MAX_COST_USD=0.00`): bloqueia qualquer rota marcada como paga (`paid: true` ou OpenRouter sem sufixo `:free`) a menos que o usuário habilite explicitamente no `.env`.
   - `privacy: strict` (`SYNTH_PRIVACY=strict`): descarta da cadeia efetiva qualquer rota que exija cessão de dados para treinamento (`allow_training: true` / `;allow_training`) e envia `provider.data_collection: "deny"` ao OpenRouter. Liberável apenas via `SYNTH_PRIVACY=allow-training`.
7. **Implementar circuit breaker imediato para `401` e pré-flight do Plano Efetivo:**
   - Resposta `401 UNAUTHENTICATED` desativa imediatamente o slot de chave inválido (no pool `gemini`) ou todos os modelos daquele provedor pelo restante da sessão, evitando repetição de `401` em cascata.
   - Antes do processamento em lote, o pré-flight valida presença de chaves, executa *healthcheck* rápido (`GET /models`, timeout `1.5s`) nos gateways locais configurados e imprime o banner **Plano Efetivo de Modelos**, idêntico à cadeia que será tentada e auditada no `.meta.json`.
8. **Integrar `figures.py`, `whisper_config.py` e `tools/run-pipeline.ps1` ao catálogo:**
   - `figures.py` consome a cadeia `figure_curation` via `ModelRouter` (eliminando `FALLBACK_MODELS` fixo).
   - `whisper_config.py` lê seus padrões GPU/CPU da seção `transcription` do `models.yaml` (`large-v3` GPU / `small` CPU), e `tools/run-pipeline.ps1` deixa de impor `-m base` quando `-ModelSize` não é informado.

```mermaid
flowchart LR
    CLI["Flags CLI"] --> RES["ModelCatalog + Resolver"]
    ENV[".env (Chaves, URLs locais e Pool GEMINI_API_KEYS)"] --> RES
    YAML["models.yaml (Explicito: Tarefas, Papeis FinOps e Guardrails)"] --> RES
    RES --> PF["Pre-flight (Filtro Privacy/Cost + Healthcheck 1.5s)"]
    PF --> ROUTER["ModelRouter (Priority Cascade + Circuit Breaker 401/429)"]
    ROUTER --> G1["gemini (AI Studio Pool AQ.* + AIza*)"]
    ROUTER --> G2["omniroute (:20129/v1)"]
    ROUTER --> G3["ninerouter (:20128/v1)"]
    ROUTER --> G4["freellm Docker (:3001/v1)"]
    ROUTER --> G5["openrouter (:free, deny training)"]
    ROUTER --> G6["ollama (:11434 local)"]
```

## Alternativas consideradas

| Alternativa | Prós | Contras | Por que não |
|-------------|------|---------|-------------|
| **Escolhida:** Catálogo `models.yaml` explícito versionado + segredos, URLs locais e pool `GEMINI_API_KEYS` concentrados no `.env` | Transparência total de quais modelos rodam (padrão LiteLLM/Continue), zero hardcode em `.py`, zero segredo em Git, aproveita múltiplas contas Gemini sem depender de serviço externo | Exige loader YAML (`pyyaml` explícito) e validação de schema na inicialização | — |
| Aliases opacos `ROLE_*` apenas no `.env` sem `models.yaml` | Reaproveita literalmente o exemplo ilustrativo do §5 de `model-routing-finops.md` | Esconde os IDs reais dos modelos em arquivos `.env` não versionados de cada curso derivado, gerando deriva silenciosa entre repositórios | Rejeitada na auditoria com Luciano em favor de IDs explícitos auditáveis em `models.yaml` |
| Manter `DEFAULT_SYNTH_MODELS` em `model_router.py` e apenas trocar `gemini-2.5-flash` por `gemini-3.5-flash` | Mudança mínima de código | Mantém acoplamento código × catálogo, não resolve `figures.py`, não integra gateways locais (`OmniRoute`/`NineRouter`/`FreeLLM`) nem pool de chaves | Não ataca a causa raiz do *split-brain* |
| Delegar o pool de chaves Gemini exclusivamente a um roteador externo (OmniRoute/NineRouter) | Centralizaria rotação fora do Python | Obriga todo curso derivado a manter container/serviço externo ativo mesmo quando o usuário quer rodar apenas com seu `.env` + Google AI Studio | Rejeitada por ressalva explícita do decisor: no momento, o pool deve ficar concentrado apenas no `.env` |

## Consequências

- **Positivas:**
  - Atualização ou substituição de modelos descontinuados passa a ser uma mudança declarativa em `models.yaml` (ou override local), sem editar lógica Python.
  - Operação resiliente e 100% gratuita por padrão combinando pool multi-conta Google AI Studio (`AQ.*` + `AIza*`), gateways locais (`OmniRoute`, `NineRouter`, `FreeLLM`), `OpenRouter :free` e `Ollama`.
  - Proteção nativa contra gastos acidentais (`allow_paid: false`) e vazamento para treino (`privacy: strict`).
  - Paridade e previsibilidade (`strategy: priority` + banner de pré-flight fiel ao `.meta.json`).
- **Negativas / custos aceitos:**
  - `pyyaml>=6.0` torna-se dependência direta declarada em `tools/knowledge-extractor/pyproject.toml` (antes já era importada transitivamente por `course_config.py`).
  - A mudança do padrão de `weighted` para `priority` altera o comportamento default descrito originalmente na `SPEC-LRT-07` (que passa a ser sucedida pela `SPEC-LRT-10`, mantendo `weighted` via configuração explícita).
- **Riscos residuais e como são monitorados:**
  - Gateways locais (`localhost:3001`, `:20128`, `:20129`, `:11434`) podem estar desligados no momento da execução: mitigado pelo *healthcheck* de pré-flight com timeout curto (`1.5s`), que marca o provedor offline antes do lote sem travar cada aula.
  - Bloqueio simultâneo de todas as chaves gratuitas em lotes muito longos: monitorado via `model_health.json` (por modelo e por `slot-N`) e métricas em `.meta.json`.

## Conformidade (como verificar que a decisão está sendo cumprida)

1. **Teste automatizado anti-hardcode (`tests/test_model_catalog.py`):** inspeciona `src/knowledge_extractor/*.py` garantindo ausência de IDs literais de modelos LLM fora de `models.yaml`.
2. **Testes de privacidade, custo e pool (`tests/test_model_router.py`):** validam offline que `privacy: strict` bloqueia `;allow_training`, `allow_paid: false` bloqueia modelos pagos, `GEMINI_API_KEYS` rotaciona chaves `AQ.*`/`AIza*` sem vazar segredos em logs/`.meta.json`, e `401` aciona desativação imediata.
3. **Teste de alinhamento de ambiente (`tests/test_env_alignment.py`):** garante zero variáveis duplicadas em `.env.example` e correspondência com as variáveis lidas pelo código.
4. **CI (`pytest + ruff + gitleaks`):** execução obrigatória em toda PR do `learning-repository-template`.

## Rastreabilidade

Issue Jira `LRT-51` (absorvendo `LRT-54`, épico `LRT-7`); branch `docs/lrt-51-adr-001-spec-lrt-10`; specs que detalham e implementam esta decisão: [SPEC-LRT-10](../specs/SPEC-LRT-10-catalogo-estrategico-modelos.md) (sucede e expande [SPEC-LRT-07](../specs/SPEC-LRT-07-rodizio-modelos.md)).
