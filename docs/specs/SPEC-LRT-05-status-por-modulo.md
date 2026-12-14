# SPEC-LRT-05 — Comando `status`: o que falta em cada módulo

**Status:** Proposta · **Branch:** `feat/lrt-05-status` · **Depende de:** LRT-01 (só para mostrar o idioma do `.meta.json`; sem ele, a coluna mostra `?`)

## Contexto

No `academy-langchain`, o módulo 05 estava transcrito e sem notas, e o 06 nem estava transcrito, mas nada mostrava isso. O usuário só percebe abrindo pastas. O pipeline já sabe as regras (`pipeline.py` `run_step_2_extraction` e `run_step_3_synthesis`), mas não há um relatório só de leitura.

Achado relacionado: em `run_step_3_synthesis` (e em `synthesize_cmd` com diretório), o skip confere `aulas/{txt.stem}.md`, mas a nota é gravada com o nome de `process_file` (`midia-x` → `aula-midia-x.md`). Essa pré-checagem nunca acerta, e o skip real acontece dentro de `process_file`. A spec centraliza a regra de nome.

## Interface

```
knowledge-extractor status [MODULE_DIR] [--json] [--strict]
```
- Sem `MODULE_DIR`: todos os módulos de `discover_modules()` (na ordem do `course.yaml`).
- `--json`: imprime JSON (schema abaixo) em stdout, sem cores.
- `--strict`: sai com **1** se houver qualquer pendência; senão, com 0. Sem `--strict`, sai sempre com 0.
- **Só leitura**: não cria pastas, não roda ffmpeg/Whisper/LLM e não grava métricas.

## Mudanças por arquivo

### 1. `src/knowledge_extractor/synthesizer.py`
Extraia de `process_file` (linhas 524-533) uma função de módulo, **sem mudar o comportamento**:
```python
def note_filename_for(stem: str) -> str:
    """Nome da nota em aulas/ para uma transcrição <stem>.txt (mesma regra de process_file)."""
```
`process_file` passa a chamá-la. Em `pipeline.py` `run_step_3_synthesis` e em `cli.py` `synthesize_cmd` (ramo diretório), troque `aulas_dir / f"{txt.stem}.md"` por `aulas_dir / note_filename_for(txt.stem)`.

### 2. `src/knowledge_extractor/status.py` (novo)
```python
MEDIA_EXTENSIONS = {".mp4", ".mkv", ".mov", ".avi", ".webm", ".wav", ".mp3", ".m4a"}  # igual a pipeline.py

@dataclass
class ItemStatus:
    stem: str
    kind: Literal["midia", "pdf", "transcricao"]   # "transcricao" = .txt sem arquivo bruto (raw é gitignored)
    has_raw: bool
    has_txt: bool
    has_srt: bool
    has_pdf_md: bool
    note: str | None          # nome do arquivo em aulas/ se existir
    note_is_scaffold: bool
    language: str | None      # do <stem>.meta.json, se existir
    pending: list[str]        # subconjunto ordenado de ["transcrever", "extrair_pdf", "sintetizar", "sintetizar_pdf_nao_suportado"]

@dataclass
class ModuleStatus:
    name: str
    path: Path
    items: list[ItemStatus]
    orphan_notes: list[str]   # .md em aulas/ sem transcrição correspondente (exceto README.md e .gitkeep)
    @property
    def pending_count(self) -> int: ...

def module_status(module_dir: Path) -> ModuleStatus: ...
def to_json(statuses: list[ModuleStatus]) -> str: ...
```
Regras, com pastas `materiais/raw`, `materiais/transcricoes` e `aulas`. Uma pasta ausente conta como vazia.
- Itens = união dos stems de mídia em `raw/`, dos `.pdf` em `raw/` e dos `.txt` em `transcricoes/`. Ignore os nomes que começam com `.`.
- Mídia sem `.txt` **ou** sem `.srt` → `transcrever`.
- PDF sem `transcricoes/<stem>.md` → `extrair_pdf`. PDF com `.md` → `sintetizar_pdf_nao_suportado`, informativo, até a B-07. **Não** conta em `--strict`.
- `.txt` existente e (`aulas/note_filename_for(stem)` inexistente **ou** `_is_scaffold_file` verdadeiro) → `sintetizar`.
- `language`: leia `transcricoes/<stem>.meta.json` → `["language"]`, com try/except. Se não houver, `None`.
- `orphan_notes`: arquivos `aulas/*.md` cujo nome não é `note_filename_for(s)` de nenhum stem `s` do módulo, excluindo `README.md`. Importante: notas `doc-*.md` geradas à mão aparecem aqui, e isso é esperado.

### 3. `src/knowledge_extractor/cli.py`
O novo comando `status` imprime, por módulo, uma `rich.table.Table` com as colunas Item | Tipo | Bruto | Transcrição | Nota | Idioma | Pendências. Use ✓ e — para presença. Depois da tabela, uma linha-resumo: `<módulo>: N itens, T transcritos, S com nota, P pendências`. No fim, um total geral. Se não houver módulos: `Nenhum módulo encontrado em modules/.` e rc 0.

JSON (`--json`), schema estável:
```json
{"modules": [{"name": "05-x", "pending_count": 3, "orphan_notes": [], "items": [{"stem": "...", "kind": "midia", "has_raw": true, "has_txt": true, "has_srt": true, "has_pdf_md": false, "note": null, "note_is_scaffold": false, "language": "en", "pending": ["sintetizar"]}]}], "total_pending": 3}
```

### 4. Documentação
Linha nova na tabela "Comandos Úteis" do README raiz e no README da ferramenta: `uv run --project tools/knowledge-extractor knowledge-extractor status [modules/<slug>] [--json] [--strict]`. Em `tools/run-pipeline.ps1`, **não** mude nada.

## Testes — `tests/test_status.py` (novo, offline, tudo com `tmp_path`)

Monte o fixture `repo` com `course.yaml` mínimo e `modules/05-a` e `modules/06-b`:
- `05-a/materiais/raw/` sem mídia (simulando o raw ignorado). `transcricoes/midia-l1.txt` + `.srt`. `aulas/` vazia.
- `06-b/materiais/raw/midia-l1.mp4` (arquivo vazio). Sem transcrições.
1. `05-a`: 1 item `kind="transcricao"`, `pending == ["sintetizar"]`.
2. `06-b`: 1 item `kind="midia"`, `pending == ["transcrever"]`.
3. Nota scaffold: crie `05-a/aulas/aula-midia-l1.md` contendo "🟡 Rascunho / Em Estruturação" → continua `sintetizar`. Com conteúdo normal → `pending == []`.
4. `note_filename_for("midia-l1") == "aula-midia-l1.md"`, `("01 intro") == "aula-01-intro.md"` e `("aula-02-x") == "aula-02-x.md"`.
5. PDF: `raw/apostila.pdf` sem `.md` → `extrair_pdf`. Com `transcricoes/apostila.md` → `sintetizar_pdf_nao_suportado`, e `--strict` com só isso retorna 0.
6. `.meta.json` com `{"language":"en"}` → `language == "en"`.
7. CLI: `CliRunner` com `monkeypatch.chdir(repo)`. `status --json` produz JSON válido com `total_pending == 2`, `status --strict` dá rc 1 e `status` dá rc 0.
8. Só leitura: compare `sorted(p for p in repo.rglob("*"))` antes e depois de `status`. Tem que ser igual.
9. Órfã: `aulas/doc-guia.md` aparece em `orphan_notes`.

## Critérios de aceite
- [ ] `uv run pytest -q` passa (≥ 13 + 9). Nenhum teste existente muda.
- [ ] No `academy-langchain`, depois de propagar: `status` mostra o módulo 05 com `sintetizar` e o 06 com `transcrever` (verificação manual do Luciano).
- [ ] `status` roda em menos de 2 s num repo com 30 notas. Ele não abre mídia.

## NÃO fazer
- Não chamar `get_media_duration`, ffmpeg nem `load_dotenv` com efeitos.
- Não "consertar" pendências (sem `--fix`).
- Não mudar a regra de nomes de `process_file`, só extraí-la.
