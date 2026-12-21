# SmartCTRL - Installation (Windows)
# Usage : powershell -ExecutionPolicy Bypass -File scripts\install.ps1

$ErrorActionPreference = 'Stop'
$ProjectDir = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectDir

Write-Host "SmartCTRL - Installation"

# Vérifier Python (lanceur py en priorité)
if (Get-Command py -ErrorAction SilentlyContinue) {
    $Python = 'py'
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    $Python = 'python'
} else {
    Write-Host "Python non installé : https://www.python.org/downloads/ (cocher 'Add to PATH')"
    exit 1
}

Write-Host " Python: $(& $Python --version)"

Write-Host ""
Write-Host "[1/1] Installation Python..."
& $Python -m venv python\venv
if ($LASTEXITCODE -ne 0) { Write-Host "Echec de la création du venv"; exit 1 }
& python\venv\Scripts\python.exe -m pip install --upgrade pip
& python\venv\Scripts\python.exe -m pip install -r python\requirements.txt
if ($LASTEXITCODE -ne 0) { Write-Host "Echec de l'installation des dépendances"; exit 1 }

Write-Host ""
Write-Host "Installation terminée !"
Write-Host "Démarrer avec: powershell -ExecutionPolicy Bypass -File scripts\start.ps1"
