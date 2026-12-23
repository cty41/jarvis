function Get-JarvisBaseline {
    $pin = (Get-Content "$PSScriptRoot/../.python-version" -Raw).Trim()
    if ($pin -notmatch '^(\d+)\.(\d+)$') { throw "Invalid .python-version $pin (expected major.minor)" }
    $next = "$($Matches[1]).$([int]$Matches[2]+1)"
    foreach ($file in 'pyproject.toml','uv.lock') {
        $content = Get-Content "$PSScriptRoot/../$file" -Raw
        if ($content -notmatch '(?m)^requires-python\s*=\s*"([^"]+)"' -or
            ($Matches[1] -replace '\s','') -notin ">=${pin},<$next","==$pin.*") {
            throw "$file requires-python conflicts with .python-version ($pin). Restore matching files or regenerate the lock."
        }
    }
    return $pin
}
function Get-JarvisPythonCheck {
    $pin = Get-JarvisBaseline
    "import sys; sys.exit(0 if sys.version_info[:2] == ($($pin.Replace('.',','))) else 1)"
}
function Test-JarvisCapability($Info, $Root, $Name) {
    $issues = @()
    if ($Info.group -and ($Info.group -notin 'base','pdf','dev','wallpaper','audio' -or
        ($Info.group -ne 'base' -and !((Get-Content "$Root/pyproject.toml") -match "^$([regex]::Escape($Info.group))\s*=")))) {
        $issues += "unknown group $($Info.group) for $Name"
    }
    foreach ($probe in $Info.external) {
        if ($probe -notin 'git','pwsh','ffmpeg','cached model','Chromium-compatible browser','fonts for source text') {
            $issues += "missing probe for $probe"
        }
    }
    foreach ($path in $Info.requires) {
        if (!(Test-Path -LiteralPath "$Root/$path" -PathType Leaf)) { $issues += "restore $path" }
    }
    if ($Info.group -and !$Info.tests) { $issues += "missing tests for $Name" }
    $issues
}
function Get-JarvisEnvironment([string]$Group) {
    $root = Split-Path $PSScriptRoot
    $key = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($root))).Substring(0,16)
    $cache = [Environment]::GetFolderPath('LocalApplicationData')
    if (!$cache) { $cache = Join-Path $HOME '.cache' }
    Join-Path $cache "jarvis/envs/$key/$Group"
}
function Get-JarvisPython([string]$Group) {
    $envDir = Get-JarvisEnvironment $Group
    if ($IsWindows) { "$envDir/Scripts/python.exe" } else { "$envDir/bin/python" }
}
function Get-JarvisFingerprint {
    foreach ($path in 'uv.lock','pyproject.toml','.python-version') {
        (Get-FileHash -LiteralPath "$PSScriptRoot/../$path").Hash
    }
}
function Test-JarvisEnvironment([string]$Group) {
    $null = Get-JarvisBaseline
    $stamp = "$(Get-JarvisEnvironment $Group)/.jarvis-lock"
    (Test-Path $stamp) -and (Test-Path (Get-JarvisPython $Group)) -and
        ((Get-Content $stamp -Raw).Trim() -eq ((Get-JarvisFingerprint) -join ':'))
}
