# Isolate all state. No downloads, user libraries or actual host configuration.
$ErrorActionPreference = 'Stop'
$repo = Split-Path $PSScriptRoot
$fixture = Join-Path ([IO.Path]::GetTempPath()) ("jarvis-runtime-" + [guid]::NewGuid())
$originalPath = $env:PATH
try {
    New-Item -ItemType Directory -Path "$fixture/scripts","$fixture/project" | Out-Null
    foreach ($file in 'doctor.ps1','prepare.ps1','smoke.ps1','environment.ps1','install-skills.json','capabilities.json') {
        Copy-Item -LiteralPath "$PSScriptRoot/$file" -Destination "$fixture/scripts"
    }
    foreach ($file in 'pyproject.toml','uv.lock','.python-version') {
        Copy-Item -LiteralPath "$repo/$file" -Destination $fixture
    }
    . "$fixture/scripts/environment.ps1"
    $stamp = Get-JarvisFingerprint
    Add-Content "$fixture/uv.lock" '# changed'
    if (($stamp -join ':') -eq ((Get-JarvisFingerprint) -join ':')) { throw 'Stale lock went unnoticed' }
    foreach ($file in '.python-version','uv.lock','pyproject.toml') {
        $pin = Get-JarvisBaseline
        (Get-Content "$fixture/$file" -Raw).Replace($pin,'0.1') | Set-Content "$fixture/$file"
        $failed = $false
        try { $null = Get-JarvisBaseline } catch { $failed = $_.Exception.Message.Contains($file) }
        if (!$failed) { throw "Ignored mismatch in $file" }
        Copy-Item "$repo/$file" $fixture -Force
    }
    $broken = @{group='unknown'; external=@('no-probe'); requires=@('missing.py')}
    $issues = (Test-JarvisCapability $broken $fixture sample) -join ', '
    foreach ($term in 'unknown group','missing probe','missing tests','restore missing.py') {
        if (!$issues.Contains($term)) { throw "No diagnostic for $term" }
    }
    $env:PATH = $PSHOME
    $report = & "$fixture/scripts/doctor.ps1" -ProjectRoot "$fixture/project" -Json | ConvertFrom-Json
    $manifest = Get-Content -Raw "$fixture/scripts/install-skills.json" | ConvertFrom-Json
    $expected = @($manifest.defaultSkills + $manifest.scopeGuardSkills | Sort-Object -Unique)
    if ($manifest.defaultSkills -notcontains 'eval-capture' -or
        (Compare-Object $expected $report.skill) -or
        ($report | Where-Object functional -ne 'untested')) { throw 'Invalid state report' }
    foreach ($key in 'memo-inbox','audio-transcribe','knowledge-maintenance','skill-wallpaper') {
        if (($report | Where-Object skill -eq $key).runtime -notmatch 'install uv') { throw "Missing uv ignored for $key" }
    }
    if (($report | Where-Object skill -eq 'grill-me').runtime -notmatch 'link grilling') { throw 'Missing route' }
    if (($report | Where-Object skill -eq 'answer-export').configuration -notmatch 'restore tools/pdf-render') { throw 'Missing renderer' }
    $md = $report | Where-Object skill -eq 'answer-export'
    if ($md.runtime -notmatch 'restore answer-export' -or $md.runtime -match 'pdf-render' -or $md.configuration -notmatch 'Markdown') { throw 'Markdown and PDF diagnostics conflated' }
    if (($report | Where-Object skill -eq 'eli5').runtime -ne 'host only') { throw 'Optional failure spread' }
    if (($report | Where-Object skill -eq 'audio-transcribe').runtime -notmatch 'install FFmpeg') { throw 'Missing FFmpeg' }
    if (($report | Where-Object skill -eq 'knowledge-maintenance').runtime -notmatch 'install Git') { throw 'Missing Git' }
    . "$repo/scripts/environment.ps1"
    $env:PATH = $originalPath
    $python = Get-JarvisPython dev
    if (Test-JarvisEnvironment dev) {
        $dir = "$fixture/中文 空格"
        New-Item -Type Directory $dir | Out-Null
        Push-Location $dir
        try {
            'import sys; print(sys.argv[1], sys.stdin.buffer.read().hex()); sys.exit(7)' | Set-Content sample.py
            $sample = "$dir/sample.py"
            $direct = '原文' | & $python -X utf8 -B $sample '参数 一'
            if ($LASTEXITCODE -ne 7) { throw 'Direct exit code' }
            $wrapped = '原文' | & "$PSHOME/pwsh" -NoProfile -File "$repo/scripts/run.ps1" dev $sample '参数 一'
            if ($LASTEXITCODE -ne 7 -or $direct -ne $wrapped -or $direct -notmatch '参数 一 e58e9fe69687') {
                throw "Launcher mismatch $direct vs $wrapped"
            }
            $pipeline = '原文' | & "$repo/scripts/run.ps1" dev $sample '参数 一'
            if ($LASTEXITCODE -ne 7 -or $pipeline -ne $direct) { throw 'Object pipeline changed' }

            # Send bytes to pwsh itself, independent of PowerShell string framing.
            $spec = [Diagnostics.ProcessStartInfo]::new((Get-Process -Id $PID).Path)
            $spec.UseShellExecute = $false
            $spec.CreateNoWindow = $true
            $spec.RedirectStandardInput = $true
            $spec.RedirectStandardOutput = $true
            foreach ($arg in '-NoProfile','-File',"$repo/scripts/run.ps1",'dev',$sample,'arg') {
                $spec.ArgumentList.Add($arg)
            }
            $bytes = [Text.Encoding]::UTF8.GetBytes("原文" + [char]10 + "a" + [char]13 + [char]10 + "last  ")
            $child = [Diagnostics.Process]::Start($spec)
            try {
                $child.StandardInput.BaseStream.Write($bytes, 0, $bytes.Length)
                $child.StandardInput.Close()
                $result = $child.StandardOutput.ReadToEnd().TrimEnd()
                $child.WaitForExit()
                if ($child.ExitCode -ne 7 -or $result -ne "arg $([Convert]::ToHexString($bytes))") {
                    throw "Redirected stdin bytes changed: $result"
                }
            } finally { $child.Dispose() }
        } finally { Pop-Location }
    }
    Write-Host '[test-runtime] PASS'
} finally {
    $env:PATH = $originalPath
    $item = Get-Item -LiteralPath $fixture
    if (!$item.LinkType -and $item.Name -match '^jarvis-runtime-[a-f0-9-]{36}$' -and
        $item.Parent.FullName -eq (Get-Item -LiteralPath ([IO.Path]::GetTempPath())).FullName) {
        Remove-Item -LiteralPath $item.FullName -Recurse -Force
    }
}
