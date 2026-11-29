# AfetLojistik.exe derleme betiği (Hafta 14 - dağıtım hazırlığı)
#
# Kullanım (frontend klasöründe, PowerShell):
#     powershell -ExecutionPolicy Bypass -File dagitim\exe_derle.ps1
#     powershell -ExecutionPolicy Bypass -File dagitim\exe_derle.ps1 -Python "C:\Python312\python.exe"
#
# Ne yapar?
#   1) dagitim\.derle-venv adında AYRI bir sanal ortam kurar (uygulamanın .venv'ine dokunmaz).
#   2) requirements.txt'deki etiketli backend sürümünü ve sabit PyInstaller sürümünü kurar.
#   3) Sürüm bilgisini backend'den üretir (dagitim\surum_dosyasi.py).
#   4) Tek dosya, konsolsuz exe üretir: dist\AfetLojistik.exe
#   5) Exe'yi --kontrol ile çalıştırıp paketlerin içinde olduğunu doğrular (pencere açmaz, veritabanına dokunmaz).
# Belirli bir sürümün exe'si için önce o etiketi çekin:  git checkout v0.12.0
param([string]$Python = "python")

$ErrorActionPreference = "Stop"
$env:PYTHONIOENCODING = "utf-8"
$Kok = Split-Path -Parent $PSScriptRoot
$Venv = Join-Path $PSScriptRoot ".derle-venv"
$Py = Join-Path $Venv "Scripts\python.exe"
$Build = Join-Path $Kok "build"
$PyInstallerSurumu = "6.22.3"

function Adim([string]$Metin) { Write-Host "==> $Metin" -ForegroundColor Cyan }
function Calistir([string]$Exe, [string[]]$Arg) {
    & $Exe @Arg
    if ($LASTEXITCODE -ne 0) { throw "Komut başarısız ($LASTEXITCODE): $Exe $($Arg -join ' ')" }
}

Adim "Derleme ortamı: $Venv"
if (-not (Test-Path $Py)) { Calistir $Python @("-m", "venv", $Venv) }
Calistir $Py @("-m", "pip", "install", "-q", "--upgrade", "pip")
Calistir $Py @("-m", "pip", "install", "-q", "-r", (Join-Path $Kok "requirements.txt"), "pyinstaller==$PyInstallerSurumu")

Adim "Sürüm bilgisi"
$Surum = (& $Py (Join-Path $PSScriptRoot "surum_dosyasi.py") (Join-Path $Build "surum.txt")).Trim()
if ($LASTEXITCODE -ne 0) { throw "Sürüm bilgisi üretilemedi" }
Write-Host "    backend sürümü: $Surum"

Adim "PyInstaller (tek dosya, konsolsuz)"
Calistir $Py @("-m", "PyInstaller", "--noconfirm", "--clean", "--onefile", "--windowed", "--log-level", "WARN",
    "--name", "AfetLojistik", "--icon", (Join-Path $PSScriptRoot "afet.ico"),
    "--version-file", (Join-Path $Build "surum.txt"),
    "--collect-data", "backend", "--hidden-import", "main", "--paths", $Kok,
    "--distpath", (Join-Path $Kok "dist"), "--workpath", $Build, "--specpath", $Build,
    (Join-Path $PSScriptRoot "afet_lojistik_exe.py"))
$Exe = Join-Path $Kok "dist\AfetLojistik.exe"

Adim "Doğrulama: AfetLojistik.exe --kontrol"
$VeriKlasoru = if ($env:AFET_VERI_KLASORU) { $env:AFET_VERI_KLASORU } else { Join-Path $HOME "AfetLojistik" }
$Rapor = Join-Path $VeriKlasoru "exe_kontrol.txt"
if (Test-Path $Rapor) { Remove-Item $Rapor }
$Islem = Start-Process -FilePath $Exe -ArgumentList "--kontrol" -PassThru -Wait
if (-not (Test-Path $Rapor)) { throw "Exe --kontrol raporu yazmadı (çıkış kodu $($Islem.ExitCode))" }
Get-Content $Rapor -Encoding UTF8 | ForEach-Object { Write-Host "    $_" }
$Boyut = [math]::Round((Get-Item $Exe).Length / 1MB, 1)
Adim "Hazır: $Exe ($Boyut MB, sürüm $Surum)"
