@echo off
setlocal
cd /d "%~dp0"

where docker-compose >nul 2>&1
if %ERRORLEVEL%==0 (
    set "COMPOSE_CMD=docker-compose"
) else (
    set "COMPOSE_CMD=docker compose"
)

echo Starting backend in a new window...
start "Backend" cmd /k "%COMPOSE_CMD% up --build"

echo Starting frontend in a new window...
start "Frontend" cmd /k "cd /d \"%~dp0frontend\" && npm.cmd run dev -- --host 0.0.0.0"

echo Launched backend and frontend.echo.
echo Frontend should be available at http://localhost:5173/
echo Backend should be available at http://localhost:8000/
echo.echo Use Ctrl+C in each window to stop the service.
endlocal
