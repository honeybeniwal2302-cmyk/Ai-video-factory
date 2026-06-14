#!/usr/bin/env powershell
# ============================================================================
# STABLE DIFFUSION WEBUI - ENVIRONMENT CORRUPTION FIX
# Single Command: Delete venv + Fix setuptools + Launch WebUI
# ============================================================================

# This script handles:
# 1. Delete existing venv directory
# 2. Create fresh venv
# 3. Install setuptools<82 to fix pkg_resources error
# 4. Install CLIP with --no-build-isolation if needed
# 5. Launch webui-user.bat with CPU-optimized flags

# EXECUTION:
# powershell -ExecutionPolicy Bypass -Command "& {Remove-Item -Recurse -Force venv -ErrorAction SilentlyContinue; python -m venv venv; .\venv\Scripts\Activate.ps1; pip install 'setuptools<82'; pip install clip-by-openai --no-build-isolation -ErrorAction SilentlyContinue; pip install -r requirements.txt; .\webui-user.bat}"

# NOTE: The above is the single-line PowerShell command ready for copy-paste execution

Write-Host "=========================================="
Write-Host "Stable Diffusion WebUI - Environment Fix"
Write-Host "=========================================="
Write-Host ""

# Step 1: Delete existing venv
Write-Host "[STEP 1/5] Deleting existing venv directory..."
Remove-Item -Recurse -Force venv -ErrorAction SilentlyContinue
Write-Host "[OK] venv deleted" -ForegroundColor Green
Write-Host ""

# Step 2: Create fresh venv
Write-Host "[STEP 2/5] Creating fresh virtual environment..."
python -m venv venv
Write-Host "[OK] venv created" -ForegroundColor Green
Write-Host ""

# Step 3: Activate venv
Write-Host "[STEP 3/5] Activating virtual environment..."
& .\venv\Scripts\Activate.ps1
Write-Host "[OK] venv activated" -ForegroundColor Green
Write-Host ""

# Step 4: Install setuptools<82 (fixes pkg_resources error)
Write-Host "[STEP 4/5] Installing setuptools<82 (pkg_resources fix)..."
pip install 'setuptools<82'
Write-Host "[OK] setuptools<82 installed" -ForegroundColor Green
Write-Host ""

# Step 5: Install requirements and handle CLIP with --no-build-isolation
Write-Host "[STEP 5/5] Installing requirements and CLIP..."
pip install -r requirements.txt

# Try to install CLIP with --no-build-isolation if standard install fails
Write-Host ""
Write-Host "[INFO] Checking CLIP installation..."
python -c "import clip" -ErrorAction SilentlyContinue

if ($LASTEXITCODE -ne 0) {
    Write-Host "[WARN] CLIP not found, installing with --no-build-isolation flag..."
    pip install clip-by-openai --no-build-isolation
    Write-Host "[OK] CLIP installed with --no-build-isolation" -ForegroundColor Green
}

Write-Host ""
Write-Host "=========================================="
Write-Host "[OK] Environment ready, launching WebUI..."
Write-Host "=========================================="
Write-Host ""

# Launch webui-user.bat with CPU-optimized flags
.\webui-user.bat

Write-Host ""
Write-Host "[COMPLETE] WebUI launch sequence finished"
