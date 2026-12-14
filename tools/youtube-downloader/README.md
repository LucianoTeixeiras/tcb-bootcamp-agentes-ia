# 📥 YouTube Downloader (`yt-dlp`) — Manual de Uso

Ferramenta utilitária do `learning-repository-template` para baixar aulas, vídeos avulsos e playlists do YouTube via [yt-dlp](https://github.com/yt-dlp/yt-dlp), organizando automaticamente os arquivos para posterior processamento pelo [`knowledge-extractor`](../knowledge-extractor/README.md).

> ⚠️ **REQUISITO OBRIGATÓRIO — WSL2:**
> Todo o processo de download (setup do ambiente, dependências externas e execução do `baixar-playlist.sh`) **requer WSL2 (Windows Subsystem for Linux 2)**.
> Execuções no Windows nativo, PowerShell/CMD, Git Bash ou WSL1 **não são suportadas** e são **bloqueadas automaticamente** pelo script.
>
> 🔑 **Sem API keys de LLM e sem `.env`:**
> Esta ferramenta **não usa** `.env` nem chaves de LLM (`GEMINI_API_KEY`, `OPENROUTER_API_KEY`, `DEEPSEEK_API_KEY`) — essas chaves são exclusivas do `knowledge-extractor`. A única credencial opcional aqui é o `cookies.txt` (apenas para conteúdo restrito).
>
> ⚖️ **Aviso legal:** baixe apenas conteúdo que você tem direito de acessar (aulas públicas, cursos adquiridos ou conteúdo próprio). Respeite os Termos de Serviço do YouTube e os direitos autorais dos criadores.

---

## Sumário

1. [Pré-requisitos no WSL2](#1-pré-requisitos-no-wsl2)
2. [Instalação e atualização do ambiente Python (`uv`)](#2-instalação-e-atualização-do-ambiente-python-uv)
3. [Script wrapper: `baixar-playlist.sh`](#3-script-wrapper-baixar-playlistsh)
4. [Integração com o pipeline do template (`knowledge-extractor`)](#4-integração-com-o-pipeline-do-template-knowledge-extractor)
5. [Vídeos restritos / com login (`cookies.txt` no WSL2)](#5-vídeos-restritos--com-login-cookiestxt-no-wsl2)
6. [Uso direto do `yt-dlp` (casos avançados)](#6-uso-direto-do-yt-dlp-casos-avançados)
7. [Solução de problemas](#7-solução-de-problemas)
8. [Referências](#8-referências)

---

## 1. Pré-requisitos no WSL2

### 1.1 Confirmar que sua distribuição está em WSL2

No PowerShell do Windows, verifique a coluna `VERSION`:

```powershell
wsl -l -v
```

A distribuição utilizada (ex.: `Ubuntu`) deve exibir **`VERSION 2`**. Caso esteja em versão 1, converta antes de prosseguir:

```powershell
wsl --set-version Ubuntu 2
```

Em seguida, abra o terminal do WSL2 e navegue até a raiz do repositório (exemplo para o drive `D:`):

```bash
cd /mnt/d/caminho/para/seu-repositorio
```

### 1.2 `uv` (gerenciador Python no WSL2)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 1.3 `ffmpeg` e `ffprobe` (obrigatórios para mesclar vídeo + áudio)

Sem o `ffmpeg`, o `yt-dlp` baixa vídeo e áudio em arquivos separados e exibe:
`WARNING: You have requested merging of multiple formats but ffmpeg is not installed`

```bash
# Opção A — com sudo (Debian/Ubuntu no WSL2)
sudo apt update && sudo apt install -y ffmpeg

# Opção B — SEM sudo (build estático em ~/.local/bin)
mkdir -p ~/.local/bin && cd /tmp
curl -sL https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz | tar -xJ
cp ffmpeg-*-amd64-static/ffmpeg ffmpeg-*-amd64-static/ffprobe ~/.local/bin/
```

> 💡 O script `baixar-playlist.sh` já adiciona `~/.local/bin` ao `PATH` automaticamente antes de chamar o `yt-dlp`.

### 1.4 `deno` (opcional — runtime JS/EJS do YouTube)

Versões recentes do `yt-dlp` utilizam um runtime JavaScript para o extrator do YouTube. Sem ele, pode aparecer `WARNING: [youtube] No supported JavaScript runtime could be found` e alguns formatos podem ficar indisponíveis:

```bash
curl -fsSL https://deno.land/install.sh | sh
```

> O script `baixar-playlist.sh` também inclui `~/.deno/bin` no `PATH` automaticamente. Detalhes técnicos em <https://github.com/yt-dlp/yt-dlp/wiki/EJS>.

---

## 2. Instalação e atualização do ambiente Python (`uv`)

As dependências ficam isoladas em [`pyproject.toml`](./pyproject.toml) (`yt-dlp[default,curl-cffi]>=2026.10.26`), sem interferir no ambiente do `knowledge-extractor`:

- **`[default]`**: dependências recomendadas pelo `yt-dlp` (`brotli`, `certifi`, `mutagen`, `pycryptodomex`, `requests`, `urllib3`, `websockets`).
- **`[curl-cffi]`**: impersonificação de fingerprint TLS de navegador, reduzindo bloqueios anti-bot do YouTube e ajudando em fluxos autenticados com `cookies.txt`.

Execute dentro do **WSL2**, a partir da raiz do repositório:

```bash
# Criar/sincronizar o ambiente isolado (uma vez)
uv sync --project tools/youtube-downloader

# Verificar versão instalada
uv run --project tools/youtube-downloader yt-dlp --version

# Atualizar o yt-dlp no futuro (recomendado sempre que o YouTube alterar o extrator)
uv lock --project tools/youtube-downloader --upgrade-package yt-dlp
uv sync --project tools/youtube-downloader
```

---

## 3. Script wrapper: `baixar-playlist.sh`

O script [`baixar-playlist.sh`](./baixar-playlist.sh) é a **forma recomendada** de baixar vídeos e playlists no repositório. Pode ser executado tanto da **raiz do repositório** quanto de dentro de `tools/youtube-downloader/`.

### Uso rápido (no WSL2)

```bash
# Garantir permissão de execução (uma vez)
chmod +x tools/youtube-downloader/baixar-playlist.sh

# Ver ajuda completa
./tools/youtube-downloader/baixar-playlist.sh --help

# Baixar vídeo ou playlist (até 1080p + melhor áudio, mesclado em MP4)
./tools/youtube-downloader/baixar-playlist.sh "https://www.youtube.com/playlist?list=SEU_LIST_ID"

# Baixar apenas áudio em MP3 (com metadados embutidos)
./tools/youtube-downloader/baixar-playlist.sh "URL" --audio

# Listar itens de uma playlist sem baixar
./tools/youtube-downloader/baixar-playlist.sh "URL" --listar

# Repassar opções extras diretamente para o yt-dlp
./tools/youtube-downloader/baixar-playlist.sh "URL" --playlist-items 1-5
./tools/youtube-downloader/baixar-playlist.sh "URL" --audio --audio-quality 3
```

### Comportamento automático

| Funcionalidade | Detalhes |
| :--- | :--- |
| **Blindagem WSL2** | Valida `/proc/version` e bloqueia execuções fora do WSL2 (Windows nativo, Git Bash, WSL1) |
| **Detecção playlist vs. avulso** | Detecta `list=...` na URL para escolher o template de saída e o arquivo de archive |
| **Organização de saída** | Playlists → `<DOWNLOAD_DIR>/<Canal>/<Título da Playlist>/NN - <Título>.mp4`<br>Vídeo avulso → `<DOWNLOAD_DIR>/<Canal>/<Título>.mp4`<br>Áudio (`--audio`) → `<DOWNLOAD_DIR>/<Canal>/<Título da Playlist> - Áudio/NN - <Título>.mp3` (ou `<DOWNLOAD_DIR>/<Canal>/Áudio/<Título>.mp3`) |
| **Controle de re-download** | Grava `<ARCHIVE_DIR>/baixados-<playlist_id>.txt` (playlist) ou `baixados-<hash>.txt` (avulso) |
| **Cookies opcionais** | Usa `tools/youtube-downloader/cookies.txt` automaticamente se existir (sobrescrevível via `COOKIES_FILE`) |
| **Qualidade padrão** | Vídeo: `bv*[height<=1080]+ba` mesclado em `.mp4` com `--embed-metadata`<br>Áudio: `-x --audio-format mp3 --embed-metadata` |
| **Resiliência** | `--ignore-errors` evita abortar a playlist inteira caso um item falhe |
| **Binários locais** | Adiciona `~/.local/bin` e `~/.deno/bin` ao `PATH` e invoca via `uv run --project` |

### Variáveis de ambiente opcionais

| Variável | Padrão | Finalidade |
| :--- | :--- | :--- |
| `DOWNLOAD_DIR` | `tools/youtube-downloader/download` | Pasta base onde os arquivos baixados serão gravados |
| `ARCHIVE_DIR` | `tools/youtube-downloader` | Pasta onde os arquivos `baixados-<id\|hash>.txt` são mantidos |
| `COOKIES_FILE` | `tools/youtube-downloader/cookies.txt` | Caminho alternativo para o arquivo de cookies |

Exemplos com sobrescrita:

```bash
COOKIES_FILE="/caminho/para/meus-cookies.txt" \
  ./tools/youtube-downloader/baixar-playlist.sh "URL"

DOWNLOAD_DIR="modules/01-fundamentos-e-introducao/materiais/raw" \
  ./tools/youtube-downloader/baixar-playlist.sh "URL"
```

---

## 4. Integração com o pipeline do template (`knowledge-extractor`)

Fluxo completo para transformar aulas do YouTube em notas técnicas estruturadas:

1. **Baixe as aulas no WSL2** usando `baixar-playlist.sh` (na pasta padrão `tools/youtube-downloader/download/` ou apontando `DOWNLOAD_DIR`).
2. **Mova ou copie os `.mp4`** para a pasta `raw/` do módulo correspondente:
   ```text
   modules/<slug-do-modulo>/materiais/raw/
   ```
3. **Execute o pipeline do `knowledge-extractor`** (normalização De-Para → transcrição Whisper + keyframes → síntese multimodal → catálogo → governança Git):
   ```powershell
   .\tools\run-pipeline.ps1 -Module modules/<slug-do-modulo>
   ```

> 🛡️ **Governança Git:** o `.gitignore` da raiz já bloqueia `tools/youtube-downloader/download/`, `cookies.txt`, `*.cookies.txt`, `baixados*.txt`, `*.part`, `*.ytdl`, `.venv/` e todos os arquivos `.mp4`/`.mkv`/`.webm`. Nenhuma mídia pesada nem credencial entra no repositório.

---

## 5. Vídeos restritos / com login (`cookies.txt` no WSL2)

Para conteúdo restrito (vídeos privados autorizados, *members-only* ou com verificação de idade), o `yt-dlp` requer cookies de uma sessão autenticada.

No **WSL2**, a flag `--cookies-from-browser` **não funciona** com navegadores instalados no Windows porque o Chrome/Edge criptografam os cookies usando DPAPI do Windows. O método confiável é exportar o arquivo `cookies.txt`:

1. No navegador do Windows (logado na conta com acesso ao conteúdo), instale a extensão **"Get cookies.txt LOCALLY"**.
2. Acesse `youtube.com` autenticado e exporte o arquivo `cookies.txt`.
3. Salve o arquivo em `tools/youtube-downloader/cookies.txt`.
4. Rode `./tools/youtube-downloader/baixar-playlist.sh "URL"` no WSL2 — o script detecta o arquivo automaticamente.

> 🔒 **Segurança:** `cookies.txt` equivale à sua sessão logada. **Nunca compartilhe nem faça commit desse arquivo** (ele está bloqueado no `.gitignore`).

---

## 6. Uso direto do `yt-dlp` (casos avançados)

Para comandos pontuais fora do wrapper, execute sempre via `uv run --project` dentro do WSL2:

```bash
# Listar formatos disponíveis de um vídeo
uv run --project tools/youtube-downloader yt-dlp -F "URL_DO_VIDEO"

# Escolher qualidade específica (ex.: melhor MP4/M4A até 720p)
uv run --project tools/youtube-downloader yt-dlp \
  -f "bv*[height<=720][ext=mp4]+ba[ext=m4a]" \
  --merge-output-format mp4 "URL_DO_VIDEO"

# Baixar legendas em português (manuais ou automáticas) sem baixar o vídeo
uv run --project tools/youtube-downloader yt-dlp \
  --skip-download --write-subs --write-auto-subs --sub-langs "pt.*" "URL_DO_VIDEO"

# Baixar a partir de uma lista de URLs em arquivo texto
uv run --project tools/youtube-downloader yt-dlp -a urls.txt

# Inspecionar metadados sem baixar
uv run --project tools/youtube-downloader yt-dlp \
  --print "%(title)s | %(duration_string)s | %(webpage_url)s" "URL_DO_VIDEO"

# Simular download (dry-run)
uv run --project tools/youtube-downloader yt-dlp --simulate "URL_DO_VIDEO"
```

### Opções úteis para repassar ao `baixar-playlist.sh`

| Opção | Descrição |
| :--- | :--- |
| `--playlist-items 1-5` | Baixa apenas os itens 1 a 5 da playlist (ou `1,3,7-10`) |
| `--playlist-start 10` | Inicia a partir do item 10 |
| `--limit-rate 2M` | Limita a velocidade de download (ex.: 2 MB/s) |
| `--sleep-requests 1` | Pausa entre requisições para reduzir rate-limit |
| `--write-subs --sub-langs "pt.*"` | Baixa legendas em português junto com o vídeo |
| `--embed-thumbnail` | Embute a thumbnail como capa do arquivo |
| `--verbose` | Exibe diagnóstico completo para depuração |

> 📌 **Retomada automática:** se um download for interrompido (gerando arquivos `.part`), basta repetir o mesmo comando — o `yt-dlp` retoma de onde parou automaticamente.

---

## 7. Solução de problemas

| Sintoma | Causa provável | Ação |
| :--- | :--- | :--- |
| `ERRO: o processo de download do YouTube requer execução dentro do WSL2` | Executado no PowerShell, CMD, Git Bash ou WSL1 | Abra o terminal do WSL2 (`wsl`), valide `wsl -l -v` (`VERSION 2`) e rode de `/mnt/...` |
| `/usr/bin/env: 'bash\r': No such file or directory` | Quebra de linha CRLF no script | Converta para LF: `sed -i 's/\r$//' tools/youtube-downloader/baixar-playlist.sh` |
| `HTTP Error 403` ou erro de extração | `yt-dlp` desatualizado frente a mudanças do YouTube | Atualize via `uv lock --project tools/youtube-downloader --upgrade-package yt-dlp && uv sync --project tools/youtube-downloader` |
| `Join this channel to get access to members-only content` | Conteúdo exclusivo para membros ou restrito | Exporte `cookies.txt` da conta autorizada para `tools/youtube-downloader/cookies.txt` (seção 5) |
| `WARNING: ... ffmpeg is not installed` | `ffmpeg` ausente no WSL2 | Instale `ffmpeg` no WSL2 (seção 1.3), remova os arquivos parciais `.fXXX` e a linha do `baixados-*.txt` e reexecute |
| `WARNING: No supported JavaScript runtime` | `deno` não instalado no WSL2 | Instale o `deno` no WSL2 (seção 1.4) |
| `--cookies-from-browser` falha no WSL2 | Cookies do navegador Windows são criptografados | Use o arquivo `cookies.txt` exportado via extensão (seção 5) |
| Playlist baixa apenas 1 vídeo | URL aponta para um vídeo sem parâmetro `list=...` | Use a URL completa da playlist contendo `list=...` |

---

## 8. Referências

- **Repositório oficial:** <https://github.com/yt-dlp/yt-dlp>
- **Documentação completa:** <https://github.com/yt-dlp/yt-dlp#readme>
- **FAQ do yt-dlp:** <https://github.com/yt-dlp/yt-dlp/wiki/FAQ>
- **Extrator JS (EJS):** <https://github.com/yt-dlp/yt-dlp/wiki/EJS>
- **Ajuda local do script:** `./tools/youtube-downloader/baixar-playlist.sh --help`
