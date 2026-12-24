Describe 'On-demand groups' {
    BeforeAll {
        $repo = Split-Path $PSScriptRoot
        foreach ($file in 'scripts/prepare.ps1','scripts/capabilities.json','scripts/environment.ps1',
            'pyproject.toml','uv.lock','.python-version','answer-export/scripts/export.py','answer-to-pdf/scripts/export.py') {
            $null = New-Item -Type Directory -Force (Split-Path "$TestDrive/$file")
            Copy-Item "$repo/$file" "$TestDrive/$file"
        }
    }
    It 'leaves an unused Markdown environment absent and independent' {
        $result = & "$TestDrive/scripts/prepare.ps1" markdown
        $result.group | Should -Be base
        $result.status | Should -Be 'not enabled'
        $result.issues -join ' ' | Should -Not -Match 'pdf|audio|browser'
    }
    It 'requires renderer files for both PDF routes, never for Markdown' {
        foreach ($op in 'pdf','both') {
            $result = & "$TestDrive/scripts/prepare.ps1" $op
            $result.group | Should -Be pdf
            $result.status | Should -Be 'repair required'
            $result.issues -join ' ' | Should -Match 'restore tools/pdf-render'
        }
    }
    It 'leaves uv absent until explicit preparation' {
        $old = $env:PATH
        try {
            $env:PATH = $TestDrive
            . "$TestDrive/scripts/environment.ps1"
            $result = & "$TestDrive/scripts/prepare.ps1" markdown
            $result.issues -join ' ' | Should -Match 'install uv'
            Test-Path (Get-JarvisEnvironment bootstrap) | Should -BeFalse
        } finally { $env:PATH = $old }
    }
    It 'does not require uv for a usable existing environment' {
        . "$repo/scripts/environment.ps1"
        $python = Get-JarvisPython dev
        $old = $env:PATH
        $fixture = "$TestDrive/scripts/environment.ps1"
        $original = Get-Content $fixture -Raw
        try {
            $env:PATH = $TestDrive
            Add-Content $fixture @'
function Test-JarvisEnvironment { return $true }
function Get-JarvisPython { return $testInterpreter }
'@
            $testInterpreter = $python
            (& "$TestDrive/scripts/prepare.ps1" markdown).status | Should -Be ready
        } finally {
            Set-Content $fixture $original -NoNewline
            $env:PATH = $old
        }
    }
}
