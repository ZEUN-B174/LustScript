<#
.SYNOPSIS
    Global installer and uninstaller for LustScript (.ah) on Windows.

.DESCRIPTION
    Downloads the standalone lustscript-windows-x64.exe from GitHub Releases
    (with SHA-256 verification), installs lustscript.exe and its short alias
    ah.exe into %LOCALAPPDATA%\LustScript\bin, and registers the directory in
    the current user's PATH.

.EXAMPLE
    irm https://raw.githubusercontent.com/ZEUN-B174/LustScript/main/install.ps1 | iex

.EXAMPLE
    $env:LUSTSCRIPT_VERSION = "v3.0.0"
    irm https://raw.githubusercontent.com/ZEUN-B174/LustScript/main/install.ps1 | iex

.EXAMPLE
    .\install.ps1 -FromLocal .\dist\lustscript.exe

.EXAMPLE
    .\install.ps1 -Uninstall
#>
param(
    [string]$Version = $(if ($env:LUSTSCRIPT_VERSION) { $env:LUSTSCRIPT_VERSION } else { 'latest' }),
    [string]$InstallDir = $(if ($env:LUSTSCRIPT_INSTALL_DIR) { $env:LUSTSCRIPT_INSTALL_DIR } else { Join-Path $env:LOCALAPPDATA 'LustScript\bin' }),
    [string]$FromLocal = $(if ($env:LUSTSCRIPT_FROM_LOCAL) { $env:LUSTSCRIPT_FROM_LOCAL } else { '' }),
    [string]$Repo = $(if ($env:LUSTSCRIPT_REPO) { $env:LUSTSCRIPT_REPO } else { 'ZEUN-B174/LustScript' }),
    [switch]$NoPath,
    [switch]$Uninstall
)

$ErrorActionPreference = 'Stop'

if (-not $Uninstall -and $env:LUSTSCRIPT_UNINSTALL -match '^(1|true|yes)$') {
    $Uninstall = $true
}
if (-not $NoPath -and $env:LUSTSCRIPT_NO_PATH -match '^(1|true|yes)$') {
    $NoPath = $true
}

function Format-PathEntry {
    param([string]$Entry)
    if ([string]::IsNullOrWhiteSpace($Entry)) { return '' }
    return $Entry.Trim().TrimEnd('\')
}

function Get-UserPathEntries {
    $raw = [Environment]::GetEnvironmentVariable('Path', 'User')
    if ([string]::IsNullOrEmpty($raw)) { return @() }
    return @($raw -split ';' | Where-Object { -not [string]::IsNullOrWhiteSpace($_) })
}

function Add-ToUserPath {
    param([string]$Dir)
    $normDir = Format-PathEntry $Dir
    $entries = Get-UserPathEntries
    $exists = $false
    foreach ($entry in $entries) {
        if ((Format-PathEntry $entry) -ieq $normDir) {
            $exists = $true
            break
        }
    }
    if (-not $exists) {
        $newPath = ($entries + $Dir) -join ';'
        [Environment]::SetEnvironmentVariable('Path', $newPath, 'User')
        Write-Host "[LustScript] Added to User PATH: $Dir"
    }

    $procEntries = @($env:Path -split ';' | Where-Object { -not [string]::IsNullOrWhiteSpace($_) })
    $procExists = $false
    foreach ($entry in $procEntries) {
        if ((Format-PathEntry $entry) -ieq $normDir) {
            $procExists = $true
            break
        }
    }
    if (-not $procExists) {
        $env:Path = "$env:Path;$Dir"
    }
}

function Remove-FromUserPath {
    param([string]$Dir)
    $normDir = Format-PathEntry $Dir
    $entries = Get-UserPathEntries
    $kept = @($entries | Where-Object { (Format-PathEntry $_) -ine $normDir })
    if ($kept.Count -ne $entries.Count) {
        [Environment]::SetEnvironmentVariable('Path', ($kept -join ';'), 'User')
        Write-Host "[LustScript] Removed from User PATH: $Dir"
    }

    $procEntries = @($env:Path -split ';' | Where-Object { -not [string]::IsNullOrWhiteSpace($_) })
    $procKept = @($procEntries | Where-Object { (Format-PathEntry $_) -ine $normDir })
    $env:Path = $procKept -join ';'
}

if ($Uninstall) {
    $exePath = Join-Path $InstallDir 'lustscript.exe'
    $aliasPath = Join-Path $InstallDir 'ah.exe'
    foreach ($target in @($aliasPath, $exePath)) {
        if (Test-Path -LiteralPath $target) {
            Remove-Item -LiteralPath $target -Force
            Write-Host "[LustScript] Removed: $target"
        }
    }
    if (-not $NoPath) {
        Remove-FromUserPath -Dir $InstallDir
    }

    if ($env:LOCALAPPDATA) {
        $cacheDir = Join-Path $env:LOCALAPPDATA 'LustScript\cache'
        if (Test-Path -LiteralPath $cacheDir) {
            Remove-Item -LiteralPath $cacheDir -Recurse -Force
            Write-Host "[LustScript] Removed cache: $cacheDir"
        }
    }

    if ((Test-Path -LiteralPath $InstallDir) -and (@(Get-ChildItem -LiteralPath $InstallDir -Force).Count -eq 0)) {
        Remove-Item -LiteralPath $InstallDir -Force
        $parentDir = Split-Path -Parent $InstallDir
        if ($parentDir -and (Split-Path -Leaf $parentDir) -ieq 'LustScript' -and (Test-Path -LiteralPath $parentDir) -and (@(Get-ChildItem -LiteralPath $parentDir -Force).Count -eq 0)) {
            Remove-Item -LiteralPath $parentDir -Force
        }
    }
    Write-Host '[LustScript] Uninstall complete.'
    return
}

$assetName = 'lustscript-windows-x64.exe'
$tempRoot = Join-Path ([System.IO.Path]::GetTempPath()) ("lustscript-install-" + [System.Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force -Path $tempRoot | Out-Null

try {
    $stagedExe = Join-Path $tempRoot 'lustscript.exe'

    if (-not [string]::IsNullOrWhiteSpace($FromLocal)) {
        if (-not (Test-Path -LiteralPath $FromLocal)) {
            throw "Local executable not found: $FromLocal"
        }
        Write-Host "[LustScript] Installing from local binary: $FromLocal"
        Copy-Item -LiteralPath $FromLocal -Destination $stagedExe -Force
    } else {
        try {
            [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
        } catch {
            # Ignore on newer .NET runtimes where TLS is OS-managed
        }

        if ($Version -eq 'latest') {
            $baseUrl = "https://github.com/$Repo/releases/latest/download"
        } else {
            $baseUrl = "https://github.com/$Repo/releases/download/$Version"
        }

        $exeUrl = "$baseUrl/$assetName"
        $sumsUrl = "$baseUrl/SHA256SUMS.txt"
        $sumsFile = Join-Path $tempRoot 'SHA256SUMS.txt'

        Write-Host "[LustScript] Downloading $assetName ($Version)..."
        Invoke-WebRequest -Uri $exeUrl -OutFile $stagedExe -UseBasicParsing

        Write-Host '[LustScript] Verifying SHA-256 checksum...'
        Invoke-WebRequest -Uri $sumsUrl -OutFile $sumsFile -UseBasicParsing

        $expectedHash = $null
        foreach ($line in Get-Content -LiteralPath $sumsFile) {
            if ($line -match '^\s*([0-9a-fA-F]{64})\s+\*?(.+?)\s*$') {
                if ($Matches[2] -eq $assetName) {
                    $expectedHash = $Matches[1].ToLowerInvariant()
                    break
                }
            }
        }
        if (-not $expectedHash) {
            throw "Checksum entry for '$assetName' not found in SHA256SUMS.txt."
        }

        $actualHash = (Get-FileHash -LiteralPath $stagedExe -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($actualHash -ne $expectedHash) {
            throw "SHA-256 mismatch for $assetName (expected $expectedHash, got $actualHash)."
        }
        Write-Host '[LustScript] Checksum verified.'
    }

    New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null

    $destExe = Join-Path $InstallDir 'lustscript.exe'
    $destAlias = Join-Path $InstallDir 'ah.exe'

    if (Test-Path -LiteralPath $destAlias) {
        Remove-Item -LiteralPath $destAlias -Force
    }
    if (Test-Path -LiteralPath $destExe) {
        Remove-Item -LiteralPath $destExe -Force
    }

    Move-Item -LiteralPath $stagedExe -Destination $destExe -Force

    try {
        New-Item -ItemType HardLink -Path $destAlias -Target $destExe | Out-Null
    } catch {
        Copy-Item -LiteralPath $destExe -Destination $destAlias -Force
    }

    if (-not $NoPath) {
        Add-ToUserPath -Dir $InstallDir
    }

    Write-Host ''
    Write-Host '[LustScript] Installation complete!'
    Write-Host "  Binary : $destExe"
    Write-Host "  Alias  : $destAlias"
    Write-Host ''
    Write-Host 'Try running (open a new terminal if another window does not see it yet):'
    Write-Host '  lustscript --version'
    Write-Host '  lustscript --help'
    Write-Host '  ah'
    Write-Host '  ah hello.ah'
} finally {
    if (Test-Path -LiteralPath $tempRoot) {
        Remove-Item -LiteralPath $tempRoot -Recurse -Force -ErrorAction SilentlyContinue
    }
}
