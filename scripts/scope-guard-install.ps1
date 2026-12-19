# Dot-sourced by install-user.ps1. Paths for mutations are derived from the selected
# roots, never from records on disk. Null content denotes an absent file.
$guardFile = Join-Path $userHome '.jarvis/scope-guard.json'
$guardUtf8 = [Text.UTF8Encoding]::new($false, $true)
$guardComparison = if (Test-WindowsLike) { [StringComparison]::OrdinalIgnoreCase } else { [StringComparison]::Ordinal }

function Read-GuardText($Path) {
    Assert-UnlinkedAncestors $Path
    if ([IO.Directory]::Exists($Path)) { throw "Expected regular file: $Path" }
    if ([IO.File]::Exists($Path)) {
        $content = $guardUtf8.GetString([IO.File]::ReadAllBytes($Path))
        if ($content.Contains([char]0)) { throw "Expected UTF-8 text: $Path" }
        return $content
    }
    return $null
}

function Set-GuardText($Path, $Before, $After) {
    if ([object]::Equals($Before, $After)) { return }
    $parent = Split-Path -Parent $Path
    Assert-UnlinkedAncestors $Path
    if ($null -ne $After) {
        [IO.Directory]::CreateDirectory($parent) | Out-Null
        $temp = Join-Path $parent ([IO.Path]::GetRandomFileName())
    } else { $temp = $null }
    try {
        if ($temp) { [IO.File]::WriteAllText($temp, $After, $guardUtf8) }
        if (![object]::Equals((Read-GuardText $Path), $Before)) { throw "Concurrent edit: $Path" }
        if (!$temp) { [IO.File]::Delete($Path) }
        elseif ($null -eq $Before) { [IO.File]::Move($temp, $Path) }
        else { [IO.File]::Replace($temp, $Path, [NullString]::Value) }
    } finally {
        if ($temp -and [IO.File]::Exists($temp)) { [IO.File]::Delete($temp) }
    }
}

function Get-GuardDigest([string]$Text) {
    [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($guardUtf8.GetBytes($Text)))
}

function Read-GuardState($Raw) {
    if ($null -eq $Raw) { return [ordered]@{version=1; checkout=$repoRoot; links=@{}; rule=$null} }
    try { $s = ConvertFrom-Json -InputObject $Raw -AsHashtable -ErrorAction Stop }
    catch { throw "Unreadable Scope Guard record: $guardFile" }
    if ($s.version -ne 1 -or $s.checkout -cne $repoRoot -or $s.links -isnot [Collections.IDictionary] -or !$s.Contains('rule')) {
        throw "Unknown Scope Guard record or different checkout: $guardFile"
    }
    foreach ($key in $s.links.Keys) {
        $v = $s.links[$key]
        if ($key -cnotmatch '^(agents|qoder)/(scope-guard|plan-plain)$' -or $v.owned -isnot [bool] -or
            $v.users -isnot [array] -or !$v.users.Count -or $v.target -cne (Join-Path $repoRoot $key.Split('/')[1])) {
            throw "Invalid Scope Guard link record: $guardFile"
        }
        foreach ($u in $v.users) {
            if (($key.StartsWith('qoder/') -and $u -cne 'Qoder') -or
                ($key.StartsWith('agents/') -and $u -cnotin 'Codex','Cursor','Default') -or
                ($u -eq 'Default' -and $key -ne 'agents/plan-plain')) { throw 'Invalid link consumers' }
        }
    }
    if ($null -ne $s.rule -and ($s.rule.digest -notmatch '^[0-9A-F]{64}$' -or
        $s.rule.created -isnot [bool] -or $s.rule.prefix -notin '',"`n","`r`n" -or !$s.rule.path)) {
        throw 'Invalid Scope Guard rule record'
    }
    return $s
}

function Get-GuardStateText($State) {
    if ($State.links.Count -or $null -ne $State.rule) { ConvertTo-Json -InputObject $State -Depth 8 }
    else { return $null }
}

function Sync-DefaultPlanUsage {
    # If a default installation starts using a guard-created link, transfer
    # responsibility to the default installer when the guard is removed.
    if (!(Test-Path -LiteralPath $guardFile)) { return }
    $raw = Read-GuardText $guardFile
    $s = Read-GuardState $raw
    $link = $s.links['agents/plan-plain']
    if (!$link) { return }
    $path = Join-Path $userHome '.agents/skills/plan-plain'
    Assert-UnlinkedAncestors (Split-Path $path)
    if (!(Test-GuardLink $path $link.target)) { throw "Shared link changed: $path" }
    $link.users = @($link.users | Where-Object { $_ -ne 'Default' })
    if (!$Remove) { $link.users += 'Default' }
    if (!$DryRun) { Set-GuardText $guardFile $raw (Get-GuardStateText $s) }
    return $path
}

function Test-GuardLink($Path, $Target) {
    $entry = Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue
    if ($entry.LinkType -notin 'Junction','SymbolicLink') { return $false }
    $actual = Get-NormalizedPath ($entry.Target -join '') (Split-Path $Path)
    return $actual.Equals($Target, $guardComparison) -and (Test-Path -LiteralPath (Join-Path $Path 'SKILL.md') -PathType Leaf)
}

function Get-GuardRuleChange($State, $Template) {
    $dir = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $userHome '.codex' }
    if (![IO.Path]::IsPathFullyQualified($dir)) { throw 'CODEX_HOME must be absolute' }
    $path = Join-Path $dir 'AGENTS.md'
    $overridePath = Join-Path $dir 'AGENTS.override.md'
    if (![string]::IsNullOrWhiteSpace((Read-GuardText $overridePath))) { throw "User instructions shadowed by $overridePath" }
    $before = Read-GuardText $path
    $text = $before ?? ''
    $bom = [string][char]0xFEFF
    $begin = '<!-- jarvis:scope-guard:begin -->'
    $end = '<!-- jarvis:scope-guard:end -->'
    $nl = if ($text.Contains("`r`n")) { "`r`n" } else { "`n" }
    $block = $begin + $nl + ($Template -replace '\r?\n',$nl) + $nl + $end
    $old = $State.rule
    $start = $text.IndexOf($begin,[StringComparison]::Ordinal)
    $finish = $text.IndexOf($end,[StringComparison]::Ordinal)
    if ($old) {
        if ([regex]::Matches($text,'<!-- jarvis:scope-guard:').Count -ne 2 -or
            $old.path -cne $path -or $start -lt 0 -or $finish -le $start -or
            $text.LastIndexOf($begin,[StringComparison]::Ordinal) -ne $start -or
            $text.LastIndexOf($end,[StringComparison]::Ordinal) -ne $finish) { throw "Missing, moved or duplicate markers: $path" }
        $length = $finish + $end.Length - $start
        if ((Get-GuardDigest $text.Substring($start,$length)) -ne $old.digest) { throw "Edited Scope Guard block: $path" }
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
        if ($text.Contains('<!-- jarvis:scope-guard:')) { throw "Unowned Scope Guard markers: $path" }
        $action = 'absent'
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

function Invoke-GuardLinkChange($Op, [switch]$Undo) {
    Assert-UnlinkedAncestors (Split-Path $Op.path)
    $create = ($Op.action -eq 'link') -xor $Undo.IsPresent
    if ($create) {
        $kind = if (Test-WindowsLike) { 'Junction' } else { 'SymbolicLink' }
        [IO.Directory]::CreateDirectory((Split-Path $Op.path)) | Out-Null
        New-Item -ItemType $kind -Path $Op.path -Target $Op.target -ErrorAction Stop | Out-Null
    } else {
        if (!(Test-GuardLink $Op.path $Op.target)) { throw "Link changed: $($Op.path)" }
        Remove-SkillLink $Op.path
    }
}

function Invoke-GuardInstall {
    if (![IO.Path]::IsPathFullyQualified($userHome)) { throw 'HOME must be absolute' }
    $selected = @('Codex','Cursor','Qoder' | Where-Object { $HostTarget -eq 'All' -or $_ -eq $HostTarget })
    $raw = Read-GuardText $guardFile
    $state = Read-GuardState $raw
    $mode = if ($Status) { 'status' } elseif ($Remove) { 'remove' } else { 'install' }
    $roots = @()
    $ready = $true
    $ops = @()
    $manual = @()
    $rule = $null
    $templatePath = Join-Path $PSScriptRoot 'user-instructions/scope-guard.md'
    $template = [IO.File]::ReadAllText($templatePath).TrimEnd()
    if (!$template -or ($manifest.scopeGuardSkills -join ',') -cne 'scope-guard,plan-plain') { throw 'Invalid Scope Guard package' }
    foreach ($group in 'agents','qoder') {
        $users = @($selected | Where-Object { ($_ -eq 'Qoder') -eq ($group -eq 'qoder') })
        if (!$users.Count) { continue }
        $root = Join-Path $userHome ".$group/skills"
        $roots += $root
        if ($Remove -and $RulesOnly) { continue }
        Assert-UnlinkedAncestors $root
        foreach ($name in $manifest.scopeGuardSkills) {
            $key = "$group/$name"
            $entry = $state.links[$key]
            $target = Join-Path $repoRoot $name
            $path = Join-Path $root $name
            $exists = $null -ne (Get-Item -LiteralPath $path -Force -ErrorAction SilentlyContinue)
            if (($exists -and !(Test-GuardLink $path $target)) -or (!$exists -and $entry)) {
                $reason = if ($exists) { 'Conflicting, broken or changed link preserved' } else { 'Recorded link missing' }
                Add-Event 'conflict' $name $path $target $reason $root
                throw "$reason at $path. Check the link and $guardFile before retrying."
            }
            if (!$exists -and !$Remove -and !(Test-Path -LiteralPath (Join-Path $target 'SKILL.md') -PathType Leaf)) { throw "Missing source: $target" }
            $action = if ($exists) { 'keep' } else { 'absent' }
            if ($Status -or $RulesOnly) {
                if (!$exists) { $ready = $false }
            } elseif ($Remove) {
                if ($entry) {
                    $entry.users = @($entry.users | Where-Object { $_ -notin $users })
                    if (!@($entry.users | Where-Object { $_ -ne 'Default' }).Count) {
                        if ($entry.owned -and !$entry.users.Count) { $action = 'remove' }
                        $state.links.Remove($key)
                    }
                }
            } else {
                if (!$exists) { $action = 'link' }
                if (!$entry) {
                    $entry = @{target=$target; owned=(!$exists); users=@()}
                    $state.links[$key] = $entry
                }
                foreach ($consumer in $users) { if ($consumer -notin $entry.users) { $entry.users += $consumer } }
            }
            $ownership = if ($entry.owned) { 'managed' } elseif ($exists) { 'reused' } else { 'absent' }
            Add-Event $action $name $path $target "$ownership users=$($entry.users -join ',')" $root
            if ($action -in 'remove','link') { $ops += @{action=$action; path=$path; target=$target} }
        }
    }
    if ($RulesOnly -and !$ready) { throw 'Install Scope Guard skills before enabling rules' }
    if ($IncludeRules -or $RulesOnly -or $Remove -or $Status) {
        if ('Codex' -in $selected) {
            $rule = Get-GuardRuleChange $state $template
            Add-Event $rule.action 'Codex user instructions' $rule.path '' '' (Split-Path $rule.path)
        }
        foreach ($ide in $selected) {
            if ($ide -eq 'Codex') { continue }
            $location = if ($ide -eq 'Cursor') { 'Cursor Settings > Rules > User Rules' } else { 'Qoder IDE Settings > Rules > User Rule > Always Apply' }
            $step = if ($Remove) { 'Remove only the Jarvis Scope Guard text' } else { "Check or paste the text from $templatePath" }
            $manual += @{host=$ide; status='manual-required'; location=$location; instruction=$step}
            if (!$Json) { Write-Host "[manual-required] $location - $step" }
        }
    }
    if (!$Status -and !$DryRun) {
        $written = $false
        $done = [Collections.Stack]::new()
        try {
            foreach ($op in $ops) {
                Invoke-GuardLinkChange $op
                $done.Push($op)
            }
            if ($rule) {
                Set-GuardText $rule.path $rule.before $rule.after
                $written = $true
            }
            Set-GuardText $guardFile $raw (Get-GuardStateText $state)
        } catch {
            $problem = $_.Exception.Message
            if ($written) {
                try { Set-GuardText $rule.path $rule.after $rule.before }
                catch { $problem += " Restore failed: $($_.Exception.Message)" }
            }
            foreach ($op in $done) {
                try { Invoke-GuardLinkChange $op -Undo }
                catch { $problem += " Restore failed: $($_.Exception.Message)" }
            }
            throw $problem
        }
    }
    if ($Json) {
        [ordered]@{ok=$true; mode=$mode; dryRun=[bool]$DryRun; targetRoots=$roots; events=@($events)
            hosts=$selected; linksReady=($ready -and !$Remove -and !$DryRun); codexRule=$rule.action; manual=$manual
        } | ConvertTo-Json -Depth 7
    } elseif ($manual.Count -and !$Remove -and !$Status) { Write-Host $template }
}
