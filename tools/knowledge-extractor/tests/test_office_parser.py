"""Testes unitários para extração nativa de .vtt, .docx e .xlsx (office_parser)."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

import pytest

from knowledge_extractor.office_parser import (
    OfficeParseError,
    extract_docx_text,
    extract_office_or_vtt,
    extract_vtt_transcript,
    extract_xlsx_summary,
    is_office_lock_file,
    office_output_collisions,
    try_extract_office,
)


def test_extract_vtt_consolidates_speaker_turns(tmp_path: Path) -> None:
    vtt = tmp_path / "aula-01-reuniao.vtt"
    vtt.write_text(
        """WEBVTT

1
00:00:05.100 --> 00:00:08.000
<v Ana Souza>Olá pessoal,</v>

2
00:00:08.000 --> 00:00:11.500
<v Ana Souza>vamos revisar o painel de vendas.</v>

3
00:00:12.000 --> 00:00:14.000
<v Bruno Lima>Perfeito, estamos vendo a tela.</v>
""",
        encoding="utf-8",
    )
    out = extract_vtt_transcript(vtt, tmp_path / "transcricoes")
    text = out.read_text(encoding="utf-8")
    assert "[00:00:05] Ana Souza: Olá pessoal, vamos revisar o painel de vendas." in text
    assert "[00:00:12] Bruno Lima: Perfeito, estamos vendo a tela." in text
    meta = json.loads((tmp_path / "transcricoes" / "aula-01-reuniao.meta.json").read_text(encoding="utf-8"))
    assert meta["source_kind"] == "vtt"
    assert meta["turns"] == 2


def test_extract_docx_paragraphs_and_tables(tmp_path: Path) -> None:
    docx = tmp_path / "aula-02-especificacao.docx"
    doc_xml = """<?xml version="1.0" encoding="UTF-8"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    <w:p><w:r><w:t>Especificação do Relatório 2026</w:t></w:r></w:p>
    <w:tbl>
      <w:tr>
        <w:tc><w:p><w:r><w:t>Coluna</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>Regra</w:t></w:r></w:p></w:tc>
      </w:tr>
      <w:tr>
        <w:tc><w:p><w:r><w:t>Custo Total</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>Volume x Preço</w:t></w:r></w:p></w:tc>
      </w:tr>
    </w:tbl>
  </w:body>
</w:document>"""
    with zipfile.ZipFile(docx, "w") as zf:
        zf.writestr("word/document.xml", doc_xml)

    out = extract_docx_text(docx, tmp_path / "transcricoes")
    text = out.read_text(encoding="utf-8")
    assert "Especificação do Relatório 2026" in text
    assert "| Coluna | Regra |" in text
    assert "| Custo Total | Volume x Preço |" in text


def test_extract_xlsx_sheets_and_formulas(tmp_path: Path) -> None:
    xlsx = tmp_path / "aula-03-indicadores.xlsx"
    wb_xml = """<?xml version="1.0" encoding="UTF-8"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"
          xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets>
    <sheet name="Vendas_Q1" sheetId="1" r:id="rId1"/>
  </sheets>
</workbook>"""
    rels_xml = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Target="worksheets/sheet1.xml"/>
</Relationships>"""
    ss_xml = """<?xml version="1.0" encoding="UTF-8"?>
<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="2" uniqueCount="2">
  <si><t>Indicador</t></si>
  <si><t>Valor</t></si>
</sst>"""
    sh_xml = """<?xml version="1.0" encoding="UTF-8"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <dimension ref="A1:B2"/>
  <sheetData>
    <row r="1">
      <c r="A1" t="s"><v>0</v></c>
      <c r="B1" t="s"><v>1</v></c>
    </row>
    <row r="2">
      <c r="A2" t="inlineStr"><is><t>Custo_Total</t></is></c>
      <c r="B2"><f>SUM(C2:D2)</f><v>42.5</v></c>
    </row>
  </sheetData>
</worksheet>"""
    with zipfile.ZipFile(xlsx, "w") as zf:
        zf.writestr("xl/workbook.xml", wb_xml)
        zf.writestr("xl/_rels/workbook.xml.rels", rels_xml)
        zf.writestr("xl/sharedStrings.xml", ss_xml)
        zf.writestr("xl/worksheets/sheet1.xml", sh_xml)

    out = extract_office_or_vtt(xlsx, tmp_path / "transcricoes")
    assert out == extract_xlsx_summary(xlsx, tmp_path / "transcricoes")
    text = out.read_text(encoding="utf-8")
    assert "Vendas_Q1" in text
    assert "B2: =SUM(C2:D2)" in text
    assert "| Indicador | Valor |" in text


def test_extract_vtt_with_bom_and_cue_ids(tmp_path: Path) -> None:
    vtt = tmp_path / "bom.vtt"
    vtt.write_bytes(
        "\ufeffWEBVTT\n\nNOTE comentário\n\ncue-1\n00:00:01.000 --> 00:00:02.000\nSem locutor\n".encode()
    )
    out = extract_vtt_transcript(vtt, tmp_path / "t")
    text = out.read_text(encoding="utf-8")
    assert "[00:00:01] Participante: Sem locutor" in text
    assert "NOTE" not in text


def test_corrupt_docx_raises_office_parse_error(tmp_path: Path) -> None:
    bad = tmp_path / "quebrado.docx"
    bad.write_bytes(b"isto nao e um zip")
    with pytest.raises(OfficeParseError):
        extract_docx_text(bad, tmp_path / "t")


def test_docx_without_document_part_is_not_keyerror(tmp_path: Path) -> None:
    docx = tmp_path / "vazio.docx"
    with zipfile.ZipFile(docx, "w") as zf:
        zf.writestr("[Content_Types].xml", "<Types/>")
    with pytest.raises(OfficeParseError):
        extract_docx_text(docx, tmp_path / "t")


def test_try_extract_office_skips_bad_file_and_keeps_batch(tmp_path: Path) -> None:
    bad = tmp_path / "ruim.xlsx"
    bad.write_bytes(b"lixo")
    assert try_extract_office(bad, tmp_path / "t") is None
    assert not (tmp_path / "t" / "ruim.txt").exists()


def test_unsupported_extension_raises_value_error(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        extract_office_or_vtt(tmp_path / "x.pptx", tmp_path / "t")


def test_office_lock_file_detected() -> None:
    assert is_office_lock_file(Path("~$aula-01.docx"))
    assert not is_office_lock_file(Path("aula-01.docx"))


def _make_module(tmp_path: Path) -> Path:
    """Módulo mínimo com um .vtt, um .docx válido, um .docx de bloqueio e um arquivo corrompido."""
    module = tmp_path / "modulo"
    raw = module / "materiais" / "raw"
    raw.mkdir(parents=True)
    (raw / "reuniao.vtt").write_text(
        "WEBVTT\n\n00:00:01.000 --> 00:00:02.000\n<v Ana>Bom dia.</v>\n",
        encoding="utf-8",
    )
    with zipfile.ZipFile(raw / "spec.docx", "w") as zf:
        zf.writestr(
            "word/document.xml",
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            "<w:body><w:p><w:r><w:t>Texto da spec</w:t></w:r></w:p></w:body></w:document>",
        )
    (raw / "~$spec.docx").write_bytes(b"lock")
    (raw / "ruim.xlsx").write_bytes(b"lixo")
    return module


def test_pipeline_step2_extracts_office_and_survives_bad_files(tmp_path: Path) -> None:
    from knowledge_extractor.pipeline import ModulePipeline

    module = _make_module(tmp_path)
    ModulePipeline(module).run_step_2_extraction()

    out = module / "materiais" / "transcricoes"
    assert (out / "reuniao.txt").exists()
    assert "Texto da spec" in (out / "spec.txt").read_text(encoding="utf-8")
    assert not (out / "~$spec.txt").exists()
    assert not (out / "ruim.txt").exists()


def test_process_module_cli_extracts_office(tmp_path: Path) -> None:
    from click.testing import CliRunner

    from knowledge_extractor.cli import cli

    module = _make_module(tmp_path)
    res = CliRunner().invoke(cli, ["process-module", str(module)])
    assert res.exit_code == 0, res.output
    assert (module / "materiais" / "transcricoes" / "reuniao.txt").exists()
    assert (module / "materiais" / "transcricoes" / "spec.txt").exists()


def test_office_with_same_stem_as_media_does_not_collide(tmp_path: Path) -> None:
    from knowledge_extractor.pipeline import ModulePipeline

    module = tmp_path / "modulo"
    raw = module / "materiais" / "raw"
    raw.mkdir(parents=True)
    (raw / "aula.mp3").write_bytes(b"")  # mídia já transcrita (skip)
    out = module / "materiais" / "transcricoes"
    out.mkdir(parents=True)
    (out / "aula.txt").write_text("transcrição da mídia", encoding="utf-8")
    (out / "aula.srt").write_text("", encoding="utf-8")
    with zipfile.ZipFile(raw / "aula.docx", "w") as zf:
        zf.writestr("word/document.xml", "<w:document xmlns:w='x'/>")

    ModulePipeline(module).run_step_2_extraction()
    assert (out / "aula.txt").read_text(encoding="utf-8") == "transcrição da mídia"


def test_catalog_lists_raw_kinds_in_insumos(tmp_path: Path) -> None:
    from knowledge_extractor.catalog_sync import CatalogSynchronizer

    mod = tmp_path / "01-teste"
    raw = mod / "materiais" / "raw"
    raw.mkdir(parents=True)
    (raw / "aula-01-intro.mp4").write_bytes(b"v")
    (raw / "aula-01-intro.docx").write_bytes(b"d")
    (raw / "aula-02-dados.xlsx").write_bytes(b"x")

    cat = CatalogSynchronizer().sync_module_catalog(mod)
    assert cat is not None
    content = cat.read_text(encoding="utf-8")
    assert "DOCX/Vídeo" in content
    assert "XLSX" in content


def _corrupt_member(path: Path, mode: str) -> None:
    """Estraga um .docx/.xlsx válido: 'crc' (CRC-32), 'enc' (flag de criptografia) ou 'comp' (compressão)."""
    data = bytearray(path.read_bytes())
    i = data.find(b"PK\x03\x04")
    j = data.find(b"PK\x01\x02")
    if mode == "crc":
        k = data.find(b"<w:document")
        if k < 0:
            k = data.find(b"<workbook")
        data[k + 3] ^= 0xFF
    elif mode == "enc":
        data[i + 6] |= 1
        data[j + 8] |= 1
    elif mode == "comp":
        data[i + 8] = 99
        data[j + 10] = 99
    path.write_bytes(bytes(data))


def _valid_docx(path: Path) -> Path:
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr(
            "word/document.xml",
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            "<w:body><w:p><w:r><w:t>Texto</w:t></w:r></w:p></w:body></w:document>",
        )
    return path


@pytest.mark.parametrize("mode", ["crc", "enc", "comp"])
def test_damaged_zip_member_becomes_office_parse_error(tmp_path: Path, mode: str) -> None:
    docx = _valid_docx(tmp_path / "danificado.docx")
    _corrupt_member(docx, mode)
    with pytest.raises(OfficeParseError):
        extract_docx_text(docx, tmp_path / "t")
    assert try_extract_office(docx, tmp_path / "t") is None


def test_pipeline_continues_after_encrypted_or_corrupt_member(tmp_path: Path) -> None:
    from knowledge_extractor.pipeline import ModulePipeline

    module = tmp_path / "modulo"
    raw = module / "materiais" / "raw"
    raw.mkdir(parents=True)
    _corrupt_member(_valid_docx(raw / "aaa-bloqueado.docx"), "enc")
    _valid_docx(raw / "zzz-bom.docx")
    ModulePipeline(module).run_step_2_extraction()
    out = module / "materiais" / "transcricoes"
    assert not (out / "aaa-bloqueado.txt").exists()
    assert (out / "zzz-bom.txt").exists()


def _xlsx(path: Path) -> Path:
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr(
            "xl/workbook.xml",
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheets/></workbook>',
        )
        zf.writestr(
            "xl/_rels/workbook.xml.rels",
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>',
        )
    return path


def test_office_output_collisions_keeps_first_alphabetically(tmp_path: Path) -> None:
    a = tmp_path / "aula.docx"
    b = tmp_path / "aula.xlsx"
    c = tmp_path / "outra.docx"
    assert office_output_collisions([b, a, c]) == {b}


def test_docx_and_xlsx_same_stem_do_not_overwrite_each_other(tmp_path: Path) -> None:
    from knowledge_extractor.pipeline import ModulePipeline

    module = tmp_path / "modulo"
    raw = module / "materiais" / "raw"
    raw.mkdir(parents=True)
    _valid_docx(raw / "aula-01.docx")
    _xlsx(raw / "aula-01.xlsx")
    ModulePipeline(module).run_step_2_extraction()
    text = (module / "materiais" / "transcricoes" / "aula-01.txt").read_text(encoding="utf-8")
    assert "Extração Estruturada DOCX" in text


def test_process_module_docx_and_xlsx_same_stem(tmp_path: Path) -> None:
    from click.testing import CliRunner

    from knowledge_extractor.cli import cli

    module = tmp_path / "modulo"
    raw = module / "materiais" / "raw"
    raw.mkdir(parents=True)
    _valid_docx(raw / "aula-01.docx")
    _xlsx(raw / "aula-01.xlsx")
    res = CliRunner().invoke(cli, ["process-module", str(module)])
    assert res.exit_code == 0, res.output
    text = (module / "materiais" / "transcricoes" / "aula-01.txt").read_text(encoding="utf-8")
    assert "Extração Estruturada DOCX" in text


def test_catalog_ignores_office_lock_files(tmp_path: Path) -> None:
    from knowledge_extractor.catalog_sync import CatalogSynchronizer

    mod = tmp_path / "01-teste"
    raw = mod / "materiais" / "raw"
    raw.mkdir(parents=True)
    (raw / "spec.docx").write_bytes(b"d")
    (raw / "~$spec.docx").write_bytes(b"lock")
    cat = CatalogSynchronizer().sync_module_catalog(mod)
    assert cat is not None
    assert "~$" not in cat.read_text(encoding="utf-8")
