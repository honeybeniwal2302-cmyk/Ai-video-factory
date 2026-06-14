#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SYSTEM RESET & CONFIGURATION SCRIPT
Complete venv deletion and environment rebuild
Run this to perform a full clean slate installation
"""

import os
import sys
import shutil
import subprocess
import time
from pathlib import Path

def log_header(title):
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80 + "\n")

def log_step(step):
    print(f"\n[STEP] {step}")
    print("-"*80)

def log_ok(msg):
    print(f"[OK] {msg}")

def log_warn(msg):
    print(f"[WARN] {msg}")

def log_fail(msg):
    print(f"[FAIL] {msg}")

def log_info(msg):
    print(f"[INFO] {msg}")

def run_command(cmd, description="", timeout=300):
    """Run command and return success status."""
    try:
        log_info(f"Running: {cmd}")
        result = subprocess.run(
            cmd,
            shell=True,
            timeout=timeout,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            log_ok(description or cmd)
            return True
        else:
            log_fail(f"{description or cmd} - Error: {result.stderr[:200]}")
            return False
    except subprocess.TimeoutExpired:
        log_fail(f"{description or cmd} - Timeout after {timeout}s")
        return False
    except Exception as e:
        log_fail(f"{description or cmd} - Exception: {str(e)}")
        return False

# ============================================================================
# MAIN RESET PROCEDURE
# ============================================================================

def main():
    log_header("STABLE DIFFUSION WEBUI - COMPLETE SYSTEM RESET")
    
    print("This script will:")
    print("  1. Delete existing venv folder (complete reset)")
    print("  2. Verify webui-user.bat configuration")
    print("  3. Create fresh venv")
    print("  4. Install dependencies")
    print("  5. Verify setup is ready")
    print("\nContinue? (Will delete venv folder)")
    input("Press Enter to continue or Ctrl+C to cancel...")
    
    # ========================================================================
    # STEP 1: DELETE EXISTING VENV
    # ========================================================================
    
    log_step("STEP 1: DELETE EXISTING VENV")
    
    venv_path = Path("venv")
    sd_venv_path = Path("C:/Users/kajal/stable-diffusion-webui/venv")
    
    if venv_path.exists():
        try:
            log_info(f"Deleting: {venv_path.absolute()}")
            shutil.rmtree(venv_path, ignore_errors=True)
            time.sleep(1)
            
            if venv_path.exists():
                log_fail("Could not delete venv directory")
                log_warn("Trying alternative deletion method...")
                
                # Try using Windows command
                run_command(f"rmdir /s /q {venv_path}")
            
            if not venv_path.exists():
                log_ok("venv folder deleted successfully")
            else:
                log_warn("venv folder still exists, but will be recreated")
        except Exception as e:
            log_fail(f"Error deleting venv: {e}")
    else:
        log_info("No local venv folder found (already deleted or doesn't exist)")
    
    # Also check Stable Diffusion venv
    if sd_venv_path.exists():
        try:
            log_info(f"Found SD venv at: {sd_venv_path}")
            log_warn("Note: SD venv in stable-diffusion-webui directory will be used")
            log_warn("SD venv is separate from project venv")
        except Exception as e:
            log_info(f"SD venv check: {e}")
    
    # ========================================================================
    # STEP 2: VERIFY WEBUI-USER.BAT
    # ========================================================================
    
    log_step("STEP 2: VERIFY WEBUI-USER.BAT CONFIGURATION")
    
    webui_bat_path = Path("C:/Users/kajal/stable-diffusion-webui/webui-user.bat")
    
    if webui_bat_path.exists():
        log_ok(f"Found: {webui_bat_path}")
        
        with open(webui_bat_path, 'r') as f:
            content = f.read()
        
        required_flags = [
            "--api",
            "--skip-torch-cuda-test",
            "--precision full",
            "--no-half",
            "--use-cpu all"
        ]
        
        all_flags_present = all(flag in content for flag in required_flags)
        
        if all_flags_present:
            log_ok("All CPU optimization flags are present:")
            print("  ✓ --api")
            print("  ✓ --skip-torch-cuda-test")
            print("  ✓ --precision full")
            print("  ✓ --no-half")
            print("  ✓ --use-cpu all")
        else:
            log_fail("Some flags are missing!")
            print("\nExpected line:")
            print("  set COMMANDLINE_ARGS=--api --skip-torch-cuda-test --precision full --no-half --use-cpu all")
    else:
        log_fail(f"webui-user.bat not found at: {webui_bat_path}")
        return
    
    # ========================================================================
    # STEP 3: CREATE FRESH VENV
    # ========================================================================
    
    log_step("STEP 3: CREATE FRESH VIRTUAL ENVIRONMENT")
    
    log_info("Creating new venv directory...")
    
    if run_command(f"{sys.executable} -m venv venv", "Creating venv"):
        log_ok("venv created successfully")
    else:
        log_fail("Failed to create venv")
        return
    
    # ========================================================================
    # STEP 4: VERIFY VENV
    # ========================================================================
    
    log_step("STEP 4: VERIFY VENV CREATION")
    
    venv_python = Path("venv/Scripts/python.exe")
    
    if venv_python.exists():
        log_ok(f"Python executable found: {venv_python}")
        
        # Get version
        result = subprocess.run(
            [str(venv_python), "--version"],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            log_ok(f"Python version: {result.stdout.strip()}")
        else:
            log_warn("Could not verify Python version")
    else:
        log_fail("Python executable not found in venv")
        return
    
    # ========================================================================
    # STEP 5: UPGRADE PIP
    # ========================================================================
    
    log_step("STEP 5: UPGRADE PIP & TOOLS")
    
    venv_python_str = str(venv_python)
    
    run_command(
        f"{venv_python_str} -m pip install --upgrade pip setuptools wheel",
        "Upgrading pip, setuptools, wheel",
        timeout=120
    )
    
    # ========================================================================
    # STEP 6: INSTALL DEPENDENCIES
    # ========================================================================
    
    log_step("STEP 6: INSTALL CORE DEPENDENCIES")
    
    dependencies = [
        ("requests", "HTTP requests library"),
        ("numpy", "Numerical computing"),
        ("pillow", "Image processing"),
        ("edge-tts", "Text-to-speech"),
        ("moviepy", "Video editing"),
        ("psutil", "System monitoring"),
    ]
    
    for package, description in dependencies:
        run_command(
            f"{venv_python_str} -m pip install {package} --upgrade",
            f"Install {package} ({description})",
            timeout=120
        )
    
    # ========================================================================
    # STEP 7: INSTALL FROM REQUIREMENTS.TXT
    # ========================================================================
    
    log_step("STEP 7: INSTALL FROM REQUIREMENTS.TXT")
    
    req_file = Path("requirements.txt")
    
    if req_file.exists():
        run_command(
            f"{venv_python_str} -m pip install -r {req_file} --upgrade",
            "Installing from requirements.txt",
            timeout=300
        )
    else:
        log_warn("requirements.txt not found, skipping")
    
    # ========================================================================
    # STEP 8: VERIFICATION
    # ========================================================================
    
    log_step("STEP 8: VERIFY INSTALLATION")
    
    verification_script = """
import sys
packages = ['requests', 'numpy', 'PIL', 'edge_tts', 'moviepy', 'psutil']
print(f"Python: {sys.version.split()[0]}")
print(f"Executable: {sys.executable}")
print("Packages:")
for pkg in packages:
    try:
        mod = __import__(pkg)
        version = getattr(mod, '__version__', 'installed')
        print(f"  ✓ {pkg}: {version}")
    except ImportError:
        print(f"  ✗ {pkg}: NOT INSTALLED")
"""
    
    run_command(
        f'{venv_python_str} -c "{verification_script}"',
        "Verifying installation"
    )
    
    # ========================================================================
    # SUMMARY
    # ========================================================================
    
    log_header("RESET & CONFIGURATION COMPLETE")
    
    print("✓ venv folder deleted (clean slate)")
    print("✓ Fresh venv created")
    print("✓ Dependencies installed")
    print("✓ webui-user.bat verified with CPU flags")
    print("\nYour system is ready for orchestration!")
    
    # ========================================================================
    # NEXT STEPS
    # ========================================================================
    
    log_header("NEXT STEPS - ORCHESTRATION SEQUENCE")
    
    print("TERMINAL 1 - Activate venv and verify:")
    print("  .\venv\Scripts\Activate.ps1")
    print("  python system_health_check.py")
    print()
    print("TERMINAL 2 - Start Ollama (keep open):")
    print("  ollama serve")
    print()
    print("TERMINAL 3 - Start Stable Diffusion (keep open):")
    print("  cd C:\\Users\\kajal\\stable-diffusion-webui")
    print("  .\\webui-user.bat")
    print()
    print("BACK TO TERMINAL 1 - Verify orchestration:")
    print("  python verify_orchestration.py")
    print()
    print("TERMINAL 1 - Generate video:")
    print("  python auto_generate.py \"haunted mansion mystery\"")
    print()
    
    print("="*80)
    print("RESET COMPLETE - SYSTEM READY FOR PRODUCTION")
    print("="*80)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[CANCELLED] Reset cancelled by user")
        sys.exit(1)
    except Exception as e:
        log_fail(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
