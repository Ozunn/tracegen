# Build portable onedir Tracegen Editorial Studio (Windows)
$ErrorActionPreference = "Stop"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $Root
$Out = Join-Path $Root "studio\out\portable"
$Dist = Join-Path $Out "TracegenEditorial"
New-Item -ItemType Directory -Force -Path $Out | Out-Null

$py = Join-Path $Root ".venv_tracegen\Scripts\python.exe"
if (-not (Test-Path $py)) { $py = "python" }

$qml = Join-Path $Root "studio\qml"
$sample = Join-Path $Root "studio\data\sample_phrases.txt"
$sep = ";"  # Windows PyInstaller add-data separator

& $py -m pip install -q "pyinstaller>=6.0" PySide6
& $py -m PyInstaller `
  --noconfirm `
  --clean `
  --windowed `
  --name TracegenEditorial `
  --distpath $Out `
  --workpath (Join-Path $Out "build") `
  --specpath (Join-Path $Out "spec") `
  --paths $Root `
  --add-data "$qml${sep}studio/qml" `
  --add-data "$sample${sep}studio/data" `
  --hidden-import studio.bridge `
  --hidden-import studio.jobs `
  --hidden-import studio.theme_colors `
  --hidden-import studio.services.mix_engine `
  --hidden-import studio.services.mix_verify `
  --hidden-import studio.services.pdf_export `
  --hidden-import studio.services.mix_service `
  --hidden-import studio.services.book_service `
  --hidden-import studio.services.quality_service `
  --hidden-import studio.services.split_service `
  --hidden-import studio.services.alias_service `
  --hidden-import studio.services.phrase_library `
  --hidden-import studio.services.project_store `
  --collect-all PySide6 `
  (Join-Path $Root "studio\main.py")

if (-not (Test-Path (Join-Path $Dist "TracegenEditorial.exe"))) {
  throw "Portable exe missing"
}

$Lab = Join-Path $Root "Esperimenti\r00_u01_k0_lo"
if (Test-Path $Lab) {
  $DestLab = Join-Path $Dist "Esperimenti\r00_u01_k0_lo"
  New-Item -ItemType Directory -Force -Path $DestLab | Out-Null
  Copy-Item -Recurse -Force (Join-Path $Lab "symbolic") (Join-Path $DestLab "symbolic")
}

# QML fallback copy se add-data fallisce parzialmente
$DestQml = Join-Path $Dist "studio\qml"
if (-not (Test-Path $DestQml)) {
  New-Item -ItemType Directory -Force -Path (Join-Path $Dist "studio") | Out-Null
  Copy-Item -Recurse -Force $qml $DestQml
}

$Launch = Join-Path $Dist "Avvia_Tracegen_Portable.vbs"
@"
Option Explicit
Dim sh, fso, root, exe
Set sh = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
root = fso.GetParentFolderName(WScript.ScriptFullName)
exe = root & "\TracegenEditorial.exe"
If Not fso.FileExists(exe) Then
  MsgBox "Manca TracegenEditorial.exe", 16, "Tracegen"
  WScript.Quit 1
End If
sh.CurrentDirectory = root
' 1 = finestra normale VISIBILE (non 0 nascosta)
sh.Run """" & exe & """", 1, False
"@ | Set-Content -Encoding ASCII $Launch

Write-Host "PORTABLE_DIR=$Dist"
Get-ChildItem $Dist | Select-Object Name, Length | Format-Table -AutoSize
