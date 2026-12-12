# -*- mode: python ; coding: utf-8 -*-
# Executabil TextDinVideo (folder dist\TextDinVideo\TextDinVideo.exe)
# - include bibliotecile NVIDIA (cuBLAS / cuDNN) -> transcriere Whisper pe GPU
# - include PyTorch CUDA -> EasyOCR pe GPU
# - include ffmpeg / ffprobe, deno (YouTube) si yt-dlp -> descarcare din link
import os
import shutil
from pathlib import Path

from PyInstaller.utils.hooks import (
    collect_all,
    collect_data_files,
    collect_dynamic_libs,
    collect_submodules,
)

ROOT = Path(SPECPATH)
ICON = str(ROOT / "assets" / "app.ico")

datas = [(ICON, "assets")]
binaries = []
hiddenimports = [
    "src.cuda_utils",
    "src.ffmpeg_utils",
    "src.models",
    "src.transcriber",
    "src.ocr_extractor",
    "src.translator",
    "src.exporter",
    "src.pipeline",
    "src.downloader",
    "src.ui.main_window",
]

# --- ffmpeg / ffprobe incluse in executabil (_internal/ffmpeg) ---
def _real_exe(name: str) -> str:
    found = shutil.which(name)
    if not found:
        raise SystemExit(f"{name} nu a fost gasit in PATH - necesar pentru executabil")
    p = Path(found)
    try:
        p = p.resolve(strict=True)  # WinGet foloseste link-uri simbolice
    except OSError:
        pass
    return str(p)

binaries += [(_real_exe("ffmpeg"), "ffmpeg"), (_real_exe("ffprobe"), "ffmpeg")]

# --- deno (motor JavaScript cerut de YouTube) ---
try:
    import deno as _deno

    _deno_bin = _deno.find_deno_bin()
    if _deno_bin and Path(_deno_bin).is_file():
        binaries.append((str(_deno_bin), "deno"))
except Exception:
    pass

for pkg in (
    "av",
    "faster_whisper",
    "rapidocr_onnxruntime",
    "easyocr",
    "minisbd",
    "torchvision",
    "yt_dlp",
    "yt_dlp_ejs",
    "curl_cffi",
    "certifi",
):
    try:
        d, b, h = collect_all(pkg)
    except Exception:
        continue
    datas += d
    binaries += b
    hiddenimports += h

for pkg in ("argostranslate", "sacremoses", "spacy", "stanza"):
    datas += collect_data_files(pkg)

for pkg in ("ctranslate2", "onnxruntime"):
    binaries += collect_dynamic_libs(pkg)
    hiddenimports += collect_submodules(pkg)

# --- DLL-uri NVIDIA CUDA 12 pentru faster-whisper / ctranslate2 (GPU) ---
for pkg in ("nvidia.cublas", "nvidia.cudnn", "nvidia.cuda_nvrtc"):
    try:
        binaries += collect_dynamic_libs(pkg)
    except Exception:
        pass

hiddenimports += collect_submodules("argostranslate")
hiddenimports += collect_submodules("spacy")
hiddenimports += collect_submodules("thinc")
hiddenimports += collect_submodules("stanza")

excludes = [
    "triton",
    "tkinter",
    "matplotlib",
    "IPython",
    "jupyter",
    "notebook",
    "pytest",
    "PyInstaller",
    "PySide6.QtWebEngineCore",
    "PySide6.QtWebEngineWidgets",
    "PySide6.QtWebEngineQuick",
    "PySide6.QtQuick",
    "PySide6.QtQml",
    "PySide6.QtPdf",
    "PySide6.Qt3DCore",
    "PySide6.Qt3DRender",
    "PySide6.QtMultimedia",
]

a = Analysis(
    ["src/main.py"],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="TextDinVideo",
    icon=ICON,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="TextDinVideo",
)
