$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$py = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$pyi = Join-Path $PSScriptRoot ".venv\Scripts\pyinstaller.exe"

if (-not (Test-Path $pyi)) {
    Write-Host "Instalare PyInstaller in .venv..."
    & $py -m pip install pyinstaller
}

Write-Host "Curatare build/ si dist/TextDinVideo..."
if (Test-Path "build") { Remove-Item -Recurse -Force "build" }
if (Test-Path "dist\TextDinVideo") { Remove-Item -Recurse -Force "dist\TextDinVideo" }

Write-Host "Construire executabil TextDinVideo (folder)..."
# PyInstaller scrie mesajele INFO pe stderr; in PowerShell 5.1 cu "Stop" asta ar opri scriptul
$ErrorActionPreference = "Continue"
cmd /c "`"$pyi`" --noconfirm --clean TextDinVideo.spec 2>&1"
$ErrorActionPreference = "Stop"
if ($LASTEXITCODE -ne 0) { throw "PyInstaller a esuat (cod $LASTEXITCODE)" }

$exePath = Join-Path $PSScriptRoot "dist\TextDinVideo\TextDinVideo.exe"
if (Test-Path $exePath) {
    $sizeGB = [math]::Round(((Get-ChildItem "dist\TextDinVideo" -Recurse -File | Measure-Object Length -Sum).Sum) / 1GB, 2)
    Write-Host "SUCCES: $exePath (folder total $sizeGB GB)"
} else {
    throw "Executabilul nu a fost generat!"
}
