# SPEC-LRT-09 — Métricas de qualidade das notas (camadas 1 e 2, custo zero)

**Status:** Proposta · **Aprovada por:** Luciano (2026-10-29) · **Depende de:** LRT-01, LRT-02, LRT-06, LRT-07 · **Branch sugerida:** `feat/lrt-09-qualidade-notas`

## Contexto
O teste de modelos na aula `05-lesson-5` (pasta de trabalho `lrt-compare`, fora do repo) mostrou falhas que hoje passam sem aviso:
- `qwen/qwen3.7-flash`: o diagrama **não renderiza** (rótulo de aresta `-->|Não (Resposta Direta)|` sem aspas e `<br/>`), e a nota traz um lab **"RAG Hybrid"** que não existe na aula (a transcrição não contém "hybrid").
- `anthropic/claude-haiku-5.5`: **truncada** (`finish_reason=length`, 16.000 tokens), parou no meio do código e ficou sem trade-offs e sem resumo.

A avaliação foi manual. Esta spec torna as checagens automáticas, offline e sem chamada de LLM.

## Escopo
- **Camada 1 — forma** (determinística): renderização, truncamento, idioma, estrutura, proporção.
- **Camada 2 — fidelidade à fonte** (léxica, sem LLM): cobertura de termos, termos inventados, âncoras.
- Score 0–100 no `.meta.json` da nota, comando `check-notes --min-score`, feedback ao `model_router`.
- **Fora do escopo:** camada 3 (LLM-judge por amostragem) → **B-16** no backlog.

## Entradas por nota
| Fonte | Arquivo |
|---|---|
| Nota | `modules/<m>/notas/<nota>.md` |
| Transcrição | `materiais/transcricoes/<stem>.txt` (ou `.md` vindo de PDF, LRT-06) + `<stem>.meta.json` (idioma, LRT-01) |
| Metadados da síntese | `<nota>.meta.json` (LRT-07: modelo, `finish_reason`, tokens, custo) |
| OCR de frames | `materiais/frames/<stem>/*.txt`, **se existir** (não é gerado por esta spec) |
| Glossário | `course.keep_terms` (LRT-01) |

## Camada 1 — forma (peso 60)
| Id | Métrica | Regra | Peso |
|---|---|---|---|
| M1 | **Mermaid renderiza** | Cada bloco ```` ```mermaid ```` é validado com `mmdc` (mermaid-cli). Score = válidos/total. Sem `mmdc` instalado: métrica `null`, peso redistribuído e aviso no log (nunca falha). Nota sem diagrama: 1,0 (a exigência de diagrama é da estrutura, M4). | 15 |
| M2 | **Não truncada** | 0 se `finish_reason` ∈ {`length`, `max_tokens`} no meta, ou se a seção de resumo (`## 📋 Resumo Executivo…`) não existir, ou se a nota terminar dentro de um bloco de código aberto (contagem ímpar de ```` ``` ````). Senão 1. **Gate:** M2=0 limita o score final a 40. | 15 |
| M3 | **Fração pt-BR** | Usa `language.check_ptbr` estendido: fração de stopwords pt sobre pt+en+es, fora de blocos de código, inline code, URLs e de `keep_terms`; penaliza marcas de pt-PT. Score = clamp((fração − 0,70)/0,25). | 10 |
| M4 | **Estrutura** | Presença das 6 seções do template (Objetivos, Glossário, Arquitetura, Passo a Passo, Trade-offs, Resumo), ≥1 diagrama mermaid, rótulos de frame no formato `[Frame NN — MM:SS]` quando a aula tiver frames (rótulo fora do formato ou NN inexistente conta como erro). Score = itens ok/itens esperados. | 10 |
| M5 | **Proporção nota/transcrição** | r = palavras da nota (sem código) / palavras da transcrição. Faixa ideal 0,25–1,2 → 1; abaixo de 0,10 ou acima de 2,0 → 0; linear entre. | 10 |

## Camada 2 — fidelidade (peso 40)
| Id | Métrica | Regra | Peso |
|---|---|---|---|
| F1 | **Cobertura de termos técnicos** | Termos candidatos da transcrição: identificadores (`snake_case`, `CamelCase`, `pkg.mod`), palavras em código inline e `keep_terms`, com frequência ≥ 2. Score = fração presente na nota (comparação normalizada: minúsculas, sem acento). | 15 |
| F2 | **Termos inventados** | Termos técnicos da nota (mesma extração, + títulos de seção/labs em Title Case com ≥2 palavras) ausentes de transcrição ∪ PDF ∪ OCR ∪ `keep_terms` ∪ lista de termos genéricos permitidos (`allowlist` no pacote: LLM, API, RAG, Python…). Comparação por tokens: um termo composto só é "inventado" se a combinação não aparece. Score = 1 − min(1, inventados/5). Lista dos inventados vai para o meta. | 15 |
| F3 | **Âncoras** | Identificadores dentro de blocos de código da nota (funções, classes, parâmetros) e saídas citadas ("saída:", blocos `text`/`console`) devem aparecer na fonte (transcrição/PDF/OCR). Score = fração ancorada. Blocos marcados `<!-- reconstruído -->` são ignorados (nota honesta de reconstrução). | 10 |

## Score
`score = round(100 × Σ(peso × métrica) / Σ(pesos das métricas não-nulas))`, depois aplica o gate do M2.
Gravado em `<nota>.meta.json`:
```json
{"quality": {"version": 1, "score": 62, "computed_at": "2026-10-30T10:00:00-03:00",
  "metrics": {"M1": 0.0, "M2": 1, "M3": 0.96, "M4": 0.83, "M5": 1, "F1": 0.71, "F2": 0.8, "F3": 0.9},
  "invented_terms": ["RAG Hybrid"], "mermaid_errors": ["bloco 1: Parse error on line 4"],
  "truncated": false, "model": "openrouter:qwen/qwen3.7-flash"}}
```
Calculado ao final da síntese (`synthesize`, `pipeline`) e sob demanda.

## CLI
- `knowledge-extractor check-notes --min-score 70 [--module M] [--recompute] [--json]`: lista as notas abaixo do mínimo (caminho, score, piores métricas, modelo), em ordem crescente; código de saída 1 se houver alguma (útil no CI do derivado). Sem `--min-score`, mantém o comportamento atual (nomes antigos e órfãs).
- `--recompute` recalcula a partir dos arquivos; sem ele, usa o score do meta (ou calcula se faltar).

## Feedback ao `model_router`
- Arquivo `.cache/model_quality.json` com média móvel (últimas 20 notas) do score por `modelo` e por `modelo × curso`.
- `ModelRouter` multiplica o peso configurado por um fator `clamp(score_médio/80, 0,25, 1,25)` quando houver ≥ 5 amostras; nunca zera um modelo (o circuit breaker de LRT-07 cuida de falhas). Desligável com `SYNTH_QUALITY_FEEDBACK=0`.
- O log da síntese mostra o fator aplicado.

## Critérios de aceite
1. Nenhuma métrica chama rede ou LLM; o cálculo de uma nota leva < 2 s sem `mmdc` (o `mmdc`, se presente, < 10 s por nota).
2. Score e métricas gravados no `.meta.json` sem apagar campos existentes (LRT-01/07).
3. `check-notes --min-score 70` lista exatamente as notas abaixo de 70 e sai com 1; com todas ≥ 70, sai com 0.
4. Sem `mmdc`, M1 vira `null` e o score é renormalizado; com `mmdc`, um diagrama inválido zera o M1 daquele bloco.
5. Nota truncada nunca passa de 40.
6. Termos do `keep_terms` nunca contam como inglês (M3) nem como inventados (F2).
7. O feedback ao router só atua com ≥ 5 amostras e respeita `SYNTH_QUALITY_FEEDBACK=0`.
8. Testes offline (mmdc mockado/marcado), ruff e pytest verdes no CI.

## Casos de teste (fixtures a partir de `lrt-compare/out`, aula 05-lesson-5)
Fixtures **recortadas** (trechos mínimos, sem a transcrição inteira de conteúdo de terceiros), em `tests/fixtures/quality/`:
| Caso | Fonte real | Esperado |
|---|---|---|
| T1 mermaid quebrado | bloco mermaid de `qwen__qwen3.7-flash.md` (rótulo `-->|Não (Resposta Direta)|`, `<br/>`) | M1 = 0 com mmdc; erro listado em `mermaid_errors` |
| T2 termo inventado | linha "Lab 05.3 - RAG Hybrid" da nota qwen + trecho da transcrição sem "hybrid" | `"RAG Hybrid"` em `invented_terms`; F2 < 1 |
| T3 truncada | `anthropic__claude-haiku-5.5.md` (termina em `.with_listeners(on_`) + meta `finish=length` | M2 = 0, `truncated: true`, score ≤ 40 |
| T4 nota boa | `z-ai__glm-5.3-flash.md` (6 seções, mermaid válido 3/3) | M2 = 1, M4 = 1, score ≥ 70 |
| T5 keep_terms | nota pt-BR com `LangGraph`, `checkpointer` repetidos | M3 não cai; F2 não lista esses termos |
| T6 rótulos de frame | `[Frame 03 — 12:40]` válido; `[Frame 3]` e `[Frame 99 — 01:00]` (frame inexistente) | M4 conta 2 erros |
| T7 código reconstruído | bloco com `<!-- reconstruído -->` e identificadores ausentes da fonte | F3 ignora o bloco |
| T8 sem mmdc | T1 com `mmdc` ausente | M1 = null, score renormalizado, aviso no log |
| T9 check-notes | 3 notas (T3, T4, T1) | `--min-score 70` lista T3 e T1, sai 1 |
| T10 feedback | 5 scores 40 para modelo X e 5 de 90 para Y | fator X = 0,5, Y = 1,125; com 4 amostras, fator 1 |

## Arquivos
`quality.py` (novo: métricas e score) · `cli.py` (`check-notes --min-score`) · `synthesizer.py`/`pipeline.py` (calcular ao final) · `model_router.py` (fator de qualidade) · `language.py` (exclusão de `keep_terms`) · `tests/test_quality.py` + fixtures.

## Fora do escopo
Camada 3 (B-16), OCR de frames (só consome se existir), regeneração automática das notas reprovadas.
