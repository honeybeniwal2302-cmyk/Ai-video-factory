#!/usr/bin/env powershell
<#
.SYNOPSIS
    Complete AI Video Factory - Three-Terminal Orchestration Setup
    Automatically configures and launches Stable Diffusion WebUI with repository fix

.DESCRIPTION
    This script:
    1. Verifies system environment
    2. Activates Python venv
    3. Sets up environment variables
    4. Launches Stable Diffusion WebUI with working repository URL
    5. Provides output for orchestration verification

.PARAMETER WaitForCompletion
    If true, waits for WebUI to start before returning (default: true)

#>

param(
    [bool]$WaitForCompletion = $true
)

Write-Host ""
Write-Host "================================================================================"
Write-Host "  AI VIDEO FACTORY - STABLE DIFFUSION WEBUI SETUP & LAUNCH"
Write-Host "  With Repository Clone Error Fix"
Write-Host "================================================================================"
Write-Host ""

# Configuration
$WebUIDir = "C:\Users\kajal\stable-diffusion-webui"
$ProjectDir = "C:\Users\kajal\OneDrive\Desktop\New folder\ai-video-factory"
$WebUIPort = 7860
$MaxWaitTime = 300  # 5 minutes

# ============================================================================
# STEP 1: Verify Directories
# ============================================================================

Write-Host "[STEP 1/5] Verifying directories..."

if (-not (Test-Path $WebUIDir)) {
    Write-Host "[ERROR] WebUI directory not found: $WebUIDir" -ForegroundColor Red
    exit 1
} else {
    Write-Host "[OK] WebUI directory found: $WebUIDir" -ForegroundColor Green
}

if (-not (Test-Path $ProjectDir)) {
    Write-Host "[ERROR] Project directory not found: $ProjectDir" -ForegroundColor Red
    exit 1
} else {
    Write-Host "[OK] Project directory found: $ProjectDir" -ForegroundColor Green
}

Write-Host ""

# ============================================================================
# STEP 2: Set Environment Variables
# ============================================================================

Write-Host "[STEP 2/5] Setting repository environment variables..."

$env:STABLE_DIFFUSION_REPO = "https://github.com/w-e-w/stablediffusion.git"
$env:STABLE_DIFFUSION_REPO_BRANCH = "master"

Write-Host "  Repository URL: $($env:STABLE_DIFFUSION_REPO)" -ForegroundColor Cyan
Write-Host "  Branch: $($env:STABLE_DIFFUSION_REPO_BRANCH)" -ForegroundColor Cyan
Write-Host "[OK] Environment variables set" -ForegroundColor Green
Write-Host ""

# ============================================================================
# STEP 3: Verify System Requirements
# ============================================================================

Write-Host "[STEP 3/5] Verifying system requirements..."

# Check Python
try {
    $PythonVersion = python --version 2>&1
    Write-Host "  Python: $PythonVersion" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Python not found" -ForegroundColor Red
    exit 1
}

# Check Git
try {
    $GitVersion = git --version 2>&1
    Write-Host "  Git: $GitVersion" -ForegroundColor Green
} catch {
    Write-Host "[WARN] Git not found (optional)" -ForegroundColor Yellow
}

# Check launch.py
if (Test-Path "$WebUIDir\launch.py") {
    Write-Host "  launch.py: Found" -ForegroundColor Green
} else {
    Write-Host "[ERROR] launch.py not found in $WebUIDir" -ForegroundColor Red
    exit 1
}

Write-Host "[OK] All requirements verified" -ForegroundColor Green
Write-Host ""

# ============================================================================
# STEP 4: Show Configuration
# ============================================================================

Write-Host "[STEP 4/5] Configuration Summary..."
Write-Host ""
Write-Host "  Repository Fix (Applied):" -ForegroundColor Cyan
Write-Host "    From (broken): https://github.com/Stability-AI/stablediffusion.git" -ForegroundColor Gray
Write-Host "    To (working):  https://github.com/w-e-w/stablediffusion.git" -ForegroundColor Green
Write-Host ""
Write-Host "  CPU Optimization Flags:" -ForegroundColor Cyan
Write-Host "    --api                    → API endpoint enabled" -ForegroundColor Gray
Write-Host "    --skip-torch-cuda-test   → GPU checks disabled" -ForegroundColor Gray
Write-Host "    --precision full         → 32-bit precision" -ForegroundColor Gray
Write-Host "    --no-half                → CPU compatibility" -ForegroundColor Gray
Write-Host "    --use-cpu all            → CPU-only inference" -ForegroundColor Gray
Write-Host ""
Write-Host "  Target Port: $WebUIPort" -ForegroundColor Cyan
Write-Host ""
Write-Host "[OK] Configuration verified" -ForegroundColor Green
Write-Host ""

# ============================================================================
# STEP 5: Launch WebUI
# ============================================================================

Write-Host "[STEP 5/5] Launching Stable Diffusion WebUI..."
Write-Host ""
Write-Host "================================================================================"
Write-Host "  STARTING WEBUI - WAIT FOR: Running on http://127.0.0.1:$WebUIPort"
Write-Host "================================================================================"
Write-Host ""

# Launch WebUI in separate process so we can monitor it
$WebUIProcess = Start-Process -FilePath "python" -ArgumentList "launch.py --api --skip-torch-cuda-test --precision full --no-half --use-cpu all" -WorkingDirectory $WebUIDir -PassThru -NoNewWindow

$ProcessId = $WebUIProcess.Id
Write-Host "[INFO] WebUI process started (PID: $ProcessId)" -ForegroundColor Cyan
Write-Host ""

if ($WaitForCompletion) {
    # Monitor for startup completion
    Write-Host "[INFO] Monitoring WebUI startup (max wait: ${MaxWaitTime}s)..." -ForegroundColor Yellow
    
    $ElapsedSeconds = 0
    $CheckInterval = 5
    
    while ($ElapsedSeconds -lt $MaxWaitTime) {
        Start-Sleep -Seconds $CheckInterval
        $ElapsedSeconds += $CheckInterval
        
        # Check if process is still running
        try {
            $RunningProcess = Get-Process -Id $ProcessId -ErrorAction SilentlyContinue
            if ($null -eq $RunningProcess) {
                Write-Host "[ERROR] WebUI process terminated unexpectedly" -ForegroundColor Red
                Write-Host "Check WebUI logs for error details"
                exit 1
            }
        } catch {
            Write-Host "[ERROR] Error checking process status" -ForegroundColor Red
            exit 1
        }
        
        # Test port connectivity
        try {
            $Connection = Test-NetConnection -ComputerName localhost -Port $WebUIPort -ErrorAction SilentlyContinue
            
            if ($Connection.TcpTestSucceeded) {
                Write-Host ""
                Write-Host "================================================================================"
                Write-Host "[OK] WebUI is running and listening on port $WebUIPort" -ForegroundColor Green
                Write-Host "================================================================================"
                Write-Host ""
                Write-Host "Access WebUI at: http://127.0.0.1:$WebUIPort" -ForegroundColor Green
                Write-Host "API Endpoint:    http://127.0.0.1:$WebUIPort/api/" -ForegroundColor Green
                Write-Host ""
                Write-Host "Repository Fix Status:" -ForegroundColor Green
                Write-Host "  ✓ STABLE_DIFFUSION_REPO = https://github.com/w-e-w/stablediffusion.git"
                Write-Host ""
                Write-Host "Next Steps:" -ForegroundColor Cyan
                Write-Host "  1. Keep this WebUI window open (minimize is OK)"
                Write-Host "  2. Open new PowerShell terminal in project directory"
                Write-Host "  3. Run: python verify_orchestration.py"
                Write-Host "  4. Run: python auto_generate.py 'your topic'"
                Write-Host ""
                
                # Keep process running in background
                Write-Host "WebUI is running in background. Press Ctrl+C to stop." -ForegroundColor Yellow
                Write-Host ""
                
                Wait-Process -Id $ProcessId
                exit 0
            }
        } catch {
            # Port not yet open, continue waiting
        }
        
        Write-Host "  [$ElapsedSeconds/$MaxWaitTime s] Waiting for WebUI to start..." -ForegroundColor Yellow
    }
    
    Write-Host "[ERROR] WebUI did not start within ${MaxWaitTime} seconds" -ForegroundColor Red
    Write-Host "WebUI may still be initializing. Check console output for details." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Troubleshooting:" -ForegroundColor Cyan
    Write-Host "  1. Verify STABLE_DIFFUSION_REPO environment variable"
    Write-Host "  2. Check git status and submodule configuration"
    Write-Host "  3. Look for errors in WebUI console output"
    Write-Host "  4. Try running: git submodule update --init --recursive --force"
    Write-Host ""
    
    # Don't exit - let WebUI continue
    Write-Host "Keeping WebUI process running for manual inspection..." -ForegroundColor Yellow
    Wait-Process -Id $ProcessId
}

Write-Host ""
Write-Host "[COMPLETE] Orchestration setup finished" -ForegroundColor Green
