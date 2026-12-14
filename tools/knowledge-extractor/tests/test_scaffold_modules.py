"""Testes do comando scaffold-modules e da flag --prune-examples."""

from __future__ import annotations

from pathlib import Path

from click.testing import CliRunner

from knowledge_extractor.cli import cli


def _setup_repo(tmp_path: Path) -> Path:
    (tmp_path / "course.yaml").write_text(
        """version: "1.0"
course:
  id: "trilha-teste"
  title: "Trilha Teste"
  institution: "Instituicao"
  track_role: "AI Engineer"
modules:
  01-introducao:
    id: "01"
    name: "Introducao"
    summary: "Resumo"
    competencies:
      - "Comp 1"
""",
        encoding="utf-8",
    )
    for ex in ("01-fundamentos-e-introducao", "02-arquitetura-e-padroes"):
        mod = tmp_path / "modules" / ex
        for sub in ("aulas", "labs", "materiais/raw", "materiais/transcricoes", "portal"):
            (mod / sub).mkdir(parents=True, exist_ok=True)
            (mod / sub / ".gitkeep").write_text("", encoding="utf-8")
        (mod / "README.md").write_text("# Exemplo\n", encoding="utf-8")
    return tmp_path


def test_scaffold_prune_examples_dry_run_preserves_examples(
    tmp_path: Path, monkeypatch
) -> None:
    _setup_repo(tmp_path)
    monkeypatch.chdir(tmp_path)
    res = CliRunner().invoke(cli, ["scaffold-modules", "--dry-run", "--prune-examples"])
    assert res.exit_code == 0, res.output
    assert (tmp_path / "modules" / "01-fundamentos-e-introducao").exists()
    assert (tmp_path / "modules" / "02-arquitetura-e-padroes").exists()
    assert not (tmp_path / "modules" / "01-introducao").exists()


def test_scaffold_prune_examples_removes_empty_and_keeps_populated(
    tmp_path: Path, monkeypatch
) -> None:
    _setup_repo(tmp_path)
    # Popula apenas o segundo exemplo com uma nota real
    (
        tmp_path / "modules" / "02-arquitetura-e-padroes" / "aulas" / "aula-01.md"
    ).write_text("# Nota real\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    res = CliRunner().invoke(cli, ["scaffold-modules", "--prune-examples"])
    assert res.exit_code == 0, res.output
    assert (tmp_path / "modules" / "01-introducao" / "README.md").exists()
    assert not (tmp_path / "modules" / "01-fundamentos-e-introducao").exists()
    assert (tmp_path / "modules" / "02-arquitetura-e-padroes").exists()


def test_scaffold_without_prune_keeps_examples(tmp_path: Path, monkeypatch) -> None:
    _setup_repo(tmp_path)
    monkeypatch.chdir(tmp_path)

    res = CliRunner().invoke(cli, ["scaffold-modules"])
    assert res.exit_code == 0, res.output
    assert (tmp_path / "modules" / "01-introducao" / "README.md").exists()
    assert (tmp_path / "modules" / "01-fundamentos-e-introducao").exists()
    assert (tmp_path / "modules" / "02-arquitetura-e-padroes").exists()
