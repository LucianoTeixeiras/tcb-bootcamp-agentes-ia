"""Testes unitários do ordenador automático de arquivos (file_orderer)."""

from __future__ import annotations

import os
from pathlib import Path

from click.testing import CliRunner

from knowledge_extractor.cli import cli
from knowledge_extractor.file_orderer import (
    execute_module_ordering,
    parse_ementa_section,
    plan_module_ordering,
)


def test_parse_google_skills_and_match_pdfs_and_mp4(tmp_path: Path) -> None:
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "ementa-disciplinas.md").write_text(
        """# Ementa

## Curso 01 — `01-gen-ai-beyond-the-chatbot` (`1h 30m`)

- **Atividades:**
  1. **Course introduction**
     - `Executive introduction` *(vídeo)*
  2. **Introduction to gen AI for businesses**
     - `Introduction to Gen AI: Beyond the Chatbot`
     - `The business impact of generative AI`
     - `Quiz 1` *(obrigatório)*
  3. **Introduction to gen AI foundations**
     - `Foundations of gen AI`
     - `Quiz 2` *(obrigatório)*
  4. **Gen AI strategy**
     - `The AI-first company`
     - `Building a successful gen AI strategy`
  6. **Your Next Steps**
     - `Completion` *(badge)*
""",
        encoding="utf-8",
    )

    mod = tmp_path / "modules" / "01-gen-ai-beyond-the-chatbot"
    raw = mod / "materiais" / "raw"
    trans = mod / "materiais" / "transcricoes"
    raw.mkdir(parents=True)
    trans.mkdir(parents=True)

    (
        raw
        / "doc-gen-ai-strategy-building-a-successful-gen-ai-strategy-_-google-skills.pdf"
    ).write_bytes(b"pdf-strat")
    (raw / "midia-building-a-successful-gen-ai-strategy-intro.mp4").write_bytes(
        b"mp4-strat"
    )
    (trans / "midia-building-a-successful-gen-ai-strategy-intro.txt").write_text(
        "transcricao", encoding="utf-8"
    )
    (
        raw / "doc-introducao-as-bases-de-ia-geral-quiz-2-_-google-skills.pdf"
    ).write_bytes(b"pdf-q2")
    (raw / "1726669691512-attachment.pdf").write_bytes(b"unknown")

    ops, unmatched, source = plan_module_ordering(mod, tmp_path)
    assert source == tmp_path / "docs" / "ementa-disciplinas.md"
    raw_ops = {op["old_name"]: op["new_name"] for op in ops if op["category"] == "raw"}
    assert (
        raw_ops[
            "doc-gen-ai-strategy-building-a-successful-gen-ai-strategy-_-google-skills.pdf"
        ]
        == "aula-04-02-building-a-successful-gen-ai-strategy.pdf"
    )
    assert (
        raw_ops["midia-building-a-successful-gen-ai-strategy-intro.mp4"]
        == "aula-04-02-building-a-successful-gen-ai-strategy.mp4"
    )
    assert (
        raw_ops["doc-introducao-as-bases-de-ia-geral-quiz-2-_-google-skills.pdf"]
        == "aula-03-02-quiz-2.pdf"
    )
    assert [u["file"] for u in unmatched] == ["1726669691512-attachment.pdf"]

    # Aplica de fato e verifica renomeação sincronizada da transcrição + idempotência
    executed = execute_module_ordering(mod, tmp_path, dry_run=False)
    assert len(executed) == 4  # 3 raw + 1 transcript
    assert (raw / "aula-04-02-building-a-successful-gen-ai-strategy.pdf").exists()
    assert (raw / "aula-04-02-building-a-successful-gen-ai-strategy.mp4").exists()
    assert (trans / "aula-04-02-building-a-successful-gen-ai-strategy.txt").exists()
    assert (raw / "1726669691512-attachment.pdf").exists()

    # Segunda execução é idempotente (não tenta renomear arquivos já ordenados)
    ops_again, unmatched_again, _ = plan_module_ordering(mod, tmp_path)
    assert ops_again == []
    assert [u["file"] for u in unmatched_again] == ["1726669691512-attachment.pdf"]


def test_parse_rocketseat_and_youtube_table_formats() -> None:
    rocketseat_entries = parse_ementa_section(
        """### Capítulo 1 — Contextualizando LLMs *(4 aulas)*
- `01-01 - O que sao LLMs.mp4` (`00:01:57`)
- `01-02 - Limitacoes dos LLMs.mp4` (`00:03:37`)
"""
    )
    assert [(e.prefix, e.title) for e in rocketseat_entries] == [
        ("01-01", "O que sao LLMs"),
        ("01-02", "Limitacoes dos LLMs"),
    ]

    yt_entries = parse_ementa_section(
        """| # Playlist | Título | Duração |
| :---: | :--- | :---: |
| 02 | What are AI agents? | `05:57` |
| 03 | Which AI agent framework to use | `08:21` |
"""
    )
    assert [(e.prefix, e.title) for e in yt_entries] == [
        ("02", "What are AI agents?"),
        ("03", "Which AI agent framework to use"),
    ]


def test_collision_same_extension_gets_numeric_suffix(tmp_path: Path) -> None:
    mod = tmp_path / "modules" / "01-mod"
    raw = mod / "materiais" / "raw"
    portal = mod / "portal"
    raw.mkdir(parents=True)
    portal.mkdir(parents=True)
    (portal / "ordem.txt").write_text("01 | Arquitetura RAG\n", encoding="utf-8")
    (raw / "arquitetura-rag-slides.pdf").write_bytes(b"a")
    (raw / "arquitetura-rag-resumo.pdf").write_bytes(b"b")

    ops, _, _ = plan_module_ordering(mod, tmp_path)
    targets = sorted(op["new_name"] for op in ops)
    assert targets == [
        "aula-01-arquitetura-rag-2.pdf",
        "aula-01-arquitetura-rag.pdf",
    ]


def test_by_mtime_orders_chronologically_via_cli(
    tmp_path: Path, monkeypatch
) -> None:
    mod = tmp_path / "modules" / "01-mod"
    raw = mod / "materiais" / "raw"
    raw.mkdir(parents=True)
    f_second = raw / "aaa-segundo.pdf"
    f_first = raw / "zzz-primeiro.mp4"
    f_second.write_bytes(b"2")
    f_first.write_bytes(b"1")
    os.utime(f_first, (1000, 1000))
    os.utime(f_second, (2000, 2000))

    monkeypatch.chdir(tmp_path)
    res = CliRunner().invoke(
        cli, ["order-files", str(mod), "--by-mtime", "--apply"]
    )
    assert res.exit_code == 0, res.output
    assert (raw / "aula-01-zzz-primeiro.mp4").exists()
    assert (raw / "aula-02-aaa-segundo.pdf").exists()


def test_orderer_enriches_generic_numbered_filenames_from_catalog(
    tmp_path: Path,
) -> None:
    mod = tmp_path / "modules" / "01-mod"
    raw = mod / "materiais" / "raw"
    portal = mod / "portal"
    raw.mkdir(parents=True)
    portal.mkdir(parents=True)
    (portal / "ordem.txt").write_text(
        "01 | Executive introduction\n02 | What are AI agents?\n",
        encoding="utf-8",
    )
    (raw / "aula-01.mp4").write_bytes(b"1")
    (raw / "aula-02-what-are-ai-agents.mp4").write_bytes(b"2")

    ops, unmatched, _ = plan_module_ordering(mod, tmp_path)
    assert unmatched == []
    assert [(op["old_name"], op["new_name"]) for op in ops] == [
        ("aula-01.mp4", "aula-01-executive-introduction.mp4")
    ]


def test_parse_ementa_extracts_durations_from_tables_and_lists() -> None:
    table_entries = parse_ementa_section(
        """| # | Título | Duração | Observação |
| :---: | :--- | :---: | :--- |
| 01 | Bem-vindo(a) à formação Microsoft Fabric | 01:42 | Vídeo |
| 02 | O que é o Microsoft Fabric? Visão geral | 03:47 | Vídeo |
"""
    )
    assert [(e.prefix, e.duration_seconds) for e in table_entries] == [
        ("01", 102),
        ("02", 227),
    ]

    list_entries = parse_ementa_section(
        """### Capítulo 1 — Contextualizando LLMs
- `01-01 - O que sao LLMs.mp4` (`00:01:57`)
- `01-02 - Limitacoes dos LLMs.mp4` (`00:03:37`)
"""
    )
    assert [(e.prefix, e.duration_seconds) for e in list_entries] == [
        ("01-01", 117),
        ("01-02", 217),
    ]


def test_course_title_copies_match_by_duration_and_sync_note(
    tmp_path: Path, monkeypatch
) -> None:
    import knowledge_extractor.file_orderer as fo

    (tmp_path / "course.yaml").write_text(
        'version: "1.0"\ncourse:\n  id: "udemy-fabric"\n  title: "Microsoft Fabric - A Formação Completa 2026"\n',
        encoding="utf-8",
    )
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "ementa-disciplinas.md").write_text(
        """# Ementa

## Módulo 01 — `01-introducao-ao-microsoft-fabric`

| # | Título da Aula no Portal | Duração | Observação |
| :---: | :--- | :---: | :--- |
| 01 | Bem-vindo(a) à formação Microsoft Fabric | 01:42 | Vídeo |
| 02 | O que é o Microsoft Fabric? Visão geral | 03:47 | Vídeo |
""",
        encoding="utf-8",
    )

    mod = tmp_path / "modules" / "01-introducao-ao-microsoft-fabric"
    raw = mod / "materiais" / "raw"
    trans = mod / "materiais" / "transcricoes"
    aulas = mod / "aulas"
    raw.mkdir(parents=True)
    trans.mkdir(parents=True)
    aulas.mkdir(parents=True)

    (raw / "aula-01-bem-vindoa-a-formacao-microsoft-fabric.mp4").write_bytes(b"v1")
    v2 = raw / "midia-microsoft-fabric-a-formacao-completa-2026-1.mp4"
    v2.write_bytes(b"v2")
    (trans / "midia-microsoft-fabric-a-formacao-completa-2026-1.txt").write_text(
        "transcricao", encoding="utf-8"
    )
    (aulas / "aula-midia-microsoft-fabric-a-formacao-completa-2026-1.md").write_text(
        "# Nota", encoding="utf-8"
    )

    monkeypatch.setattr(
        fo,
        "_extract_file_metadata",
        lambda p: fo.FileMetadata(duration_seconds=227.4)
        if p == v2
        else fo.FileMetadata(),
    )

    ops, unmatched, _ = plan_module_ordering(mod, tmp_path)
    assert unmatched == []
    by_cat = {(op["category"], op["old_name"]): op["new_name"] for op in ops}
    assert by_cat[
        ("raw", "midia-microsoft-fabric-a-formacao-completa-2026-1.mp4")
    ] == "aula-02-o-que-e-o-microsoft-fabric-visao-geral.mp4"
    assert by_cat[
        ("transcript", "midia-microsoft-fabric-a-formacao-completa-2026-1.txt")
    ] == "aula-02-o-que-e-o-microsoft-fabric-visao-geral.txt"
    assert by_cat[
        ("note", "aula-midia-microsoft-fabric-a-formacao-completa-2026-1.md")
    ] == "aula-02-o-que-e-o-microsoft-fabric-visao-geral.md"


def test_single_course_title_copy_does_not_false_match_lecture_1(
    tmp_path: Path, monkeypatch
) -> None:
    import knowledge_extractor.file_orderer as fo

    (tmp_path / "course.yaml").write_text(
        'version: "1.0"\ncourse:\n  id: "udemy-fabric"\n  title: "Microsoft Fabric - A Formação Completa 2026"\n',
        encoding="utf-8",
    )
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "ementa-disciplinas.md").write_text(
        """# Ementa

## Módulo 01 — `01-introducao-ao-microsoft-fabric`

| # | Título da Aula no Portal | Duração |
| :---: | :--- | :---: |
| 01 | Bem-vindo(a) à formação Microsoft Fabric | 01:42 |
| 02 | O que é o Microsoft Fabric? Visão geral | 03:47 |
""",
        encoding="utf-8",
    )

    mod = tmp_path / "modules" / "01-introducao-ao-microsoft-fabric"
    raw = mod / "materiais" / "raw"
    raw.mkdir(parents=True)
    only_v2 = raw / "Microsoft Fabric - A Formação Completa 2026.mp4"
    only_v2.write_bytes(b"v2-only")

    monkeypatch.setattr(
        fo,
        "_extract_file_metadata",
        lambda p: fo.FileMetadata(duration_seconds=227.1),
    )

    ops, unmatched, _ = plan_module_ordering(mod, tmp_path)
    assert unmatched == []
    assert [(op["old_name"], op["new_name"]) for op in ops] == [
        (
            "Microsoft Fabric - A Formação Completa 2026.mp4",
            "aula-02-o-que-e-o-microsoft-fabric-visao-geral.mp4",
        )
    ]


def test_embedded_video_and_pdf_metadata_titles_match_catalog(
    tmp_path: Path, monkeypatch
) -> None:
    from pypdf import PdfWriter

    import knowledge_extractor.file_orderer as fo

    mod = tmp_path / "modules" / "04-ingestao"
    raw = mod / "materiais" / "raw"
    portal = mod / "portal"
    raw.mkdir(parents=True)
    portal.mkdir(parents=True)
    (portal / "ordem.txt").write_text(
        "01 | Criar um Lakehouse Bronze | 04:12\n"
        "02 | Limpar e transformar dados com Spark SQL | 08:45\n",
        encoding="utf-8",
    )

    opaque_mp4 = raw / "54324765.mp4"
    opaque_mp4.write_bytes(b"fake-mp4")

    # PDF real com metadado /Title embutido (sem mocks)
    opaque_pdf = raw / "1726669691512-attachment.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    writer.add_metadata({"/Title": "Limpar e transformar dados com Spark SQL"})
    with open(opaque_pdf, "wb") as fh:
        writer.write(fh)

    real_extract = fo._extract_file_metadata

    def fake_extract(path: Path) -> fo.FileMetadata:
        if path == opaque_mp4:
            return fo.FileMetadata(title="Criar um Lakehouse Bronze")
        return real_extract(path)

    monkeypatch.setattr(fo, "_extract_file_metadata", fake_extract)

    ops, unmatched, _ = plan_module_ordering(mod, tmp_path)
    assert unmatched == []
    raw_ops = {op["old_name"]: op["new_name"] for op in ops if op["category"] == "raw"}
    assert raw_ops["54324765.mp4"] == "aula-01-criar-um-lakehouse-bronze.mp4"
    assert (
        raw_ops["1726669691512-attachment.pdf"]
        == "aula-02-limpar-e-transformar-dados-com-spark-sql.pdf"
    )


def test_generic_numbered_variants_and_transcript_tiebreak(
    tmp_path: Path, monkeypatch
) -> None:
    import knowledge_extractor.file_orderer as fo

    mod = tmp_path / "modules" / "10-pipelines"
    raw = mod / "materiais" / "raw"
    trans = mod / "materiais" / "transcricoes"
    portal = mod / "portal"
    raw.mkdir(parents=True)
    trans.mkdir(parents=True)
    portal.mkdir(parents=True)
    (portal / "ordem.txt").write_text(
        "01 | Apresentação dos dados de origem | 04:04\n"
        "02 | Testar os notebooks da arquitetura em medallion | 04:05\n"
        "03 | Agendar a execução automática de um pipeline | 02:57\n",
        encoding="utf-8",
    )

    (raw / "midia-03.mp4").write_bytes(b"v3")
    tied_vid = raw / "videoplayback.mp4"
    tied_vid.write_bytes(b"v2")
    (trans / "videoplayback.txt").write_text(
        "Nesta aula vamos testar os notebooks da arquitetura em medallion no Fabric.",
        encoding="utf-8",
    )

    monkeypatch.setattr(
        fo,
        "_extract_file_metadata",
        lambda p: fo.FileMetadata(duration_seconds=244.5)
        if p == tied_vid
        else fo.FileMetadata(),
    )

    ops, unmatched, _ = plan_module_ordering(mod, tmp_path)
    assert unmatched == []
    raw_ops = {op["old_name"]: op["new_name"] for op in ops if op["category"] == "raw"}
    assert (
        raw_ops["midia-03.mp4"]
        == "aula-03-agendar-a-execucao-automatica-de-um-pipeline.mp4"
    )
    assert (
        raw_ops["videoplayback.mp4"]
        == "aula-02-testar-os-notebooks-da-arquitetura-em-medallion.mp4"
    )


def test_duration_tie_without_transcript_goes_to_unmatched(
    tmp_path: Path, monkeypatch
) -> None:
    import knowledge_extractor.file_orderer as fo

    mod = tmp_path / "modules" / "10-pipelines"
    raw = mod / "materiais" / "raw"
    portal = mod / "portal"
    raw.mkdir(parents=True)
    portal.mkdir(parents=True)
    (portal / "ordem.txt").write_text(
        "01 | Apresentação dos dados de origem | 04:04\n"
        "02 | Testar os notebooks da arquitetura em medallion | 04:05\n",
        encoding="utf-8",
    )

    v1 = raw / "videoplayback-1.mp4"
    v2 = raw / "videoplayback-2.mp4"
    v1.write_bytes(b"v1")
    v2.write_bytes(b"v2")

    monkeypatch.setattr(
        fo,
        "_extract_file_metadata",
        lambda p: fo.FileMetadata(duration_seconds=245.0),
    )

    ops, unmatched, _ = plan_module_ordering(mod, tmp_path)
    assert ops == []
    assert [u["file"] for u in unmatched] == [
        "videoplayback-1.mp4",
        "videoplayback-2.mp4",
    ]
    for item in unmatched:
        assert "empate de duração: 01, 02" in item["reason"]
        assert "empate de duração: 01, 02" in item["best_guess"]


def test_duration_tie_with_transcript_still_resolves(
    tmp_path: Path, monkeypatch
) -> None:
    import knowledge_extractor.file_orderer as fo

    mod = tmp_path / "modules" / "10-pipelines"
    raw = mod / "materiais" / "raw"
    trans = mod / "materiais" / "transcricoes"
    portal = mod / "portal"
    raw.mkdir(parents=True)
    trans.mkdir(parents=True)
    portal.mkdir(parents=True)
    (portal / "ordem.txt").write_text(
        "01 | Apresentação dos dados de origem | 04:04\n"
        "02 | Testar os notebooks da arquitetura em medallion | 04:05\n",
        encoding="utf-8",
    )

    v1 = raw / "videoplayback-1.mp4"
    v2 = raw / "videoplayback-2.mp4"
    v1.write_bytes(b"v1")
    v2.write_bytes(b"v2")
    (trans / "videoplayback-1.txt").write_text(
        "Nesta aula fazemos a apresentacao dos dados de origem do projeto.",
        encoding="utf-8",
    )
    (trans / "videoplayback-2.txt").write_text(
        "Vamos testar os notebooks da arquitetura em medallion.",
        encoding="utf-8",
    )

    monkeypatch.setattr(
        fo,
        "_extract_file_metadata",
        lambda p: fo.FileMetadata(duration_seconds=245.0),
    )

    ops, unmatched, _ = plan_module_ordering(mod, tmp_path)
    assert unmatched == []
    raw_ops = {op["old_name"]: op["new_name"] for op in ops if op["category"] == "raw"}
    assert raw_ops["videoplayback-1.mp4"] == "aula-01-apresentacao-dos-dados-de-origem.mp4"
    assert (
        raw_ops["videoplayback-2.mp4"]
        == "aula-02-testar-os-notebooks-da-arquitetura-em-medallion.mp4"
    )


def test_layer1_skips_already_claimed_prefix_without_creating_suffix_2(
    tmp_path: Path, monkeypatch
) -> None:
    import knowledge_extractor.file_orderer as fo

    mod = tmp_path / "modules" / "01-mod"
    raw = mod / "materiais" / "raw"
    portal = mod / "portal"
    raw.mkdir(parents=True)
    portal.mkdir(parents=True)
    (portal / "ordem.txt").write_text(
        "01 | Introducao ao curso\n02 | Arquitetura geral\n",
        encoding="utf-8",
    )

    (raw / "aula-01-introducao-ao-curso.mp4").write_bytes(b"v1")
    extra = raw / "midia-01.mp4"
    extra.write_bytes(b"extra")

    monkeypatch.setattr(
        fo, "_extract_file_metadata", lambda p: fo.FileMetadata()
    )

    ops, unmatched, _ = plan_module_ordering(mod, tmp_path)
    assert ops == []
    assert [u["file"] for u in unmatched] == ["midia-01.mp4"]


def test_ffprobe_unavailable_corrupted_and_timeout_return_empty_metadata(
    tmp_path: Path, monkeypatch
) -> None:
    import shutil
    import subprocess

    import knowledge_extractor.file_orderer as fo

    video = tmp_path / "broken.mp4"
    video.write_bytes(b"not-a-real-mp4")

    # 1) ffprobe ausente
    monkeypatch.setattr(shutil, "which", lambda _: None)
    assert fo._extract_file_metadata(video) == fo.FileMetadata()

    # 2) arquivo corrompido (ffprobe retorna código != 0)
    monkeypatch.setattr(shutil, "which", lambda _: "/usr/bin/ffprobe")
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda *args, **kwargs: subprocess.CompletedProcess(
            args=args[0], returncode=1, stdout="", stderr="Invalid data"
        ),
    )
    assert fo._extract_file_metadata(video) == fo.FileMetadata()

    # 3) JSON inválido vindo do ffprobe
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda *args, **kwargs: subprocess.CompletedProcess(
            args=args[0], returncode=0, stdout="{invalid-json", stderr=""
        ),
    )
    assert fo._extract_file_metadata(video) == fo.FileMetadata()

    # 4) subprocess.TimeoutExpired
    def raise_timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="ffprobe", timeout=10)

    monkeypatch.setattr(subprocess, "run", raise_timeout)
    assert fo._extract_file_metadata(video) == fo.FileMetadata()


def test_corrupted_pdf_returns_empty_metadata(tmp_path: Path) -> None:
    import knowledge_extractor.file_orderer as fo

    corrupt_pdf = tmp_path / "corrupted.pdf"
    corrupt_pdf.write_bytes(b"%PDF-1.4\n" + b"\x00corrupted-pdf-stream" * 8)

    assert fo._extract_file_metadata(corrupt_pdf) == fo.FileMetadata()


def test_apply_skips_entire_group_when_any_member_destination_collides(
    tmp_path: Path,
) -> None:
    import json

    mod = tmp_path / "modules" / "01-mod"
    raw = mod / "materiais" / "raw"
    trans = mod / "materiais" / "transcricoes"
    aulas = mod / "aulas"
    portal = mod / "portal"
    raw.mkdir(parents=True)
    trans.mkdir(parents=True)
    aulas.mkdir(parents=True)
    portal.mkdir(parents=True)
    (portal / "ordem.txt").write_text(
        "01 | Introducao ao curso\n02 | Arquitetura geral\n",
        encoding="utf-8",
    )

    # Grupo 1: colisão apenas no .meta.json da nota de destino
    (raw / "midia-01.mp4").write_bytes(b"v1")
    (trans / "midia-01.txt").write_text("transcricao 1", encoding="utf-8")
    (aulas / "aula-midia-01.md").write_text("# Nota 1", encoding="utf-8")
    (aulas / "aula-midia-01.meta.json").write_text('{"id": 1}', encoding="utf-8")
    (aulas / "aula-01-introducao-ao-curso.meta.json").write_text(
        '{"existing": true}', encoding="utf-8"
    )

    # Grupo 2: sem colisão — deve ser renomeado normalmente
    (raw / "midia-02.mp4").write_bytes(b"v2")
    (trans / "midia-02.txt").write_text("transcricao 2", encoding="utf-8")

    executed = execute_module_ordering(mod, tmp_path, dry_run=False)

    # Grupo 1 inteiro preservado sem renomeação parcial
    assert (raw / "midia-01.mp4").exists()
    assert not (raw / "aula-01-introducao-ao-curso.mp4").exists()
    assert (trans / "midia-01.txt").exists()
    assert not (trans / "aula-01-introducao-ao-curso.txt").exists()
    assert (aulas / "aula-midia-01.md").exists()
    assert not (aulas / "aula-01-introducao-ao-curso.md").exists()
    assert (aulas / "aula-midia-01.meta.json").exists()
    assert (
        aulas / "aula-01-introducao-ao-curso.meta.json"
    ).read_text(encoding="utf-8") == '{"existing": true}'

    # Grupo 2 executado integralmente
    assert (raw / "aula-02-arquitetura-geral.mp4").exists()
    assert (trans / "aula-02-arquitetura-geral.txt").exists()
    assert [r["old_name"] for r in executed] == ["midia-02.mp4", "midia-02.txt"]

    # Auditoria De-Para registra a colisão do grupo 1
    audit_json = tmp_path / "docs" / "logs" / "file-renaming-audit.json"
    records = json.loads(audit_json.read_text(encoding="utf-8"))
    skipped = [r for r in records if r.get("status") == "skipped_collision"]
    assert {r["old_name"] for r in skipped} == {
        "midia-01.mp4",
        "midia-01.txt",
        "aula-midia-01.md",
        "aula-midia-01.meta.json",
    }


def test_apply_idempotency_second_run_has_no_plan(
    tmp_path: Path, monkeypatch
) -> None:
    mod = tmp_path / "modules" / "01-mod"
    raw = mod / "materiais" / "raw"
    trans = mod / "materiais" / "transcricoes"
    aulas = mod / "aulas"
    portal = mod / "portal"
    raw.mkdir(parents=True)
    trans.mkdir(parents=True)
    aulas.mkdir(parents=True)
    portal.mkdir(parents=True)
    (portal / "ordem.txt").write_text(
        "01 | Introducao ao curso\n",
        encoding="utf-8",
    )

    (raw / "midia-01.mp4").write_bytes(b"v1")
    (trans / "midia-01.txt").write_text("transcricao", encoding="utf-8")
    (aulas / "aula-midia-01.md").write_text("# Nota", encoding="utf-8")
    (aulas / "aula-midia-01.meta.json").write_text('{"ok": true}', encoding="utf-8")

    monkeypatch.chdir(tmp_path)
    runner = CliRunner()
    res1 = runner.invoke(cli, ["order-files", str(mod), "--apply"])
    assert res1.exit_code == 0, res1.output
    assert (raw / "aula-01-introducao-ao-curso.mp4").exists()
    assert (trans / "aula-01-introducao-ao-curso.txt").exists()
    assert (aulas / "aula-01-introducao-ao-curso.md").exists()
    assert (aulas / "aula-01-introducao-ao-curso.meta.json").exists()

    # Segunda execução com --apply não gera plano nem executa renomeações
    ops_second, unmatched_second, _ = plan_module_ordering(mod, tmp_path)
    assert ops_second == []
    assert unmatched_second == []
    res2 = runner.invoke(cli, ["order-files", str(mod), "--apply"])
    assert res2.exit_code == 0, res2.output
    assert execute_module_ordering(mod, tmp_path, dry_run=False) == []
