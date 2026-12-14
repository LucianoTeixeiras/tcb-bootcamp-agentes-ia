# SPEC-LRT-04 — Alinhar README, `.env.example` e metadados ao código

**Status:** Proposta · **Branch:** `fix/lrt-04-docs-env` · **Depende de:** nada (é a 1ª spec)

## Divergências encontradas (`main` `e01e512`)

| # | Documentação diz | Código faz | Decisão |
|---|---|---|---|
| A1 | README raiz, Passo 2 (linha 89): `WHISPER_MODEL="base"` | nenhum código lê `WHISPER_MODEL` | Renomear no README para `WHISPER_MODEL_SIZE` |
| A2 | `.env.example` e README da ferramenta (linha 182): `WHISPER_MODEL_SIZE`, `WHISPER_DEVICE`, `WHISPER_COMPUTE_TYPE` | **nenhum dos três é lido**. As opções `--model-size`/`-m` têm `default="base"` fixo em `cli.py` (transcribe, process-module, pipeline) e `device="auto"` | Fazer o código ler as variáveis (mudança mínima, abaixo) |
| A3 | `WHISPER_LANGUAGE` não aparece em lugar nenhum da documentação | lida em `audio_transcriber.py:129` | Documentar (a semântica final vem na LRT-01) |
| A4 | `.env.example:63` `OLLAMA_TIMEOUT_SECONDS=1800`; README da ferramenta: "1800 (recomendado)" | default `300` em `synthesizer.py:194` | Mudar o default do código para `1800`, porque a doc justifica 6 a 30 min por aula em CPU |
| A5 | README raiz linhas 30, 45 e 48: `docs/logs/` e `docs/adrs/` na anatomia | `docs/` só tem `ementa-disciplinas.md`. `docs/logs/` é criado em runtime pelo `file_normalizer.py:26-27`. `docs/adrs/` não existe | Criar `docs/adrs/README.md` e `docs/logs/.gitkeep` |
| A6 | `.env.example:2` "MBA Full Cycle"; `:28` "seu hardware (32 GB RAM)"; `:36` "JÁ DISPONÍVEL NO SEU SISTEMA" | resto do projeto de origem | Neutralizar |
| A7 | `pipeline.py:1` "...para o MBA Full Cycle"; `__init__.py:1` "...do MBA UNIPDS" | docstrings | Neutralizar |
| A8 | `pyproject.toml:4` `description = "Add your description here"` | — | Descrever |
| A9 | `.env` é carregado só por `load_dotenv()` em `synthesizer.py:31`, no import | `WHISPER_*` só funciona se o `synthesizer` já tiver sido importado | Carregar no `cli.py` (abaixo) |

## Mudanças por arquivo

### 1. `.env.example` (raiz)
- Linha 2: `# Knowledge Extractor — Configuração (learning-repository-template)`.
- Linha 28: "compatíveis com máquinas de 16–32 GB de RAM (ajuste ao seu hardware):".
- Linha 36: remova ` [JÁ DISPONÍVEL NO SEU SISTEMA]`.
- Na seção 4, depois de `WHISPER_COMPUTE_TYPE`, adicione:
  ```
  # Idioma do áudio: vazio ou "auto" = detectar; ou ISO 639-1 (pt, en, es...). Sobrescreve course.yaml.
  WHISPER_LANGUAGE=
  ```
- Não mude nenhum outro valor.

### 2. `README.md` (raiz)
- Passo 2: troque `WHISPER_MODEL="base"` por `WHISPER_MODEL_SIZE="base"` e adicione a linha `WHISPER_LANGUAGE=""   # vazio/auto = detecta; ou pt, en, es...`.
- Linha 30: troque "`pipeline-metrics.csv`" por "`tools/knowledge-extractor/logs/pipeline-metrics.csv`".
- Anatomia (linhas 45 e 48): mantenha `docs/logs/` com o comentário "(criado pela Etapa 1)" e `docs/adrs/` com "(decisões do repositório do curso)".

### 3. `tools/knowledge-extractor/README.md`
- Na tabela de variáveis (linhas 175-183): `OLLAMA_TIMEOUT_SECONDS` com default `1800`, nova linha `WHISPER_LANGUAGE` com default "vazio (auto)" e a nota "lidas como default das opções `-m/--model-size` e do device".

### 4. Código (mudança mínima, sem lógica nova)
- `synthesizer.py:194`: `os.getenv("OLLAMA_TIMEOUT_SECONDS", "1800")`.
- `cli.py`: no topo, depois dos imports, `from dotenv import load_dotenv` e `load_dotenv()`. O `python-dotenv` já é dependência, porque o `synthesizer` o usa.
- `cli.py`: nas 3 opções `--model-size` (transcribe, process-module, pipeline), troque `default="base"` por `default=lambda: os.getenv("WHISPER_MODEL_SIZE", "base")` e adicione `show_default="base (ou WHISPER_MODEL_SIZE)"`. O click aceita callable como default.
- `cli.py` `transcribe_cmd`: a opção `--device` passa a ter `default=lambda: os.getenv("WHISPER_DEVICE", "auto")`.
- `audio_transcriber.py` `Transcriber.__init__`: `compute_type: str = "default"` continua. Dentro, se `compute_type == "default"`, use `os.getenv("WHISPER_COMPUTE_TYPE")` se ela existir, antes da regra float16/int8.
- `pipeline.py:1`: `"""Orquestrador do pipeline fim a fim do knowledge-extractor."""`.
- `__init__.py:1`: `"""Knowledge Extractor — transforma mídias (MP4/PDF) em notas técnicas em pt-BR."""`.
- `pyproject.toml:4`: `description = "Pipeline local-first que transforma vídeos e PDFs em notas técnicas pt-BR com diagramas Mermaid."`

### 5. Arquivos novos
- `docs/adrs/README.md`: título "ADRs do repositório", uma linha de propósito e o modelo mínimo (Contexto, Decisão, Consequências, Status). Sem ADRs reais.
- `docs/logs/.gitkeep` vazio.

## Testes — `tests/test_env_alignment.py` (novo, offline)

1. Todo nome `os.getenv("X"` em `src/` (regex `getenv\(\s*"([A-Z_]+)"`) aparece em `.env.example` como `X=`, com exceção de `METRICS_LOG`, que só precisa aparecer comentado.
2. Toda variável `^[A-Z_]+=` do `.env.example` é lida em `src/` (regex `getenv\(\s*"X"`).
3. `grep` sem acento: não existem "MBA Full Cycle", "UNIPDS", "SEU SISTEMA" nem "Add your description" em `.env.example`, `src/**/*.py` e `pyproject.toml`.
4. `LectureSynthesizer` sem env: monkeypatch delenv `OLLAMA_TIMEOUT_SECONDS` e passe `provider="ollama"`. Se o construtor exigir rede, teste só a leitura isolando a linha. `ollama_timeout == 1800`.
5. `CliRunner().invoke(cli, ["transcribe", "--help"])` contém `WHISPER_MODEL_SIZE`.

Para achar `.env.example` nos testes: `Path(__file__).resolve().parents[3] / ".env.example"`.

## Critérios de aceite
- [ ] `uv run pytest -q` passa (≥ 13 + 5).
- [ ] `git grep -n "WHISPER_MODEL\b"` não aponta mais para `WHISPER_MODEL=` sem `_SIZE`.
- [ ] `git grep -n "MBA Full Cycle"` vazio.

## NÃO fazer
- Não mudar `course.yaml` (o "MBA" em `degree_level` é exemplo legítimo de nível de curso).
- Não mexer em `GEMINI_MODEL` nem nos modelos de fallback hardcoded (BACKLOG B-08).
- Não reestruturar o README. Só as linhas citadas.

---

## rev.2 — Configuração do Whisper (implementada em `feat/lrt-04-whisper-config`)

- Módulo único `whisper_config.resolve_whisper_config()`, que lê `WHISPER_MODEL_SIZE`, `WHISPER_DEVICE`, `WHISPER_COMPUTE_TYPE` e `WHISPER_LANGUAGE`. Precedência: **CLI > .env > padrão**. O idioma segue a LRT-01.
- `device=auto`: usa cuda se `ctranslate2.get_cuda_device_count() > 0` (com fallback para `torch.cuda`); senão, cpu. Se `cuda` for pedido sem GPU, gera erro.
- `compute_type=auto`: float16 na GPU e int8 na CPU. `float16`, `bfloat16` e `int8_float16` em CPU caem para int8, com aviso.
- Modelo padrão: **large-v3 na GPU** e **small na CPU**. Na CPU, o large-v3 leva várias vezes a duração da aula, e o base erra termos técnicos. `medium` é aceito para quem quer mais fidelidade na CPU.
- Valores inválidos geram `WhisperConfigError`, que a CLI mostra como `UsageError` com a lista dos valores aceitos.
- O log mostra os valores efetivos e a origem de cada um (cli, .env ou padrão).
- `WHISPER_MODEL` vira `WHISPER_MODEL_SIZE`. O nome antigo continua aceito, com aviso de depreciação.
- O teste `test_env_example_matches_code` compara as variáveis `WHISPER_*` do `.env.example` com as que o código lê.
