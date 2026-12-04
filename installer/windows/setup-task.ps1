# SmartCTRL - Création de la tâche planifiée (appelé par l'installateur, en administrateur)
#
# La tâche lance SmartCTRL avec les privilèges les plus élevés, sans fenêtre UAC :
# sans cela, Windows bloque le contrôle des fenêtres lancées en administrateur (UIPI).
# Elle sert aussi au raccourci du menu Démarrer (smartctrl.exe la déclenche).

param(
    [Parameter(Mandatory = $true)][string]$Exe,
    [switch]$Autostart
)

$ErrorActionPreference = 'Stop'

# Utilisateur de la session ouverte (et non le compte administrateur
# éventuellement saisi dans la fenêtre UAC de l'installateur)
$User = (Get-CimInstance Win32_ComputerSystem).UserName
if (-not $User) { $User = "$env:USERDOMAIN\$env:USERNAME" }

$action = New-ScheduledTaskAction -Execute $Exe -Argument '--background'
$principal = New-ScheduledTaskPrincipal -UserId $User -LogonType Interactive -RunLevel Highest
$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew

$task = @{
    TaskName    = 'SmartCTRL'
    Description = 'SmartCTRL - télécommande pour PC (droits administrateur sans fenêtre UAC)'
    Action      = $action
    Principal   = $principal
    Settings    = $settings
    Force       = $true
}

if ($Autostart) {
    $trigger = New-ScheduledTaskTrigger -AtLogOn -User $User
    $trigger.Delay = 'PT10S'  # laisser le réseau démarrer
    $task.Trigger = $trigger
}

Register-ScheduledTask @task | Out-Null
