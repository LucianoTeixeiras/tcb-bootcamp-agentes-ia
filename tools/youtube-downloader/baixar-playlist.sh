#!/usr/bin/env bash
# =============================================================================
# baixar-playlist.sh — Baixa vídeos ou playlists do YouTube com yt-dlp (WSL2)
# =============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

usage() {
  cat <<'EOF'
baixar-playlist.sh — Baixa qualquer playlist ou vídeo do YouTube com yt-dlp

REQUISITO OBRIGATÓRIO:
  Este script deve ser executado exclusivamente dentro do WSL2
  (Windows Subsystem for Linux 2). Execuções no Windows nativo,
  PowerShell/CMD, Git Bash ou WSL1 são bloqueadas automaticamente.

Uso (a partir da raiz do repositório ou de dentro de tools/youtube-downloader/):
  ./tools/youtube-downloader/baixar-playlist.sh <URL>                      # vídeo (até 1080p, MP4)
  ./tools/youtube-downloader/baixar-playlist.sh <URL> --audio              # apenas áudio em MP3
  ./tools/youtube-downloader/baixar-playlist.sh <URL> --listar             # lista os itens, sem baixar
  ./tools/youtube-downloader/baixar-playlist.sh <URL> [--audio|--listar] [opções extras do yt-dlp...]

Exemplos:
  ./tools/youtube-downloader/baixar-playlist.sh "https://www.youtube.com/playlist?list=PL..."
  ./tools/youtube-downloader/baixar-playlist.sh "https://www.youtube.com/watch?v=VIDEO_ID" --audio
  ./tools/youtube-downloader/baixar-playlist.sh "$URL" --audio --audio-quality 3
  ./tools/youtube-downloader/baixar-playlist.sh "$URL" --playlist-items 1-5
  DOWNLOAD_DIR="modules/01-fundamentos/materiais/raw" ./tools/youtube-downloader/baixar-playlist.sh "$URL"

Variáveis de ambiente opcionais:
  DOWNLOAD_DIR   Pasta de saída dos arquivos (padrão: tools/youtube-downloader/download)
  ARCHIVE_DIR    Pasta dos arquivos baixados-<id>.txt (padrão: tools/youtube-downloader)
  COOKIES_FILE   Caminho do cookies.txt para conteúdo restrito
                 (padrão: tools/youtube-downloader/cookies.txt)

Pré-requisitos (dentro do WSL2):
  1. Ambiente Python: uv sync --project tools/youtube-downloader
  2. ffmpeg/ffprobe instalados (apt ou build estático em ~/.local/bin)
  3. (Opcional) deno para runtime JS/EJS do YouTube
  4. (Opcional) cookies.txt exportado do navegador — necessário apenas para
     conteúdo restrito (members-only, privado ou verificação de idade).
     Nenhuma API key de LLM ou .env é necessária.

Organização padrão da saída (derivada dos metadados da mídia):
  <DOWNLOAD_DIR>/<Canal>/<Título da Playlist>/NN - <Título>.mp4            (playlists)
  <DOWNLOAD_DIR>/<Canal>/<Título>.mp4                                      (vídeo avulso)
  <DOWNLOAD_DIR>/<Canal>/<Título da Playlist> - Áudio/NN - <Título>.mp3    (--audio, playlists)
  <DOWNLOAD_DIR>/<Canal>/Áudio/<Título>.mp3                                (--audio, avulso)
  <ARCHIVE_DIR>/baixados-<id|hash>.txt evita re-downloads entre execuções.
EOF
}

check_wsl2() {
  if [[ "${ALLOW_NON_WSL2:-0}" == "1" ]]; then
    return 0
  fi

  local os_name
  os_name="$(uname -s 2>/dev/null || true)"

  if [[ "$os_name" != "Linux" ]] || ! grep -qiE 'microsoft.*wsl2|wsl2' /proc/version 2>/dev/null; then
    cat >&2 <<'EOF'
ERRO: o processo de download do YouTube requer execução dentro do WSL2
(Windows Subsystem for Linux 2).
Ambiente atual não é WSL2 (Windows nativo, PowerShell/CMD, Git Bash ou WSL1
não são suportados).

Como executar corretamente:
  1. Confirme no PowerShell que sua distro usa versão 2: wsl -l -v
  2. Abra o terminal do WSL2 (ex.: wsl)
  3. Acesse o repositório via /mnt/<drive>/...
  4. Execute: ./tools/youtube-downloader/baixar-playlist.sh <URL>
EOF
    exit 1
  fi
}

hash_url() {
  local input="$1"
  if command -v md5sum >/dev/null 2>&1; then
    printf '%s' "$input" | md5sum | cut -c1-8
  elif command -v sha256sum >/dev/null 2>&1; then
    printf '%s' "$input" | sha256sum | cut -c1-8
  else
    printf '%s' "$input" | cksum | awk '{print $1}'
  fi
}

# ---------------------------------------------------------------------------
# Parsing flexível: o primeiro argumento que não começa com "-" é a URL;
# --audio e --listar são modos deste script; todo o resto é repassado ao yt-dlp
# ---------------------------------------------------------------------------
URL=""
MODO=""
EXTRA_ARGS=()

for arg in "$@"; do
  case "$arg" in
    -h|--help)
      usage
      exit 0
      ;;
    --audio|--listar)
      MODO="$arg"
      ;;
    -*)
      EXTRA_ARGS+=("$arg")
      ;;
    *)
      if [[ -z "$URL" ]]; then
        URL="$arg"
      else
        EXTRA_ARGS+=("$arg")
      fi
      ;;
  esac
done

# Blindagem obrigatória: bloqueia execução fora do WSL2
check_wsl2

if [[ -z "$URL" ]]; then
  echo "ERRO: informe a URL do vídeo ou playlist. Use --help para ver o uso." >&2
  exit 1
fi

# Garante que binários locais no WSL2 (ffmpeg estático, uv, deno) sejam encontrados
export PATH="$HOME/.local/bin:$HOME/.deno/bin:$PATH"

# Localiza o yt-dlp: prioriza `uv run --project`, com fallback para .venv ou PATH
YTDLP_CMD=()
if command -v uv >/dev/null 2>&1 && [[ -f "$SCRIPT_DIR/pyproject.toml" ]]; then
  YTDLP_CMD=(uv run --project "$SCRIPT_DIR" yt-dlp)
elif [[ -x "$SCRIPT_DIR/.venv/bin/yt-dlp" ]]; then
  YTDLP_CMD=("$SCRIPT_DIR/.venv/bin/yt-dlp")
elif command -v yt-dlp >/dev/null 2>&1; then
  YTDLP_CMD=(yt-dlp)
else
  echo "ERRO: yt-dlp não encontrado. No WSL2, rode: uv sync --project tools/youtube-downloader" >&2
  exit 1
fi

if [[ "$MODO" == "--listar" ]]; then
  exec "${YTDLP_CMD[@]}" --flat-playlist \
    --print "%(playlist_index&{:02d} - |)s%(title)s [%(playlist_channel,playlist_uploader,channel,uploader|Canal Desconhecido)s]" \
    ${EXTRA_ARGS[@]+"${EXTRA_ARGS[@]}"} "$URL"
fi

DOWNLOAD_DIR="${DOWNLOAD_DIR:-$SCRIPT_DIR/download}"
ARCHIVE_DIR="${ARCHIVE_DIR:-$SCRIPT_DIR}"

mkdir -p "$DOWNLOAD_DIR" "$ARCHIVE_DIR"

# cookies.txt é opcional: necessário apenas para conteúdo restrito
COOKIES_FILE="${COOKIES_FILE:-$SCRIPT_DIR/cookies.txt}"
if [[ -f "$COOKIES_FILE" ]]; then
  COOKIES_ARGS=(--cookies "$COOKIES_FILE")
else
  echo "AVISO: $COOKIES_FILE não encontrado — apenas conteúdo público será baixado." >&2
  COOKIES_ARGS=()
fi

# Identifica o canal nos metadados (resiliente com múltiplos fallbacks):
# 1. playlist_channel / playlist_uploader (mantém a playlist agrupada pelo canal criador)
# 2. channel / uploader (nome do canal/uploader do vídeo)
# 3. Fallback: "Canal Desconhecido" caso nenhum esteja disponível
CHANNEL_TMPL="%(playlist_channel,playlist_uploader,channel,uploader|Canal Desconhecido)s"

# Detecta playlist e define template de saída + arquivo de controle por playlist
if [[ "$URL" =~ [\?\&]list=([A-Za-z0-9_-]+) ]]; then
  LIST_ID="${BASH_REMATCH[1]}"
  OUT_VIDEO="$DOWNLOAD_DIR/$CHANNEL_TMPL/%(playlist_title)s/%(playlist_index)02d - %(title)s.%(ext)s"
  OUT_AUDIO="$DOWNLOAD_DIR/$CHANNEL_TMPL/%(playlist_title)s - Áudio/%(playlist_index)02d - %(title)s.%(ext)s"
  ARCHIVE="$ARCHIVE_DIR/baixados-${LIST_ID}.txt"
else
  OUT_VIDEO="$DOWNLOAD_DIR/$CHANNEL_TMPL/%(title)s.%(ext)s"
  OUT_AUDIO="$DOWNLOAD_DIR/$CHANNEL_TMPL/Áudio/%(title)s.%(ext)s"
  ARCHIVE="$ARCHIVE_DIR/baixados-$(hash_url "$URL").txt"
fi

if [[ "$MODO" == "--audio" ]]; then
  exec "${YTDLP_CMD[@]}" \
    ${COOKIES_ARGS[@]+"${COOKIES_ARGS[@]}"} \
    -x --audio-format mp3 \
    --embed-metadata \
    -o "$OUT_AUDIO" \
    --download-archive "$ARCHIVE" \
    --ignore-errors \
    ${EXTRA_ARGS[@]+"${EXTRA_ARGS[@]}"} "$URL"
fi

# Download padrão: vídeo em até Full HD + melhor áudio, mesclado em MP4
exec "${YTDLP_CMD[@]}" \
  ${COOKIES_ARGS[@]+"${COOKIES_ARGS[@]}"} \
  -f "bv*[height<=1080]+ba" \
  --merge-output-format mp4 \
  --embed-metadata \
  -o "$OUT_VIDEO" \
  --download-archive "$ARCHIVE" \
  --ignore-errors \
  ${EXTRA_ARGS[@]+"${EXTRA_ARGS[@]}"} "$URL"
