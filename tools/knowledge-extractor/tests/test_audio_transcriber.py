"""Testes de pré-verificação de ffmpeg/ffprobe em audio_transcriber."""

from __future__ import annotations

import logging
from pathlib import Path
from unittest.mock import patch

import pytest

from knowledge_extractor.audio_transcriber import (
    extract_audio_chunks,
    extract_audio_from_video,
    get_media_duration,
)


def test_extract_audio_from_video_missing_ffmpeg_raises_clear_error(
    tmp_path: Path,
) -> None:
    video = tmp_path / "aula.mp4"
    out = tmp_path / "aula.wav"
    with (
        patch("knowledge_extractor.audio_transcriber.shutil.which", return_value=None),
        pytest.raises(RuntimeError, match="ffmpeg.*PATH"),
    ):
        extract_audio_from_video(video, out)


def test_extract_audio_chunks_missing_ffmpeg_raises_clear_error(
    tmp_path: Path,
) -> None:
    video = tmp_path / "aula.mp4"
    chunks_dir = tmp_path / "chunks"
    with (
        patch("knowledge_extractor.audio_transcriber.shutil.which", return_value=None),
        pytest.raises(RuntimeError, match="ffmpeg.*PATH"),
    ):
        extract_audio_chunks(video, chunks_dir)


def test_get_media_duration_missing_ffprobe_returns_zero_without_subprocess(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    video = tmp_path / "aula.mp4"
    with (
        caplog.at_level(logging.WARNING),
        patch("knowledge_extractor.audio_transcriber.shutil.which", return_value=None),
        patch("knowledge_extractor.audio_transcriber.subprocess.run") as mock_run,
    ):
        duration = get_media_duration(video)

    assert duration == 0.0
    mock_run.assert_not_called()
    assert "ffprobe não encontrado no PATH" in caplog.text
