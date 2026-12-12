"""Utilitare FFmpeg / FFprobe si informatii video."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class VideoInfo:
    """Metadate de baza ale unui fisier video."""

    path: str
    duration: float
    width: int
    height: int
    fps: float
    has_audio: bool


def _bundled_ffmpeg_dir() -> Path | None:
    """In executabil, ffmpeg.exe / ffprobe.exe sunt livrate in _internal/ffmpeg."""
    meipass = getattr(sys, "_MEIPASS", None)
    if getattr(sys, "frozen", False) and meipass:
        d = Path(meipass) / "ffmpeg"
        if (d / "ffmpeg.exe").is_file():
            return d
    return None


def ensure_ffmpeg() -> tuple[str, str]:
    """Gaseste ffmpeg si ffprobe (intai cele incluse in executabil, apoi in PATH)."""
    bundled = _bundled_ffmpeg_dir()
    if bundled is not None:
        return str(bundled / "ffmpeg.exe"), str(bundled / "ffprobe.exe")
    ffmpeg_bin = shutil.which("ffmpeg")
    ffprobe_bin = shutil.which("ffprobe")
    if not ffmpeg_bin:
        raise RuntimeError(
            "FFmpeg nu a fost gasit in PATH. Instaleaza FFmpeg si reporneste aplicatia."
        )
    if not ffprobe_bin:
        raise RuntimeError(
            "FFprobe nu a fost gasit in PATH. Instaleaza pachetul complet FFmpeg."
        )
    return ffmpeg_bin, ffprobe_bin


def _hidden_startupinfo() -> subprocess.STARTUPINFO | None:
    if hasattr(subprocess, "STARTUPINFO"):
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        return si
    return None


def get_video_info(video_path: str) -> VideoInfo:
    """Citeste durata, rezolutia, FPS si existenta pistei audio folosind ffprobe."""
    path = Path(video_path)
    if not path.is_file():
        raise FileNotFoundError(f"Fisierul video nu exista: {video_path}")

    _, ffprobe_bin = ensure_ffmpeg()
    cmd = [
        ffprobe_bin,
        "-v",
        "quiet",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(path),
    ]
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        startupinfo=_hidden_startupinfo(),
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"FFprobe a esuat pentru {path.name}: {proc.stderr.strip()}")

    data = json.loads(proc.stdout or "{}")
    streams = data.get("streams", [])
    fmt = data.get("format", {})

    duration = float(fmt.get("duration") or 0.0)
    width = 0
    height = 0
    fps = 0.0
    has_audio = False

    for stream in streams:
        codec_type = stream.get("codec_type")
        if codec_type == "video" and width == 0:
            width = int(stream.get("width") or 0)
            height = int(stream.get("height") or 0)
            rate_str = stream.get("r_frame_rate") or "0/1"
            if "/" in rate_str:
                num, den = rate_str.split("/", 1)
                den_f = float(den) if float(den) != 0 else 1.0
                fps = float(num) / den_f
            if duration <= 0.0 and stream.get("duration"):
                duration = float(stream["duration"])
        elif codec_type == "audio":
            has_audio = True

    return VideoInfo(
        path=str(path),
        duration=duration,
        width=width,
        height=height,
        fps=fps,
        has_audio=has_audio,
    )


def extract_audio_wav(video_path: str, output_wav: str) -> str:
    """Extrage pista audio in WAV 16kHz mono PCM pentru Whisper."""
    ffmpeg_bin, _ = ensure_ffmpeg()
    cmd = [
        ffmpeg_bin,
        "-y",
        "-i",
        video_path,
        "-vn",
        "-acodec",
        "pcm_s16le",
        "-ar",
        "16000",
        "-ac",
        "1",
        output_wav,
    ]
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        startupinfo=_hidden_startupinfo(),
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"Nu s-a putut extrage audio-ul din video: {proc.stderr[-500:].strip()}"
        )
    return output_wav
