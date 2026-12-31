#Requires -RunAsAdministrator
Unregister-ScheduledTask -TaskName "MTProxy" -Confirm:$false
Write-Host "Scheduled task MTProxy removed."
