[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateSet('audio','markdown','pdf','both')]$Operation,
    [switch]$Install, [switch]$InstallFFmpeg, [switch]$DownloadModel, [switch]$RepairModel,
    [switch]$InstallBrowser, [string]$Model, [string]$FFmpeg, [switch]$Save,
    [string]$Sample, [string]$ExpectedLanguage, [double]$Duration,
    [string]$Keyword1, [string]$Keyword2,
    [switch]$VerifyModel, [switch]$Json
)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/environment.ps1"
if ($Sample -and ($Operation -ne 'audio' -or !$ExpectedLanguage -or $Duration -le 0 -or
    !$Keyword1.Trim() -or !$Keyword2.Trim() -or $Keyword1.Trim() -eq $Keyword2.Trim())) {
    throw 'Supply audio, -ExpectedLanguage, positive -Duration and two distinct keywords.'
}
$root = Split-Path $PSScriptRoot
$caps = Get-Content "$PSScriptRoot/capabilities.json" -Raw | ConvertFrom-Json -AsHashtable
$name = if ($Operation -eq 'audio') {'audio-transcribe'} else {'answer-export'}
$group = $caps[$name].operations[$Operation]
if (!$group) { throw 'Unknown operation mapping' }
$issues = @(Test-JarvisCapability $caps[$name] $root $name)
if ($group -eq 'pdf') { $issues += @(Test-JarvisCapability ($caps[$name].pdf + @{tests=$caps[$name].tests}) $root $name) }
$envDir = Get-JarvisEnvironment $group
$python = Get-JarvisPython $group
function Test-GroupRuntime {
    if (!(Test-JarvisEnvironment $group)) { return $false }
    try {
        & $python -B -c (Get-JarvisPythonCheck)
        if ($LASTEXITCODE) { return $false }
        if ($group -eq 'audio') { & $python -B -c 'import numpy,faster_whisper' 2>$null }
        if ($group -eq 'pdf') { & $python -B -c 'import markdown_it,mdit_py_plugins,playwright.sync_api,pygments' 2>$null }
        return $LASTEXITCODE -eq 0
    } catch { return $false }
}
$ready = Test-GroupRuntime
if ($Install -and !$ready -and !$issues.Count) {
    & "$PSScriptRoot/setup.ps1" -Group $group -BootstrapUv -PackagesOnly 6>&1 | ForEach-Object { [Console]::Error.WriteLine($_) }
    $ready = Test-GroupRuntime
}
if (!$ready -and !(Get-JarvisUv)) { $issues += 'install uv via -Install (PyPI, about 20 MB)' }
if (!$ready) { $issues += "run scripts/setup.ps1 -Group $group" }
$details = $null
$configured = Test-Path -LiteralPath $envDir
if ($group -eq 'audio') {
    $options = @()
    if ($Model) { $options += @('--model',$Model) }
    if ($FFmpeg) { $options += @('--ffmpeg',$FFmpeg) }
    $runtime = "$root/audio-transcribe/scripts/runtime.py"
    if ($ready -and (Test-Path $runtime)) {
        if ($VerifyModel) { $options += '--verify' }
        if ($DownloadModel) { $options += '--download' }
        if ($RepairModel) { $options += '--repair' }
        if ($Save) { $options += '--save' }
        $details = & $python -X utf8 -B $runtime @options | ConvertFrom-Json
        if ($details.issues -match 'install FFmpeg') {
            $adapter = "$root/audio-transcribe/scripts/prepare.ps1"
            $details | Add-Member NoteProperty installCommand (& $adapter)
            if ($InstallFFmpeg -and !$FFmpeg -and $details.ffmpeg -eq 'ffmpeg') {
                $binary = & $adapter -Apply
                $options = @($options | Where-Object { $_ -notin '--download','--repair' })
                $options += @('--ffmpeg',$binary)
                $details = & $python -X utf8 -B $runtime @options | ConvertFrom-Json
            }
        }
        if ($LASTEXITCODE -or !$details) { $issues += 'check jarvis/audio.json or audio runtime' }
        else { $issues += @($details.issues) }
    } elseif (!(Get-Command ffmpeg -CommandType Application -ErrorAction Ignore)) { $issues += 'install FFmpeg' }
    if ($FFmpeg -or $Model -or $details.configured) { $configured = $true }
}
if ($group -eq 'pdf' -and $ready) {
    $details = [ordered]@{packages='ready';assets='unchecked';browser='unchecked'}
    $renderer = "$root/tools/pdf-render"
    if ($Install -and !$issues.Count) {
        $output = & $python -X utf8 -B "$renderer/assets.py" 2>&1
        if ($LASTEXITCODE) { $issues += "PDF assets failed: $($output -join ' ')" }
    }
    $browserOptions = @()
    if ($InstallBrowser) { $browserOptions += '--install-browser' }
    $probe = & $python -X utf8 -B "$renderer/probe.py" @browserOptions 2>&1
    $code = $LASTEXITCODE
    if ($code -eq 20) {
        $details.assets = 'missing or invalid'
        $issues += 'run prepare.ps1 pdf -Install to restore PDF assets'
    } else {
        $details.assets = 'ready'
        $details.browser = if (!$code) {'ready'} elseif ($code -eq 21) {'missing'} else {'check failed'}
        if ($code) { $issues += "check JARVIS_CHROMIUM and fonts: $($probe -join ' ')" }
    }
}
$status = if (!$issues.Count) {'ready'} elseif ($configured -or ($issues -match '^restore ')) {'repair required'} else {'not enabled'}
$result = [pscustomobject]@{operation=$Operation;group=$group;status=$status;issues=$issues;details=$details}
if ($Sample) {
    if ($issues.Count) { throw ($issues -join '; ') }
    $output = & "$PSScriptRoot/run.ps1" audio audio-transcribe/scripts/transcribe.py $Sample --model $details.model --ffmpeg $details.ffmpeg
    if ($LASTEXITCODE) { throw "Transcription failed ($LASTEXITCODE)" }
    $transcript = ($output -join "`n") | ConvertFrom-Json -ErrorAction Stop
    . "$root/audio-transcribe/scripts/verify.ps1"
    Assert-SpeechResult $transcript $ExpectedLanguage $Duration $Keyword1 $Keyword2
    $details.loaded = $true
    $result | Add-Member NoteProperty functional 'speech verified'
}
if ($Json) { $result | ConvertTo-Json -Depth 6 } else { $result }
