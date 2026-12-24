function Get-GlobalRuleChange($State, $Template, $Id, [switch]$DetectManual) {
    $dir = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $userHome '.codex' }
    if (![IO.Path]::IsPathFullyQualified($dir)) { throw 'CODEX_HOME must be absolute' }
    $path = Join-Path $dir 'AGENTS.md'
    $overridePath = Join-Path $dir 'AGENTS.override.md'
    if (![string]::IsNullOrWhiteSpace((Read-GuardText $overridePath))) { throw "User instructions shadowed by $overridePath" }
    $before = Read-GuardText $path
    $text = $before ?? ''
    $bom = [string][char]0xFEFF
    $begin = "<!-- jarvis:${Id}:begin -->"
    $end = "<!-- jarvis:${Id}:end -->"
    $nl = if ($text.Contains("`r`n")) { "`r`n" } else { "`n" }
    $block = $begin + $nl + ($Template -replace '\r?\n',$nl) + $nl + $end
    $label = if ($Id -eq "scope-guard") { "Scope Guard" } else { $Id }
    $old = $State.rule
    # Refuse overlapping ownership before replacing or deleting any block.
    $open = $null
    foreach ($match in [regex]::Matches($text, '<!-- jarvis:([a-z0-9-]+):(begin|end) -->')) {
        $key = $match.Groups[1].Value
        if ($match.Groups[2].Value -eq "begin") {
            if ($open) { throw "Nested Jarvis markers: $path" }
            $open = $key
        } else {
            if ($open -cne $key) { throw "Unmatched Jarvis markers: $path" }
            $open = $null
        }
    }
    if ($open) { throw "Incomplete Jarvis markers: $path" }
    $start = $text.IndexOf($begin,[StringComparison]::Ordinal)
    $finish = $text.IndexOf($end,[StringComparison]::Ordinal)
    if ($old) {
        if ([regex]::Matches($text,"<!-- jarvis:${Id}:").Count -ne 2 -or
            $old.path -cne $path -or $start -lt 0 -or $finish -le $start -or
            $text.LastIndexOf($begin,[StringComparison]::Ordinal) -ne $start -or
            $text.LastIndexOf($end,[StringComparison]::Ordinal) -ne $finish) { throw "Missing, moved or duplicate markers: $path" }
        $length = $finish + $end.Length - $start
        if ((Get-GuardDigest $text.Substring($start,$length)) -ne $old.digest) { throw "Edited $label block: $path" }
        $left = $text.Substring(0,$start)
        $right = $text.Substring($start+$length)
        if ($Remove) {
            if ($old.prefix -and $left.EndsWith($old.prefix,[StringComparison]::Ordinal)) {
                $left = $left.Substring(0,$left.Length-$old.prefix.Length)
            }
            $after = $left + $right
            if ($old.created -and !$after.Length) { $after = $null }
            $State.rule = $null
            $action = 'remove'
        } else {
            $after = $left + $block + $right
            $old.digest = Get-GuardDigest $block
            $action = if ($after -ceq $text) { 'current' } else { 'update' }
        }
    } else {
        if ($text.Contains("<!-- jarvis:${Id}:")) { throw "Unowned $label markers: $path" }
        if ($DetectManual -and ($text -replace "\r\n",[char]10).Contains(($Template -replace "\r\n",[char]10))) {
            return @{path=$path; action="manual-existing"; before=$before; after=$before}
        }
        $action = "absent"
        $after = $before
        if (!$Remove -and !$Status) {
            $prefix = if ($text.Length -and !$text.Equals($bom) -and !$text.EndsWith("`n")) { $nl } else { '' }
            $after = $text + $prefix + $block
            $State.rule = @{path=$path; prefix=$prefix; created=($null -eq $before); digest=(Get-GuardDigest $block)}
            $action = 'install'
        }
    }
    return @{path=$path; action=$action; before=$before; after=$after}
}


# Rule-only operations never create skills or register new link consumers.
function Invoke-GlobalRule([string]$Id, [switch]$PreviewOnly, [switch]$ReturnAction) {
    if (![IO.Path]::IsPathFullyQualified($userHome)) { throw 'HOME must be absolute' }
    $catalog = @{}
    foreach ($item in $manifest.globalRules) {
        if ($item.id -cnotmatch '\A[a-z][a-z0-9-]*\z' -or $catalog.ContainsKey($item.id) -or
            $item.template -cne "user-instructions/$($item.id).md" -or
            $item.skills -isnot [array] -or $item.hosts -isnot [array] -or !$item.hosts.Count) {
            throw 'Invalid or duplicate global rule'
        }
        foreach ($name in $item.skills) {
            if ($name -cnotmatch '\A[a-z][a-z0-9-]*\z') { throw 'Invalid rule dependency' }
        }
        foreach ($target in $item.hosts) {
            if ($target -cnotin 'Codex','Cursor','Qoder') { throw 'Invalid rule host' }
        }
        $catalog[$item.id] = $item
    }
    $spec = $catalog[$Id]
    if (!$spec -or $spec.id -cne $Id) { throw "Unknown global rule: $Id" }
    $legacy = $Id -ceq 'scope-guard'
    if ($legacy -and ($spec.skills -join ',') -cne 'scope-guard,plan-plain') { throw 'Invalid Scope Guard dependencies' }
    $source = Join-Path $PSScriptRoot $spec.template
    Assert-UnlinkedAncestors $source
    $body = [IO.File]::ReadAllText($source).TrimEnd()
    if ($Id -ceq 'skill-selection') {
        $index = Join-Path $repoRoot 'skills-index.md'
        if (!$Remove) {
            Assert-UnlinkedAncestors $index
            if (!(Test-Path -LiteralPath $index -PathType Leaf)) { throw 'Restore skills-index.md before enabling selection' }
        }
        if ($index -match '[\x00-\x1f"]') { throw 'Unsupported checkout path' }
        $body = $body.Replace('{{INDEX}}',$index)
    }
    if (!$body -or $body.Contains('<!-- jarvis:')) { throw "Invalid template: $source" }
    $targets = @($spec.hosts | Where-Object { $HostTarget -eq 'All' -or $_ -eq $HostTarget })
    if (!$targets.Count) { throw "Unsupported host: $HostTarget" }
    $missing = @()
    $manual = @()
    foreach ($target in $targets) {
        if (!$Remove) {
            $root = if ($target -eq 'Qoder') { '.qoder/skills' } else { '.agents/skills' }
            foreach ($skill in $spec.skills) {
                $folder = Join-Path $userHome $root
                Assert-UnlinkedAncestors $folder
                if (!(Test-GuardLink (Join-Path $folder $skill) (Join-Path $repoRoot $skill))) {
                    $missing += "${target}/$skill"
                }
            }
        }
        if ($target -ne 'Codex') {
            $location = Get-ManualRuleLocation $target
            $step = if ($Remove) { "Remove only $Id" } elseif ($Status) { "Check $Id manually" } else { "Paste or replace $Id" }
            $manual += @{host=$target; status='manual-required'; location=$location; instruction=$step; text=$body}
        }
    }
    if ($missing.Count -and !$Status) { throw "Missing $missing. Install -ScopeGuard for the selected hosts first." }
    $action = $null
    if ('Codex' -in $targets) {
        $record = if ($legacy) { $guardFile } else { Join-Path $userHome ".jarvis/global-rules/$Id.json" }
        $raw = Read-GuardText $record
        if ($legacy) { $state = Read-GuardState $raw }
        elseif ($null -eq $raw) { $state = [ordered]@{version=1; checkout=$repoRoot; id=$Id; rule=$null} }
        else {
            $state = ConvertFrom-Json -InputObject $raw -AsHashtable
            if ($state.version -ne 1 -or $state.checkout -cne $repoRoot -or $state.id -cne $Id -or
                $state.rule -isnot [Collections.IDictionary] -or $state.rule.created -isnot [bool] -or
                $state.rule.prefix -isnot [string] -or $state.rule.prefix -notin '',"`n","`r`n" -or
                $state.rule.digest -cnotmatch '^[A-F0-9]{64}$') { throw "Invalid rule record: $record" }
        }
        $change = Get-GlobalRuleChange $state $body $Id -DetectManual
        $action = $change.action
        if (!$PreviewOnly -and !$DryRun -and !$Status -and $action -in 'install','update','remove') {
            $next = if ($legacy) { Get-GuardStateText $state } elseif ($state.rule) { ConvertTo-Json -InputObject $state -Depth 8 }
            Set-GlobalRuleState $change $record $raw $next
        }
    }
    if ($ReturnAction) { return $action }
    $mode = if ($Remove) { 'remove' } elseif ($Status) { 'status' } else { 'install' }
    if ($Json) {
        [ordered]@{ok=$true; rule=$Id; mode=$mode; dryRun=[bool]$DryRun; hosts=$targets; codexRule=$action
            missingSkills=$missing; manual=$manual; activation='unverified; check in a fresh host session'} | ConvertTo-Json -Depth 6
    } else {
        if ($action) { Write-Host "Codex $Id $mode (dry run: $DryRun): $action" }
        if ($missing.Count) { Write-Host "Missing skills: $missing" }
        foreach ($entry in $manual) { Write-Host "$($entry.location) - $($entry.instruction)" }
        if ($manual.Count) { Write-Host $body }
    }
}

function Get-ManualRuleLocation($Target) {
    switch ($Target) {
        Cursor { 'Cursor Settings > Rules > User Rules' }
        Qoder { 'Qoder IDE Settings > Rules > User Rule > Always Apply' }
        default { throw "No manual rule location: $Target" }
    }
}

function Set-GlobalRuleState($Change, $Record, $Before, $After) {
    if ($Change) { Set-GuardText $Change.path $Change.before $Change.after }
    try { Set-GuardText $Record $Before $After }
    catch {
        $failure = $_.Exception.Message
        if ($Change) {
            try { Set-GuardText $Change.path $Change.after $Change.before }
            catch { throw "$failure Restore failed: $($_.Exception.Message)" }
        }
        throw $failure
    }
}
