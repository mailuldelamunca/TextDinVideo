"""Descarcare video din link (YouTube, Vimeo, Facebook, TikTok, etc.) cu yt-dlp."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Callable

from .ffmpeg_utils import ensure_ffmpeg

ProgressCallback = Callable[[int, str], None]
LogCallback = Callable[[str], None]
CancelCheck = Callable[[], bool]

_URL_RE = re.compile(r"^https?://", re.IGNORECASE)


class DownloadCancelled(Exception):
    """Descarcarea a fost oprita de utilizator."""


def is_url(text: str) -> bool:
    return bool(_URL_RE.match((text or "").strip()))


def default_download_dir() -> Path:
    """Folderul unde se salveaza videoclipurile descarcate: Videos\\TextDinVideo."""
    videos = Path.home() / "Videos"
    base = videos if videos.is_dir() else Path.home() / "Downloads"
    out = base / "TextDinVideo"
    out.mkdir(parents=True, exist_ok=True)
    return out


def download_video(
    url: str,
    output_dir: str | Path | None = None,
    max_height: int = 1080,
    cookies_browser: str | None = None,
    progress_cb: ProgressCallback | None = None,
    log_cb: LogCallback | None = None,
    is_cancelled: CancelCheck | None = None,
) -> str:
    """Descarca videoclipul (video + audio, maxim `max_height`p) si intoarce calea fisierului."""
    import yt_dlp

    log = log_cb or (lambda _msg: None)
    report = progress_cb or (lambda _pct, _msg: None)
    cancelled = is_cancelled or (lambda: False)

    out_dir = Path(output_dir) if output_dir else default_download_dir()
    out_dir.mkdir(parents=True, exist_ok=True)
    ffmpeg_bin, _ = ensure_ffmpeg()

    def hook(d: dict) -> None:
        if cancelled():
            raise DownloadCancelled("Descarcarea a fost oprita de utilizator.")
        status = d.get("status")
        if status == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            done = d.get("downloaded_bytes") or 0
            pct = int(done * 100 / total) if total else 0
            mb_done = done / (1024 * 1024)
            mb_total = total / (1024 * 1024) if total else 0
            msg = (
                f"Descarcare: {mb_done:.0f} / {mb_total:.0f} MB"
                if total
                else f"Descarcare: {mb_done:.0f} MB"
            )
            report(min(99, pct), msg)
        elif status == "finished":
            report(99, "Descarcare terminata, se uneste video + audio...")

    class _Logger:
        def debug(self, msg: str) -> None:
            if msg.startswith("[download] Destination") or msg.startswith("[Merger]"):
                log(msg)

        def info(self, msg: str) -> None:
            log(msg)

        def warning(self, msg: str) -> None:
            log(f"Atentie: {msg}")

        def error(self, msg: str) -> None:
            log(f"Eroare: {msg}")

    opts = {
        "format": (
            f"bv*[height<={max_height}][ext=mp4]+ba[ext=m4a]/"
            f"bv*[height<={max_height}]+ba/"
            f"b[height<={max_height}]/b"
        ),
        "merge_output_format": "mp4",
        "outtmpl": str(out_dir / "%(title).150B [%(id)s].%(ext)s"),
        "windowsfilenames": True,
        "noplaylist": True,
        "ffmpeg_location": str(Path(ffmpeg_bin).parent),
        "progress_hooks": [hook],
        "logger": _Logger(),
        "quiet": True,
        "no_warnings": False,
        "retries": 5,
        "fragment_retries": 5,
    }

    # Contul din browser (Vimeo cere autentificare; utile si pentru clipuri private)
    if cookies_browser and cookies_browser != "none":
        opts["cookiesfrombrowser"] = (cookies_browser,)
        log(f"Se foloseste sesiunea de autentificare din browserul: {cookies_browser}")

    # Motor JavaScript (deno) necesar pentru YouTube; vine cu pachetul pip 'deno'
    deno_bin: str | None = None
    meipass = getattr(sys, "_MEIPASS", None)
    if getattr(sys, "frozen", False) and meipass:
        candidate = Path(meipass) / "deno" / "deno.exe"
        if candidate.is_file():
            deno_bin = str(candidate)
    if deno_bin is None:
        try:
            import deno

            found = deno.find_deno_bin()
            if found and Path(found).is_file():
                deno_bin = str(found)
        except Exception:
            pass
    if deno_bin:
        opts["js_runtimes"] = {"deno": {"path": deno_bin}}

    # Imitare browser (necesara pentru Vimeo si alte platforme), daca e disponibila
    try:
        from yt_dlp.networking.impersonate import ImpersonateTarget

        opts["impersonate"] = ImpersonateTarget("chrome")
    except Exception:
        pass

    log(f"Descarcare video din link: {url}")
    report(0, "Citire informatii video...")
    with yt_dlp.YoutubeDL(opts) as ydl:
        try:
            info = ydl.extract_info(url, download=True)
        except DownloadCancelled:
            raise
        except Exception as exc:
            text = str(exc)
            if "logged-in" in text or "--cookies" in text or "Sign in" in text:
                raise RuntimeError(
                    "Platforma cere sa fii autentificat pentru acest video.\n\n"
                    "Intra in cont pe site in browserul tau (Firefox, Edge sau Chrome), "
                    "apoi alege acel browser la 'Cont din browser' si incearca din nou.\n"
                    "(Daca browserul e deschis si apare o eroare de cookie-uri, inchide-l si reincearca.)"
                ) from exc
            if "DRM" in text:
                raise RuntimeError(
                    "Acest video este protejat DRM si nu poate fi descarcat."
                ) from exc
            raise
        if info is None:
            raise RuntimeError("Nu s-au putut citi informatiile videoclipului din link.")
        if "entries" in info and info["entries"]:
            info = info["entries"][0]

        # Calea finala dupa unire (merge) poate avea alta extensie decat cea initiala
        final_path: str | None = None
        for req in info.get("requested_downloads") or []:
            p = req.get("filepath")
            if p and Path(p).is_file():
                final_path = p
        if not final_path:
            p = Path(ydl.prepare_filename(info)).with_suffix(".mp4")
            if p.is_file():
                final_path = str(p)
        if not final_path:
            raise RuntimeError("Descarcarea s-a terminat, dar fisierul video nu a fost gasit.")

    log(f"Video salvat: {final_path}")
    report(100, "Descarcare completa.")
    return final_path
