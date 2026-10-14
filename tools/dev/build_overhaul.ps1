# Builds server (game, db) and client with every overhaul flag ON for a local test session.
# Usage (PowerShell, repo root):  .\tools\dev\build_overhaul.ps1
# Output: build-overhaul\server\bin\Release\{game,db}.exe and build-overhaul\client\bin\Release\Metin2_Release.exe
$ErrorActionPreference = "Stop"
$root  = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$cmake = "C:\Program Files\Microsoft Visual Studio\2022\Community\Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin\cmake.exe"
$server = @("-DENABLE_OFFLINE_SHOP_TRANSACTIONS=ON","-DENABLE_AUTO_RECONNECT=ON","-DENABLE_CHANNEL_CHANGE=ON",
            "-DENABLE_INVENTORY_OVERHAUL=ON","-DENABLE_MATERIAL_STORAGE=ON","-DENABLE_ACCOUNT_STORAGE=ON","-DENABLE_MAILBOX=ON",
            "-DENABLE_INVENTORY_SORT=ON","-DENABLE_SEAL_VAULT=ON","-DENABLE_EMBLEM_V2=ON","-DENABLE_SKILL_MARKS=ON",
            "-DENABLE_CRAFT_ROUTE=ON","-DENABLE_CONTRACTS=ON","-DENABLE_BASE_LOOT=ON","-DENABLE_MASTERY_INSCRIPTION=ON","-DENABLE_DUNGEON_FLOW=ON","-DENABLE_MARKET_HISTORY=ON","-DENABLE_SHOUT_GUARD=ON","-DENABLE_ATTR_REFINE=ON","-DENABLE_MEMORIES=ON","-DENABLE_ACHIEVEMENTS=ON","-DENABLE_SEAL_DROPS=ON")
$client = @("-DENABLE_AUTO_RECONNECT=ON","-DENABLE_CHANNEL_CHANGE=ON","-DENABLE_WINDOW_RESIZE=ON","-DENABLE_INPUT_CUSTOMIZATION=ON","-DENABLE_INVENTORY_OVERHAUL=ON","-DENABLE_MATERIAL_STORAGE=ON","-DENABLE_ACCOUNT_STORAGE=ON","-DENABLE_MAILBOX=ON",
            "-DENABLE_INVENTORY_SORT=ON","-DENABLE_SEAL_VAULT=ON","-DENABLE_EMBLEM_V2=ON","-DENABLE_SKILL_MARKS=ON",
            "-DENABLE_CONTRACTS=ON","-DENABLE_COMBAT_VFX=ON","-DENABLE_DUNGEON_FLOW=ON","-DENABLE_MARKET_HISTORY=ON","-DENABLE_ATTR_REFINE=ON","-DENABLE_MEMORIES=ON","-DENABLE_ACHIEVEMENTS=ON")
$out = Join-Path $root "build-overhaul"
& $cmake -S (Join-Path $root "m2dev-server-src") -B (Join-Path $out "server") -G "Visual Studio 17 2022" -A x64 @server
& $cmake --build (Join-Path $out "server") --config Release --target game db --parallel
if ($LASTEXITCODE -ne 0) { throw "server build failed" }
& $cmake -S (Join-Path $root "m2dev-client-src") -B (Join-Path $out "client") -G "Visual Studio 17 2022" -A x64 @client
& $cmake --build (Join-Path $out "client") --config Release --target UserInterface --parallel
if ($LASTEXITCODE -ne 0) { throw "client build failed" }
Write-Host "Done. Copy game.exe/db.exe to m2dev-server\share\bin and Metin2_Release.exe to m2dev-client (see docs/TEST_GUIDE.md)."
