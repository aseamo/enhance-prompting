<#
.SYNOPSIS
    Installs the Lean-Loop & High-Signal Agent Protocol (v2) globally for Antigravity,
    and optionally initializes a project-isolated Second Brain (.agents/memory/).
.PARAMETER WithSecondBrainLock
    Install the variant that includes the Opt-In Second Brain Lock rule.
.PARAMETER InitProjectBrain
    Path to a project root where starter .agents/memory/ files should be initialized.
#>
param(
    [switch]$WithSecondBrainLock,
    [string]$InitProjectBrain = ""
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$TargetDir = Join-Path $HOME ".gemini\config"
$TargetFile = Join-Path $TargetDir "AGENTS.md"

New-Item -ItemType Directory -Force -Path $TargetDir | Out-Null

if (Test-Path $TargetFile) {
    $BackupFile = "$TargetFile.bak"
    Copy-Item -Path $TargetFile -Destination $BackupFile -Force
    Write-Output "Backed up existing AGENTS.md to $BackupFile"
}

$SourceFile = if ($WithSecondBrainLock) {
    Join-Path $RepoRoot "templates\AGENTS.with-second-brain.md"
} else {
    Join-Path $RepoRoot "AGENTS.md"
}

Copy-Item -Path $SourceFile -Destination $TargetFile -Force
Write-Output "Installed protocol to $TargetFile (mode: $(if ($WithSecondBrainLock) { 'protocol+second-brain-lock' } else { 'stateless-protocol-only' }))"

if ($InitProjectBrain -ne "") {
    if (-not (Test-Path $InitProjectBrain)) {
        throw "Project path does not exist: $InitProjectBrain"
    }
    $MemDir = Join-Path $InitProjectBrain ".agents\memory"
    $SessDir = Join-Path $MemDir "sessions"
    New-Item -ItemType Directory -Force -Path $SessDir | Out-Null

    $TemplateDir = Join-Path $RepoRoot "templates\second-brain"
    foreach ($name in @("STATE.md", "DECISIONS.md", "LESSONS.md")) {
        $dst = Join-Path $MemDir $name
        if (-not (Test-Path $dst)) {
            Copy-Item -Path (Join-Path $TemplateDir $name) -Destination $dst
            Write-Output "Created $dst"
        } else {
            Write-Output "Skipped existing $dst"
        }
    }
}
