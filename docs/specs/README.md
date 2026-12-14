# Specs do learning-repository-template (LRT)

Specs "zero-guesswork" para execução no Cursor (Composer). Cada spec diz **quais arquivos mudar, as assinaturas, as variáveis de ambiente, os testes a escrever, os critérios de aceite e o que NÃO fazer**. Se algo não estiver escrito aqui, **pare e pergunte**; não improvise.

## Achado que mudou o escopo (29/10/2026)

Os PRs #1 e #2 do `academy-langchain` **já foram portados** para este template pelos PRs #7 (`57215b4`) e #8 (`e01e512`). O diretório `tools/` dos dois repos é idêntico byte a byte. Por isso a LRT-01 e a LRT-02 **não copiam código**: elas corrigem os defeitos que vieram junto no port e completam o objetivo (qualquer idioma → pt-BR, diagramas legíveis em fundo claro).

## Ordem e dependências

| Ordem | Spec | Depende de | Esforço | Toca código? |
|---|---|---|---|---|
| 1 | [SPEC-LRT-04](SPEC-LRT-04-alinhar-docs-env.md) — alinhar docs e `.env.example` ao código | — | P | Só docstring/pyproject (sem lógica) |
| 2 | [SPEC-LRT-03](SPEC-LRT-03-repos-privados.md) — repos derivados privados por padrão | LRT-04 (mesmo README) | P | Script novo opcional |
| 3 | [SPEC-LRT-01](SPEC-LRT-01-idioma-e-traducao.md) — idioma do áudio e tradução técnica pt-BR | LRT-04 (`WHISPER_LANGUAGE` documentada) | M | Sim |
| 4 | [SPEC-LRT-02](SPEC-LRT-02-mermaid-fundo-claro.md) — mermaid fundo claro / alto contraste | — (paralelizável com 01) | P | Sim |
| 5 | [SPEC-LRT-05](SPEC-LRT-05-status-por-modulo.md) — comando `status` por módulo | LRT-01 (`.meta.json` opcional) | M | Sim |
| 6 | [SPEC-LRT-06](SPEC-LRT-06-pdf-para-nota.md) — síntese e tradução técnica de PDF para nota pt-BR | LRT-01, LRT-02 | M | Sim |
| 7 | [SPEC-LRT-07](SPEC-LRT-07-rodizio-modelos.md) — rodízio ponderado de modelos de síntese *(sucedida pela SPEC-LRT-10)* | LRT-06 | M | Sim |
| 8 | [SPEC-LRT-09](SPEC-LRT-09-metricas-qualidade-notas.md) — métricas de qualidade das notas (camadas 1–2, score 0–100) | LRT-01, LRT-07 | M | Sim |
| 9 | [SPEC-LRT-10](SPEC-LRT-10-catalogo-estrategico-modelos.md) — catálogo explícito `models.yaml`, Multi-Gateway e pool `.env` ([ADR-001](../adrs/ADR-001-catalogo-estrategico-e-roteamento-de-modelos.md)) | LRT-04, LRT-07 | G | Sim (Gates 2–6) |
| 10 | [SPEC-LRT-11](SPEC-LRT-11-orderer-empates-e-colisoes.md) — `file_orderer`: empates de duração, prefixos ocupados e colisão atômica | LRT-35 | P | Sim (Gate 8) |

Itens futuros: [BACKLOG.md](BACKLOG.md).

## Regras para o executor (todas as specs)

1. Uma spec por branch e por PR: `feat/lrt-0N-<slug>` a partir da `main` atualizada. **Não faça merge.**
2. Comandos de verificação, rodados em `tools/knowledge-extractor/`:
   ```bash
   uv sync
   uv run pytest -q
   ```
   Hoje passam 13 testes. Nenhuma spec pode reduzir esse número.
3. Testes **offline**: nada de rede, Whisper real, Ollama, Gemini ou `gh` real. Use `monkeypatch`, `tmp_path` e objetos falsos.
4. Nunca commitar `.env`, mídias, frames, transcrições de cursos reais nem chaves.
5. Não reformatar arquivos inteiros (o repo ainda não tem ruff configurado; ver BACKLOG). Diffs mínimos.
6. Commits com a identidade `Luciano Teixeira <luciano.teixeiras@gmail.com>`, Conventional Commits.
7. No PR, liste os comandos rodados, o resultado do pytest e qualquer desvio da spec.
8. Depois de mergear no template, **propagar para os repos derivados** (ex.: `academy-langchain`) copiando `tools/knowledge-extractor/` inteiro, até o BACKLOG B-01 (pacote único) eliminar essa cópia.
