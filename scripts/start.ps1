# Скрипт запуска приложения на Windows
# Использование: .\scripts\start.ps1

Write-Host "🚀 Запуск Currency Exchange API..." -ForegroundColor Green

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location "$ScriptDir\.."

.\venv\Scripts\Activate.ps1

$env:DEBUG = "False"
$env:HOST = "0.0.0.0"
$env:PORT = "8000"

uvicorn app.main:app --host $env:HOST --port $env:PORT --workers 4 --log-level info