[CmdletBinding()]
param([ValidateSet('base','dev','audio','wallpaper','pdf')][string]$Group='base',[switch]$InstallBrowser,[switch]$BootstrapUv,[switch]$PackagesOnly)
$ErrorActionPreference='Stop'
. "$PSScriptRoot/environment.ps1"
$baseline = Get-JarvisBaseline
$old = $env:UV_PROJECT_ENVIRONMENT
try {
    $env:UV_PROJECT_ENVIRONMENT = Get-JarvisEnvironment $Group
    $options = if ($Group -ne 'base') { @('--group',$Group) } else { @() }
    Write-Host "Preparing $Group in $env:UV_PROJECT_ENVIRONMENT (may download Python and packages, no models)"
    $uv = Get-JarvisUv -Install:$BootstrapUv
    if (!$uv) { throw "Install uv first or authorize -BootstrapUv." }
    & $uv sync --python $baseline --index-url https://pypi.org/simple --project (Split-Path $PSScriptRoot) --locked --no-default-groups @options
    if ($LASTEXITCODE) { throw "uv sync failed for $Group" }
    & (Get-JarvisPython $Group) -c (Get-JarvisPythonCheck)
    Write-Host "Python entry: $(Get-JarvisPython $Group)"
    if ($LASTEXITCODE) { throw 'Interpreter check failed' }
    # The lock records the Python environment only. Probe assets and browser independently.
    (Get-JarvisFingerprint) -join ':' | Set-Content "$env:UV_PROJECT_ENVIRONMENT/.jarvis-lock"
    if ($Group -eq 'pdf' -and !$PackagesOnly) {
        Write-Host 'Preparing browser assets from registry.npmjs.org (integrity checked)'
        & (Get-JarvisPython pdf) -B "$PSScriptRoot/../tools/pdf-render/assets.py"
        if ($LASTEXITCODE) { throw 'Cannot prepare PDF assets' }
        $browserOptions = @()
        if ($InstallBrowser) { $browserOptions += '--install-browser' }
        & (Get-JarvisPython pdf) -B "$PSScriptRoot/../tools/pdf-render/probe.py" @browserOptions
        if ($LASTEXITCODE) { throw 'Check PDF assets, Chromium executable and CJK fonts' }
    }

} finally { $env:UV_PROJECT_ENVIRONMENT = $old }
