# Spirit Realm - display add-on installer (run through install.cmd).
# Finds the game through Steam, sets aside the game's UE4SS v3, copies the add-on, and puts the Steam
# launch option in the clipboard. Nothing outside the game folder is changed.
param([string]$GameDir)
$ErrorActionPreference = 'Stop'
$src = Split-Path -Parent $PSScriptRoot          # folder where the zip was extracted

# plain string paths: Join-Path fails on a library whose drive is gone (unplugged disk)
function Test-Game([string]$dir) { $dir -and (Test-Path -LiteralPath ($dir.TrimEnd('\') + '\Windows\X_Game.exe')) }

function Find-Game {
    if (Test-Game $src) { return $src }           # zip extracted straight into the game folder
    $libs = @()
    $steam = (Get-ItemProperty 'HKCU:\Software\Valve\Steam' -ErrorAction SilentlyContinue).SteamPath
    if ($steam) {
        $libs += $steam
        $vdf = Join-Path $steam 'steamapps\libraryfolders.vdf'
        if (Test-Path $vdf) {
            foreach ($m in [regex]::Matches((Get-Content $vdf -Raw), '"path"\s+"([^"]+)"')) { $libs += ($m.Groups[1].Value -replace '\\\\', '\') }
        }
    }
    foreach ($lib in $libs) {
        $g = $lib.TrimEnd('\') + '\steamapps\common\SpiritRealm'
        if (Test-Game $g) { return (Resolve-Path $g).Path }
    }
    return $null
}

function Get-Sha1([string]$file) {   # built-in hash: that cmdlet is missing when PSModulePath points to PowerShell 7
    $sha = [System.Security.Cryptography.SHA1]::Create()
    $fs = [System.IO.File]::OpenRead($file)
    try { [BitConverter]::ToString($sha.ComputeHash($fs)) } finally { $fs.Dispose(); $sha.Dispose() }
}

function Copy-Tree([string]$from, [string]$to) {
    robocopy $from $to /E /IS /IT /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "copy failed: $from -> $to (robocopy $LASTEXITCODE)" }
}

try {
    $game = if ($GameDir) { $GameDir } else { Find-Game }
    if (-not (Test-Game $game)) {
        Write-Host 'Spirit Realm was not found. Run again with the game folder, for example:'
        Write-Host '  install.cmd "D:\SteamLibrary\steamapps\common\SpiritRealm"'
        exit 1
    }
    $game = (Resolve-Path $game).Path
    if (Get-Process -Name 'X_Game-Win64-Shipping', 'X_GameLauncher-Win64-Shipping' -ErrorAction SilentlyContinue) {
        Write-Host 'Close the game and its launcher first, then run install.cmd again.'; exit 1
    }
    Write-Host "Game folder: $game"
    $win64 = Join-Path $game 'Windows\X_Game\Binaries\Win64'
    $ours = Join-Path $src 'Windows\X_Game\Binaries\Win64\ue4ss\UE4SS.dll'

    # 1. the game's UE4SS v3 crashes on this engine: set it aside (kept, not deleted)
    $ue = Join-Path $win64 'ue4ss'
    $dll = Join-Path $ue 'UE4SS.dll'
    if ((Test-Path $dll) -and ($src -ne $game) -and ((Get-Sha1 $dll) -ne (Get-Sha1 $ours))) {
        $keep = Join-Path $game ('SpiritRealmEN\backup\ue4ss_' + (Get-Date -Format 'yyyyMMdd_HHmmss'))
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $keep) | Out-Null
        Move-Item $ue $keep
        Write-Host "Old UE4SS moved to $keep"
    }

    # 2. copy the add-on (dwmapi.dll may be read-only)
    if ($src -ne $game) {
        $proxy = Join-Path $win64 'dwmapi.dll'
        if (Test-Path $proxy) { Set-ItemProperty $proxy -Name IsReadOnly -Value $false }
        Copy-Tree (Join-Path $src 'Windows') (Join-Path $game 'Windows')
        Copy-Tree (Join-Path $src 'SpiritRealmEN') (Join-Path $game 'SpiritRealmEN')
    }
    if (-not (Test-Path (Join-Path $win64 'SpiritRealmEN_ue4ss\SpiritRealmEN\scripts\main.lua'))) { throw 'the add-on files are missing after the copy' }

    # 3. launch option
    $opt = '"' + (Join-Path $game 'SpiritRealmEN\play.cmd') + '" %command%'
    try { Set-Clipboard -Value $opt; $clip = ' (already copied: just paste it)' } catch { $clip = '' }
    Write-Host ''
    Write-Host ('Installed. Last step, in Steam: Spirit Realm > Properties > Launch options, enter' + $clip + ':')
    Write-Host "  $opt"
    Write-Host ''
    Write-Host 'Then launch the game from Steam, language on Simplified Chinese.'
    Write-Host 'To update Workshop mods later: clear the launch option, run the launcher once, then set it back.'
    exit 0
} catch {
    Write-Host "Error: $($_.Exception.Message)"
    exit 1
}
