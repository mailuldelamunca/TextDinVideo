"""Punct de intrare pentru aplicatia desktop TextDinVideo."""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from src.cuda_utils import configure_cuda_dll_paths
from src.ui.main_window import MainWindow


def _asset_path(name: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base / "assets" / name


def _selftest(args: list[str]) -> int:
    """Diagnostic fara interfata: TextDinVideo.exe --selftest <video_sau_link> <raport.txt>

    Ruleaza lantul complet (descarcare daca e link, audio pe GPU, OCR, traducere ro->en)
    si scrie in raport ce dispozitiv s-a folosit si rezultatul.
    """
    import time
    import traceback

    source, report_path = args[0], args[1]
    lines: list[str] = []

    def log(msg: str) -> None:
        lines.append(f"[{time.strftime('%H:%M:%S')}] {msg}")
        Path(report_path).write_text("\n".join(lines), encoding="utf-8")

    try:
        import ctranslate2
        import torch

        log(f"frozen={getattr(sys, 'frozen', False)}")
        log(f"ctranslate2 GPU-uri: {ctranslate2.get_cuda_device_count()}")
        log(f"torch {torch.__version__} cuda={torch.cuda.is_available()}")

        from src.downloader import download_video, is_url
        from src.models import ExtractionConfig
        from src.pipeline import run_extraction_pipeline

        video = source
        if is_url(source):
            video = download_video(source, output_dir=str(Path(report_path).parent), log_cb=log)
        cfg = ExtractionConfig(
            mode="both", source_lang="auto", whisper_model="large-v3",
            ocr_engine="easyocr", ocr_interval_sec=2.0,
            translate_enabled=True, target_lang="ro",
        )
        res = run_extraction_pipeline(video, cfg, log_cb=log)
        log(f"REZULTAT OK: {len(res.segments)} segmente, limba {res.detected_audio_language}")
        for s in res.segments[:6]:
            log(f"  {s.source} {s.start:.1f}s: {s.text[:80]} => {s.translated_text[:80]}")
        return 0
    except BaseException:
        log("ESUAT:\n" + traceback.format_exc())
        return 1


def main() -> int:
    if len(sys.argv) >= 4 and sys.argv[1] == "--selftest":
        configure_cuda_dll_paths()
        return _selftest(sys.argv[2:4])

    configure_cuda_dll_paths()
    if sys.platform == "win32":
        # Iconita proprie in bara de activitati (nu cea a lui Python)
        try:
            import ctypes

            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("TextDinVideo.App")
        except Exception:
            pass

    app = QApplication(sys.argv)
    app.setApplicationName("TextDinVideo")
    icon_file = _asset_path("app.ico")
    if icon_file.is_file():
        app.setWindowIcon(QIcon(str(icon_file)))

    # Inchide ecranul de pornire (splash) al executabilului, daca exista
    try:
        import pyi_splash  # type: ignore[import-not-found]

        pyi_splash.close()
    except Exception:
        pass

    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
