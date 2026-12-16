Describe 'PDF editions' {
    It 'runs the skill-local suite when PDF dependencies are installed' {
        $renderer = Join-Path $PSScriptRoot '../../tools/pdf-render/node_modules/playwright-core'
        if (!(Get-Command node -ErrorAction SilentlyContinue) -or !(Test-Path $renderer)) {
            Set-ItResult -Skipped -Because 'Missing PDF dependencies'
            return
        }
        & node --test (Join-Path $PSScriptRoot 'edition.test.mjs') | Out-Host
        $LASTEXITCODE | Should -Be 0
    }
}
