<#
.SYNOPSIS
    One-click startup script for the AI Code Debugger & Analysis Portal.

.DESCRIPTION
    This script automates the initial setup and launch of the project.
    It checks if Docker is running, copies the .env.example to .env if needed,
    and starts the docker-compose stack.
#>

Write-Host "=======================================================" -ForegroundColor Cyan
Write-Host "🚀 Starting AI Code Debugger & Analysis Portal" -ForegroundColor Cyan
Write-Host "=======================================================" -ForegroundColor Cyan

# 1. Check if Docker is running
Write-Host "`n[1/4] Checking Docker status..." -ForegroundColor Yellow
try {
    $dockerInfo = docker info 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Docker is not running. Please start Docker Desktop and try again." -ForegroundColor Red
        Pause
        exit 1
    }
    Write-Host "✅ Docker is running." -ForegroundColor Green
} catch {
    Write-Host "❌ Docker command not found. Please ensure Docker Desktop is installed and in your PATH." -ForegroundColor Red
    Pause
    exit 1
}

# 2. Check for .env file
Write-Host "`n[2/4] Checking configuration..." -ForegroundColor Yellow
$envFile = Join-Path -Path $PSScriptRoot -ChildPath ".env"
$envExample = Join-Path -Path $PSScriptRoot -ChildPath ".env.example"

if (-not (Test-Path -Path $envFile)) {
    Write-Host "⚠️  .env file not found. Creating one from .env.example..." -ForegroundColor DarkYellow
    if (Test-Path -Path $envExample) {
        Copy-Item -Path $envExample -Destination $envFile
        Write-Host "✅ Created .env file." -ForegroundColor Green
        Write-Host "⚠️  IMPORTANT: Please edit the .env file and add your GEMINI_API_KEY before using the AI features." -ForegroundColor Magenta
    } else {
        Write-Host "❌ .env.example not found. Cannot create .env." -ForegroundColor Red
        Pause
        exit 1
    }
} else {
    Write-Host "✅ .env file found." -ForegroundColor Green
}

function Get-ComposeCommand {
    if (Get-Command docker-compose -ErrorAction SilentlyContinue) {
        return 'docker-compose'
    }
    if (Get-Command docker -ErrorAction SilentlyContinue) {
        return 'docker compose'
    }
    return $null
}

function Wait-ForBackend {
    param(
        [int]$Retries = 20,
        [int]$DelaySeconds = 3
    )

    Write-Host "Waiting for backend health endpoint to respond..." -ForegroundColor DarkGray
    for ($i = 1; $i -le $Retries; $i++) {
        try {
            $response = Invoke-WebRequest -Uri 'http://localhost:8000/health' -UseBasicParsing -TimeoutSec 5
            if ($response.StatusCode -eq 200) {
                Write-Host "✅ Backend is healthy." -ForegroundColor Green
                return $true
            }
        } catch {
            Write-Host "  Waiting... ($i/$Retries)" -ForegroundColor DarkGray
        }
        Start-Sleep -Seconds $DelaySeconds
    }
    return $false
}

# 3. Start the backend services
Write-Host "`n[3/4] Starting the backend services with Docker Compose..." -ForegroundColor Yellow
Write-Host "This may take a few minutes the first time as images are built and downloaded.`n" -ForegroundColor DarkGray

$composeCmd = Get-ComposeCommand
if (-not $composeCmd) {
    Write-Host "❌ Docker Compose was not found. Please install Docker Desktop and ensure 'docker' or 'docker-compose' is available in your PATH." -ForegroundColor Red
    Pause
    exit 1
}

if ($composeCmd -eq 'docker compose') {
    docker compose up --build -d
} else {
    docker-compose up --build -d
}

if ($LASTEXITCODE -ne 0) {
    Write-Host "`n❌ Failed to start the backend services. Check Docker Compose output for errors." -ForegroundColor Red
    Write-Host "`nPress any key to exit..."
    $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown") | Out-Null
    exit 1
}

if (-not (Wait-ForBackend)) {
    Write-Host "❌ Backend did not become healthy on http://localhost:8000 within the expected time." -ForegroundColor Red
    Write-Host "Check the backend container logs with 'docker compose logs backend --tail 50' or 'docker-compose logs backend --tail 50'." -ForegroundColor DarkGray
    Write-Host "`nPress any key to exit..."
    $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown") | Out-Null
    exit 1
}

# 4. Start the frontend development server
Write-Host "`n[4/4] Starting the frontend development server..." -ForegroundColor Yellow
$frontendPath = Join-Path -Path $PSScriptRoot -ChildPath "frontend"

if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
    Write-Host "⚠️  npm was not found, so the frontend could not be started automatically." -ForegroundColor DarkYellow
    Write-Host "Please install Node.js and run 'npm install' inside the frontend folder." -ForegroundColor DarkGray
} else {
    if (-not (Test-Path -Path (Join-Path -Path $frontendPath -ChildPath "node_modules"))) {
        Write-Host "Installing frontend dependencies..." -ForegroundColor DarkGray
        Push-Location $frontendPath
        try {
            npm install
        } finally {
            Pop-Location
        }
    }

    Write-Host "Launching the frontend dev server..." -ForegroundColor DarkGray
    $frontendProcess = Start-Process -FilePath "npm" -ArgumentList @("run", "dev", "--", "--host", "0.0.0.0") -WorkingDirectory $frontendPath -PassThru
    Write-Host "✅ Frontend dev server started in the background." -ForegroundColor Green
    Write-Host "Frontend process ID: $($frontendProcess.Id)" -ForegroundColor DarkGray
}

Write-Host "`n=======================================================" -ForegroundColor Cyan
Write-Host "🎉 Application started successfully!" -ForegroundColor Green
Write-Host "=======================================================" -ForegroundColor Cyan
Write-Host "Frontend UI: http://localhost:5173" -ForegroundColor Cyan
Write-Host "Backend API: http://localhost:8000" -ForegroundColor Cyan
Write-Host "API Docs:    http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "`nTo view logs in real-time, run: docker-compose logs -f" -ForegroundColor DarkGray
Write-Host "To stop the app, run: docker-compose down" -ForegroundColor DarkGray

Write-Host "`nPress any key to exit..."
$Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown") | Out-Null
