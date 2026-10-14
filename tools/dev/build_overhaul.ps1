# Kept for old instructions: the build now lives in tools/dev/m2dev.py (incremental Ninja build,
# all overhaul flags ON). Outputs: build-overhaul\ninja-server\bin\{game,db}.exe and
# build-overhaul\ninja-client\bin\Metin2_Release.exe. _oyna.bat runs it automatically.
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
python (Join-Path $root "tools\dev\m2dev.py") derle
exit $LASTEXITCODE
