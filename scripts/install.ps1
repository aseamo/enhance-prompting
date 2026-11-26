<#
.SYNOPSIS
    Installs the Lean-Loop & High-Signal Agent Protocol (v2) to AGENTS.md.
.PARAMETER Target
    Optional destination file path (defaults to ~/.gemini/config/AGENTS.md).
#>
param(
    [string]$Target = ""
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$SourceFile = Join-Path $RepoRoot "AGENTS.md"

if ($Target -eq "") {
    $Target = Join-Path $HOME ".gemini\config\AGENTS.md"
}

$TargetDir = Split-Path -Parent $Target
if ($TargetDir -and -not (Test-Path $TargetDir)) {
    New-Item -ItemType Directory -Force -Path $TargetDir | Out-Null
}

if (Test-Path $Target) {
    $BackupFile = "$Target.bak"
    Copy-Item -Path $Target -Destination $BackupFile -Force
    Write-Output "Backed up existing AGENTS.md to $BackupFile"
}

Copy-Item -Path $SourceFile -Destination $Target -Force
Write-Output "Installed Lean-Loop & High-Signal Agent Protocol (v2) to $Target"
