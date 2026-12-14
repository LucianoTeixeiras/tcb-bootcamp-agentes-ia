# Changelog — knowledge-extractor

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e [SemVer](https://semver.org/lang/pt-BR/).
A versão do pacote (`pyproject.toml` e `__version__`) acompanha a tag `vX.Y.Z` do template.

## [Não publicado]

## [1.3.0] — 2026-12-12

### Adicionado
- **Catálogo estratégico explícito (`models.yaml` + `model_catalog.py` — `ADR-001` / `SPEC-LRT-10` / `LRT-61`):** centraliza provedores (`gemini`, `omniroute`, `ninerouter`, `freellm`, `openrouter`, `ollama`), papéis FinOps e cadeias por tarefa (`synthesis_vision`, `synthesis_text`, `figure_curation`, `transcription`), com suporte a override opcional `<KE_HOME>/models.yaml` e zero IDs literais de LLMs em `.py`.
- **Travas seguras por padrão (`LRT-57`):** `strategy: priority`, `privacy: strict` (bloqueia rotas `allow_training` e envia `data_collection: deny`) e `allow_paid: false` (`SYNTH_MAX_COST_USD=0.00`).
- **Resolvedor Multi-Gateway (`LRT-52` + `LRT-59`):** driver `call_openai_compatible` limpo para `omniroute`, `ninerouter` e `freellm` (sem campos proprietários do OpenRouter); remoção do código morto `synthesize_with_deepseek` e unificação de `figures.py` e `whisper_config.py`.
- **Pool Gemini no `.env`, `AQ.*`/`AIza*`, circuit breaker `401` e pré-flight (`LRT-55` + `LRT-60`):** `GEMINI_API_KEYS` (e fallback `GEMINI_API_KEY`) com rotação *round-robin* por `slot-N` anônimo, fallback único `vertexai=False -> True` para `AQ.*` em `401`, desativação imediata do slot/provedor em `401` e banner **Plano Efetivo de Modelos** com *healthcheck* de `1.5s` nos gateways locais.
- **Carregamento determinístico de `<KE_HOME>/.env` (`LRT-63`):** `load_repo_dotenv()` na entrada da CLI e `pyyaml>=6.0` declarado explicitamente.
- **Documentação para derivados (`LRT-64`):** `docs/templates/derived-ci.yml` e atualização da seção `1.2` de `docs/PROPAGACAO.md`.

### Alterado
- `.env.example` consolidado sem duplicatas (`LRT-53`); `tools/run-pipeline.ps1` deixa de forçar `-m base` (`LRT-58`).

### Corrigido
- `orderer` (SPEC-LRT-11 / LRT-65): empates de duração sem desempate pela transcrição vão para `unmatched` com motivo `empate de duração: <prefixos>` (em vez de atribuir por `mtime`); Camada 1 pula prefixos já ocupados (`claimed`) sem gerar sufixo `-2`; `--apply` valida atomicamente todos os destinos do grupo (mídia, transcrições, `.meta.json` e nota) e pula o grupo inteiro com registro no De-Para se qualquer destino já existir.

## [1.2.0] — 2026-12-11

### Adicionado
- `office_parser`: extração nativa (só stdlib) de `.vtt` (transcrição diarizada), `.docx` (parágrafos e tabelas) e `.xlsx` (abas, fórmulas e amostra) para `materiais/transcricoes/*.txt`, integrada à Etapa 2 do `pipeline` e ao `process-module`. Arquivos corrompidos viram aviso (não derrubam o lote), `~$*` é ignorado e nomes iguais ao de uma mídia não sobrescrevem a transcrição. Portado da cópia local do repo derivado `m-leao-requisitos-videos-de-apoio` (#43). Revisão do PR: zip com CRC inválido, criptografado ou compressão não suportada também vira aviso; dois documentos com o mesmo nome-base não se sobrescrevem; o catálogo ignora `~$*`.
- `sync-catalog`: a coluna "Insumos" lista os tipos reais dos brutos (Vídeo, Áudio, PDF, VTT, DOCX, XLSX) em vez de "Vídeo/PDF" fixo.

### Documentação
- `docs/PROPAGACAO.md`: migração dos derivados reescrita para o layout real (sem `pyproject.toml` na raiz; projeto e `.venv` em `tools/knowledge-extractor/`, que vira o projeto consumidor `knowledge-extractor-runner`).
- `propagate.yml`: reconhece a dependência gravada pelo `uv add` (`rev`/`tag` em `[tool.uv.sources]`, antes só `@vX`) e dá ao `uv lock` acesso de leitura ao template privado.

## [1.1.0] — 2026-12-11
Primeira versão publicada com tag (`v1.1.0`); a 1.0.0 nunca recebeu tag.

### Adicionado
- Fatiador de vídeos, captura de código, issues-as-a-prompt e vínculo com Jira v1.3 (#21).
- `order-files` por catálogo, integrado à Etapa 1 e ao menu (#28).
- Revisão determinística nível 1: kebab-case sem `_`, `aula_NN` e enriquecimento pelo catálogo (#30).
- Roteador: `dots-3-note-preview:free` como reserva gratuita, peso 5 (#20).

### Alterado
- Python 3.14 nos projetos e no CI (#37).
- `logs/` e `.cache/` (métricas e `model_health.json`) saem do pacote e vão para `KE_HOME`: por padrão a pasta com `course.yaml` mais próxima subindo do cwd, senão o cwd.

### Corrigido
- `orderer` sugere nomes via metadados (ffprobe/PDF), duração da ementa e transcrição (#36).
- Valida presença de `ffmpeg` e `ffprobe` no PATH antes da transcrição (#24).
- Erros de programação (NameError, KeyError, TypeError…) na síntese não viram mais nota scaffold silenciosa: são logados e propagam. O aviso "Configure a GEMINI_API_KEY" só aparece quando a chave está ausente.

## [1.0.0] — sem tag
Primeira versão empacotada como dependência git (`uv add 'knowledge-extractor @ git+…@v1.0.0#subdirectory=tools/knowledge-extractor'`).

### Adicionado
- LRT-01: detecção real do idioma por chunk, `.meta.json` e nota sempre em pt-BR, com `keep_terms`.
- LRT-02: tema Mermaid claro de alto contraste.
- LRT-04: configuração única do Whisper (CLI > .env > padrão) com auto GPU/CPU.
- LRT-06: PDF → nota pt-BR (páginas, figuras, partes, aviso de PDF escaneado).
- LRT-07: rodízio ponderado Gemini + OpenRouter com circuit breaker; `glm-5.3-flash` como 2ª linha paga (`data_collection: deny`) e teto `SYNTH_MAX_COST_USD`.
- CI: pytest + ruff + gitleaks no GitHub Actions; workflow de propagação de versão.

### Corrigido
- Checagem de "nota já existe" usa o mesmo nome da gravação.
- `Panel` não importado no `cli.py` (NameError ao final do ciclo global).
