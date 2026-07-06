Set-Location $PSScriptRoot

function Get-ComposeCommand {
    if (Get-Command docker-compose -ErrorAction SilentlyContinue) {
        return 'docker-compose'
    }
    if (Get-Command docker -ErrorAction SilentlyContinue) {
        return 'docker compose'
    }
    return $null
}

$composeCmd = Get-ComposeCommand
if (-not $composeCmd) {
    Write-Host '❌ Docker Compose was not found. Please install Docker Desktop and ensure docker is available.' -ForegroundColor Red
    exit 1
}

Write-Host 'Starting backend in a new window...' -ForegroundColor Cyan
if ($composeCmd -eq 'docker compose') {
    Start-Process -FilePath 'cmd.exe' -ArgumentList "/k docker compose up --build" -WindowStyle Normal
} else {
    Start-Process -FilePath 'cmd.exe' -ArgumentList "/k docker-compose up --build" -WindowStyle Normal
}

Write-Host 'Starting frontend in a new window...' -ForegroundColor Cyan
$frontendPath = Join-Path $PSScriptRoot 'frontend'

if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
    Write-Host '⚠️ npm was not found. Please install Node.js and run npm install inside the frontend folder.' -ForegroundColor Yellow
} else {
    Start-Process -FilePath 'cmd.exe' -ArgumentList "/k", "cd /d `"$frontendPath`" && npm.cmd run dev -- --host 0.0.0.0" -WindowStyle Normal
}

Write-Host 'Launched backend and frontend.' -ForegroundColor Green
Write-Host ''
Write-Host 'Frontend should be available at http://localhost:5173/' -ForegroundColor Cyan
Write-Host 'Backend should be available at http://localhost:8000/' -ForegroundColor Cyan
Write-Host ''
Write-Host 'Use Ctrl+C in each window to stop the service.' -ForegroundColor Yellow
