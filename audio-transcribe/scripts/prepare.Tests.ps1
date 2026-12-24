Describe 'FFmpeg adapter' {
    It 'only previews the platform command by default' {
        $cmd = & "$PSScriptRoot/prepare.ps1"
        if ($IsWindows) { $cmd | Should -Match '^winget install' }
        if ($IsMacOS) { $cmd | Should -Be 'brew install ffmpeg' }
    }
    It 'stops when no package manager exists' {
        $old = $env:PATH
        try {
            $env:PATH = $TestDrive
            { & "$PSScriptRoot/prepare.ps1" -Apply } | Should -Throw '*manually*'
        } finally { $env:PATH = $old }
    }
}

Describe 'Offline speech acceptance' {
    BeforeAll { . "$PSScriptRoot/verify.ps1" }
    It 'rejects empty, wrong or out-of-bounds recognition' {
        $data = @{language='en';duration=11;segments=@()}
        { Assert-SpeechResult $data en 11 hello world } | Should -Throw '*empty*'
        $data.segments = @(@{start=0;end=11;text='hello world'})
        { Assert-SpeechResult $data en 11 wrong world } | Should -Throw '*keyword*'
        Assert-SpeechResult $data en 11 hello world
        $data.segments[0].end = 12
        { Assert-SpeechResult $data en 11 hello world } | Should -Throw '*times*'
    }
}
