@echo off
REM ============================================================================
REM AI VIDEO FACTORY - FULLY AUTOMATED PIPELINE
REM Auto-launch services, health checks, and video generation
REM ============================================================================

setlocal enabledelayedexpansion

REM Colors and formatting
color 0A
title AI Video Factory - Automated Pipeline

REM ============================================================================
REM CONFIGURATION
REM ============================================================================

set "SCRIPT_DIR=%~dp0"
set "OLLAMA_PORT=11434"
set "SD_PORT=7860"
set "OLLAMA_HOST=localhost"
set "SD_HOST=localhost"
set "MAX_WAIT=300"
set "VIDEO_TOPIC=%~1"

if "!VIDEO_TOPIC!"=="" (
    set "VIDEO_TOPIC=haunted mansion mystery"
)

REM ============================================================================
REM HELPER FUNCTIONS
REM ============================================================================

REM Function to print colored headers
:print_header
cls
echo.
echo ================================================================================
echo   AI VIDEO FACTORY - FULLY AUTOMATED PIPELINE
echo ================================================================================
echo   Status: Starting automated video generation
echo   Topic: %VIDEO_TOPIC%
echo   Time: %date% %time%
echo ================================================================================
echo.
goto :eof

REM Function to check if a process exists
:check_process_exists
set "PROCESS_NAME=%~1"
tasklist /FI "IMAGENAME eq %PROCESS_NAME%" 2>NUL | find /I /N "%PROCESS_NAME%">NUL
if "%ERRORLEVEL%"=="0" (
    echo [OK] %PROCESS_NAME% is already running
    exit /b 0
) else (
    echo [INFO] %PROCESS_NAME% is not running, will start it
    exit /b 1
)

REM ============================================================================
REM MAIN PIPELINE
REM ============================================================================

call :print_header

echo.
echo ================================================================================
echo PHASE 1: CHECKING ENVIRONMENT
echo ================================================================================
echo.

REM Check Python
echo [CHECK] Verifying Python installation...
python --version >NUL 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [FAIL] Python not found! Please install Python 3.8+
    echo        Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [OK] Python %PYTHON_VERSION% found

REM Check config.json
echo [CHECK] Verifying configuration file...
if not exist "%SCRIPT_DIR%config.json" (
    echo [FAIL] config.json not found in %SCRIPT_DIR%
    pause
    exit /b 1
)
echo [OK] config.json found

REM Check auto_generate.py
echo [CHECK] Verifying main script...
if not exist "%SCRIPT_DIR%auto_generate.py" (
    echo [FAIL] auto_generate.py not found in %SCRIPT_DIR%
    pause
    exit /b 1
)
echo [OK] auto_generate.py found

REM Check wait_for_port.py
echo [CHECK] Verifying health check utility...
if not exist "%SCRIPT_DIR%wait_for_port.py" (
    echo [FAIL] wait_for_port.py not found in %SCRIPT_DIR%
    pause
    exit /b 1
)
echo [OK] wait_for_port.py found

echo.
echo [OK] All environment checks passed!
echo.

REM ============================================================================
REM PHASE 2: AUTO-LAUNCH SERVICES
REM ============================================================================

echo.
echo ================================================================================
echo PHASE 2: LAUNCHING SERVICES
echo ================================================================================
echo.

REM Check and start Ollama
echo [SERVICE] Checking Ollama...
tasklist /FI "IMAGENAME eq ollama.exe" 2>NUL | find /I /N "ollama.exe">NUL
if "%ERRORLEVEL%"=="0" (
    echo [OK] Ollama is already running
) else (
    echo [START] Launching Ollama in background...
    where ollama >NUL 2>&1
    if %ERRORLEVEL% NEQ 0 (
        echo [WARN] Ollama not installed!
        echo        Download from: https://ollama.ai
        echo        Manual startup required
        set "OLLAMA_MISSING=1"
    ) else (
        start "Ollama Service" /MIN ollama serve
        echo [START] Ollama launched in minimized window
        echo [WAIT] Waiting for Ollama to start...
        timeout /t 3 /nobreak
    )
)

REM Check and start Stable Diffusion
echo.
echo [SERVICE] Checking Stable Diffusion WebUI...
tasklist /FI "IMAGENAME eq python.exe" 2>NUL | findstr /I "launch.py" >NUL 2>&1
if "%ERRORLEVEL%"=="0" (
    echo [OK] Stable Diffusion appears to be running
) else (
    echo [START] Launching Stable Diffusion WebUI in background...
    if exist "%USERPROFILE%\stable-diffusion-webui\launch.py" (
        cd /d "%USERPROFILE%\stable-diffusion-webui"
        start "Stable Diffusion WebUI" /MIN python launch.py --listen 127.0.0.1
        echo [START] Stable Diffusion WebUI launched in minimized window
        echo [WAIT] Waiting for Stable Diffusion to start...
        timeout /t 5 /nobreak
        cd /d "%SCRIPT_DIR%"
    ) else (
        echo [WARN] Stable Diffusion not installed!
        echo        Clone from: git clone https://github.com/AUTOMATIC1111/stable-diffusion-webui
        echo        Manual startup required
        set "SD_MISSING=1"
    )
)

echo.
echo [INFO] Service startup phase complete
echo.

REM ============================================================================
REM PHASE 3: HEALTH CHECKS (Wait for Ports)
REM ============================================================================

echo.
echo ================================================================================
echo PHASE 3: HEALTH CHECKS - WAITING FOR SERVICES
echo ================================================================================
echo.

REM Check Ollama Port
if "!OLLAMA_MISSING!"=="1" (
    echo [SKIP] Skipping Ollama port check (not installed)
) else (
    echo [CHECK] Waiting for Ollama port %OLLAMA_PORT%...
    python "%SCRIPT_DIR%wait_for_port.py" %OLLAMA_PORT% %OLLAMA_HOST% 60
    if !ERRORLEVEL! NEQ 0 (
        echo [WARN] Ollama port not responding after 60 seconds
        echo        Service may still be starting...
        echo        Continuing anyway (will retry during generation)
    ) else (
        echo [OK] Ollama port %OLLAMA_PORT% is responding!
    )
)

echo.

REM Check Stable Diffusion Port
if "!SD_MISSING!"=="1" (
    echo [SKIP] Skipping Stable Diffusion port check (not installed)
) else (
    echo [CHECK] Waiting for Stable Diffusion port %SD_PORT%...
    python "%SCRIPT_DIR%wait_for_port.py" %SD_PORT% %SD_HOST% 120
    if !ERRORLEVEL! NEQ 0 (
        echo [WARN] Stable Diffusion port not responding after 120 seconds
        echo        Service may still be loading...
        echo        Continuing anyway (will retry during generation)
    ) else (
        echo [OK] Stable Diffusion port %SD_PORT% is responding!
    )
)

echo.
echo [OK] Health checks complete!
echo.

REM ============================================================================
REM PHASE 4: FINAL PRE-FLIGHT CHECK
REM ============================================================================

echo.
echo ================================================================================
echo PHASE 4: PRE-FLIGHT VERIFICATION
echo ================================================================================
echo.

if "!OLLAMA_MISSING!"=="1" (
    echo [WARN] Ollama is not available - script generation will fail
    echo        Please install Ollama from https://ollama.ai
) else (
    echo [OK] Ollama is configured
)

if "!SD_MISSING!"=="1" (
    echo [WARN] Stable Diffusion is not available - image generation will fail
    echo        Please clone from https://github.com/AUTOMATIC1111/stable-diffusion-webui
) else (
    echo [OK] Stable Diffusion is configured
)

echo [OK] Topic: %VIDEO_TOPIC%
echo [OK] Output directory: %SCRIPT_DIR%output\
echo.

REM ============================================================================
REM PHASE 5: EXECUTE VIDEO GENERATION
REM ============================================================================

echo.
echo ================================================================================
echo PHASE 5: STARTING VIDEO GENERATION
echo ================================================================================
echo.
echo [EXEC] Running: python auto_generate.py "%VIDEO_TOPIC%"
echo [INFO] This will take 5-10 minutes (first run) or 3-6 minutes (subsequent)
echo.

python "%SCRIPT_DIR%auto_generate.py" "%VIDEO_TOPIC%"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ================================================================================
    echo SUCCESS! VIDEO GENERATION COMPLETE
    echo ================================================================================
    echo.
    echo [OK] Video generation completed successfully!
    echo [OK] Check output directory: %SCRIPT_DIR%output\
    echo.
    echo Your video is ready for:
    echo   - YouTube upload
    echo   - TikTok upload
    echo   - Instagram upload
    echo   - Any other platform (no editing needed)
    echo.
    echo ================================================================================
    echo.
) else (
    echo.
    echo ================================================================================
    echo GENERATION FAILED
    echo ================================================================================
    echo.
    echo [FAIL] Video generation failed with error code: %ERRORLEVEL%
    echo [INFO] Check setup_log.txt for detailed error information
    echo.
    echo Common issues:
    echo   - Services not responding (verify they started correctly)
    echo   - Missing dependencies (check requirements.txt)
    echo   - Insufficient memory (close other applications)
    echo   - Disk space issue (verify 500MB+ free)
    echo.
    echo ================================================================================
    echo.
)

REM ============================================================================
REM CLEANUP AND EXIT
REM ============================================================================

echo.
echo Batch file execution complete.
echo To generate another video, run this batch file again.
echo.
echo Press any key to exit...
pause >NUL

endlocal
exit /b 0
