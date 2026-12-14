# Propagação do knowledge-extractor para os repos derivados

O extractor vive só no template (`tools/knowledge-extractor`) e é publicado por **tag** `vX.Y.Z`. Cada repo derivado instala uma versão fixa como dependência git, e uma atualização vira só a troca da tag.

## 1. Consumir (repo derivado)

### 1.1 Layout e modelo adotado
Nos repos criados por *"Use this template"* **não existe `pyproject.toml` na raiz**: o projeto Python e o `.venv` ficam em `tools/knowledge-extractor/`. Por isso a migração **não** usa `uv add` na raiz (não há projeto) nem dentro de `tools/knowledge-extractor/` enquanto o projeto ainda se chama `knowledge-extractor` (o uv recusa: o projeto passaria a depender de si mesmo).

O modelo é: **`tools/knowledge-extractor/` continua sendo a pasta do ambiente (com o `.venv`), mas deixa de ter código.** Ela vira um projeto consumidor chamado `knowledge-extractor-runner`, cujo único trabalho é depender do pacote do template numa tag:

```text
tools/knowledge-extractor/
├── .python-version     # 3.14
├── pyproject.toml      # name = "knowledge-extractor-runner" + dependência git @ tag
├── uv.lock
└── .venv/              # ignorado pelo git; precisa ficar DENTRO do repo (ver 1.3)
```

Nada muda no dia a dia: o comando continua `uv run --project tools/knowledge-extractor knowledge-extractor …` a partir da raiz (e o `tools/run-pipeline.ps1` também). `.env`, `course.yaml`, `modules/` e `logs/` seguem na raiz do repo. Só o código passa a vir da tag do template.

### 1.2 Migração inicial (uma vez por repo derivado, PowerShell)
**Pré-requisitos:** `git`, `uv` e `gh` instalados; `gh auth login` com acesso de leitura ao template (privado); árvore Git limpa (`git status` sem pendências).

> **Python 3.14 obrigatório a partir da v1.1.0.** O pacote declara `requires-python = ">=3.14"`. O `uv python pin 3.14` e o `uv init --python 3.14` abaixo já deixam o runner em 3.14.

**Antes de apagar a cópia local**, confirme que ela não tem melhorias que o template ainda não tem (a saída precisa estar vazia, ou só diferenças que você aceita perder; o histórico do Git guarda tudo de qualquer forma):

```powershell
# Na raiz do repo derivado. Ajuste $Tag para a versão que quer fixar
$Tag = "v1.2.0"
$Ref = Join-Path $env:TEMP "lrt-ref"
Remove-Item -Recurse -Force $Ref -ErrorAction SilentlyContinue   # sobra de uma tentativa anterior
git clone --depth 1 --branch $Tag https://github.com/LucianoTeixeiras/learning-repository-template $Ref
git diff --no-index --stat "$Ref\tools\knowledge-extractor\src" tools\knowledge-extractor\src
Remove-Item -Recurse -Force $Ref
```

Migração automatizada (recomendada, a partir da raiz do `learning-repository-template`):

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\migrate-derived.ps1 -RepoPath "<CAMINHO_DO_DERIVADO>" -OpenPr
```

*(Detecta automaticamente a última tag do template, remove `src/`/`tests/`/`propagate.yml`, aplica `derived-ci.yml`, atualiza `.env.example`/`run-pipeline.ps1`, executa `uv lock`/`uv sync` e abre a PR sem merge. Use `-DryRun` para simular.)*

Acompanhamento de evolução dos derivados: veja [`docs/catalogo-derivados.md`](catalogo-derivados.md) e atualize o placar após novas migrações com:

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\update-catalogo-derivados.ps1
```

Migração manual passo a passo:

```powershell
# 0) Na raiz do repo derivado, a partir da main atualizada
git switch main; git pull
git switch -c chore/knowledge-extractor-como-pacote
$Tag = "v1.2.0"   # a mesma versão usada na checagem acima (defina de novo se abrir outro terminal)

# 1) Entre na pasta do ambiente e remova a cópia do código
cd tools\knowledge-extractor
git rm -r -q --ignore-unmatch src tests CHANGELOG.md README.md pyproject.toml uv.lock
Remove-Item -Recurse -Force src, tests, .venv -ErrorAction SilentlyContinue   # sobras não versionadas (__pycache__, .venv antigo)

# 2) Python 3.14 + projeto consumidor + dependência na tag do template
uv python install 3.14
uv python pin 3.14
uv init --bare --name knowledge-extractor-runner --python 3.14
uv add "knowledge-extractor @ git+https://github.com/LucianoTeixeiras/learning-repository-template@${Tag}#subdirectory=tools/knowledge-extractor"

# 3) Volte à raiz e teste
cd ..\..
uv run --project tools\knowledge-extractor knowledge-extractor --help
uv run --project tools\knowledge-extractor python -c "import knowledge_extractor as k; print(k.__version__)"

# 4) Substitua o CI herdado do template e remova o workflow exclusivo do template
# O ci.yml original exige src/, tests/, grupo dev e acesso ao template privado;
# propagate.yml pertence apenas ao repositório template.
$Ref = Join-Path $env:TEMP "lrt-ref"
Remove-Item -Recurse -Force $Ref -ErrorAction SilentlyContinue
git clone --depth 1 --branch main https://github.com/LucianoTeixeiras/learning-repository-template $Ref
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item "$Ref\docs\templates\derived-ci.yml" .github\workflows\ci.yml -Force
Remove-Item -Recurse -Force $Ref
git rm -f .github/workflows/propagate.yml

# 5) Commit e PR
git add tools\knowledge-extractor .github\workflows\ci.yml
git status
git commit -m "chore(tools): knowledge-extractor passa a vir do template ($Tag)"
git push -u origin HEAD
gh pr create --fill
```

> **Sobre o CI do derivado ([`docs/templates/derived-ci.yml`](templates/derived-ci.yml)):** o workflow de consumidor roda apenas `gitleaks` e validação leve do acervo (`course.yaml`, UTF-8 das notas Markdown e ausência de arquivos proibidos versionados como `.env`, mídias e `frames/`), sem exigir `tools/knowledge-extractor/src/`, `tests/`, grupo `dev` nem clonar o template privado. Caso `propagate.yml` já tenha sido removido antes, use `git rm -f --ignore-unmatch .github/workflows/propagate.yml`.

O `uv add` grava no `pyproject.toml` (formato do uv, é o que o `propagate.yml` reconhece):

```toml
dependencies = ["knowledge-extractor"]

[tool.uv.sources]
knowledge-extractor = { git = "https://github.com/LucianoTeixeiras/learning-repository-template", subdirectory = "tools/knowledge-extractor", rev = "v1.2.0" }
```

**Desfazer** (antes do merge): `git switch main; git branch -D chore/knowledge-extractor-como-pacote`.

### 1.3 Pontos de atenção
- **Rode sempre da raiz do repo** com `--project tools\knowledge-extractor`: assim os caminhos relativos (`modules\<slug>`) e o `course.yaml` (que define o `KE_HOME`) continuam valendo.
- **O `.env` é encontrado porque o `.venv` fica dentro do repo** (`tools/knowledge-extractor/.venv`): o `python-dotenv` sobe a partir do pacote instalado até achar o `.env` na raiz. Não mova o `.venv` para fora do repo (ex.: `UV_PROJECT_ENVIRONMENT`) sem definir as variáveis por outro meio.
- **Não rode `uv add` dentro de `tools/knowledge-extractor/` antes de trocar o nome do projeto** (erro de auto-dependência), nem na raiz (sem `pyproject.toml`).
- **Sem testes/lint do extractor no derivado:** `pytest` e `ruff` do pacote rodam no CI do template. O runner só instala e executa.
- O repo do template é privado: localmente basta o `gh auth login` (ou credencial git) com acesso a ele; no CI do derivado use um token com leitura no template.
- **Atualizar depois:** normalmente chega sozinho em um PR de bump (seção 3). Manualmente: `cd tools\knowledge-extractor` e repita o `uv add` do passo 2 com a nova `$Tag` (substitui a `rev`), ou edite a `rev` e rode `uv lock --upgrade-package knowledge-extractor`.
- Se algum derivado tiver `pyproject.toml` na raiz (fora do layout do template), faça o `uv add` do passo 2 na raiz, sem renomear nada.

## 2. Publicar uma versão (template)
1. Atualize `version` no `pyproject.toml`, `__version__` e o `CHANGELOG.md` (o teste `test_version.py` garante que batem).
2. Merge no `main` com o CI verde.
3. Crie a tag: `git tag vX.Y.Z && git push origin vX.Y.Z` (ex.: `v1.2.0`).

## 3. Bump automático (workflow `propagate.yml`)
Ao publicar a tag `v*` (ou manualmente por *workflow_dispatch*), o workflow percorre `.github/derived-repos.txt` e, em cada repo que já declara a dependência (em qualquer `pyproject.toml`, tipicamente `tools/knowledge-extractor/pyproject.toml`), troca a tag antiga pela nova (`rev = "vANTIGA"` ou `tag = "vANTIGA"` em `[tool.uv.sources]`, ou `@vANTIGA` no texto da dependência), roda `uv lock --upgrade-package knowledge-extractor` na pasta desse `pyproject.toml` e abre o PR `chore(deps): knowledge-extractor vX.Y.Z` na branch `chore/knowledge-extractor-vX.Y.Z`.
- **Sem auto-merge**: o merge é manual, depois do CI do derivado. Auto-merge só depois de algumas versões estáveis (B-15).
- Repos que ainda têm a cópia em `tools/` (sem a dependência git no `pyproject.toml`) são pulados com aviso (migração inicial é manual, seção 1.2).
- O `uv lock` do workflow precisa ler o template (privado): o workflow usa o `github.token` do próprio job só para isso (o PAT cobre apenas os derivados).
- Para incluir/remover um repo, edite `.github/derived-repos.txt`.

## 4. Secret `DERIVED_REPOS_TOKEN` (configurar à mão — não está no repo)
1. GitHub → Settings → Developer settings → **Fine-grained personal access tokens** → *Generate new token*.
2. Resource owner: `LucianoTeixeiras`; **Only select repositories**: exatamente os repos de `.github/derived-repos.txt`.
3. Permissões de repositório: **Contents: Read and write**, **Pull requests: Read and write** (Metadata: read é automático). Nada mais.
4. Validade curta (ex.: 90 dias) e lembrete de renovação.
5. No template: Settings → Secrets and variables → Actions → *New repository secret* → `DERIVED_REPOS_TOKEN`.

Sem o secret, o workflow falha cedo com a mensagem "Secret DERIVED_REPOS_TOKEN ausente".

## Observação
Estado do extractor (`logs/pipeline-metrics.csv` e `.cache/model_health.json`) **nunca** fica dentro do pacote instalado. Por padrão vai para a raiz do repo do curso: a pasta mais próxima que contém `course.yaml`, subindo a partir do diretório atual (sem `course.yaml`, o próprio diretório atual). Para outro lugar, defina `KE_HOME` no `.env` (ex.: `KE_HOME=~/.local/state/ke-curso-x`). `METRICS_LOG` e `SYNTH_HEALTH_FILE` continuam valendo para apontar cada arquivo individualmente. `logs/` e `.cache/` já estão no `.gitignore` do template.

---

## 5. Propagação sob demanda de ferramentas do template (ex.: `youtube-downloader`)

O workflow `propagate.yml` cobre apenas bumps de versão do pacote Python `knowledge-extractor` nos repos listados em [`.github/derived-repos.txt`](../.github/derived-repos.txt). Ferramentas utilitárias de template (como `tools/youtube-downloader/`), `.gitattributes` e blocos extras de `.gitignore` entram automaticamente em **novos** repos criados via *"Use this template"*, e são levados **sob demanda** para repos derivados já existentes.

### 5.1 Atualizar um repositório derivado existente (checkout seletivo)

Como repos criados por *"Use this template"* possuem histórico Git independente do template, evite `git merge` e puxe apenas os arquivos desejados:

```bash
# Dentro do repositório derivado (a partir da main atualizada)
git switch -c feat/youtube-downloader-wsl2
git remote add template https://github.com/LucianoTeixeiras/learning-repository-template.git   # apenas na 1ª vez
git fetch template main

# Traz a ferramenta e a proteção LF de scripts shell (essencial para WSL2)
git checkout template/main -- tools/youtube-downloader .gitattributes
```

Adicione também o bloco abaixo ao `.gitignore` do repositório derivado (caso ainda não exista):

```gitignore
# YouTube Downloader (yt-dlp) — credenciais, estado e mídias baixadas
cookies.txt
*.cookies.txt
baixados*.txt
*.part
*.ytdl
tools/youtube-downloader/download/
```

Depois valide e abra a PR no repositório derivado. Lembrete: o `tools/youtube-downloader/` requer execução no **WSL2** e não depende de `.env` nem de API keys de LLM (ver [`tools/youtube-downloader/README.md`](../tools/youtube-downloader/README.md)).

### 5.2 Fluxo rápido concentrado via `gh` (GitHub CLI)

Para executar todo o processo sob demanda em um repositório de [`.github/derived-repos.txt`](../.github/derived-repos.txt) (clonar, puxar `tools/youtube-downloader` + `.gitattributes`, atualizar `.gitignore` de forma idempotente, abrir PR e acompanhar o CI):

```bash
OWNER="LucianoTeixeiras"
REPO="mba-fullcycle-ai-engineer"          # ajuste conforme .github/derived-repos.txt
BRANCH="feat/youtube-downloader-wsl2"

gh repo clone "${OWNER}/${REPO}" "/tmp/${REPO}"
cd "/tmp/${REPO}"

git switch -c "$BRANCH"
git remote add template "https://github.com/${OWNER}/learning-repository-template.git"
git fetch template main
git checkout template/main -- tools/youtube-downloader .gitattributes

# Adiciona as regras ao .gitignore apenas se ainda não existirem
grep -q "tools/youtube-downloader/download/" .gitignore || cat <<'EOF' >> .gitignore

# YouTube Downloader (yt-dlp) — credenciais, estado e mídias baixadas
cookies.txt
*.cookies.txt
baixados*.txt
*.part
*.ytdl
tools/youtube-downloader/download/
EOF

git add .gitattributes .gitignore tools/youtube-downloader/
git update-index --chmod=+x tools/youtube-downloader/baixar-playlist.sh
git commit -m "feat(tools): adicionar youtube-downloader com yt-dlp e blindagem WSL2"
git push -u origin "$BRANCH"

gh pr create \
  --title "feat(tools): adicionar youtube-downloader (yt-dlp) com blindagem WSL2" \
  --body "Propaga tools/youtube-downloader/, .gitattributes (LF para *.sh) e regras de .gitignore a partir do learning-repository-template. Requer WSL2; sem dependência de .env ou API keys de LLM."

# (Opcional) acompanhar o CI da PR aberta
gh pr checks --watch
```

### 5.3 Uso centralizado (sem replicar nos derivados)

Se preferir manter uma única cópia do downloader no template, execute-o no **WSL2** apontando `DOWNLOAD_DIR` diretamente para a pasta `raw/` do módulo no curso derivado:

```bash
DOWNLOAD_DIR="/mnt/d/caminho/para/<repo-derivado>/modules/<slug-do-modulo>/materiais/raw" \
  ./tools/youtube-downloader/baixar-playlist.sh "<URL>"
```
