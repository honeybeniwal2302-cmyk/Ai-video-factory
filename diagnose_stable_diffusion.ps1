#!/usr/bin/env powershell
# ============================================================================
# STABLE DIFFUSION DIAGNOSIS & MANUAL SETUP GUIDE
# PowerShell diagnostic script to locate and troubleshoot SD installation
# ============================================================================

param(
    [Switch]$Find = $false,
    [Switch]$CheckPort = $false,
    [Switch]$Launch = $false
)

# ============================================================================
# CONFIGURATION
# ============================================================================

$USERPROFILE = $env:USERPROFILE
$INSTALL_PATH = Join-Path $USERPROFILE "stable-diffusion-webui"
$REPO_URL = "https://github.com/AUTOMATIC1111/stable-diffusion-webui.git"
$API_URL = "http://localhost:7860"
$API_PORT = 7860

# ============================================================================
# FUNCTIONS
# ============================================================================

function Write-Header($Text) {
    Write-Host "`n$('='*80)" -ForegroundColor Green
    Write-Host "  $Text" -ForegroundColor Green
    Write-Host "$('='*80)`n" -ForegroundColor Green
}

function Write-Step($Text) {
    Write-Host "`n$Text" -ForegroundColor Cyan
    Write-Host "$('-'*80)" -ForegroundColor Cyan
}

function Write-Ok($Text) {
    Write-Host "[OK] $Text" -ForegroundColor Green
}

function Write-Warn($Text) {
    Write-Host "[WARN] $Text" -ForegroundColor Yellow
}

function Write-Fail($Text) {
    Write-Host "[FAIL] $Text" -ForegroundColor Red
}

function Write-Info($Text) {
    Write-Host "[INFO] $Text" -ForegroundColor Cyan
}

function Test-Port($Port, $Host = "localhost", $Timeout = 5) {
    try {
        $socket = New-Object System.Net.Sockets.TcpClient
        $socket.ConnectAsync($Host, $Port) | Wait-Process -Timeout $Timeout -ErrorAction SilentlyContinue
        if ($socket.Connected) {
            $socket.Close()
            return $true
        }
    } catch {}
    return $false
}

function Find-StableDiffusion {
    Write-Header "SEARCHING FOR STABLE DIFFUSION INSTALLATION"
    
    Write-Step "Checking standard locations"
    
    $locations = @(
        "$USERPROFILE\stable-diffusion-webui",
        "C:\stable-diffusion-webui",
        "C:\Program Files\stable-diffusion-webui",
        "$USERPROFILE\Documents\stable-diffusion-webui",
        "$USERPROFILE\Downloads\stable-diffusion-webui"
    )
    
    $found = $false
    
    foreach ($loc in $locations) {
        if (Test-Path -LiteralPath $loc) {
            Write-Ok "Found at: $loc"
            $found = $true
            
            $webuiUser = Join-Path $loc "webui-user.bat"
            if (Test-Path $webuiUser) {
                Write-Ok "  └─ webui-user.bat found"
            } else {
                Write-Warn "  └─ webui-user.bat NOT found"
            }
        }
    }
    
    if (-not $found) {
        Write-Warn "No standard installation found"
        Write-Step "Searching entire system (this may take a minute)..."
        
        try {
            $search = Get-ChildItem -Path $USERPROFILE -Directory -Filter "stable-diffusion*" -Recurse -ErrorAction SilentlyContinue | Select-Object -First 5
            
            if ($search) {
                Write-Ok "Found these directories:"
                $search | ForEach-Object { Write-Host "  $_" -ForegroundColor Green }
            } else {
                Write-Warn "No Stable Diffusion installation found on this system"
                Write-Info "Installation will be required"
            }
        } catch {
            Write-Warn "Search interrupted or completed"
        }
    }
}

function Check-Port {
    Write-Header "CHECKING PORT 7860 (Stable Diffusion API)"
    
    Write-Step "Testing port connectivity"
    
    if (Test-Port $API_PORT) {
        Write-Ok "Port $API_PORT is OPEN and responding!"
        Write-Info "Stable Diffusion API is running"
        
        Write-Step "Testing API endpoints"
        
        try {
            $response = Invoke-WebRequest -Uri "$API_URL/api/sd-models" -TimeoutSec 5 -ErrorAction SilentlyContinue
            if ($response.StatusCode -eq 200) {
                Write-Ok "✓ /api/sd-models endpoint responding"
            }
        } catch {
            Write-Warn "API test failed (service may still be loading)"
        }
        
        return $true
    } else {
        Write-Warn "Port $API_PORT is NOT responding"
        Write-Info "Stable Diffusion API is not running"
        return $false
    }
}

function Launch-StableDiffusion {
    Write-Header "LAUNCHING STABLE DIFFUSION WEBUI"
    
    if (-not (Test-Path $INSTALL_PATH)) {
        Write-Fail "Installation not found at: $INSTALL_PATH"
        Write-Info "Please run: python setup_stable_diffusion.py"
        return
    }
    
    $webuiUser = Join-Path $INSTALL_PATH "webui-user.bat"
    
    if (-not (Test-Path $webuiUser)) {
        Write-Fail "webui-user.bat not found at: $webuiUser"
        return
    }
    
    Write-Ok "Found webui-user.bat: $webuiUser"
    
    Write-Step "Launching service"
    
    try {
        Write-Info "Starting: $webuiUser"
        Write-Info "Working directory: $INSTALL_PATH"
        
        # Start the process with visible window
        Start-Process -FilePath $webuiUser -WorkingDirectory $INSTALL_PATH
        
        Write-Ok "Process launched!"
        Write-Info "The WebUI window should open in a few seconds..."
        Write-Info "Initial startup may take 1-2 minutes..."
        
        Write-Step "Waiting for service to be ready"
        
        $start = Get-Date
        $timeout = (Get-Date).AddSeconds(300)
        $attempt = 0
        
        while ((Get-Date) -lt $timeout) {
            $attempt++
            
            if (Test-Port $API_PORT) {
                $elapsed = (Get-Date) - $start
                Write-Ok "Service responding after $($elapsed.TotalSeconds) seconds! (Attempt $attempt)"
                return
            }
            
            $remaining = ([math]::Round(($timeout - (Get-Date)).TotalSeconds))
            Write-Host "[WAIT] Attempt $attempt : Waiting for port $API_PORT... ($remaining seconds remaining)"
            Start-Sleep -Seconds 3
        }
        
        Write-Warn "Timeout waiting for service (still loading - check WebUI window)"
        
    } catch {
        Write-Fail "Failed to launch: $($_.Exception.Message)"
    }
}

function Show-Manual-Instructions {
    Write-Header "MANUAL SETUP INSTRUCTIONS"
    
    Write-Host "If the automated setup doesn't work, follow these steps:" -ForegroundColor Yellow
    
    Write-Host "`n1. INSTALL GIT (if not already installed)" -ForegroundColor Cyan
    Write-Host "   Download: https://git-scm.com/download/win"
    
    Write-Host "`n2. CLONE THE REPOSITORY" -ForegroundColor Cyan
    Write-Host "   Open PowerShell and run:" -ForegroundColor Gray
    Write-Host "   `"`ncd `"$USERPROFILE`"`"" -ForegroundColor Green
    Write-Host "   git clone $REPO_URL`"`n" -ForegroundColor Green
    
    Write-Host "`n3. NAVIGATE TO INSTALLATION DIRECTORY" -ForegroundColor Cyan
    Write-Host "   `"`ncd stable-diffusion-webui`"`n" -ForegroundColor Green
    
    Write-Host "`n4. LAUNCH THE WEBUI" -ForegroundColor Cyan
    Write-Host "   `"`n.\webui-user.bat`"`n" -ForegroundColor Green
    
    Write-Host "`n5. WAIT FOR SERVICE TO START" -ForegroundColor Cyan
    Write-Host "   The WebUI window will open and models will load (1-3 minutes)"
    Write-Host "   API will be available at: $API_URL" -ForegroundColor Yellow
    
    Write-Host "`n6. VERIFY THE SERVICE" -ForegroundColor Cyan
    Write-Host "   Once running, you'll see:" -ForegroundColor Gray
    Write-Host "   ✓ Web interface at: $API_URL" -ForegroundColor Green
    Write-Host "   ✓ API responding on port $API_PORT" -ForegroundColor Green
    
    Write-Host "`n7. RUN YOUR PIPELINE" -ForegroundColor Cyan
    Write-Host "   `"`npython auto_generate.py `"your topic`"`"`n" -ForegroundColor Green
}

# ============================================================================
# MAIN
# ============================================================================

Write-Host "`n$('='*80)" -ForegroundColor Cyan
Write-Host "  STABLE DIFFUSION - DIAGNOSTIC & SETUP TOOL" -ForegroundColor Cyan
Write-Host "  PowerShell Diagnostic Script" -ForegroundColor Cyan
Write-Host "$('='*80)`n" -ForegroundColor Cyan

if ($Find -or (-not $CheckPort -and -not $Launch)) {
    Find-StableDiffusion
}

if ($CheckPort) {
    Check-Port | Out-Null
}

if ($Launch) {
    Launch-StableDiffusion
}

if (-not $Find -and -not $CheckPort -and -not $Launch) {
    Show-Manual-Instructions
}

Write-Host "`nDiagnostic complete." -ForegroundColor Green
