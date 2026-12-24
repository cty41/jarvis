# Called by test-install-user.ps1 with a disposable HOME.
if (!$tempRoot -or !$installer -or !(Test-Path -LiteralPath $fakeHome)) { throw 'Run test-install-user.ps1' }
& {
    $env:HOME = Join-Path $tempRoot 'rule tests'
    $env:CODEX_HOME = Join-Path $env:HOME 'codex'
    $path = Join-Path $env:CODEX_HOME 'AGENTS.md'
    $stateFile = Join-Path $env:HOME '.jarvis/global-rules/concise-output.json'
    function Invoke-RuleTest { Invoke-InstallerJson (@('-Json','-GlobalRule','concise-output') + $args) }
    function Assert-RuleError {
        $out = & $engine -NoProfile -File $installer -Json -GlobalRule concise-output @args
        if (!$LASTEXITCODE -or !($out | ConvertFrom-Json).error) { throw "Expected rule error: $args" }
    }
    $body = [IO.File]::ReadAllText("$PSScriptRoot/user-instructions/concise-output.md").TrimEnd()
    $preview = Invoke-RuleTest -DryRun
    if ($preview.manual.Count -ne 2 -or $preview.codexRule -ne 'install') { throw 'Preview failed' }
    foreach ($ide in 'Cursor','Qoder') {
        $r = Invoke-RuleTest -HostTarget $ide
        if ($r.manual.Count -ne 1 -or $r.manual[0].text -cne $body -or $r.codexRule) { throw 'Manual output mismatch' }
    }
    Assert-RuleError -ScopeGuard
    Assert-RuleError -IncludeRules
    Assert-RuleError -Status -Remove
    $null = & $engine -NoProfile -File $installer -Json -GlobalRule '../unknown'
    if (!$LASTEXITCODE -or (Test-Path $env:HOME)) { throw 'Invalid request or manual host wrote files' }
    $null = Invoke-RuleTest
    if ((Test-Path "$env:HOME/.agents") -or (Invoke-RuleTest -Status).codexRule -ne 'current') { throw 'Unexpected skill dependency' }
    $selection = @('-Json','-GlobalRule','skill-selection','-HostTarget','Codex')
    $prior = (Get-FileHash $path).Hash
    $previewIndex = Invoke-InstallerJson ($selection + '-DryRun')
    if ($previewIndex.codexRule -ne 'install' -or (Get-FileHash $path).Hash -ne $prior) { throw 'Index preview wrote state' }
    $null = Invoke-InstallerJson $selection
    $indexPath = Join-Path (Split-Path $PSScriptRoot) 'skills-index.md'
    if (![IO.File]::ReadAllText($path).Contains($indexPath) -or (Invoke-InstallerJson $selection).codexRule -ne 'current') { throw 'Index location or idempotence' }
    $null = Invoke-InstallerJson ($selection + '-Remove')
    if ((Get-FileHash $path).Hash -ne $prior) { throw 'Selection changed another rule' }
    $null = Invoke-RuleTest -Remove
    if ((Test-Path $path) -or (Test-Path $stateFile)) { throw 'New file removal failed' }
    [IO.File]::WriteAllText($path,$body)
    if ((Invoke-RuleTest).codexRule -ne 'manual-existing') { throw 'Duplicate manual rule' }
    $null = Invoke-RuleTest -Remove
    if ([IO.File]::ReadAllText($path) -cne $body -or (Test-Path $stateFile)) { throw 'Unowned text changed' }
    [IO.File]::WriteAllText($path,"personal`r`n原文",[Text.UTF8Encoding]::new($true))
    $initial = (Get-FileHash $path).Hash
    $legacy = @('-Json','-ScopeGuard','-HostTarget','Codex')
    $guardArgs = @('-Json','-GlobalRule','scope-guard','-HostTarget','Codex')
    $null = & $engine -NoProfile -File $installer @guardArgs
    if (!$LASTEXITCODE) { throw 'Missing skills accepted' }
    foreach ($first in $true,$false) {
        if ($first) { $null = Invoke-RuleTest }
        $null = Invoke-InstallerJson ($legacy + '-IncludeRules')
        if (!$first) { $null = Invoke-RuleTest }
        if ((Invoke-InstallerJson $guardArgs).codexRule -ne 'current') { throw 'Legacy record not recognized' }
        $valid = [IO.File]::ReadAllBytes($path)
        [IO.File]::AppendAllText($path,'<!-- jarvis:concise-output:begin -->')
        Assert-RuleError -Remove
        [IO.File]::WriteAllBytes($path,$valid)
        if ($first) {
            $null = Invoke-RuleTest -Remove
            if ((Invoke-InstallerJson ($legacy + '-Status')).codexRule -ne 'current') { throw 'Guard changed' }
        } else {
            $null = Invoke-InstallerJson ($guardArgs + '-Remove')
            if ((Invoke-RuleTest).codexRule -ne 'current') { throw 'Concise rule changed' }
            $null = Invoke-RuleTest -Remove
        }
        $null = Invoke-InstallerJson ($legacy + '-Remove')
        if ((Get-FileHash $path).Hash -ne $initial) { throw 'Original bytes changed' }
    }
    # Exercise a real template upgrade and damaged records outside the source checkout.
    $dir = Join-Path $tempRoot 'rule copy/scripts'
    New-Item -ItemType Directory "$dir/user-instructions" | Out-Null
    foreach ($name in 'install-user.ps1','scope-guard-install.ps1','global-rules.ps1','install-skills.json','user-instructions/concise-output.md') {
        Copy-Item -LiteralPath "$PSScriptRoot/$name" -Destination "$dir/$name"
    }
    $installer = Join-Path $dir 'install-user.ps1'
    Copy-Item "$PSScriptRoot/user-instructions/skill-selection.md" "$dir/user-instructions"
    $otherIndex = Join-Path (Split-Path $dir) 'skills-index.md'
    $null = & $engine -NoProfile -File $installer @selection
    if (!$LASTEXITCODE -or (Get-FileHash $path).Hash -ne $initial) { throw 'Missing index changed instructions' }
    Copy-Item -LiteralPath $indexPath -Destination $otherIndex
    $null = Invoke-InstallerJson $selection
    $ownedBytes = [IO.File]::ReadAllBytes($path)
    $owned = [IO.File]::ReadAllText($path)
    if (!$owned.Contains($otherIndex)) { throw 'Relocation failed' }
    [IO.File]::WriteAllText($path,$owned.Replace($otherIndex,'manual edit'))
    $null = & $engine -NoProfile -File $installer @selection -Remove
    if (!$LASTEXITCODE -or ![IO.File]::ReadAllText($path).Contains('manual edit')) { throw 'Manual edit lost' }
    [IO.File]::WriteAllBytes($path,$ownedBytes)
    $null = Invoke-InstallerJson ($selection + '-Remove')
    if ((Get-FileHash $path).Hash -ne $initial) { throw 'Relocated rule damaged personal text' }
    $null = Invoke-RuleTest
    [IO.File]::AppendAllText("$dir/user-instructions/concise-output.md","`nRevision two")
    if ((Invoke-RuleTest).codexRule -ne 'update' -or (Invoke-RuleTest).codexRule -ne 'current') { throw 'Upgrade failed' }
    $bytes = [IO.File]::ReadAllBytes($stateFile)
    $installed = (Get-FileHash $path).Hash
    [IO.File]::WriteAllText($stateFile,'{}')
    Assert-RuleError -Remove
    if ((Get-FileHash $path).Hash -ne $installed) { throw 'Corrupt record changed instructions' }
    [IO.File]::WriteAllBytes($stateFile,$bytes)
    $null = Invoke-RuleTest -Remove
    if ((Get-FileHash $path).Hash -ne $initial) { throw 'Upgrade damaged original bytes' }
    $config = Get-Content "$dir/install-skills.json" -Raw | ConvertFrom-Json
    $config.globalRules[1].template = '../outside.md'
    $config | ConvertTo-Json -Depth 8 | Set-Content "$dir/install-skills.json"
    Assert-RuleError
    $config.globalRules[1] = $config.globalRules[0]
    $config | ConvertTo-Json -Depth 8 | Set-Content "$dir/install-skills.json"
    Assert-RuleError
}
Write-Host '[test-global-rules] PASS'
