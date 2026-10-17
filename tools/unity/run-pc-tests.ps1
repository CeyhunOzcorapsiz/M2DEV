param(
    [ValidateSet('Prepare', 'PlayMode', 'Build', 'Smoke', 'Launch')][string]$Action = 'Build',
    [string]$UnityExe,
    [string]$NativePlugin
)
$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$projectPath = Join-Path $repoRoot 'rokin2-unity'
$evidenceRoot = Join-Path $repoRoot 'build/unity-pc'
if (-not $UnityExe) {
    $candidates = @(
        "$env:LOCALAPPDATA/Programs/Unity/6000.0.85f1/Editor/Unity.exe",
        "$env:ProgramFiles/Unity/Hub/Editor/6000.0.85f1/Editor/Unity.exe",
        "$env:ProgramFiles/Unity 6000.0.85f1/Editor/Unity.exe"
    )
    $UnityExe = $candidates | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
    if (-not $UnityExe) { throw 'Unity 6000.0.85f1 is not installed in the usual locations. Install/activate it or pass -UnityExe.' }
}
if (-not (Test-Path -LiteralPath $UnityExe -PathType Leaf)) { throw "Unity Editor missing: $UnityExe. Install/activate Unity 6000.0.85f1 first." }
New-Item -ItemType Directory -Force -Path $evidenceRoot | Out-Null
function Invoke-Editor([string]$Stage, [string[]]$EditorArguments) {
    $logPath = Join-Path $evidenceRoot "$Stage.log"
    $arguments = @('-batchmode', '-projectPath', ('"' + $projectPath + '"'), '-logFile', ('"' + $logPath + '"')) + $EditorArguments
    $process = Start-Process -FilePath $UnityExe -ArgumentList $arguments -WindowStyle Hidden -PassThru
    if (-not $process.WaitForExit(1800000)) { throw "Unity $Stage exceeded 30 minutes; inspect process $($process.Id) and $logPath. No other Editor was stopped." }
    if ($process.ExitCode -eq 198) { throw "Unity license is not active. Sign in/activate an eligible license in Unity Hub, then retry. Evidence: $logPath" }
    if ($process.ExitCode -ne 0) { throw "Unity $Stage failed ($($process.ExitCode)); see $logPath" }
}
if ($Action -in @('Prepare', 'PlayMode', 'Build')) {
    if (-not $NativePlugin) { $NativePlugin = Join-Path $repoRoot 'build/secure-runtime/Release/rokin2_crypto.dll' }
    if (-not (Test-Path -LiteralPath $NativePlugin -PathType Leaf)) { throw 'Build the Native~ plugin with ROKIN2_CRYPTO_TEST_FIXTURE=OFF and pass -NativePlugin.' }
    # Reject fixture DLLs before Unity imports/distributes a native library.
    if (-not ('RokinNativeExportCheck' -as [type])) {
        Add-Type @'
using System;
using System.Runtime.InteropServices;
public static class RokinNativeExportCheck {
    [DllImport("kernel32", SetLastError=true, CharSet=CharSet.Unicode)] public static extern IntPtr LoadLibraryEx(string path, IntPtr file, uint flags);
    [DllImport("kernel32", CharSet=CharSet.Ansi)] public static extern IntPtr GetProcAddress(IntPtr library, string name);
    [DllImport("kernel32")] public static extern bool FreeLibrary(IntPtr library);
}
'@
    }
    $nativePath = (Resolve-Path -LiteralPath $NativePlugin).Path
    $library = [RokinNativeExportCheck]::LoadLibraryEx($nativePath, [IntPtr]::Zero, 1)
    if ($library -eq [IntPtr]::Zero) { throw 'Cannot inspect native plugin' }
    try {
        if ([RokinNativeExportCheck]::GetProcAddress($library, 'rokin_crypto_create') -eq [IntPtr]::Zero) { throw 'Native crypto API missing' }
        foreach ($entry in @('rokin_test_world_packet', 'rokin_test_accept', 'rokin_test_challenge')) {
            if ([RokinNativeExportCheck]::GetProcAddress($library, $entry) -ne [IntPtr]::Zero) { throw "Refusing test fixture DLL: $entry" }
        }
    } finally { [void][RokinNativeExportCheck]::FreeLibrary($library) }
    $pluginDirectory = Join-Path $projectPath 'Assets/Plugins/x86_64'
    New-Item -ItemType Directory -Force -Path $pluginDirectory | Out-Null
    Copy-Item -LiteralPath $nativePath -Destination (Join-Path $pluginDirectory 'rokin2_crypto.dll')
    Invoke-Editor 'prepare' @('-quit', '-executeMethod', 'Rokin2.Editor.PcSliceBuild.Prepare')
}
if ($Action -eq 'PlayMode') {
    $testResults = Join-Path $evidenceRoot 'playmode.xml'
    if (Test-Path -LiteralPath $testResults) { Remove-Item -LiteralPath $testResults }
    # No -quit: Unity Test Runner owns process completion after test execution.
    Invoke-Editor 'playmode' @('-runTests', '-testPlatform', 'PlayMode', '-testFilter', 'SceneBindingTests', '-testResults', ('"' + $testResults + '"'))
    [xml]$result = Get-Content -LiteralPath $testResults -Raw
    $cases = @($result.SelectNodes('//test-case'))
    if ($cases.Count -lt 3 -or @($cases | Where-Object result -ne 'Passed').Count -ne 0) { throw 'Expected all 3 scene-binding tests to pass; missing/skipped tests are not acceptance.' }
}
if ($Action -eq 'Build') { Invoke-Editor 'build' @('-quit', '-executeMethod', 'Rokin2.Editor.PcSliceBuild.BuildWindows') }
if ($Action -in @('Smoke', 'Launch')) {
    $player = Join-Path $evidenceRoot 'Rokin2.exe'
    if (-not (Test-Path -LiteralPath $player -PathType Leaf)) { throw 'Build the PC player first' }
    if ($Action -eq 'Launch') { Start-Process -FilePath $player -WindowStyle Normal -ArgumentList @('-screen-fullscreen', '0'); exit }
    foreach ($filename in @('player-smoke.json', 'scene-smoke.png', 'player.log')) {
        $oldEvidence = Join-Path $evidenceRoot $filename
        if (Test-Path -LiteralPath $oldEvidence) { Remove-Item -LiteralPath $oldEvidence }
    }
    # Hidden Unity windows can capture a black frame despite successful startup.
    # The render check needs a visible window and must inspect the saved pixels.
    $playerProcess = Start-Process -FilePath $player -WindowStyle Normal -ArgumentList @('--rokin-smoke', '-screen-fullscreen', '0', '-screen-width', '1280', '-screen-height', '720', '-logFile', ('"' + (Join-Path $evidenceRoot 'player.log') + '"')) -PassThru
    if (-not $playerProcess.WaitForExit(120000)) { throw "PC smoke timed out; inspect process $($playerProcess.Id)." }
    if ($playerProcess.ExitCode -ne 0) { throw 'PC smoke failed; inspect player.log' }
    $evidence = Get-Content -LiteralPath (Join-Path $evidenceRoot 'player-smoke.json') -Raw | ConvertFrom-Json
    if (-not $evidence.nativeCipherLoaded -or $evidence.connectedToGame -or $evidence.width -le 0 -or $evidence.height -le 0) { throw 'Invalid PC login-smoke evidence' }
    if (-not (Test-Path -LiteralPath (Join-Path $evidenceRoot 'scene-smoke.png'))) { throw 'PC screenshot missing' }
    Add-Type -AssemblyName System.Drawing
    $screenshot = [System.Drawing.Bitmap]::new((Join-Path $evidenceRoot 'scene-smoke.png'))
    try {
        $colors = [System.Collections.Generic.HashSet[int]]::new()
        for ($pixelY = 4; $pixelY -lt $screenshot.Height; $pixelY += 8) {
            for ($pixelX = 4; $pixelX -lt $screenshot.Width; $pixelX += 8) {
                [void]$colors.Add($screenshot.GetPixel($pixelX, $pixelY).ToArgb())
            }
        }
        if ($colors.Count -lt 16) { throw 'PC screenshot is blank/uniform; startup is not render acceptance.' }
    } finally { $screenshot.Dispose() }
    Write-Output 'PC login/geometry smoke passed. Live login/combat/loot acceptance was NOT run.'
}
