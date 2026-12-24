# Run only from test-install-user.ps1, inside its disposable fixture.
if (!$tempRoot -or !$installer -or !(Test-Path -LiteralPath $fakeHome)) { throw 'Run test-install-user.ps1' }
$env:HOME = Join-Path $tempRoot 'guard home'
$env:CODEX_HOME = Join-Path $env:HOME 'codex custom'
$file = Join-Path $env:CODEX_HOME 'AGENTS.md'
$record = Join-Path $env:HOME '.jarvis/scope-guard.json'
$guard = Join-Path $env:HOME '.agents/skills/scope-guard'
$plan = Join-Path $env:HOME '.agents/skills/plan-plain'
$qoder = Join-Path $env:HOME '.qoder/skills/scope-guard'

function Invoke-GuardTest {
    Invoke-InstallerJson (@('-ScopeGuard','-Json') + $args)
}
function Assert-GuardConflict {
    $output = & $engine -NoProfile -File $installer -ScopeGuard -Json @args
    if (!$LASTEXITCODE -or !($output | ConvertFrom-Json).error) { throw "Expected conflict: $args" }
}

$preview = Invoke-GuardTest -IncludeRules -DryRun
$status = Invoke-GuardTest -Status
if ($preview.targetRoots.Count -ne 2 -or $preview.manual.Count -ne 2 -or $status.linksReady -or
    (Test-Path -LiteralPath $env:HOME)) { throw 'Incorrect preview or status' }
Assert-GuardConflict -RulesOnly
Assert-GuardConflict -Scope Project -ProjectRoot $projectRoot
Assert-GuardConflict -IncludeClaude
Assert-GuardConflict -Status -Remove
$first = Invoke-GuardTest -IncludeRules
if (@($first.events | Where-Object action -eq link).Count -ne 4) { throw 'Expected four links' }
$again = Invoke-GuardTest -IncludeRules
if ($again.codexRule -ne 'current' -or !$again.linksReady) { throw 'Not idempotent' }
$smoke = & $engine -NoProfile -File (Join-Path $PSScriptRoot 'smoke.ps1') -ScopeGuard -Json | ConvertFrom-Json
if (!$smoke.ok -or $smoke.manual.Count -ne 2) { throw 'Scope Guard smoke failed' }
$null = Invoke-GuardTest -Remove -HostTarget Cursor
if (!(Test-Path $guard) -or !(Test-Path $file)) { throw 'Removed shared Codex files' }
$null = Invoke-GuardTest -Remove -RulesOnly
if ((Test-Path $file) -or !(Test-Path $guard)) { throw 'Rules-only removal failed' }
$null = Invoke-InstallerJson @('-Json','-SkipSkillSelection')
$null = Invoke-GuardTest -Remove
if (!(Test-Path $plan) -or (Test-Path $qoder) -or (Test-Path $record)) { throw 'Default installation lost' }
[IO.File]::WriteAllText($file,'')
$null = Invoke-GuardTest -IncludeRules
$null = Invoke-InstallerJson @('-Json','-Remove','-SkipSkillSelection')
if (!(Test-Path $plan)) { throw 'Default removal broke Scope Guard' }
$null = Invoke-GuardTest -Remove
if (!(Test-Path $plan) -or !(Test-Path $file) -or (Get-Item $file).Length) { throw 'Existing link or empty file lost' }
Remove-TestLink $plan

# Vary the template in a disposable checkout.
$copy = Join-Path $tempRoot 'guard checkout'
$dir = Join-Path $copy 'scripts'
New-Item -ItemType Directory -Path "$dir/user-instructions","$copy/scope-guard","$copy/plan-plain" | Out-Null
foreach ($name in 'install-user.ps1','scope-guard-install.ps1','global-rules.ps1','install-skills.json','user-instructions/scope-guard.md') {
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot $name) -Destination (Join-Path $dir $name)
}
foreach ($name in 'scope-guard','plan-plain') {
    Copy-Item -LiteralPath "$repoRoot/$name/SKILL.md" -Destination "$copy/$name"
}
$installer = Join-Path $dir 'install-user.ps1'
$original = "private line`r`n中文"
[IO.File]::WriteAllText($file,$original,[Text.UTF8Encoding]::new($true))
$hash = (Get-FileHash $file).Hash
$null = Invoke-GuardTest
$null = Invoke-GuardTest -RulesOnly
[IO.File]::AppendAllText("$copy/scope-guard/SKILL.md","update probe")
if (![IO.File]::ReadAllText("$guard/SKILL.md").EndsWith('update probe')) { throw 'Update not visible through link' }
if (((Invoke-GuardTest -Status) | ConvertTo-Json -Depth 9).Contains('private line')) { throw 'User content in status' }
[IO.File]::AppendAllText("$dir/user-instructions/scope-guard.md","`nUpdated")
if ((Invoke-GuardTest -RulesOnly).codexRule -ne 'update') { throw 'Rule update failed' }
$valid = [IO.File]::ReadAllBytes($file)
$content = [Text.Encoding]::UTF8.GetString($valid)
if (!$content.Contains("`r`nUpdated`r`n") -or [IO.File]::ReadAllText($record).Contains('private line')) { throw 'Newline or privacy violation' }
foreach ($bad in ($content.Replace('Updated','manual edit')), ($content + $content), ($content.Substring(0,$content.Length-5))) {
    [IO.File]::WriteAllText($file,$bad)
    Assert-GuardConflict -Remove
    if (!(Test-Path $guard) -or [IO.File]::ReadAllText($file) -cne $bad.TrimStart([char]0xFEFF)) { throw 'Edited block lost' }
}
[IO.File]::WriteAllBytes($file,$valid)
$override = Join-Path $env:CODEX_HOME 'AGENTS.override.md'
[IO.File]::WriteAllText($override,'shadow')
Assert-GuardConflict -IncludeRules
[IO.File]::WriteAllText($override,'')
$raw = [IO.File]::ReadAllText($record)
[IO.File]::WriteAllText($record,'{')
Assert-GuardConflict -Remove
[IO.File]::WriteAllText($record,$raw)
Remove-TestLink $qoder
New-TestLink $qoder $outsideRoot
Assert-GuardConflict -Remove
Remove-TestLink $qoder
New-TestLink $qoder "$copy/scope-guard"
$null = Invoke-GuardTest -Remove
if ((Get-FileHash $file).Hash -ne $hash) { throw 'Original bytes changed' }
[IO.File]::WriteAllText($file,"outside`n")
$null = Invoke-GuardTest -IncludeRules
[IO.File]::AppendAllText($file,"`nuser addition")
$null = Invoke-GuardTest -Remove
if ([IO.File]::ReadAllText($file) -cne "outside`n`nuser addition") { throw 'Lost user addition' }
[IO.File]::WriteAllBytes($file,[byte[]](255,254,0,0))
Assert-GuardConflict -IncludeRules
New-TestLink $qoder (Join-Path $outsideRoot 'missing')
Assert-GuardConflict
Remove-TestLink $qoder
New-Item -ItemType Directory -Path $qoder | Out-Null
Assert-GuardConflict
if ((Test-Path $guard) -or (Test-Path $record)) { throw 'Partial installation after conflict' }

# Simulate an intervening edit after preflight, including rollback of new links.
& {
    $userHome = Join-Path $tempRoot 'rollback'
    $env:CODEX_HOME = Join-Path $userHome '.codex'
    $manifest = Get-Content -Raw "$PSScriptRoot/install-skills.json" | ConvertFrom-Json
    $HostTarget = 'Codex'
    $Status = $Remove = $DryRun = $RulesOnly = $Json = $false
    $IncludeRules = $true
    function Test-WindowsLike { $isWindowsLike }
    function Assert-UnlinkedAncestors($Path) {}
    function Remove-SkillLink($Path) { Remove-TestLink $Path }
    function Get-NormalizedPath($Path) { [IO.Path]::GetFullPath($Path) }
    function Add-Event($action,$name,$path) {
        if ($name -eq 'Codex user instructions') {
            [IO.Directory]::CreateDirectory($env:CODEX_HOME) | Out-Null
            [IO.File]::WriteAllText($path,'concurrent')
        }
    }
    . (Join-Path $PSScriptRoot 'scope-guard-install.ps1')
    try { Invoke-GuardInstall; throw 'Missing concurrent edit protection' }
    catch { if ($_.Exception.Message -notlike 'Concurrent edit:*' -or $_.Exception.Message.Contains('Restore failed')) { throw } }
    if ((Test-Path "$userHome/.agents/skills/scope-guard") -or (Test-Path $guardFile) -or
        [IO.File]::ReadAllText("$env:CODEX_HOME/AGENTS.md") -ne 'concurrent') { throw 'Rollback failed' }

    # A failing record write must undo the already-written instructions too.
    function Add-Event {}
    $realWriter = ${function:Set-GuardText}
    function Set-GuardText($Path,$Before,$After) {
        if ($Path -eq $guardFile) { throw 'Simulated record write failure' }
        & $realWriter $Path $Before $After
    }
    try { Invoke-GuardInstall; throw 'Expected record write error' }
    catch { if ($_.Exception.Message -ne 'Simulated record write failure') { throw } }
    if ((Test-Path "$userHome/.agents/skills/plan-plain") -or (Test-Path $guardFile) -or
        [IO.File]::ReadAllText("$env:CODEX_HOME/AGENTS.md") -ne 'concurrent') { throw 'Record rollback failed' }
}
Write-Host '[test-scope-guard] PASS'
