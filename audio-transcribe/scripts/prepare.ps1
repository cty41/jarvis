param([switch]$Apply)
$ErrorActionPreference = 'Stop'
$command = if ($IsWindows) {
    @('winget','install','--exact','--id','Gyan.FFmpeg.Essentials','--scope','user','--source','winget')
} elseif ($IsMacOS) { @('brew','install','ffmpeg') }
elseif (Test-Path /etc/debian_version) { @('apt-get','install','-y','ffmpeg') }
else { @() }
if (!$Apply) { return ($command -join ' ') }
if (!$command -or !(Get-Command $command[0] -CommandType Application -ErrorAction Ignore)) {
    throw 'Install FFmpeg manually and specify -FFmpeg with its absolute path.'
}
if ($IsLinux -and (& id -u) -ne '0') { throw 'Ask the administrator to install FFmpeg or use -FFmpeg. No elevation attempted.' }
$exe, $arguments = $command
& $exe @arguments | Out-Host
if ($LASTEXITCODE) { throw "FFmpeg installation failed ($LASTEXITCODE). Check the package source or supply -FFmpeg." }
if ($IsWindows) {
    $link = Join-Path $env:LOCALAPPDATA 'Microsoft/WinGet/Links/ffmpeg.exe'
    if (Test-Path -LiteralPath $link) { return $link }
}
$found = Get-Command ffmpeg -CommandType Application -ErrorAction Ignore | Select-Object -First 1
if (!$found) { throw 'Reopen the shell or specify -FFmpeg with its absolute path.' }
$found.Source
