# SPEC-LRT-07: rodízio ponderado de modelos de síntese

Status: implementado (PR feat/lrt-07-rodizio-modelos, empilhado sobre LRT-06 / #14) · **Sucedida e expandida em 2026-12-12 pelo [ADR-001](../adrs/ADR-001-catalogo-estrategico-e-roteamento-de-modelos.md) e pela [SPEC-LRT-10](SPEC-LRT-10-catalogo-estrategico-modelos.md) (`LRT-51` / `LRT-54`)**
Base empírica: comparação de modelos gratuitos do OpenRouter em 29/10/2026, com 1 aula (amostra pequena).

> **Nota de Evolução (2026-12-12 — `ADR-001` / `SPEC-LRT-10`):**
> O formato de override `provedor:id[:peso][;flag]`, a persistência de saúde em `<KE_HOME>/.cache/model_health.json` e a auditoria em `aulas/<nota>.meta.json` permanecem válidos, porém a arquitetura evoluiu nos seguintes pontos normativos:
> 1. Os IDs de modelos saem do código Python (`DEFAULT_SYNTH_MODELS`) e passam para o manifesto declarativo explícito **`models.yaml`** (unificando também `figures.py` e `whisper_config.py`).
> 2. O roteador expande de 2 para **6 provedores** (`gemini`, `omniroute`, `ninerouter`, `freellm`, `openrouter` e `ollama`), com **pool de chaves `GEMINI_API_KEYS` (`AQ.*` + `AIza*`) concentrado no `.env`** e circuit breaker imediato para `401`.
> 3. O modo padrão passa a ser **cascata determinística por prioridade** (`strategy: priority`, mantendo `weighted` como opt-in via `SYNTH_STRATEGY=weighted`), com travas **`allow_paid: false`** (`SYNTH_MAX_COST_USD=0.00`) e **`privacy: strict`** (sem rotas `;allow_training` por padrão).
> Para a especificação vigente dos Gates do EPIC 7, consulte [SPEC-LRT-10](SPEC-LRT-10-catalogo-estrategico-modelos.md).

## Problema
- A síntese dependia de um único Gemini, com fallback fixo no código (`gemini-3.5-flash-lite` e `gemini-2.0-flash`).
- Quando havia 429/503, o pipeline caía em scaffold.
- Não havia como usar modelos gratuitos do OpenRouter, nem controlar a privacidade ou registrar qual modelo gerou cada nota.

## Configuração (.env)
```
SYNTH_MODELS=gemini:gemini-2.5-flash:45,openrouter:z-ai/glm-5.3-flash:25,openrouter:nvidia/nemotron-3.5-super-vl:free:20;allow_training,gemini:gemini-3.5-flash-lite:5,openrouter:dots-studio/dots-3-note-preview:free:5,openrouter:google/gemma-4-31b-it:free:0
SYNTH_TEXT_MODELS=            # ex.: openrouter:nvidia/nemotron-3.5-lightning:free:20
OPENROUTER_API_KEY=
SYNTH_SEED=                   # opcional
SYNTH_COOLDOWN_MIN=10
SYNTH_RETRIES=2
SYNTH_BACKOFF_S=3
```

### Formato de cada entrada
`provedor:id[:peso][;flag...]`
- O **provedor é o 1º campo** e o **peso é o último campo, se for inteiro**. O padrão é peso 1.
- O id pode conter `:`, como em `modelo:free`. Se o id terminar em `:<número>`, o peso precisa ser informado.
- Flags:
  - `allow_training`;
  - `text` e `vision`, que sobrescrevem a capacidade do modelo.
- Entrada inválida gera um ValueError com mensagem clara.

## Comportamento
1. **Capacidades.**
   - `SYNTH_MODELS` é multimodal.
   - `SYNTH_TEXT_MODELS` é só texto.
   - Aula com frames ou PDF com figuras usa só modelos multimodais. Sem imagens, usa as duas listas.
2. **Sorteio.**
   - A ordem é ponderada, sem reposição, e sorteada a cada chamada.
   - Peso 0 entra no fim, como último recurso, na ordem da config.
   - Com `SYNTH_SEED`, a ordem é reprodutível.
3. **Falhas.**
   - 429, 503 ou timeout: backoff curto (`SYNTH_BACKOFF_S × tentativa`) até `SYNTH_RETRIES` tentativas, depois o próximo modelo.
   - Outros erros: próximo modelo, sem repetir.
4. **Circuit breaker.**
   - Ao esgotar as tentativas por 429/503 duas vezes seguidas, o modelo fica fora por `SYNTH_COOLDOWN_MIN`.
   - O estado fica em `<KE_HOME>/.cache/model_health.json` (raiz do curso por padrão; ver `docs/PROPAGACAO.md`), ignorado pelo git.
   - Um sucesso zera o contador.
   - 403/404 desativa o modelo **na execução** e mostra uma mensagem clara. O 404 de data policy explica como liberar a coleta em openrouter.ai/settings/privacy e a flag `;allow_training`.
5. **Privacidade.**
   - Todo request ao OpenRouter leva `provider.data_collection: "deny"`. Só modelos marcados `;allow_training` usam `"allow"`, e nada é liberado implicitamente.
   - Decisão (Luciano, 2026-10-29): o `nemotron-3.5-super-vl` vem marcado `;allow_training` por padrão; a conta precisa ter "Allow free endpoints that train on request data" ligado no OpenRouter, senão ele devolve 404 e é pulado.
   - A chave vai só no header `Authorization` e nunca aparece em log nem em mensagem de erro.
6. **Integração.**
   - `SYNTHESIS_PROVIDER=auto` mantém o Ollama primeiro (sem frames) e depois a cadeia.
   - `gemini` restringe a cadeia às entradas `gemini:`.
   - A lista fixa de fallback foi removida do synthesizer.
   - A curadoria de figuras (figures.py) ainda usa o próprio fallback Gemini e fica fora do escopo.
7. **Meta.** Junto à nota, `aulas/<nota>.meta.json` registra provedor, modelo, tentativas (modelo, tentativa, status, latência), latência total e tokens de entrada e saída. Em PDF dividido em partes, registra também `calls[]` e os totais.
8. **Pós-processamento (LRT-02).** Roda sempre e agora também remove `<br/>` dos diagramas mermaid.

## Investigação: NameError em `build_system_prompt`
- Na `main` (desde #8, e01e512), a linha `%%{init: {...}}%%` dentro da f-string faz o Python avaliar `{init: ...}` e levantar `NameError: name 'init' is not defined` a cada chamada.
- O erro era **engolido**:
  - `synthesize_with_gemini` propagava a exceção;
  - `_generate` fazia `except Exception as e` e imprimia "⚠️ Falha no Gemini (name 'init' is not defined). Gerando scaffold";
  - o resultado era um **scaffold**, descartado quando já existia nota válida.
- O Ollama tinha o mesmo destino.
- Na prática, nenhuma síntese real foi possível na main depois do #8.
- A `nota-atual` usada na comparação deve ser anterior ao #8.
- A correção está no #10 (LRT-02), que troca o texto por `%%{init}%%` literal e injeta a diretiva no pós-processamento. Esta branch inclui o #10.
- O teste `test_system_prompt_sem_nameerror` cobre a regressão.
- Agora a falha da cadeia registra `cloud_erro` com tipo e mensagem nas métricas e no meta.

## Testes (offline, httpx falso)
- parse/formato;
- `.env.example` igual ao padrão;
- sorteio com seed e proporções;
- filtro multimodal;
- fallback em 429 sem vazar a chave;
- cooldown persistido entre execuções;
- 404 de política;
- deny e allow_training;
- meta.json fim a fim via `process_file`;
- `<br/>` no mermaid.

## Fora de escopo / próximos
- Validar o Gemma fora do pico e o `nemotron-3.5-lightning` em PDF.
- Repetir a comparação em 2 ou 3 aulas.

## Rev. 2026-10-29 — segunda linha paga e teto de gasto
- **Decisão (Luciano, 2026-10-29):** `openrouter:z-ai/glm-5.3-flash` entra no rodízio padrão com peso 25, antes do `super-vl:free`, **sem** `allow_training` (vai com `data_collection: deny`). No teste pago da aula 05-lesson-5 teve 29/30 (Gemini atual 24, super-vl 26, gpt-6-luna 27), a ~US$ 0,007 por nota (~US$ 0,29 por curso de 40 aulas). Pesos: gemini-2.5-flash 45, glm 25, super-vl 20, flash-lite 10, gemma 0.
- **Teto de gasto:** `SYNTH_MAX_COST_USD` (padrão `1.00`). Modelo pago = OpenRouter com id sem sufixo `:free`. O payload pede `usage: {include: true}` e o roteador soma `usage.cost` por execução (instância do `ModelRouter`). Ao atingir o teto, os modelos pagos são pulados com aviso no log; os gratuitos e o Gemini seguem. `0` desliga os pagos.
- **Decisão (Luciano, 2026-10-29):** `openrouter:dots-studio/dots-3-note-preview:free` entra como **reserva gratuita** com peso 5 (o flash-lite cai de 10 para 5), **sem** `allow_training` (rodou com `data_collection: deny`). Na aula 05-lesson-5 teve 25/30, com erros de código e deslizes de pt-BR, por isso o peso é baixo. Pesos: gemini-2.5-flash 45, glm 25, super-vl 20, flash-lite 5, dots-3 5, gemma 0.
