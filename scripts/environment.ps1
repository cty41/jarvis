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

function Get-JarvisUv([switch]$Install) {
    $exe = if ($IsWindows) { 'uv.exe' } else { 'uv' }
    $dir = Get-JarvisEnvironment 'bootstrap/uv-0.12.2'
    $target = Join-Path $dir $exe
    $system = Get-Command uv -CommandType Application -ErrorAction Ignore | Select-Object -First 1
    foreach ($candidate in $system.Source,$target) {
        if (!$candidate -or !(Test-Path -LiteralPath $candidate -PathType Leaf)) { continue }
        try {
            $version = & $candidate --version 2>$null
            if (!$LASTEXITCODE -and $version -match '^uv \d+\.') { return $candidate }
        } catch { continue }
    }
    if (!$Install) { return }
    $arch = [Runtime.InteropServices.RuntimeInformation]::ProcessArchitecture
    $os = if ($IsWindows) {'windows'} elseif ($IsMacOS) {'macos'} elseif ($arch -eq 'X64' -and (Test-Path /lib/ld-musl-x86_64.so.1)) {'musl'} else {'linux'}
    $pins = Get-Content "$PSScriptRoot/uv-bootstrap.json" -Raw | ConvertFrom-Json -AsHashtable
    $pin = $pins["$os-$arch"]
    if (!$pin) { throw "Install uv manually for $os-$arch and retry." }
    $null = New-Item -Type Directory -Force -Path $dir
    $wheel = Join-Path $dir "$([guid]::NewGuid()).whl"
    $stage = "$wheel-$exe"
    try {
        Invoke-WebRequest -Uri $pin.url -OutFile $wheel -TimeoutSec 180
        if ((Get-FileHash -LiteralPath $wheel -Algorithm SHA256).Hash -ne $pin.sha256) { throw 'Invalid uv wheel digest' }
        $zip = [IO.Compression.ZipFile]::OpenRead($wheel)
        try {
            $entry = $zip.GetEntry("uv-0.12.2.data/scripts/$exe")
            if (!$entry) { throw 'Missing uv executable in wheel' }
            [IO.Compression.ZipFileExtensions]::ExtractToFile($entry,$stage)
        } finally { $zip.Dispose() }
        if (!$IsWindows) { & chmod 755 $stage; if ($LASTEXITCODE) { throw 'Cannot set uv permissions' } }
        $version = & $stage --version
        if ($LASTEXITCODE -or $version -notmatch '^uv 0\.12\.2\b') { throw 'Cannot start downloaded uv' }
        [IO.File]::Move($stage,$target,$true)
        return $target
    } finally {
        foreach ($file in $wheel,$stage) { if (Test-Path -LiteralPath $file) { Remove-Item -LiteralPath $file } }
    }
}
