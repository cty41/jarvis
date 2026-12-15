#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Validate this skills repository before pushing.

.DESCRIPTION
    - nesting audit: rejects any SKILL.md deeper than <root>/<skill-name>/
    - per-skill quick_validate (when the skill-creator validator is installed)
    - relative markdown link check inside every skill directory
    - isolated installer/install-removal tests
    - OKF-lite unit tests
    - wallpaper generator unit tests

    Exit code 0 = green, 1 = failures.
#>
[CmdletBinding()]
param(
    [switch]$SkipOkf
)

$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Split-Path -Parent $PSScriptRoot)).Path
$failures = 0
$optionalSkips = [Collections.Generic.List[string]]::new()

function Write-Step([string]$Message) { Write-Host "[validate] $Message" }
function Invoke-Python {
    if (Get-Command uv -ErrorAction SilentlyContinue) { & uv run --quiet --no-project @script:uvWith python @args }
    else { & python @args }
}
function Test-WindowsLike {
    if ($null -ne $IsWindows) { return [bool]$IsWindows }
    return $env:OS -eq 'Windows_NT'
}

# --- 1. nesting audit -------------------------------------------------------
$nested = Get-ChildItem -Path $repoRoot -Recurse -Filter 'SKILL.md' -File | Where-Object {
    $rel = $_.FullName.Substring($repoRoot.Length + 1) -replace '\\', '/'
    if ($rel.StartsWith('.git/') -or $rel.StartsWith('.worktrees/')) { return $false }
    # npm-installed Playwright ships its own unrelated SKILL.md files.
    if ($rel.StartsWith('tools/pdf-render/node_modules/')) { return $false }
    ($rel -split '/').Count -ne 2
}
if ($nested) {
    Write-Step 'NESTING AUDIT FAILED:'
    $nested | ForEach-Object { Write-Host "  [FAIL] $($_.FullName)" -ForegroundColor Red }
    $failures++
} else {
    Write-Step 'nesting audit ok (all SKILL.md are one level deep)'
}

# --- 2. per-skill quick_validate --------------------------------------------
$skillDirs = @(
    Get-ChildItem -Path $repoRoot -Directory | Where-Object { Test-Path (Join-Path $_.FullName 'SKILL.md') }
)
if (Test-WindowsLike) {
    $validator = Join-Path (Join-Path $HOME '.codex') 'skills\.system\skill-creator\scripts\quick_validate.py'
} else {
    $validator = Join-Path (Join-Path $HOME '.codex') 'skills/.system/skill-creator/scripts/quick_validate.py'
}
$script:uvWith = @('--with', 'pyyaml')
$previousEap = $ErrorActionPreference
$ErrorActionPreference = 'Continue'
$yamlReady = $false
if (Test-Path $validator) {
    Invoke-Python -c 'import yaml' 2>&1 | Out-Null
    $yamlReady = $LASTEXITCODE -eq 0
}
$ErrorActionPreference = $previousEap
if (-not $yamlReady) { $script:uvWith = @() }
if ($yamlReady) {
    $previousEap = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    foreach ($skill in $skillDirs) {
        Write-Step "quick_validate: $($skill.Name)"
        Invoke-Python $validator $skill.FullName 2>&1 | ForEach-Object { Write-Host "  $_" }
        if ($LASTEXITCODE -ne 0) { $failures++ }
    }
    $ErrorActionPreference = $previousEap
} else {
    Write-Step 'quick_validate or its pyyaml dependency unavailable; skipped'
    $optionalSkips.Add('quick_validate unavailable')
}

# --- 3. relative markdown link check ----------------------------------------
foreach ($skill in $skillDirs) {
    $mdFiles = Get-ChildItem -Path $skill.FullName -Recurse -Filter '*.md' -File
    foreach ($file in $mdFiles) {
        $content = Get-Content -Path $file.FullName -Raw
        $matches = [regex]::Matches($content, '\]\(([^)]+)\)')
        foreach ($m in $matches) {
            $target = $m.Groups[1].Value
            if ($target -match '^(https?://|#|mailto:|/)') { continue }
            $fragment = $null
            if ($target -match '^(.*?)(#.*)$') { $target = $Matches[1]; $fragment = $Matches[2] }
            if ([string]::IsNullOrWhiteSpace($target)) { continue }
            $resolved = Join-Path $file.DirectoryName $target
            if (-not (Test-Path $resolved)) {
                Write-Host "[FAIL] $($file.FullName): broken link -> $target" -ForegroundColor Red
                $failures++
            }
        }
    }
    Write-Step "link check: $($skill.Name) ok"
}

# --- 4. isolated installer tests --------------------------------------------
Write-Step 'installer unit tests'
$previousEap = $ErrorActionPreference
$ErrorActionPreference = 'Continue'
& (Join-Path $PSScriptRoot 'test-install-user.ps1') 2>&1 | ForEach-Object { Write-Host "  $_" }
$ErrorActionPreference = $previousEap
if ($LASTEXITCODE -ne 0) { $failures++ }

# --- 5. OKF-lite unit tests -------------------------------------------------
if (-not $SkipOkf) {
    $okfDir = Join-Path (Join-Path $repoRoot 'tools') 'okf-lite'
    if (Test-Path (Join-Path $okfDir 'test_validate_bundle.py')) {
        Write-Step 'OKF-lite unit tests'
        $previousEap = $ErrorActionPreference
        $ErrorActionPreference = 'Continue'
        Invoke-Python -m unittest discover -s $okfDir -p 'test_*.py' 2>&1 | ForEach-Object { Write-Host "  $_" }
        $errorActionPreference = $previousEap
        if ($LASTEXITCODE -ne 0) { $failures++ }
    } else {
        Write-Step 'OKF-lite tests not found; skipped'
        $optionalSkips.Add('OKF tests missing')
    }
}

# --- 6. tests bundled with skills -------------------------------------------
foreach ($skill in $skillDirs) {
    $pyTests = @(Get-ChildItem -Path $skill.FullName -Recurse -Filter 'test_*.py' -File)
    foreach ($dir in @($pyTests | ForEach-Object DirectoryName | Sort-Object -Unique)) {
        Write-Step "python tests: $($dir.Substring($repoRoot.Length + 1))"
        $previousEap = $ErrorActionPreference
        $ErrorActionPreference = 'Continue'
        Invoke-Python -m unittest discover -s $dir -p 'test_*.py' 2>&1 | ForEach-Object { Write-Host "  $_" }
        $ErrorActionPreference = $previousEap
        if ($LASTEXITCODE -ne 0) { $failures++ }
    }

    $pesterTests = @(Get-ChildItem -Path $skill.FullName -Recurse -Filter '*.Tests.ps1' -File)
    if ($pesterTests.Count -eq 0) { continue }
    Write-Step "pester tests: $($skill.Name)"
    if (-not (Get-Module -ListAvailable Pester | Where-Object { $_.Version -ge [version]'5.5.0' })) {
        Write-Host '  [FAIL] Pester 5.5+ is required (Install-Module Pester -Scope CurrentUser)' -ForegroundColor Red
        $failures++
        continue
    }
    Import-Module Pester -MinimumVersion 5.5.0
    $config = New-PesterConfiguration
    $config.Run.Path = @($pesterTests.FullName)
    $config.Run.PassThru = $true
    $config.Output.Verbosity = 'Normal'
    $run = Invoke-Pester -Configuration $config
    if ($run.FailedCount -gt 0 -or $run.Result -ne 'Passed') { $failures++ }
}

# --- 7. Windows-only archive tool tests -------------------------------------
$archiveToolsDir = Join-Path $repoRoot 'tools/imgur-archive'
if (Test-Path (Join-Path $archiveToolsDir 'test_artsee.py')) {
    if (Test-WindowsLike) {
        Write-Step 'python tests: tools/imgur-archive'
        $previousEap = $ErrorActionPreference
        $ErrorActionPreference = 'Continue'
        Invoke-Python -m unittest discover -s $archiveToolsDir -p 'test_*.py' 2>&1 | ForEach-Object { Write-Host "  $_" }
        $ErrorActionPreference = $previousEap
        if ($LASTEXITCODE -ne 0) { $failures++ }
    } else {
        $optionalSkips.Add('imgur-archive tests are Windows-only (msvcrt)')
    }
}

# --- 8. wallpaper tool tests -------------------------------------------------
$wallpaperDir = Join-Path (Join-Path $repoRoot 'tools') 'wallpaper'
if (Test-Path (Join-Path $wallpaperDir 'test_wallpaper.py')) {
    Write-Step 'wallpaper unit tests'
    $previousUvWith = $script:uvWith
    $script:uvWith = @('--with', 'pillow')
    $previousEap = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    Invoke-Python -m unittest discover -s $wallpaperDir -p 'test_*.py' 2>&1 | ForEach-Object { Write-Host "  $_" }
    $ErrorActionPreference = $previousEap
    $script:uvWith = $previousUvWith
    if ($LASTEXITCODE -ne 0) { $failures++ }
} else {
    Write-Step 'wallpaper tests not found; skipped'
    $optionalSkips.Add('wallpaper tests missing')
}

Write-Step 'answer-to-pdf and shared renderer'
$pdfRoot = Join-Path $repoRoot 'tools/pdf-render'
if ((Get-Command node -ErrorAction SilentlyContinue) -and (Test-Path (Join-Path $pdfRoot 'node_modules/playwright-core'))) {
    & node --test (Join-Path $pdfRoot 'tests/export.test.mjs')
    if ($LASTEXITCODE -ne 0) { $failures++ }
} else {
    Write-Warning 'PDF tests skipped. Install Node and run npm ci in tools/pdf-render.'
    $optionalSkips.Add('PDF dependencies missing')
}

if ($failures -eq 0) {
    if ($SkipOkf) { $optionalSkips.Add('OKF explicitly skipped') }
    Write-Host "[validate] COMPLETED failures=0 optional_skips=$($optionalSkips.Count) ($($skillDirs.Count) skills); inspect test-level skips above" -ForegroundColor Green
    exit 0
} else {
    Write-Host "[validate] FAILED ($failures issue groups)" -ForegroundColor Red
    exit 1
}