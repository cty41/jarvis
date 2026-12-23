# Positional arguments preserve the target CLI, including flags beginning with '-'.
. "$PSScriptRoot/environment.ps1"
$group = $args[0]
if ($group -notin 'base','dev','audio','pdf','wallpaper' -or $args.Count -lt 2) { throw 'Usage: run.ps1 GROUP SCRIPT [arguments]' }
if (!(Test-JarvisEnvironment $group)) { throw "Run pwsh -File $PSScriptRoot/setup.ps1 -Group $group first" }
& (Get-JarvisPython $group) -B -c (Get-JarvisPythonCheck)
if ($LASTEXITCODE) { throw "Interpreter mismatch. Run setup.ps1 -Group $group" }
$target = $args[1]
if (![IO.Path]::IsPathRooted($target)) { $target = Join-Path (Split-Path $PSScriptRoot) $target }
$rest = @($args | Select-Object -Skip 2)
if ($MyInvocation.ExpectingInput) {
    $OutputEncoding = [Text.UTF8Encoding]::new($false)
    # A direct reference to the automatic input variable makes pwsh -File
    # consume redirected stdin as text before Python can inherit its handle.
    # Resolve it only for an actual PowerShell object pipeline.
    $objects = Get-Variable -Name input -ValueOnly
    $objects | & (Get-JarvisPython $group) -X utf8 -B $target @rest
} else {
    & (Get-JarvisPython $group) -X utf8 -B $target @rest
}
exit $LASTEXITCODE
