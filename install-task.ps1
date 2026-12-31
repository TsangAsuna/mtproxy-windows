#Requires -RunAsAdministrator
$ErrorActionPreference = "Stop"

$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$cfg = Join-Path $dir "config.py"
$exe = Join-Path $dir "mtprotoproxy.exe"
$py  = Join-Path $dir "mtprotoproxy.py"

if (-not (Test-Path $cfg)) {
    Copy-Item (Join-Path $dir "config.example.py") $cfg
    Write-Host "config.py was created from config.example.py - edit USERS before starting."
}

if (Test-Path $exe) {
    $action = New-ScheduledTaskAction -Execute $exe -Argument (""" + $cfg + """) -WorkingDirectory $dir
} else {
    $pythonw = (Get-Command pythonw.exe -ErrorAction SilentlyContinue).Source
    if (-not $pythonw) { throw "pythonw.exe not found; install Python or use the exe build" }
    $action = New-ScheduledTaskAction -Execute $pythonw -Argument (""" + $py + "" "" + $cfg + """) -WorkingDirectory $dir
}

$trigger = New-ScheduledTaskTrigger -AtStartup
$principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)

Register-ScheduledTask -TaskName "MTProxy" -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Force | Out-Null
Write-Host "Scheduled task MTProxy installed (runs at startup as SYSTEM)."
