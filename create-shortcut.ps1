# Creates a Desktop shortcut "Update WoW Addons" that runs update-addons.cmd.
# Run once:  powershell -ExecutionPolicy Bypass -File .\create-shortcut.ps1

$projectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$target     = Join-Path $projectDir 'update-addons.cmd'
$desktop    = [Environment]::GetFolderPath('Desktop')
$linkPath   = Join-Path $desktop 'Update WoW Addons.lnk'

$cfExe = Join-Path $env:LOCALAPPDATA 'Programs\CurseForge Windows\CurseForge.exe'

$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($linkPath)
$shortcut.TargetPath       = $target
$shortcut.WorkingDirectory = $projectDir
$shortcut.WindowStyle      = 1
$shortcut.Description       = 'Update all WoW addons via CurseForge'
if (Test-Path $cfExe) { $shortcut.IconLocation = "$cfExe,0" }
$shortcut.Save()

Write-Host "Created shortcut: $linkPath"
Write-Host "You can right-click it and choose 'Pin to taskbar' or 'Pin to Start'."
