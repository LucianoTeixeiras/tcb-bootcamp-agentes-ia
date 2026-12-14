"""Ordenação automática de arquivos brutos (PDF, MP4, áudio) a partir da ementa/catálogo."""

from __future__ import annotations

import json
import logging
import re
import shutil
import subprocess
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

from rich.console import Console
from rich.table import Table

from knowledge_extractor.file_normalizer import (
    FileNormalizer,
    compute_sha256,
    slugify,
)
from knowledge_extractor.note_naming import note_path_for

console = Console(highlight=False)
log = logging.getLogger(__name__)

_ALREADY_ORDERED_RE = re.compile(r"^aula-(\d{2}(?:-\d{2})?)(?:-(.+))?$", re.IGNORECASE)
_GENERIC_REST_RE = re.compile(
    r"^(?:aula|video|midia|doc|parte|t\d+)(?:[-_\s]*\d+)?$", re.IGNORECASE
)
_GENERIC_NUMBERED_RE = re.compile(
    r"^(?:(?:midia|video|aula|doc|parte)[-_ ]+)?(\d{1,2}(?:-\d{1,2})?)"
    r"(?:[-_ ]+(?:aula|video|midia|doc|parte|t\d+)(?:[-_ ]*\d+)?)?$",
    re.IGNORECASE,
)
_NOISE_PREFIX_RE = re.compile(r"^(?:doc|midia|apostila|guia|video)-", re.IGNORECASE)
_NOISE_SUFFIX_RE = re.compile(
    r"(?:[-_]+google[-_]+skills|[-_]+youtube|[-_]+rocketseat)+$", re.IGNORECASE
)
_COPY_COUNTER_SUFFIX_RE = re.compile(r"-(\d{1,3})$")
_DIGIT_TOKEN_RE = re.compile(r"\d+")
_DURATION_RE = re.compile(r"\b(?:(\d{1,2}):)?(\d{1,2}):(\d{2})\b")
_MEDIA_EXTENSIONS = {".mp4", ".mkv", ".mov", ".avi", ".webm", ".mp3", ".wav", ".m4a"}
_SKIP_TITLES = {"completion"}
_STOPWORDS = {
    "a",
    "o",
    "as",
    "os",
    "de",
    "do",
    "da",
    "dos",
    "das",
    "e",
    "em",
    "no",
    "na",
    "nos",
    "nas",
    "um",
    "uma",
    "uns",
    "umas",
    "para",
    "por",
    "com",
    "que",
    "se",
    "ao",
    "aos",
    "num",
    "numa",
    "seu",
    "sua",
    "the",
    "and",
    "for",
    "of",
    "to",
    "in",
    "on",
    "with",
    "your",
    "how",
}


@dataclass(frozen=True)
class FileMetadata:
    """Metadados técnicos extraídos do arquivo (título embutido e/ou duração)."""

    title: str | None = None
    duration_seconds: float | None = None


@dataclass(frozen=True)
class CatalogEntry:
    """Um item ordenado extraído da ementa ou de portal/ordem.txt."""

    section: int
    item: int
    title: str
    section_title: str = ""
    explicit_prefix: str = ""
    duration_seconds: int | None = None

    @property
    def prefix(self) -> str:
        if self.explicit_prefix:
            return self.explicit_prefix
        if self.section > 0:
            return f"{self.section:02d}-{self.item:02d}"
        return f"{self.item:02d}"

    @property
    def title_slug(self) -> str:
        return slugify(self.title)

    @property
    def section_slug(self) -> str:
        return slugify(self.section_title) if self.section_title else ""


def _parse_duration_seconds(text: str) -> int | None:
    """Extrai duração em segundos de strings como '01:42', '`05:57`' ou '01:02:15'."""
    m = _DURATION_RE.search(text)
    if not m:
        return None
    hours = int(m.group(1)) if m.group(1) else 0
    minutes = int(m.group(2))
    seconds = int(m.group(3))
    if minutes >= 60 or seconds >= 60:
        return None
    total = hours * 3600 + minutes * 60 + seconds
    return total if total > 0 else None


def _format_duration(seconds: float) -> str:
    """Formata segundos como MM:SS (ou HH:MM:SS se >= 1h)."""
    total = max(0, round(seconds))
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def _parse_ordem_txt(path: Path) -> list[CatalogEntry]:
    """Lê portal/ordem.txt (formatos: 'CC-AA | Título [| MM:SS]', 'NN | Título [| MM:SS]' ou 'Título')."""
    entries: list[CatalogEntry] = []
    idx = 0
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        m_pipe = re.match(r"^(\d{1,2}(?:-\d{1,2})?)\s*\|\s*(.+)$", line)
        if m_pipe:
            raw_prefix = m_pipe.group(1)
            rest_cols = [c.strip() for c in m_pipe.group(2).split("|")]
            title = rest_cols[0]
            dur_s = (
                _parse_duration_seconds(" ".join(rest_cols[1:]))
                if len(rest_cols) > 1
                else None
            )
            parts = raw_prefix.split("-")
            if len(parts) == 2:
                sec, it = int(parts[0]), int(parts[1])
                entries.append(
                    CatalogEntry(
                        section=sec,
                        item=it,
                        title=title,
                        explicit_prefix=f"{sec:02d}-{it:02d}",
                        duration_seconds=dur_s,
                    )
                )
            else:
                it = int(parts[0])
                entries.append(
                    CatalogEntry(
                        section=0,
                        item=it,
                        title=title,
                        explicit_prefix=f"{it:02d}",
                        duration_seconds=dur_s,
                    )
                )
        else:
            idx += 1
            entries.append(CatalogEntry(section=0, item=idx, title=line))
    return entries


def _extract_module_section(markdown: str, module_slug: str) -> str:
    """Extrai o bloco '## ...' correspondente a module_slug em docs/ementa-disciplinas.md."""
    lines = markdown.splitlines()
    collecting = False
    collected: list[str] = []
    for line in lines:
        if line.startswith("## "):
            if collecting:
                break
            if module_slug in line:
                collecting = True
                continue
        elif collecting:
            collected.append(line)
    return "\n".join(collected)


def parse_ementa_section(section_md: str) -> list[CatalogEntry]:
    """Extrai entradas ordenadas de uma seção de docs/ementa-disciplinas.md.

    Suporta:
    - Sublistas numeradas + backticks (formato Google Skills)
    - Subtítulos '### Capítulo N' + '- `CC-AA - Título.mp4`' (formato Rocketseat)
    - Tabelas Markdown '| 02 | Título | 05:57 | ... |' (formato YouTube/Microsoft)
    """
    entries: list[CatalogEntry] = []
    current_section = 0
    current_section_title = ""
    item_in_section = 0

    for raw_line in section_md.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        # Formato Rocketseat: ### Capítulo N — Título
        m_cap = re.match(
            r"^###\s+(?:Cap[ií]tulo|Se[çc][aã]o|M[oó]dulo)\s+(\d+)\s*[—–-]\s*(.+?)(?:\s*\*\(.*\)\*)?$",
            line,
            re.IGNORECASE,
        )
        if m_cap:
            current_section = int(m_cap.group(1))
            current_section_title = m_cap.group(2).strip()
            item_in_section = 0
            continue

        # Formato Google Skills: 1. **Nome da Seção**
        m_sec = re.match(r"^(\d+)\.\s+\*\*(.+?)\*\*\s*$", line)
        if m_sec:
            current_section = int(m_sec.group(1))
            current_section_title = m_sec.group(2).strip()
            item_in_section = 0
            continue

        # Item de lista com backtick: - `01-01 - Boas Vindas.mp4` (`00:01:57`) ou - `Prompting models`
        m_item = re.match(r"^[-*]\s+`([^`]+)`(.*)$", line)
        if m_item:
            raw_title = m_item.group(1).strip()
            line_tail = m_item.group(2) or ""
            dur_s = _parse_duration_seconds(line_tail)
            # Remove extensão de mídia caso venha no catálogo (ex: .mp4)
            raw_title_no_ext = re.sub(
                r"\.(?:mp4|mkv|mov|avi|webm|mp3|wav|pdf)$",
                "",
                raw_title,
                flags=re.IGNORECASE,
            )
            if raw_title_no_ext.lower() in _SKIP_TITLES:
                continue

            # Prefixo explícito CC-AA - Título ou NN - Título
            m_pref = re.match(
                r"^(\d{1,2})(?:-(\d{1,2}))?\s*[-–—]\s*(.+)$", raw_title_no_ext
            )
            if m_pref:
                first = int(m_pref.group(1))
                second = m_pref.group(2)
                title = m_pref.group(3).strip()
                if second is not None:
                    sec, it = first, int(second)
                    entries.append(
                        CatalogEntry(
                            section=sec,
                            item=it,
                            title=title,
                            section_title=current_section_title,
                            explicit_prefix=f"{sec:02d}-{it:02d}",
                            duration_seconds=dur_s,
                        )
                    )
                else:
                    entries.append(
                        CatalogEntry(
                            section=0,
                            item=first,
                            title=title,
                            section_title=current_section_title,
                            explicit_prefix=f"{first:02d}",
                            duration_seconds=dur_s,
                        )
                    )
            else:
                item_in_section += 1
                entries.append(
                    CatalogEntry(
                        section=current_section,
                        item=item_in_section,
                        title=raw_title_no_ext,
                        section_title=current_section_title,
                        duration_seconds=dur_s,
                    )
                )
            continue

        # Formato tabela Markdown: | 02 | What are AI agents? | 05:57 | ... |
        m_row = re.match(r"^\|\s*(\d{1,3})\s*\|\s*([^|]+?)\s*\|(.*)$", line)
        if m_row:
            num = int(m_row.group(1))
            title = m_row.group(2).strip()
            dur_s = _parse_duration_seconds(m_row.group(3) or "")
            entries.append(
                CatalogEntry(
                    section=0,
                    item=num,
                    title=title,
                    explicit_prefix=f"{num:02d}",
                    duration_seconds=dur_s,
                )
            )

    return entries


def load_catalog_for_module(
    module_dir: Path,
    root_dir: Path,
    catalog_path: Path | None = None,
) -> tuple[list[CatalogEntry], Path | None]:
    """Carrega a ordem oficial do módulo a partir de catalog_path, portal/ordem.txt ou docs/ementa-disciplinas.md."""
    if catalog_path is not None:
        if not catalog_path.exists():
            return [], None
        if catalog_path.suffix.lower() == ".md":
            section = _extract_module_section(
                catalog_path.read_text(encoding="utf-8"), module_dir.name
            )
            return parse_ementa_section(section), catalog_path
        return _parse_ordem_txt(catalog_path), catalog_path

    ordem_txt = module_dir / "portal" / "ordem.txt"
    if ordem_txt.exists():
        return _parse_ordem_txt(ordem_txt), ordem_txt

    ementa_md = root_dir / "docs" / "ementa-disciplinas.md"
    if ementa_md.exists():
        section = _extract_module_section(
            ementa_md.read_text(encoding="utf-8"), module_dir.name
        )
        if section:
            return parse_ementa_section(section), ementa_md

    return [], None


def _clean_stem_for_match(stem: str) -> str:
    """Remove prefixos de normalização e sufixos de portal para melhorar matching."""
    cleaned = slugify(stem)
    cleaned = _NOISE_PREFIX_RE.sub("", cleaned)
    cleaned = _NOISE_SUFFIX_RE.sub("", cleaned)
    return cleaned.strip("-")


def _score_match(clean_file: str, entry: CatalogEntry) -> float:
    """Calcula similaridade [0.0, 1.0] entre nome limpo de arquivo e item do catálogo."""
    title_slug = entry.title_slug
    if not title_slug or not clean_file:
        return 0.0

    # Proteção contra troca de números (ex.: Quiz 1 vs Quiz 2, Parte 1 vs Parte 2)
    title_nums = set(_DIGIT_TOKEN_RE.findall(title_slug))
    file_nums = set(_DIGIT_TOKEN_RE.findall(clean_file))
    if title_nums and file_nums and not title_nums.issubset(file_nums):
        return 0.0

    full_slug = (
        f"{entry.section_slug}-{title_slug}" if entry.section_slug else title_slug
    )

    if clean_file == full_slug or clean_file == title_slug:
        return 1.0

    ratio_title = SequenceMatcher(None, clean_file, title_slug).ratio()
    ratio_full = SequenceMatcher(None, clean_file, full_slug).ratio()

    title_tokens = [t for t in title_slug.split("-") if len(t) >= 2 or t.isdigit()]
    file_tokens = set(clean_file.split("-"))
    if title_tokens:
        matched_tokens = sum(1 for t in title_tokens if t in file_tokens)
        token_cov = matched_tokens / len(title_tokens)
    else:
        token_cov = 0.0

    # Substring exata do título inteiro dentro do nome do arquivo (muito comum em PDFs salvos do navegador)
    substring_bonus = 0.0
    if title_slug in clean_file:
        # Se for título curto/genérico (ex.: "quiz-1"), exige match de número + boa cobertura
        if len(title_tokens) >= 3 or (title_nums and title_nums.issubset(file_nums)):
            substring_bonus = 0.92
        else:
            substring_bonus = 0.72

    combined = 0.75 * token_cov + 0.25 * max(ratio_title, ratio_full)
    return round(min(1.0, max(ratio_title, ratio_full, combined, substring_bonus)), 4)


def _extract_file_metadata(file_path: Path) -> FileMetadata:
    """Extrai metadados reais do arquivo (ffprobe para vídeo/áudio; pypdf para PDF)."""
    suffix = file_path.suffix.lower()
    if suffix in _MEDIA_EXTENSIONS:
        try:
            if file_path.stat().st_size == 0:
                return FileMetadata()
        except OSError:
            return FileMetadata()
        ffprobe_bin = shutil.which("ffprobe")
        if not ffprobe_bin:
            return FileMetadata()
        try:
            proc = subprocess.run(
                [
                    ffprobe_bin,
                    "-v",
                    "quiet",
                    "-print_format",
                    "json",
                    "-show_format",
                    str(file_path),
                ],
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            if proc.returncode != 0 or not proc.stdout.strip():
                return FileMetadata()
            payload = json.loads(proc.stdout)
            fmt = payload.get("format") or {}
            raw_dur = fmt.get("duration")
            duration_s: float | None = None
            if raw_dur is not None:
                try:
                    val = float(raw_dur)
                    if val > 0:
                        duration_s = val
                except (TypeError, ValueError):
                    pass
            tags = fmt.get("tags") or {}
            title: str | None = None
            for key in ("title", "Title", "TITLE"):
                candidate = str(tags.get(key) or "").strip()
                if len(candidate) >= 3:
                    title = candidate
                    break
            return FileMetadata(title=title, duration_seconds=duration_s)
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            log.debug("ffprobe indisponível/falhou para %s (%s)", file_path.name, exc)
            return FileMetadata()

    if suffix == ".pdf":
        try:
            if file_path.stat().st_size < 64:
                return FileMetadata()
            from pypdf import PdfReader

            reader = PdfReader(str(file_path))
            meta_title = ""
            if reader.metadata:
                meta_title = str(getattr(reader.metadata, "title", "") or "").strip()
            if len(meta_title) >= 4:
                return FileMetadata(title=meta_title)
            if reader.pages:
                first_text = (reader.pages[0].extract_text() or "").strip()
                for line in first_text.splitlines():
                    cand = line.strip()
                    if 4 <= len(cand) <= 120 and not cand.isdigit():
                        return FileMetadata(title=cand)
        except Exception as exc:  # noqa: BLE001
            log.debug("Metadados PDF não lidos em %s (%s)", file_path.name, exc)
            return FileMetadata()

    return FileMetadata()


def _load_course_title_slug(root_dir: Path) -> str:
    """Lê o slug do título do curso em root_dir/course.yaml (se existir)."""
    cfg_file = Path(root_dir) / "course.yaml"
    if not cfg_file.is_file():
        return ""
    try:
        from knowledge_extractor.course_config import load_course_config

        cfg = load_course_config(root_dir)
        return slugify(cfg.title) if cfg.title else ""
    except Exception:  # noqa: BLE001
        return ""


def _strip_copy_counter(clean_slug: str) -> str:
    """Remove sufixo numérico de cópia do navegador (ex.: 'curso-2026-1' -> 'curso-2026')."""
    return _COPY_COUNTER_SUFFIX_RE.sub("", clean_slug).strip("-")


def _extract_copy_counter(clean_slug: str) -> int:
    """Retorna o índice numérico de cópia do navegador (0 para o primeiro arquivo sem sufixo)."""
    m = _COPY_COUNTER_SUFFIX_RE.search(clean_slug)
    return int(m.group(1)) if m else 0


def _is_generic_course_copy(
    clean_file: str,
    course_title_slug: str,
    repeated_bases: set[str],
) -> bool:
    """True quando o nome do arquivo é apenas uma cópia do título do curso ou nome repetido."""
    if not clean_file:
        return True
    base = _strip_copy_counter(clean_file)
    if base in repeated_bases or clean_file in repeated_bases:
        return True
    if course_title_slug and len(course_title_slug) >= 8:
        if clean_file == course_title_slug or base == course_title_slug:
            return True
        if SequenceMatcher(None, base, course_title_slug).ratio() >= 0.90:
            return True
    return False


def _match_by_duration(
    duration_s: float,
    entries: list[CatalogEntry],
    claimed: set[str],
    tolerance_s: float = 3.5,
) -> tuple[CatalogEntry | None, float, list[CatalogEntry]]:
    """Casa vídeo com a ementa pela duração (tolerância padrão ±3.5s ou 2%).

    Retorna (best_entry_se_univoco, score, candidatos_empate).
    """
    candidates: list[tuple[float, CatalogEntry]] = []
    for entry in entries:
        if entry.prefix in claimed or entry.duration_seconds is None:
            continue
        allowed = max(tolerance_s, entry.duration_seconds * 0.02)
        diff = abs(duration_s - entry.duration_seconds)
        if diff <= allowed:
            candidates.append((diff, entry))

    if not candidates:
        return None, 0.0, []

    candidates.sort(key=lambda item: (item[0], item[1].prefix))
    matched_entries = [entry for _, entry in candidates]
    if len(candidates) == 1:
        diff, entry = candidates[0]
        score = round(max(0.88, 0.98 - diff * 0.02), 4)
        return entry, score, matched_entries

    best_diff, best_entry = candidates[0]
    second_diff, _ = candidates[1]
    if best_diff <= 1.5 and (second_diff - best_diff) >= 3.0:
        score = round(max(0.86, 0.95 - best_diff * 0.02), 4)
        return best_entry, score, matched_entries

    return None, 0.0, matched_entries


def _match_by_transcript(
    trans_dir: Path,
    raw_stem: str,
    candidates: list[CatalogEntry],
) -> tuple[CatalogEntry | None, float]:
    """Tenta casar o início da transcrição já extraída com os títulos candidatos do catálogo."""
    if not trans_dir.is_dir() or not candidates:
        return None, 0.0
    text = ""
    for ext in (".txt", ".md"):
        t_path = trans_dir / f"{raw_stem}{ext}"
        if t_path.is_file():
            try:
                text = t_path.read_text(encoding="utf-8", errors="ignore")[:1500]
            except OSError:
                return None, 0.0
            break
    if not text.strip():
        return None, 0.0

    transcript_tokens = {
        tok
        for tok in slugify(text).split("-")
        if len(tok) >= 3 and tok not in _STOPWORDS
    }
    if not transcript_tokens:
        return None, 0.0

    best_entry: CatalogEntry | None = None
    best_score = 0.0
    for entry in candidates:
        title_tokens = [
            tok
            for tok in entry.title_slug.split("-")
            if len(tok) >= 3 and tok not in _STOPWORDS
        ]
        if not title_tokens:
            continue
        cov = sum(1 for tok in title_tokens if tok in transcript_tokens) / len(
            title_tokens
        )
        if cov > best_score:
            best_score = cov
            best_entry = entry

    if best_entry is not None and best_score >= 0.6:
        return best_entry, round(min(0.90, 0.65 + best_score * 0.25), 4)
    return None, 0.0


def _best_title_match(
    clean_text: str,
    entries: list[CatalogEntry],
    claimed: set[str],
) -> tuple[CatalogEntry | None, float]:
    """Encontra o melhor match textual; prefere itens não reivindicados em caso de empate."""
    best_entry: CatalogEntry | None = None
    best_score = 0.0
    for entry in entries:
        score = _score_match(clean_text, entry)
        if score > best_score or (
            score == best_score
            and score > 0
            and best_entry is not None
            and best_entry.prefix in claimed
            and entry.prefix not in claimed
        ):
            best_score = score
            best_entry = entry
    return best_entry, best_score


def _extract_generic_numbered_prefix(stem: str) -> str | None:
    """Extrai prefixo normalizado ('01' ou '01-02') de nomes genéricos numerados."""
    m = _GENERIC_NUMBERED_RE.match(stem.strip())
    if not m:
        return None
    raw_pref = m.group(1)
    if "-" in raw_pref:
        sec, it = raw_pref.split("-", 1)
        return f"{int(sec):02d}-{int(it):02d}"
    return f"{int(raw_pref):02d}"


def plan_module_ordering(
    module_dir: Path,
    root_dir: Path,
    catalog_path: Path | None = None,
    by_mtime: bool = False,
    min_score: float = 0.55,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], Path | None]:
    """Planeja a ordenação de arquivos em materiais/raw/.

    Usa múltiplas camadas determinísticas:
    1. Enriquecimento de nomes numerados genéricos (ex.: aula-01.mp4, 01.mp4, midia-01.mp4)
    2. Metadados embutidos (ffprobe tags.title em vídeo/áudio; pypdf metadata/título em PDF)
    3. Match textual pelo nome do arquivo (bloqueando falsos positivos de cópias do título do curso)
    4. Match por duração real do vídeo/áudio (ffprobe) contra a duração na ementa
    5. Desempate/fallback pelo conteúdo da transcrição existente ou ordem de cópia

    Retorna: (operations, unmatched, source_path).
    """
    module_dir = Path(module_dir).resolve()
    raw_dir = module_dir / "materiais" / "raw"
    trans_dir = module_dir / "materiais" / "transcricoes"

    if not raw_dir.exists():
        return [], [], None

    raw_files = [
        p
        for p in sorted(raw_dir.iterdir())
        if p.is_file() and not p.name.startswith(".")
    ]
    if not raw_files:
        return [], [], None

    operations: list[dict[str, Any]] = []
    unmatched: list[dict[str, Any]] = []
    used_targets: set[str] = {p.name for p in raw_files}
    source_path: Path | None = None

    if by_mtime:
        ordered_files = sorted(raw_files, key=lambda p: (p.stat().st_mtime, p.name))
        width = max(2, len(str(len(ordered_files))))
        for idx, raw_file in enumerate(ordered_files, start=1):
            if _ALREADY_ORDERED_RE.match(raw_file.stem):
                continue
            clean = _clean_stem_for_match(raw_file.stem) or slugify(raw_file.stem)
            base_stem = f"aula-{idx:0{width}d}-{clean}"
            new_stem = _dedupe_stem(base_stem, raw_file.suffix, used_targets)
            new_name = f"{new_stem}{raw_file.suffix}"
            used_targets.add(new_name)
            operations.extend(
                _build_file_ops(
                    module_dir, raw_dir, trans_dir, raw_file, new_stem, "mtime", 1.0
                )
            )
        return operations, unmatched, None

    entries, source_path = load_catalog_for_module(
        module_dir, root_dir, catalog_path=catalog_path
    )
    if not entries:
        return [], [], None

    entries_by_prefix = {entry.prefix: entry for entry in entries}
    course_title_slug = _load_course_title_slug(root_dir)

    # Passagem 1: registra prefixos já ocupados por arquivos ordenados e detecta bases repetidas
    claimed_by_ext: dict[str, set[str]] = {}
    unordered_files: list[Path] = []
    generic_ordered_files: list[tuple[Path, str, str]] = []
    base_counts: Counter[str] = Counter()

    for raw_file in raw_files:
        ext_key = raw_file.suffix.lower()
        ordered_match = _ALREADY_ORDERED_RE.match(raw_file.stem)
        if ordered_match:
            existing_prefix = ordered_match.group(1)
            existing_rest = (ordered_match.group(2) or "").strip("-")
            is_generic = not existing_rest or bool(
                _GENERIC_REST_RE.match(existing_rest)
            )
            claimed_by_ext.setdefault(ext_key, set()).add(existing_prefix)
            if is_generic:
                generic_ordered_files.append((raw_file, existing_prefix, existing_rest))
            continue

        unordered_files.append(raw_file)
        clean_base = _strip_copy_counter(_clean_stem_for_match(raw_file.stem))
        if clean_base and len(clean_base) >= 6:
            base_counts[clean_base] += 1

    repeated_bases = {base for base, count in base_counts.items() if count >= 2}

    # Passagem 2: enriquece arquivos aula-NN / aula-NN-video já numerados
    for raw_file, existing_prefix, existing_rest in generic_ordered_files:
        cat_entry = entries_by_prefix.get(existing_prefix)
        if (
            cat_entry is None
            or not cat_entry.title_slug
            or cat_entry.title_slug == existing_rest
        ):
            continue
        base_stem = f"aula-{cat_entry.prefix}-{cat_entry.title_slug}"
        if base_stem == raw_file.stem:
            continue
        new_stem = _dedupe_stem(base_stem, raw_file.suffix, used_targets)
        used_targets.add(f"{new_stem}{raw_file.suffix}")
        operations.extend(
            _build_file_ops(
                module_dir,
                raw_dir,
                trans_dir,
                raw_file,
                new_stem,
                f"{cat_entry.prefix} — {cat_entry.title}",
                1.0,
            )
        )

    # Passagem 3: casa arquivos ainda não ordenados (metadados + nome + duração + transcrição)
    # Ordena cópias do navegador por (copy_counter, mtime, nome) para desempates determinísticos
    unordered_files.sort(
        key=lambda p: (
            _extract_copy_counter(_clean_stem_for_match(p.stem)),
            p.stat().st_mtime,
            p.name,
        )
    )

    for raw_file in unordered_files:
        ext_key = raw_file.suffix.lower()
        claimed = claimed_by_ext.setdefault(ext_key, set())
        clean = _clean_stem_for_match(raw_file.stem)
        is_course_copy = _is_generic_course_copy(clean, course_title_slug, repeated_bases)

        best_entry: CatalogEntry | None = None
        best_score = 0.0
        match_source = ""

        # Camada 1: arquivo numerado genérico (ex.: 01.mp4, aula_01.mp4, midia-01.mp4)
        generic_prefix = _extract_generic_numbered_prefix(raw_file.stem)
        if (
            generic_prefix
            and generic_prefix in entries_by_prefix
            and generic_prefix not in claimed
        ):
            best_entry = entries_by_prefix[generic_prefix]
            best_score = 1.0
            match_source = "prefixo"

        meta: FileMetadata | None = None

        # Camada 2: título embutido em metadados (MP4/MKV tags.title ou PDF title/heading)
        if best_entry is None:
            meta = _extract_file_metadata(raw_file)
            if meta.title:
                meta_clean = _clean_stem_for_match(meta.title)
                if meta_clean and not _is_generic_course_copy(
                    meta_clean, course_title_slug, repeated_bases
                ):
                    cand, score = _best_title_match(meta_clean, entries, claimed)
                    if cand is not None and score >= min_score:
                        best_entry = cand
                        best_score = score
                        match_source = "metadados"

        # Camada 3: nome do arquivo (exceto cópias genéricas do título do curso)
        if best_entry is None and not is_course_copy:
            cand, score = _best_title_match(clean, entries, claimed)
            if cand is not None and score >= min_score:
                # Validação cruzada: rejeita falso positivo se a duração real divergir muito
                dur_mismatch = (
                    meta is not None
                    and meta.duration_seconds is not None
                    and cand.duration_seconds is not None
                    and abs(meta.duration_seconds - cand.duration_seconds)
                    > max(15.0, cand.duration_seconds * 0.25)
                )
                if not dur_mismatch:
                    best_entry = cand
                    best_score = score
                    match_source = "nome"

        # Camada 4: duração do vídeo/áudio (ffprobe) vs. duração da ementa
        tie_reason: str | None = None
        if best_entry is None and meta is not None and meta.duration_seconds is not None:
            dur_entry, dur_score, tied = _match_by_duration(
                meta.duration_seconds, entries, claimed
            )
            if dur_entry is not None:
                best_entry = dur_entry
                best_score = dur_score
                match_source = f"duração {_format_duration(meta.duration_seconds)}"
            elif len(tied) >= 2:
                # Desempata durações quase iguais via transcrição; sem desempate vai para revisão
                t_entry, t_score = _match_by_transcript(trans_dir, raw_file.stem, tied)
                if t_entry is not None:
                    best_entry = t_entry
                    best_score = max(0.88, t_score)
                    match_source = (
                        f"duração {_format_duration(meta.duration_seconds)}+transcrição"
                    )
                else:
                    tied_prefixes = ", ".join(sorted(entry.prefix for entry in tied))
                    tie_reason = f"empate de duração: {tied_prefixes}"

        # Camada 5: fallback via transcrição já existente (quando ementa não tem duração)
        if best_entry is None and tie_reason is None:
            unclaimed_entries = [e for e in entries if e.prefix not in claimed]
            t_entry, t_score = _match_by_transcript(
                trans_dir, raw_file.stem, unclaimed_entries
            )
            if t_entry is not None:
                best_entry = t_entry
                best_score = t_score
                match_source = "transcrição"

        if best_entry is None or best_score < min_score:
            guess_entry, guess_score = _best_title_match(clean, entries, claimed)
            best_guess = tie_reason or (guess_entry.title if guess_entry else "-")
            unmatched.append(
                {
                    "file": raw_file.name,
                    "best_guess": best_guess,
                    "reason": tie_reason or "",
                    "score": (
                        guess_score if (not is_course_copy and not tie_reason) else 0.0
                    ),
                }
            )
            continue

        claimed.add(best_entry.prefix)
        base_stem = f"aula-{best_entry.prefix}-{best_entry.title_slug}"
        new_stem = _dedupe_stem(base_stem, raw_file.suffix, used_targets)
        used_targets.add(f"{new_stem}{raw_file.suffix}")

        label = f"{best_entry.prefix} — {best_entry.title}"
        if match_source and match_source not in {"nome", "prefixo"}:
            label = f"{label} ({match_source})"

        operations.extend(
            _build_file_ops(
                module_dir,
                raw_dir,
                trans_dir,
                raw_file,
                new_stem,
                label,
                best_score,
            )
        )

    return operations, unmatched, source_path


def _dedupe_stem(base_stem: str, suffix: str, used_targets: set[str]) -> str:
    """Garante unicidade de nome quando 2 arquivos da mesma extensão caem no mesmo item."""
    candidate = base_stem
    counter = 2
    while f"{candidate}{suffix}" in used_targets:
        candidate = f"{base_stem}-{counter}"
        counter += 1
    return candidate


def _build_file_ops(
    module_dir: Path,
    raw_dir: Path,
    trans_dir: Path,
    raw_file: Path,
    new_stem: str,
    catalog_label: str,
    score: float,
) -> list[dict[str, Any]]:
    """Cria operação para o arquivo bruto e eventuais artefatos em materiais/transcricoes/."""
    old_stem = raw_file.stem
    suffix = raw_file.suffix
    new_name = f"{new_stem}{suffix}"
    ops: list[dict[str, Any]] = [
        {
            "category": "raw",
            "module": module_dir.name,
            "old_path": raw_file,
            "new_path": raw_dir / new_name,
            "old_name": raw_file.name,
            "new_name": new_name,
            "catalog_label": catalog_label,
            "score": score,
            "type": (
                "video"
                if suffix.lower() in {".mp4", ".mkv", ".mov", ".avi", ".webm"}
                else ("pdf" if suffix.lower() == ".pdf" else "raw")
            ),
        }
    ]
    if trans_dir.exists():
        for ext in (".txt", ".srt", ".md", ".meta.json"):
            assoc = trans_dir / f"{old_stem}{ext}"
            if assoc.exists():
                new_assoc = f"{new_stem}{ext}"
                ops.append(
                    {
                        "category": "transcript",
                        "module": module_dir.name,
                        "old_path": assoc,
                        "new_path": trans_dir / new_assoc,
                        "old_name": assoc.name,
                        "new_name": new_assoc,
                        "catalog_label": catalog_label,
                        "score": score,
                        "type": f"transcript{ext}",
                    }
                )
    aulas_dir = module_dir / "aulas"
    if aulas_dir.exists():
        old_note = note_path_for(raw_file, aulas_dir)
        new_note = note_path_for(new_stem, aulas_dir)
        if old_note.exists() and old_note != new_note:
            ops.append(
                {
                    "category": "note",
                    "module": module_dir.name,
                    "old_path": old_note,
                    "new_path": new_note,
                    "old_name": old_note.name,
                    "new_name": new_note.name,
                    "catalog_label": catalog_label,
                    "score": score,
                    "type": "note.md",
                }
            )
        old_note_meta = old_note.with_suffix(".meta.json")
        new_note_meta = new_note.with_suffix(".meta.json")
        if old_note_meta.exists() and old_note_meta != new_note_meta:
            ops.append(
                {
                    "category": "note",
                    "module": module_dir.name,
                    "old_path": old_note_meta,
                    "new_path": new_note_meta,
                    "old_name": old_note_meta.name,
                    "new_name": new_note_meta.name,
                    "catalog_label": catalog_label,
                    "score": score,
                    "type": "note.meta.json",
                }
            )
    return ops


def _group_file_operations(
    operations: list[dict[str, Any]],
) -> list[list[dict[str, Any]]]:
    """Agrupa cada arquivo bruto com seus artefatos associados (transcrição, nota, meta)."""
    groups: list[list[dict[str, Any]]] = []
    for op in operations:
        if op["category"] == "raw" or not groups:
            groups.append([op])
        else:
            groups[-1].append(op)
    return groups


def _is_same_path(first: Path, second: Path) -> bool:
    """True quando ambos os caminhos apontam para o mesmo arquivo no disco."""
    try:
        return first.resolve() == second.resolve()
    except OSError:
        return first == second


def execute_module_ordering(
    module_dir: Path,
    root_dir: Path,
    dry_run: bool = True,
    catalog_path: Path | None = None,
    by_mtime: bool = False,
    min_score: float = 0.55,
    quiet_when_empty: bool = False,
) -> list[dict[str, Any]]:
    """Exibe tabela De -> Para e, se dry_run=False, renomeia registrando auditoria De-Para."""
    operations, unmatched, source_path = plan_module_ordering(
        module_dir=module_dir,
        root_dir=root_dir,
        catalog_path=catalog_path,
        by_mtime=by_mtime,
        min_score=min_score,
    )

    if not operations and not unmatched:
        if not quiet_when_empty:
            console.print(
                f"[dim]ℹ Nenhuma ordenação pendente em {module_dir.name} "
                "(arquivos já ordenados ou sem catálogo encontrado).[/dim]"
            )
        return []

    mode_label = "SIMULAÇÃO" if dry_run else "APLICAÇÃO REAL"
    src_info = (
        "ordem cronológica (mtime)"
        if by_mtime
        else (source_path.name if source_path else "catálogo")
    )
    table = Table(
        title=f"Ordenação de Arquivos ({src_info}): {module_dir.name} ({mode_label})"
    )
    table.add_column("De (Arquivo Atual)", style="cyan")
    table.add_column("Para (Ordenado)", style="bold green")
    table.add_column("Item do Catálogo", style="magenta")
    table.add_column("Confiança", justify="right", style="yellow")

    for op in operations:
        if op["category"] != "raw":
            continue
        table.add_row(
            op["old_name"],
            op["new_name"],
            op["catalog_label"],
            f"{round(op['score'] * 100)}%",
        )

    for miss in unmatched:
        table.add_row(
            miss["file"],
            "[yellow]⚠️ Sem match (mantido)[/yellow]",
            f"[dim]{miss['best_guess']}[/dim]",
            f"[dim]{round(miss['score'] * 100)}%[/dim]",
        )

    console.print(table)

    if dry_run or not operations:
        if dry_run and operations:
            console.print(
                "[bold yellow]⚠️ Modo Dry-Run (Simulação). Use --apply para renomear.[/bold yellow]\n"
            )
        return operations

    normalizer = FileNormalizer(root_dir=root_dir)
    audit_records = normalizer.load_audit_log()
    executed: list[dict[str, Any]] = []

    for group in _group_file_operations(operations):
        active_ops = [op for op in group if op["old_path"].exists()]
        if not active_ops:
            continue

        collisions = [
            op["new_path"]
            for op in active_ops
            if op["new_path"].exists()
            and not _is_same_path(op["old_path"], op["new_path"])
        ]
        if collisions:
            collision_names = ", ".join(path.name for path in collisions)
            raw_op = active_ops[0]
            console.print(
                f"[yellow]⚠️ Colisão de destino ({collision_names}). "
                f"Grupo '{raw_op['old_name']}' pulado integralmente.[/yellow]"
            )
            for op in active_ops:
                old_path = op["old_path"]
                audit_records.append(
                    {
                        "timestamp": datetime.now(UTC).isoformat(),
                        "module": op["module"],
                        "category": op["category"],
                        "old_name": op["old_name"],
                        "new_name": f"{op['new_name']} [pulado: colisão em {collision_names}]",
                        "type": f"{op['type']} [pulado]",
                        "size_bytes": old_path.stat().st_size,
                        "sha256": compute_sha256(old_path),
                        "status": "skipped_collision",
                    }
                )
            continue

        for op in active_ops:
            old_path: Path = op["old_path"]
            new_path: Path = op["new_path"]
            sha256_hash = compute_sha256(old_path)
            size_bytes = old_path.stat().st_size

            old_path.rename(new_path)
            record = {
                "timestamp": datetime.now(UTC).isoformat(),
                "module": op["module"],
                "category": op["category"],
                "old_name": op["old_name"],
                "new_name": op["new_name"],
                "type": op["type"],
                "size_bytes": size_bytes,
                "sha256": sha256_hash,
            }
            audit_records.append(record)
            executed.append(record)

    normalizer.save_audit_log(audit_records)
    console.print(
        f"[bold green]✓ {len(executed)} arquivo(s) ordenado(s) e auditado(s) em {normalizer.audit_md_path}[/bold green]"
    )
    return executed
