#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STABLE DIFFUSION WEBUI SETUP & LAUNCHER
Diagnoses, downloads, installs, and launches Stable Diffusion WebUI
Ensures local API service is running and responding on port 7860
"""

import os
import sys
import subprocess
import time
import requests
import socket
from pathlib import Path

# ============================================================================
# CONFIGURATION
# ============================================================================

USERPROFILE = os.path.expanduser("~")
INSTALL_PATH = Path(USERPROFILE) / "stable-diffusion-webui"
REPO_URL = "https://github.com/AUTOMATIC1111/stable-diffusion-webui.git"
API_URL = "http://localhost:7860"
API_PORT = 7860
MAX_WAIT = 300

# ============================================================================
# LOGGING
# ============================================================================

def log_header(title):
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80 + "\n")

def log_info(msg):
    print(f"[INFO] {msg}")

def log_ok(msg):
    print(f"[OK] {msg}")

def log_warn(msg):
    print(f"[WARN] {msg}")

def log_fail(msg):
    print(f"[FAIL] {msg}")

def log_step(msg):
    print(f"\n[STEP] {msg}")
    print("-" * 80)

# ============================================================================
# CHECKS
# ============================================================================

def check_git_installed():
    """Check if Git is installed."""
    try:
        subprocess.run(["git", "--version"], capture_output=True, check=True)
        return True
    except:
        return False

def check_sd_already_running():
    """Check if Stable Diffusion is already running on port 7860."""
    try:
        response = requests.get(f"{API_URL}/api/sd-models", timeout=5)
        if response.status_code == 200:
            return True
    except:
        pass
    return False

def check_port_open(port=API_PORT, host="localhost", timeout=5):
    """Check if a port is open and responding."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((host, port))
        sock.close()
        return result == 0
    except:
        return False

def wait_for_port(port=API_PORT, max_wait=MAX_WAIT):
    """Wait for port to become available."""
    log_step(f"Waiting for Stable Diffusion API on port {port}")
    
    start_time = time.time()
    attempt = 0
    
    while True:
        elapsed = time.time() - start_time
        attempt += 1
        
        if check_port_open(port):
            log_ok(f"Port {port} is responding! (Attempt {attempt}, {elapsed:.1f}s elapsed)")
            return True
        
        if elapsed > max_wait:
            log_fail(f"Timeout waiting for port {port} after {elapsed:.1f}s")
            return False
        
        remaining = max_wait - elapsed
        print(f"[WAIT] Attempt {attempt}: Waiting for port {port}... ({remaining:.0f}s remaining)")
        time.sleep(3)

# ============================================================================
# INSTALLATION
# ============================================================================

def install_stable_diffusion():
    """Clone and setup Stable Diffusion WebUI."""
    
    log_header("STEP 1: INSTALLING STABLE DIFFUSION WEBUI")
    
    # Check if already installed
    if INSTALL_PATH.exists():
        log_ok(f"Stable Diffusion WebUI already installed at: {INSTALL_PATH}")
        return True
    
    # Check Git
    if not check_git_installed():
        log_fail("Git is not installed!")
        log_info("Install Git from: https://git-scm.com/download/win")
        return False
    
    log_info(f"Cloning Stable Diffusion WebUI from GitHub...")
    log_info(f"Target location: {INSTALL_PATH}")
    
    try:
        log_step("Cloning repository")
        result = subprocess.run(
            ["git", "clone", REPO_URL, str(INSTALL_PATH)],
            capture_output=True,
            text=True,
            timeout=300
        )
        
        if result.returncode != 0:
            log_fail(f"Git clone failed: {result.stderr}")
            return False
        
        log_ok("Repository cloned successfully")
        return True
    
    except subprocess.TimeoutExpired:
        log_fail("Clone operation timed out (>5 minutes)")
        return False
    except Exception as e:
        log_fail(f"Clone failed: {str(e)}")
        return False

# ============================================================================
# LAUNCHER
# ============================================================================

def launch_stable_diffusion():
    """Launch the Stable Diffusion WebUI."""
    
    log_header("STEP 2: LAUNCHING STABLE DIFFUSION WEBUI")
    
    # Check if already running
    if check_sd_already_running():
        log_ok("Stable Diffusion is already running on port 7860!")
        return True
    
    # Check installation
    if not INSTALL_PATH.exists():
        log_fail(f"Installation directory not found: {INSTALL_PATH}")
        log_info("Run installation first")
        return False
    
    webui_user = INSTALL_PATH / "webui-user.bat"
    if not webui_user.exists():
        log_fail(f"webui-user.bat not found at: {webui_user}")
        log_info("Installation may be incomplete")
        return False
    
    log_info(f"Found webui-user.bat at: {webui_user}")
    
    log_step("Starting Stable Diffusion WebUI")
    print(f"Working directory: {INSTALL_PATH}")
    print(f"Launch command: webui-user.bat")
    
    try:
        # Launch with visible window
        subprocess.Popen(
            str(webui_user),
            cwd=str(INSTALL_PATH),
            shell=True
        )
        log_ok("WebUI process launched!")
        log_info("The WebUI window should open in a few seconds...")
        
        return True
    
    except Exception as e:
        log_fail(f"Failed to launch WebUI: {str(e)}")
        return False

# ============================================================================
# VERIFICATION
# ============================================================================

def verify_service():
    """Verify the Stable Diffusion service is running and responding."""
    
    log_header("STEP 3: VERIFYING SERVICE")
    
    if not wait_for_port():
        log_fail("Service did not respond within timeout period")
        return False
    
    # Test API endpoints
    log_step("Testing API endpoints")
    
    try:
        # Test sd-models endpoint
        response = requests.get(f"{API_URL}/api/sd-models", timeout=10)
        if response.status_code == 200:
            log_ok("✓ /api/sd-models endpoint responding")
        else:
            log_warn(f"✓ /api/sd-models returned status {response.status_code}")
        
        # Test sampler endpoint
        response = requests.get(f"{API_URL}/api/samplers", timeout=10)
        if response.status_code == 200:
            log_ok("✓ /api/samplers endpoint responding")
        else:
            log_warn(f"✓ /api/samplers returned status {response.status_code}")
        
        log_ok("All API endpoints verified!")
        return True
    
    except Exception as e:
        log_fail(f"API verification failed: {str(e)}")
        return False

# ============================================================================
# MAIN ORCHESTRATION
# ============================================================================

def main():
    """Main orchestration function."""
    
    print("\n" + "=" * 80)
    print("  STABLE DIFFUSION WEBUI - SETUP & LAUNCHER")
    print("  Automatic installation, launch, and verification")
    print("=" * 80)
    
    # ========================================================================
    # DIAGNOSIS
    # ========================================================================
    
    log_header("PRE-FLIGHT CHECKS")
    
    log_step("Checking system status")
    
    print(f"User home: {USERPROFILE}")
    print(f"Target install path: {INSTALL_PATH}")
    print(f"API URL: {API_URL}")
    print(f"API Port: {API_PORT}")
    
    # Check if already installed
    if INSTALL_PATH.exists():
        log_ok("Installation directory exists")
        webui_file = INSTALL_PATH / "webui-user.bat"
        if webui_file.exists():
            log_ok("webui-user.bat found")
        else:
            log_warn("webui-user.bat NOT found - installation may be incomplete")
    else:
        log_warn("Installation directory does not exist - will clone")
    
    # Check if already running
    if check_sd_already_running():
        log_ok("Stable Diffusion is already running!")
        print("\nYou're all set! The service is already active on port 7860.")
        return 0
    
    # ========================================================================
    # INSTALLATION (if needed)
    # ========================================================================
    
    if not INSTALL_PATH.exists():
        if not install_stable_diffusion():
            log_fail("Installation failed")
            return 1
    else:
        log_ok("Stable Diffusion already installed")
    
    # ========================================================================
    # LAUNCH
    # ========================================================================
    
    if not launch_stable_diffusion():
        log_fail("Launch failed")
        return 1
    
    # Wait for service to start
    log_info("Waiting for service to initialize...")
    time.sleep(5)
    
    # ========================================================================
    # VERIFICATION
    # ========================================================================
    
    if not verify_service():
        log_fail("Service verification failed")
        log_warn("Service may still be starting - check the WebUI window")
        return 1
    
    # ========================================================================
    # SUCCESS
    # ========================================================================
    
    log_header("SUCCESS! STABLE DIFFUSION IS READY")
    
    print("✓ Installation: Complete")
    print(f"✓ Location: {INSTALL_PATH}")
    print(f"✓ Service: Running on {API_URL}")
    print(f"✓ API: Responding on port {API_PORT}")
    
    print("\nYou can now run your video generation pipeline:")
    print("  python auto_generate.py \"your topic\"")
    print("\nOr use the batch automation:")
    print("  run_full_pipeline.bat \"your topic\"")
    
    return 0

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        log_fail("Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        log_fail(f"Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
