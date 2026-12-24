param([string]$Skill,[switch]$Json,[string]$ProjectRoot)
. "$PSScriptRoot/environment.ps1"
$root = Split-Path $PSScriptRoot
$manifest = Get-Content "$PSScriptRoot/install-skills.json" -Raw | ConvertFrom-Json
$caps = Get-Content "$PSScriptRoot/capabilities.json" -Raw | ConvertFrom-Json -AsHashtable
$options = if ($ProjectRoot) { @('-Scope','Project','-ProjectRoot',$ProjectRoot) } else { @() }
$links = & (Get-Process -Id $PID).Path -NoProfile -File "$PSScriptRoot/smoke.ps1" -Json @options | ConvertFrom-Json
function Test-Program($Exe, $Arguments) {
    try {
        if (!(Get-Command $Exe -CommandType Application -ErrorAction Ignore)) { return $false }
        $null = & $Exe @Arguments 2>$null
        return $LASTEXITCODE -eq 0
    } catch { return $false }
}
$names = @($manifest.defaultSkills) + 'scope-guard'
if ($Skill -and $Skill -notin $names) { throw "Unknown skill: $Skill" }
$report = foreach ($name in $names) {
    if ($Skill -and $name -ne $Skill) { continue }
    $row = $links.results | Where-Object name -eq $name
    $link = if ($row.ok) {'ok'} elseif ($name -eq 'scope-guard') {'optional: use smoke -ScopeGuard'} else {'missing or invalid'}
    $issues = @()
    $config = if ($name -eq 'answer-export') {'Markdown; for PDF check answer-to-pdf separately'} else {'n/a'}
    $issues += @(Test-JarvisCapability $caps[$name] $root $name)
    $group = $caps[$name].group
    if ($group) {
        if (!(Test-Program uv @('--version'))) { $issues += 'install uv' }

        try {
            $check = Get-JarvisPythonCheck
            if (!(Test-JarvisEnvironment $group) -or !(Test-Program (Get-JarvisPython $group) @('-B','-c',$check)) -or
                ($group -eq 'audio' -and !(Test-Program (Get-JarvisPython audio) @('-B','-c','import numpy,faster_whisper')))) {
                $issues += "run scripts/setup.ps1 -Group $group"
            }
        } catch { $issues += $_.Exception.Message }
    }
    switch ($name) {
        'memo-inbox' { $config='supply vault or profile (not inspected)' }
        'life-knowledge' { $config='supply -VaultPath or profile (not inspected)' }
        'grill-me' { if (!($links.results | Where-Object name -eq grilling).ok) { $issues+='link grilling' } }
    }
    $pdfChecked = $false
    foreach ($external in $caps[$name].external) {
        switch ($external) {
        'git' { if (!(Test-Program git @('--version'))) { $issues+='install Git' } }
        'pwsh' { if (!(Test-Program pwsh @('--version'))) { $issues+='install PowerShell' } }
        'ffmpeg' {
            if (!(Test-Program ffmpeg @('-version'))) { $issues+='install FFmpeg' }
        }
        'cached model' {
            $hub = if ($env:HF_HUB_CACHE) {$env:HF_HUB_CACHE} elseif ($env:HF_HOME) {"$env:HF_HOME/hub"} else {"$HOME/.cache/huggingface/hub"}
            $config = if (Test-Path "$hub/models--Systran--faster-whisper-medium/snapshots/*/model.bin") {'medium file found; load untested'} else {'prepare medium model or select cached alternative'}
        }
        { $_ -in 'Chromium-compatible browser','fonts for source text' } {
            if ($pdfChecked) { break }
            $pdfChecked = $true
            try {
            if ((Test-JarvisEnvironment pdf) -and !(Test-Program (Get-JarvisPython pdf) @('-B',"$root/tools/pdf-render/probe.py"))) {
                $issues+='check setup.ps1 -Group pdf, JARVIS_CHROMIUM and CJK fonts'
            }
        }
            catch { $issues += $_.Exception.Message }
        }
        }
    }
    [pscustomobject]@{skill=$name;link=$link;runtime=if ($issues.Count) {$issues -join '; '} elseif (!$caps[$name]) {'host only'} else {'prerequisites found'};configuration=$config;functional='untested'}
}
if ($Json) {ConvertTo-Json -InputObject @($report)} else {$report | Format-Table -Wrap -AutoSize | Out-String -Width 180}
