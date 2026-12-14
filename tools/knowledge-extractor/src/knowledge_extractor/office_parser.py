"""Extração estruturada nativa de artefatos corporativos (.vtt, .docx, .xlsx) usando stdlib."""

from __future__ import annotations

import contextlib
import logging
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
import zlib
from pathlib import Path

from rich.console import Console

from knowledge_extractor.errors import describe
from knowledge_extractor.language import detect_text_language, write_meta

if sys.platform == "win32":
    # Console legado sem reconfigure (ou stream redirecionado): segue com o encoding padrão.
    with contextlib.suppress(AttributeError, OSError, ValueError):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")

console = Console(highlight=False)
log = logging.getLogger(__name__)

OFFICE_EXTENSIONS: frozenset[str] = frozenset({".vtt", ".docx", ".xlsx"})

#: Erros de leitura de um zip OOXML danificado, criptografado ou com compressão não suportada.
#: ``NotImplementedError`` (compressão não suportada) é subclasse de ``RuntimeError`` (zip criptografado).
_ZIP_READ_ERRORS: tuple[type[Exception], ...] = (
    zipfile.BadZipFile,
    RuntimeError,
    EOFError,
    zlib.error,
)


class OfficeParseError(Exception):
    """Arquivo .docx/.xlsx corrompido ou fora do formato OOXML esperado."""


def is_office_lock_file(path: Path) -> bool:
    """Arquivo temporário de bloqueio do Office (``~$nome.docx``), criado com o documento aberto."""
    return path.name.startswith("~$")


def _open_zip(path: Path) -> zipfile.ZipFile:
    """Abre o zip OOXML; arquivo que não é zip válido vira OfficeParseError."""
    try:
        return zipfile.ZipFile(path)
    except _ZIP_READ_ERRORS as exc:
        raise OfficeParseError(f"{path.name} não é um arquivo OOXML válido ({exc})") from exc


def _read_member(zf: zipfile.ZipFile, name: str) -> bytes:
    """Lê um membro do zip OOXML; ausência, CRC inválido, criptografia etc. viram OfficeParseError."""
    try:
        return zf.read(name)
    except KeyError as exc:
        raise OfficeParseError(f"parte '{name}' ausente no arquivo") from exc
    except _ZIP_READ_ERRORS as exc:
        raise OfficeParseError(f"parte '{name}' ilegível ({type(exc).__name__}: {exc})") from exc


def _parse_xml(data: bytes, what: str) -> ET.Element:
    try:
        return ET.fromstring(data)
    except ET.ParseError as exc:
        raise OfficeParseError(f"XML inválido em {what}: {exc}") from exc


def extract_vtt_transcript(vtt_path: Path, output_dir: Path) -> Path:
    """Converte WebVTT (ex.: Microsoft Teams) em transcrição diarizada .txt + .meta.json."""
    vtt_path = Path(vtt_path).resolve()
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    raw = vtt_path.read_text(encoding="utf-8-sig", errors="replace")
    blocks = re.split(r"\r?\n\r?\n+", raw.strip())
    merged: list[tuple[str, str, str]] = []

    for blk in blocks:
        lines = [ln.strip() for ln in blk.splitlines() if ln.strip()]
        if not lines or lines[0].startswith("WEBVTT"):
            continue
        ts_line = next((ln for ln in lines if "-->" in ln), None)
        if not ts_line:
            continue
        start_ts = ts_line.split("-->")[0].strip().split(".")[0]
        ts_idx = lines.index(ts_line)
        body = " ".join(lines[ts_idx + 1 :])
        m_v = re.match(r"<v\s+([^>]+)>(.*?)(?:</v>)?$", body, flags=re.DOTALL)
        if m_v:
            speaker = m_v.group(1).strip()
            text = re.sub(r"</?v[^>]*>", "", m_v.group(2)).strip()
        else:
            speaker = "Participante"
            text = re.sub(r"<[^>]+>", "", body).strip()
        if not text:
            continue
        if merged and merged[-1][1] == speaker:
            prev_ts, prev_spk, prev_txt = merged[-1]
            merged[-1] = (prev_ts, prev_spk, f"{prev_txt} {text}")
        else:
            merged.append((start_ts, speaker, text))

    out_txt = output_dir / f"{vtt_path.stem}.txt"
    header = [
        f"# Transcrição Diarizada (WebVTT): {vtt_path.name}",
        f"# Total de turnos consolidados: {len(merged)}",
        "",
    ]
    body_lines = [f"[{ts}] {spk}: {txt}" for ts, spk, txt in merged]
    full_text = "\n".join(header + body_lines) + "\n"
    out_txt.write_text(full_text, encoding="utf-8")

    lang, prob = detect_text_language(full_text)
    write_meta(
        out_txt,
        {
            "source": vtt_path.name,
            "source_kind": "vtt",
            "language": lang,
            "language_probability": prob,
            "language_mode": "offline-heuristic",
            "turns": len(merged),
            "output_language": "pt-BR",
        },
    )
    console.print(
        f"[bold green][OK] Transcrição VTT extraída:[/bold green] [blue]{out_txt.name}[/blue] ({len(merged)} turnos)"
    )
    return out_txt


def extract_docx_text(docx_path: Path, output_dir: Path) -> Path:
    """Extrai parágrafos e tabelas de documento .docx para .txt estruturado + .meta.json."""
    docx_path = Path(docx_path).resolve()
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    lines: list[str] = [f"# Extração Estruturada DOCX: {docx_path.name}", ""]
    img_count = 0

    with _open_zip(docx_path) as zf:
        img_count = sum(1 for n in zf.namelist() if n.startswith("word/media/"))
        root = _parse_xml(_read_member(zf, "word/document.xml"), "word/document.xml")
        body = root.find("w:body", ns)
        if body is not None:
            for child in body:
                tag = child.tag.split("}")[-1]
                if tag == "p":
                    texts = [t.text for t in child.findall(".//w:t", ns) if t.text]
                    p_txt = "".join(texts).strip()
                    if not p_txt:
                        continue
                    p_style = child.find(".//w:pStyle", ns)
                    style_val = (
                        p_style.attrib.get(f"{{{ns['w']}}}val", "")
                        if p_style is not None
                        else ""
                    )
                    if "Heading1" in style_val or "Titulo1" in style_val:
                        lines.append(f"\n## {p_txt}")
                    elif "Heading" in style_val or "Titulo" in style_val:
                        lines.append(f"\n### {p_txt}")
                    else:
                        lines.append(p_txt)
                elif tag == "tbl":
                    rows_md: list[list[str]] = []
                    for tr in child.findall(".//w:tr", ns):
                        cells: list[str] = []
                        for tc in tr.findall("./w:tc", ns):
                            c_txt = " ".join(
                                "".join(
                                    t.text for t in p.findall(".//w:t", ns) if t.text
                                ).strip()
                                for p in tc.findall(".//w:p", ns)
                            ).strip()
                            cells.append(c_txt.replace("|", "/"))
                        if any(cells):
                            rows_md.append(cells)
                    if rows_md:
                        cols = max(len(r) for r in rows_md)
                        norm = [r + [""] * (cols - len(r)) for r in rows_md]
                        lines.append("")
                        lines.append("| " + " | ".join(norm[0]) + " |")
                        lines.append("| " + " | ".join(["---"] * cols) + " |")
                        for r in norm[1:]:
                            lines.append("| " + " | ".join(r) + " |")
                        lines.append("")

    out_txt = output_dir / f"{docx_path.stem}.txt"
    full_text = "\n".join(lines) + "\n"
    out_txt.write_text(full_text, encoding="utf-8")

    lang, prob = detect_text_language(full_text)
    write_meta(
        out_txt,
        {
            "source": docx_path.name,
            "source_kind": "docx",
            "language": lang,
            "language_probability": prob,
            "language_mode": "offline-heuristic",
            "embedded_images": img_count,
            "output_language": "pt-BR",
        },
    )
    console.print(
        f"[bold green][OK] Documento DOCX extraído:[/bold green] [blue]{out_txt.name}[/blue]"
    )
    return out_txt


def _col_letters_to_idx(cell_ref: str) -> int:
    letters = "".join(ch for ch in cell_ref if ch.isalpha())
    idx = 0
    for ch in letters:
        idx = idx * 26 + (ord(ch.upper()) - ord("A") + 1)
    return max(0, idx - 1)


def extract_xlsx_summary(
    xlsx_path: Path,
    output_dir: Path,
    max_sample_rows: int = 35,
    max_cols: int = 24,
) -> Path:
    """Extrai inventário de abas, fórmulas e amostra estrutural de planilha .xlsx para .txt."""
    xlsx_path = Path(xlsx_path).resolve()
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    ns_main = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    ns_rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    lines: list[str] = [
        f"# Extração Estruturada de Planilha Excel: {xlsx_path.name}",
        "",
    ]
    sheet_summaries: list[dict[str, object]] = []

    with _open_zip(xlsx_path) as zf:
        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            ss_root = _parse_xml(
                _read_member(zf, "xl/sharedStrings.xml"), "xl/sharedStrings.xml"
            )
            for si in ss_root.findall(f"{{{ns_main}}}si"):
                txt = "".join(t.text or "" for t in si.findall(f".//{{{ns_main}}}t"))
                shared_strings.append(txt.strip())

        wb_root = _parse_xml(_read_member(zf, "xl/workbook.xml"), "xl/workbook.xml")
        rels_root = _parse_xml(
            _read_member(zf, "xl/_rels/workbook.xml.rels"), "xl/_rels/workbook.xml.rels"
        )
        rel_map = {
            rel.attrib["Id"]: rel.attrib["Target"].lstrip("/")
            for rel in rels_root
            if "Id" in rel.attrib and "Target" in rel.attrib
        }

        sheets_el = wb_root.find(f"{{{ns_main}}}sheets")
        sheets = list(sheets_el) if sheets_el is not None else []
        lines.append(f"**Total de Abas (Worksheets):** {len(sheets)}")
        lines.append("")

        for sh in sheets:
            sh_name = sh.attrib.get("name", "Sheet")
            rid = sh.attrib.get(f"{{{ns_rel}}}id", "")
            target = rel_map.get(rid, "")
            if target and not target.startswith("xl/"):
                target = f"xl/{target}"
            if target not in zf.namelist():
                continue

            sh_root = _parse_xml(_read_member(zf, target), target)
            dim_el = sh_root.find(f"{{{ns_main}}}dimension")
            dim_ref = dim_el.attrib.get("ref", "?") if dim_el is not None else "?"

            rows_el = sh_root.findall(f".//{{{ns_main}}}sheetData/{{{ns_main}}}row")
            total_rows = len(rows_el)
            extracted_rows: list[list[str]] = []
            formulas_found: list[str] = []

            for r_el in rows_el:
                if len(extracted_rows) >= max_sample_rows and len(formulas_found) >= 25:
                    break
                row_vals: dict[int, str] = {}
                for c_el in r_el.findall(f"{{{ns_main}}}c"):
                    ref = c_el.attrib.get("r", "A1")
                    c_idx = _col_letters_to_idx(ref)
                    if c_idx >= max_cols:
                        continue
                    c_type = c_el.attrib.get("t", "")
                    f_el = c_el.find(f"{{{ns_main}}}f")
                    v_el = c_el.find(f"{{{ns_main}}}v")
                    is_el = c_el.find(f"{{{ns_main}}}is")

                    if f_el is not None and f_el.text and len(formulas_found) < 25:
                        formulas_found.append(f"{ref}: ={f_el.text.strip()}")

                    val = ""
                    if c_type == "s" and v_el is not None and v_el.text is not None:
                        with contextlib.suppress(ValueError):
                            s_idx = int(v_el.text)
                            if 0 <= s_idx < len(shared_strings):
                                val = shared_strings[s_idx]
                    elif c_type == "inlineStr" and is_el is not None:
                        val = "".join(
                            t.text or "" for t in is_el.findall(f".//{{{ns_main}}}t")
                        )
                    elif v_el is not None and v_el.text is not None:
                        val = v_el.text.strip()
                    elif f_el is not None and f_el.text:
                        val = f"={f_el.text.strip()}"

                    val = re.sub(r"\s+", " ", val).strip().replace("|", "/")
                    if len(val) > 80:
                        val = val[:77] + "..."
                    if val:
                        row_vals[c_idx] = val

                if row_vals and len(extracted_rows) < max_sample_rows:
                    hi = max(row_vals.keys()) + 1
                    extracted_rows.append([row_vals.get(i, "") for i in range(hi)])

            lines.append(
                f"## Aba: `{sh_name}` (Dimensão: `{dim_ref}` · Linhas preenchidas: {total_rows})"
            )
            if formulas_found:
                lines.append("\n### Fórmulas Excel Detectadas (Amostra):")
                for fm in formulas_found[:15]:
                    lines.append(f"- `{fm}`")
            if extracted_rows:
                cols = max(len(r) for r in extracted_rows)
                norm = [r + [""] * (cols - len(r)) for r in extracted_rows]
                lines.append(
                    f"\n### Cabeçalho e Amostra Estrutural (até {len(norm)} linhas):"
                )
                lines.append("| " + " | ".join(norm[0]) + " |")
                lines.append("| " + " | ".join(["---"] * cols) + " |")
                for r in norm[1:]:
                    lines.append("| " + " | ".join(r) + " |")
            else:
                lines.append("*(Aba vazia)*")
            lines.append("")
            sheet_summaries.append(
                {"sheet": sh_name, "dimension": dim_ref, "rows": total_rows}
            )

    out_txt = output_dir / f"{xlsx_path.stem}.txt"
    full_text = "\n".join(lines) + "\n"
    out_txt.write_text(full_text, encoding="utf-8")

    lang, prob = detect_text_language(full_text)
    write_meta(
        out_txt,
        {
            "source": xlsx_path.name,
            "source_kind": "xlsx",
            "language": lang,
            "language_probability": prob,
            "language_mode": "offline-heuristic",
            "sheets": sheet_summaries,
            "output_language": "pt-BR",
        },
    )
    console.print(
        f"[bold green][OK] Planilha XLSX extraída:[/bold green] [blue]{out_txt.name}[/blue] ({len(sheet_summaries)} aba(s))"
    )
    return out_txt


def extract_office_or_vtt(file_path: Path, output_dir: Path) -> Path:
    """Despacha extração para .vtt, .docx ou .xlsx."""
    ext = file_path.suffix.lower()
    if ext == ".vtt":
        return extract_vtt_transcript(file_path, output_dir)
    if ext == ".docx":
        return extract_docx_text(file_path, output_dir)
    if ext == ".xlsx":
        return extract_xlsx_summary(file_path, output_dir)
    raise ValueError(f"Extensão não suportada por office_parser: {ext}")


def try_extract_office(file_path: Path, output_dir: Path) -> Path | None:
    """Como :func:`extract_office_or_vtt`, mas um arquivo ruim não derruba o lote.

    Falhas de arquivo (corrompido, bloqueado, ilegível) viram aviso e ``None``;
    erros de programação continuam propagando.
    """
    try:
        return extract_office_or_vtt(file_path, output_dir)
    except (OfficeParseError, OSError) as exc:
        log.warning("%s não extraído (%s)", file_path.name, describe(exc))
        console.print(
            f"[yellow]Aviso: {file_path.name} não extraído ({type(exc).__name__}: {exc}).[/yellow]"
        )
        return None


def office_output_collisions(files: list[Path]) -> set[Path]:
    """Arquivos .docx/.xlsx/.vtt que dividem o mesmo nome-base com outro arquivo Office.

    Todos gravam ``<stem>.txt``; sem isto, o último processado sobrescreveria o anterior.
    Mantém o primeiro em ordem alfabética e devolve os demais (a ignorar, com aviso).
    """
    seen: set[str] = set()
    dupes: set[Path] = set()
    for f in sorted(files, key=lambda p: p.name):
        if f.suffix.lower() not in OFFICE_EXTENSIONS or is_office_lock_file(f):
            continue
        key = f.stem.casefold()
        if key in seen:
            dupes.add(f)
        else:
            seen.add(key)
    return dupes
