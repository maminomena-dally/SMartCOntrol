# SmartCTRL - Démarrage (Windows)
# Usage : powershell -ExecutionPolicy Bypass -File scripts\start.ps1

Write-Host "Démarrage SmartCTRL..."

Set-Location (Join-Path (Split-Path -Parent $PSScriptRoot) 'python')
& .\venv\Scripts\python.exe -m smartctrl
