# SPEC-LRT-10 — Catálogo Estratégico Explícito (`models.yaml`), Roteamento Multi-Gateway e Pool de Chaves no `.env`

- **Status:** Aceita (2026-12-12) — Especifica a implementação do [ADR-001](../adrs/ADR-001-catalogo-estrategico-e-roteamento-de-modelos.md)
- **Jira:** `LRT-51` (absorve `LRT-54` · épico `LRT-7`)
- **Implementação fatiada (Gates 2 a 6):** `LRT-63`, `LRT-61`, `LRT-57`, `LRT-52`, `LRT-59`, `LRT-55`, `LRT-60`, `LRT-53` e `LRT-58`
- **Sucede / Expande:** [SPEC-LRT-07](SPEC-LRT-07-rodizio-modelos.md) e encerra o item `B-08` do [BACKLOG.md](BACKLOG.md)

---

## 1. Objetivo

Eliminar todos os IDs de modelos LLM hardcoded em arquivos Python (`model_router.py`, `synthesizer.py`, `figures.py`) e o `-m base` forçado em `tools/run-pipeline.ps1`, centralizando o catálogo de modelos em um manifesto declarativo explícito (`models.yaml`) reconciliado com a política FinOps da frota (`.agent-kit/content/policies/model-routing-finops.md`, `AKIT-67`), adicionando suporte nativo aos gateways locais/Docker (`omniroute`, `ninerouter`, `freellm`) + provedores diretos (`gemini`, `openrouter`, `ollama`) e implementando pool de chaves Gemini (`AQ.*` e `AIza*`) **exclusivamente no `.env`**.

---

## 2. Precedência e Resolução de Configuração

Toda resolução de modelo e política no `knowledge-extractor` DEVE obedecer estritamente à ordem:

```text
1. Opção explícita da CLI (ex.: --provider, --gemini-model, --ollama-model, -m/--model-size)
2. Variáveis de ambiente / <KE_HOME>/.env (carregadas deterministicamente com override=False)
3. Manifesto local opcional <KE_HOME>/models.yaml (override por repositório derivado)
4. Manifesto canônico embarcado no pacote: src/knowledge_extractor/models.yaml
```

### 2.1 Carregamento Determinístico de `<KE_HOME>/.env` (`LRT-63`)

- Assinatura em `paths.py`:
  ```python
  def load_repo_dotenv(*, override: bool = False) -> Path | None:
      """Carrega <KE_HOME>/.env deterministicamente se o arquivo existir."""
  ```
- Deve ser invocado logo na entrada de `cli.py` e na inicialização de `LectureSynthesizer` / `ModelRouter`, garantindo leitura idêntica independentemente do `cwd` ou de o ambiente virtual residir fora da árvore do repositório (`knowledge-extractor-runner`).

---

## 3. Schema Canônico do `models.yaml` (`LRT-61` + `LRT-57`)

O arquivo `tools/knowledge-extractor/src/knowledge_extractor/models.yaml` é empacotado junto ao wheel/sdist (`uv_build`) e validado por `model_catalog.py` na leitura.

> **Regra de Segurança:** `models.yaml` NUNCA contém valores de chaves, tokens, senhas ou IPs privados. Ele referencia apenas os **nomes** das variáveis de ambiente esperadas.

```yaml
version: 1

defaults:
  strategy: priority              # "priority" (cascata determinística padrão) | "weighted" (legado LRT-07)
  privacy: strict                 # "strict" (bloqueia allow_training e envia deny) | "allow-training"
  allow_paid: false               # false = zero custo por padrão (bloqueia rotas paid: true)
  max_cost_usd: 0.00              # teto financeiro quando allow_paid=true
  cooldown_minutes: 10
  retries: 2
  backoff_seconds: 3
  preflight_timeout_seconds: 1.5

roles:
  executor-free:
    description: "Rotas gratuitas, SLMs locais e agregadores FreeLLM para volume em lote."
  executor-low-cost:
    description: "Modelos rápidos de alta fidelidade técnica orientados por prompt estruturado."
  thinking:
    description: "Modelos de raciocínio profundo reservados para arbitragem complexa."
  reviewer:
    description: "Portão transversal de verificação de qualidade (ex.: LLM-judge SPEC-LRT-09/B-16)."

providers:
  gemini:
    driver: google-genai
    api_key_env: GEMINI_API_KEY
    api_keys_pool_env: GEMINI_API_KEYS
    model_override_env: GEMINI_MODEL
    local_healthcheck: false
  omniroute:
    driver: openai-compatible
    base_url_env: OMNIROUTE_BASE_URL
    api_key_env: OMNIROUTE_API_KEY
    local_healthcheck: true
  ninerouter:
    driver: openai-compatible
    base_url_env: NINEROUTER_BASE_URL
    api_key_env: NINEROUTER_API_KEY
    local_healthcheck: true
  freellm:
    driver: openai-compatible
    base_url_env: FREELLM_BASE_URL
    api_key_env: FREELLM_API_KEY
    local_healthcheck: true
  openrouter:
    driver: openrouter
    default_base_url: "https://openrouter.ai/api/v1"
    api_key_env: OPENROUTER_API_KEY
    local_healthcheck: false
  ollama:
    driver: ollama
    base_url_env: OLLAMA_BASE_URL
    default_base_url: "http://localhost:11434"
    model_override_env: OLLAMA_MODEL
    local_healthcheck: true

tasks:
  synthesis_vision:
    - provider: gemini
      model: gemini-3.5-flash
      role: executor-low-cost
      vision: true
      paid: false
      allow_training: false
      weight: 45
    - provider: gemini
      model: gemini-3.5-flash-lite
      role: executor-free
      vision: true
      paid: false
      allow_training: false
      weight: 25
    - provider: omniroute
      model: auto/best-vision
      role: executor-free
      vision: true
      paid: false
      allow_training: false
      weight: 15
    - provider: openrouter
      model: google/gemma-4-26b-a4b-it:free
      role: executor-free
      vision: true
      paid: false
      allow_training: false
      weight: 10
    - provider: openrouter
      model: qwen/qwen3.6-plus:free
      role: executor-free
      vision: true
      paid: false
      allow_training: false
      weight: 5

  synthesis_text:
    - provider: omniroute
      model: auto/best-fast
      role: executor-free
      vision: false
      paid: false
      allow_training: false
      weight: 20
    - provider: freellm
      model: auto
      role: executor-free
      vision: false
      paid: false
      allow_training: false
      weight: 20
    - provider: freellm
      model: glm-5.3-flash
      role: executor-free
      vision: false
      paid: false
      allow_training: false
      weight: 15
    - provider: ninerouter
      model: auto
      role: executor-free
      vision: false
      paid: false
      allow_training: false
      weight: 15
    - provider: openrouter
      model: qwen/qwen3-coder:free
      role: executor-free
      vision: false
      paid: false
      allow_training: false
      weight: 10
    - provider: ollama
      model: qwen2.5:7b-instruct
      role: executor-free
      vision: false
      paid: false
      allow_training: false
      weight: 5

  figure_curation:
    - provider: gemini
      model: gemini-3.5-flash-lite
      role: executor-free
      vision: true
      paid: false
      allow_training: false
      weight: 50
    - provider: gemini
      model: gemini-3.5-flash
      role: executor-low-cost
      vision: true
      paid: false
      allow_training: false
      weight: 30
    - provider: omniroute
      model: auto/best-vision
      role: executor-free
      vision: true
      paid: false
      allow_training: false
      weight: 15
    - provider: openrouter
      model: google/gemma-4-26b-a4b-it:free
      role: executor-free
      vision: true
      paid: false
      allow_training: false
      weight: 5

  transcription:
    gpu_model: large-v3
    cpu_model: small
    gpu_compute_type: float16
    cpu_compute_type: int8
```

### 3.1 Regras de Validação do Loader (`model_catalog.py`)

- `version` diferente de `1`, provedor desconhecido, `role` fora de `roles` ou lista `synthesis_vision` vazia levantam `ModelCatalogError(ValueError)` com mensagem acionável indicando o campo inválido.
- Quando `<KE_HOME>/models.yaml` existir, ele faz *merge* por seção de topo (`defaults`, `providers`, `tasks`), permitindo a um repositório derivado customizar apenas uma tarefa sem copiar o arquivo inteiro.

---

## 4. Variáveis de Ambiente Padronizadas (`.env` e `.env.example`)

| Variável | Padrão | Semântica |
|---|---|---|
| `GEMINI_API_KEY` | *(vazio)* | Chave única do Google AI Studio (`AQ.*` ou `AIza*`). Usada quando `GEMINI_API_KEYS` não estiver definida. |
| `GEMINI_API_KEYS` | *(vazio)* | **Pool exclusivo no `.env`:** lista separada por vírgulas (`chave1,chave2,chave3`) aceitando combinação mista `AQ.*` e `AIza*`. Tem precedência sobre `GEMINI_API_KEY`. |
| `GEMINI_MODEL` | *(vazio → usa `models.yaml`)* | Se definida, promove/insere este modelo como 1ª opção `gemini:` nas tarefas de síntese e curadoria. |
| `OMNIROUTE_BASE_URL` | *(vazio)* | Ex.: `http://localhost:20129/v1`. Provedor só entra na cadeia se a URL estiver definida. |
| `OMNIROUTE_API_KEY` | *(vazio)* | Token Bearer do OmniRoute (opcional se o gateway local aceitar requisição sem auth, obrigatório se configurado). |
| `NINEROUTER_BASE_URL` | *(vazio)* | Ex.: `http://localhost:20128/v1`. Provedor só entra na cadeia se a URL estiver definida. |
| `NINEROUTER_API_KEY` | *(vazio)* | Token Bearer do NineRouter. |
| `FREELLM_BASE_URL` | *(vazio)* | Ex.: `http://localhost:3001/v1`. Provedor só entra na cadeia se a URL estiver definida. |
| `FREELLM_API_KEY` | *(vazio)* | Token Bearer do FreeLLM em Docker. |
| `OPENROUTER_API_KEY` | *(vazio)* | Chave `sk-or-v1-...`. Provedor `openrouter` é pulado silenciosamente no pré-flight se vazia. |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Endpoint HTTP do servidor Ollama local. |
| `OLLAMA_MODEL` | *(vazio → usa `models.yaml`)* | Override do SLM local do Ollama. |
| `OLLAMA_TIMEOUT_SECONDS` | `1800` | Timeout HTTP por chamada de síntese no Ollama. |
| `SYNTHESIS_PROVIDER` | `auto` | `auto` (cadeia completa do catálogo) ou filtro explícito de provedor único: `gemini`, `omniroute`, `ninerouter`, `freellm`, `openrouter`, `ollama`. |
| `SYNTH_STRATEGY` | `priority` | `priority` (ordem determinística do catálogo) ou `weighted` (sorteio ponderado legado LRT-07). |
| `SYNTH_PRIVACY` | `strict` | `strict` (descarta qualquer rota `allow_training` e envia `data_collection: "deny"`) ou `allow-training`. |
| `SYNTH_ALLOW_PAID` | `false` | `false` bloqueia rotas pagas; `true` habilita rotas pagas até `SYNTH_MAX_COST_USD`. |
| `SYNTH_MAX_COST_USD` | `0.00` | Teto de gasto acumulado por execução quando `SYNTH_ALLOW_PAID=true`. |
| `SYNTH_MODELS` | *(vazio → usa `models.yaml`)* | Override avançado em string `provedor:id[:peso][;flag]` para `synthesis_vision`. |
| `SYNTH_TEXT_MODELS` | *(vazio → usa `models.yaml`)* | Override avançado em string `provedor:id[:peso][;flag]` para `synthesis_text`. |
| `FIGURE_MODELS` | *(vazio → usa `models.yaml`)* | Override avançado em string `provedor:id[:peso]` para `figure_curation`. |
| `SYNTH_SEED` | *(vazio)* | Seed opcional para reprodutibilidade quando `SYNTH_STRATEGY=weighted`. |
| `SYNTH_COOLDOWN_MIN` | `10` | Minutos de *cooldown* em `model_health.json` após falhas transitórias repetidas (`429`/`503`). |
| `SYNTH_RETRIES` | `2` | Tentativas por modelo em erro transitório antes de avançar na cadeia. |
| `SYNTH_BACKOFF_S` | `3` | Fator base (segundos) do backoff linear/exponencial entre tentativas. |
| `WHISPER_MODEL_SIZE` | *(vazio → auto GPU/CPU do `models.yaml`)* | Override do modelo `faster-whisper`. |
| `WHISPER_DEVICE` | `auto` | `auto`, `cuda` ou `cpu`. |
| `WHISPER_COMPUTE_TYPE` | `auto` | `auto`, `float16`, `int8`, etc. |
| `WHISPER_LANGUAGE` | *(vazio → auto / `course.yaml`)* | Código ISO 639-1 (`pt`, `en`, `es`...) ou `auto`. |
| `PDF_PART_CHARS` | `60000` | Limite de caracteres por fatia na síntese de PDFs longos. |
| `PDF_MAX_IMAGES` | `12` | Máximo de figuras extraídas por PDF. |
| `KE_HOME` | *(vazio → raiz com `course.yaml`)* | Diretório-base para `.env`, `.cache/model_health.json` e `logs/`. |

---

## 5. Pool de Chaves Gemini no `.env`, Formatos `AQ.*` / `AIza*` e Circuit Breaker `401` (`LRT-55`)

### 5.1 Parsing e Sanitização do Pool (`.env`-only)

1. `GeminiKeyPool.from_env()` lê `GEMINI_API_KEYS` (separando por `,`) e, caso não produza nenhuma chave válida, lê `GEMINI_API_KEY`.
2. Cada item passa por `.strip()`, remoção de aspas simples/duplas envolventes e descarte de valores vazios ou placeholders conhecidos (`sua_...`, `your_...`, `changeme`, `xxx`, `<...>`).
3. **Proibição de filtro por prefixo:** chaves iniciadas por `AQ.` (~53 chars, padrão moderno do Google AI Studio e Vertex Express) e por `AIza` (~39 chars, padrão clássico) são aceitas igualmente, assim como formatos futuros não vazios.
4. Chaves duplicadas são removidas preservando a ordem; cada chave recebe apenas um identificador opaco sequencial: `slot-1`, `slot-2`, ..., `slot-N`.

### 5.2 Construção Explícita do Cliente e Fallback `AQ.*`

1. Toda chamada ao SDK `google-genai` DEVE instanciar `genai.Client(api_key=slot.secret, vertexai=slot.vertexai)` passando `api_key` explicitamente — **nunca** `genai.Client()` sem argumento, para impedir que `GOOGLE_API_KEY` do ambiente sequestre a autenticação.
2. Para chaves iniciadas por `AQ.`:
   - Inicia com `vertexai=False` (Google AI Studio Developer API).
   - Se a 1ª requisição retornar `401 UNAUTHENTICATED`, executa **1 única tentativa imediata** com `vertexai=True` (Vertex AI Express Mode). Se funcionar, memoriza `slot.vertexai = True` na sessão; se também retornar `401`, marca o `slot-N` como inválido (`disabled_401`) pelo restante da sessão.
3. Para chaves não iniciadas por `AQ.` (ex.: `AIza*`), `401` marca imediatamente o `slot-N` como `disabled_401` na sessão sem tentar `vertexai=True`.

### 5.3 Rotação Round-Robin, Cooldown por Slot e Circuit Breaker `401`

1. Em cada chamada a um modelo `gemini:*`, o pool seleciona o próximo slot saudável em *round-robin*.
2. Se o slot retornar `429` ou `503`, o roteador tenta imediatamente o **próximo slot saudável do pool** para o mesmo modelo antes de rebaixar para o próximo modelo da cadeia — aproveitando integralmente as quotas independentes das contas Google.
3. Quando todos os slots do pool estiverem `disabled_401`, o provedor `gemini` inteiro fica desativado na sessão: nenhum outro modelo `gemini:*` da cadeia é chamado (zero repetição de `401`).
4. Nos demais provedores (`openrouter`, `omniroute`, `ninerouter`, `freellm`), `401` desativa imediatamente o provedor inteiro pelo restante da sessão.
5. **Isolamento absoluto de segredos:** logs, console, exceções, `.meta.json` (`key_slot: "slot-2"`) e `model_health.json` NUNCA podem conter qualquer substring da chave real.

---

## 6. Drivers Multi-Gateway e Pré-flight (`LRT-52`, `LRT-59` e `LRT-60`)

### 6.1 Separação Limpa entre `openai-compatible` e `openrouter`

- **`openai-compatible` (`omniroute`, `ninerouter`, `freellm`):**
  - Endpoint: `POST {BASE_URL.rstrip('/')}/chat/completions` via `httpx`.
  - Header `Authorization: Bearer <KEY>` enviado apenas quando a respectiva `*_API_KEY` estiver preenchida.
  - Payload estritamente OpenAI Chat Completions (`model`, `messages` texto ou multimodal `image_url` data-URI base64, `temperature`, `max_tokens`) — **sem** `provider: {"data_collection": ...}` e **sem** `usage: {"include": true}`.
- **`openrouter`:**
  - Mantém `provider: {"data_collection": "deny"}` em `SYNTH_PRIVACY=strict` (ou `"allow"` apenas para entradas `allow_training: true` quando `SYNTH_PRIVACY=allow-training`) e contabilidade de `usage.cost` quando `SYNTH_ALLOW_PAID=true`.
- **Remoção de código morto:** `LectureSynthesizer.synthesize_with_deepseek` e os parâmetros legados `deepseek_*` não utilizados pela CLI são removidos.

### 6.2 Pré-flight e Banner "Plano Efetivo de Modelos" (`LRT-60`)

Antes de iniciar `synthesize`, `process-module` ou `pipeline`, `ModelRouter.preflight(task=...)` executa uma única vez por sessão:

1. Descarta entradas incompatíveis com `SYNTH_PRIVACY` (`allow_training` em modo `strict`) e com `SYNTH_ALLOW_PAID` (`paid` quando `false`).
2. Descarta provedores sem configuração mínima no `.env`:
   - `gemini`: pool vazio (`GEMINI_API_KEYS` e `GEMINI_API_KEY` ausentes);
   - `openrouter`: `OPENROUTER_API_KEY` ausente;
   - `omniroute`, `ninerouter`, `freellm`: respectiva `*_BASE_URL` ausente.
3. Para provedores com `local_healthcheck: true` cuja URL esteja ativa (`omniroute`, `ninerouter`, `freellm`, `ollama`), executa `GET {BASE_URL}/models` (ou `GET {OLLAMA_BASE_URL}/api/tags` no Ollama) com timeout máximo de **`1.5s`**:
   - Se falhar por `ConnectError`/`TimeoutException` ou HTTP `401`, marca o provedor como indisponível no pré-flight com motivo claro (`offline` ou `401`) sem travar aula por aula.
4. Imprime no console um resumo conciso do **Plano Efetivo de Modelos** (ordem exata que será tentada, quantidade de slots ativos no pool Gemini e provedores pulados com motivo) — garantindo paridade 1:1 com as tentativas gravadas em `<nota>.meta.json`.

---

## 7. Unificação de `figures.py`, `whisper_config.py` e `tools/run-pipeline.ps1` (`LRT-52` e `LRT-58`)

1. **`figures.py`:** remove `FALLBACK_MODELS = ("gemini-3.5-flash-lite", "gemini-3.5-flash")` e delega a chamada multimodal de seleção JSON à tarefa `figure_curation` do `ModelRouter`, herdando automaticamente o pool `GEMINI_API_KEYS`, o fallback multi-gateway e o circuit breaker.
2. **`whisper_config.py`:** lê `DEFAULT_MODEL_GPU`, `DEFAULT_MODEL_CPU`, ` gpu_compute_type` e `cpu_compute_type` da seção `tasks.transcription` de `models.yaml` (mantendo a precedência `CLI > WHISPER_* > models.yaml`).
3. **`tools/run-pipeline.ps1`:**
   - Altera `[string]$ModelSize = "base"` para `[string]$ModelSize = ""`, repassando `-m $ModelSize` à CLI Python **somente** quando `-ModelSize` for informado explicitamente pelo usuário;
   - Aceita todos os valores válidos de `-Provider` (`auto`, `gemini`, `omniroute`, `ninerouter`, `freellm`, `openrouter`, `ollama`);
   - Corrige caracteres de escape corrompidos no bloco de ajuda (atendendo a parte PowerShell do `B-11`).

---

## 8. Matriz de Testes Offline Obrigatórios

Todos os testes rodam 100% offline em `tools/knowledge-extractor/tests/` (`uv run --group dev pytest -q`), simulando HTTP via `httpx.MockTransport` e SDK Gemini via dublês leves:

1. `tests/test_paths.py` (`LRT-63`): `load_repo_dotenv()` carrega `<KE_HOME>/.env` mesmo com `cwd` fora do repositório e respeita `override=False`.
2. `tests/test_model_catalog.py` (`LRT-61` + `LRT-57`):
   - Carregamento válido do `models.yaml` embarcado;
   - Override parcial via `<KE_HOME>/models.yaml`;
   - Rejeição de schema inválido (`ModelCatalogError`);
   - Filtro `privacy=strict` removendo entradas `allow_training: true` e `allow_paid=false` removendo entradas `paid: true`;
   - **Inspeção estática anti-hardcode:** varre `src/knowledge_extractor/*.py` verificando que nenhum ID literal de modelo LLM (`gemini-2.5-flash`, `gemini-3.5-flash`, `glm-5.3-flash`, `nemotron`, `gemma-4`, `qwen2.5`, etc.) reside fora de `models.yaml`.
3. `tests/test_model_router.py` (`LRT-52`, `LRT-59`, `LRT-55`, `LRT-60`):
   - Ordem determinística em `strategy=priority` e compatibilidade legada com `strategy=weighted`;
   - Driver `openai-compatible` para `omniroute`, `ninerouter` e `freellm` sem enviar `provider.data_collection`;
   - Pool `GEMINI_API_KEYS` com chaves mistas `AQ.*` + `AIza*`: rotação *round-robin*, failover de `slot-1` (`429`) para `slot-2` no mesmo modelo, fallback único `vertexai=False -> True` em `AQ.*`, desativação imediata em `401` sem repetir em outro modelo `gemini:*`, e zero vazamento da chave em logs/`.meta.json`/`model_health.json`;
   - Pré-flight pulando provedor sem chave e gateway local offline (`ConnectError` em `<= 1.5s`), mantendo paridade com `.meta.json`.
4. `tests/test_env_alignment.py` (`LRT-53`):
   - Zero chaves `^[A-Z0-9_]+=` duplicadas em `.env.example`;
   - Todas as variáveis de configuração lidas pelo código documentadas em `.env.example`.

---

## 9. Critérios de Aceite Globais (Gates 2 a 6)

- [ ] `uv run --group dev ruff check .` e `uv run --group dev pytest -q` 100% verdes em `tools/knowledge-extractor/`.
- [ ] Zero IDs literais de modelos LLM hardcoded em `tools/knowledge-extractor/src/knowledge_extractor/*.py`.
- [ ] Pool `GEMINI_API_KEYS` funcionando exclusivamente via `.env` com chaves `AQ.*` e `AIza*` e zero vazamento de segredos.
- [ ] `.env.example` sem variáveis duplicadas, `allow_paid=false` / `SYNTH_MAX_COST_USD=0.00` e `SYNTH_PRIVACY=strict` por padrão.
- [ ] `tools/run-pipeline.ps1` sem `-m base` forçado.

## 10. O Que NÃO Fazer

- **NÃO** alterar nenhum repositório derivado diretamente neste ciclo (escopo exclusivo em `learning-repository-template`).
- **NÃO** gravar chaves reais, tokens ou o conteúdo do `.env` local em `models.yaml`, testes, fixtures ou commits.
- **NÃO** validar `GEMINI_API_KEY` exigindo prefixo `AIza`.
- **NÃO** configurar ou exigir serviços externos para gerenciar o pool de chaves Gemini (o pool reside apenas no `.env`).
