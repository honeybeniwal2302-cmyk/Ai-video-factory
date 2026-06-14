#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ORCHESTRATION VERIFICATION SCRIPT
Verifies both services are responding before attempting video generation
Run this BEFORE running auto_generate.py
"""

import requests
import socket
import sys
import time
from pathlib import Path

# ============================================================================
# CONFIGURATION
# ============================================================================

OLLAMA_URL = "http://localhost:11434"
SD_URL = "http://localhost:7860"
OLLAMA_PORT = 11434
SD_PORT = 7860
TIMEOUT = 10
MAX_RETRIES = 5

# ============================================================================
# LOGGING
# ============================================================================

def log_header(title):
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80 + "\n")

def log_ok(msg):
    print(f"[OK] {msg}")

def log_warn(msg):
    print(f"[WARN] {msg}")

def log_fail(msg):
    print(f"[FAIL] {msg}")

def log_info(msg):
    print(f"[INFO] {msg}")

def log_wait(msg, remaining=0):
    if remaining > 0:
        print(f"[WAIT] {msg} ({remaining}s remaining)")
    else:
        print(f"[WAIT] {msg}")

# ============================================================================
# PORT CHECKING
# ============================================================================

def check_port(host, port, timeout=5):
    """Check if port is open."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((host, port))
        sock.close()
        return result == 0
    except:
        return False

def wait_for_port(host, port, max_wait=300, retry_interval=3):
    """Wait for port to become available."""
    log_info(f"Waiting for {host}:{port}")
    
    start_time = time.time()
    attempt = 0
    
    while True:
        elapsed = time.time() - start_time
        attempt += 1
        
        if check_port(host, port):
            log_ok(f"Port {port} is responsive! (Attempt {attempt}, {elapsed:.1f}s elapsed)")
            return True
        
        if elapsed > max_wait:
            log_fail(f"Port {port} not responsive after {elapsed:.1f}s")
            return False
        
        remaining = max_wait - elapsed
        log_wait(f"Port {port} checking", int(remaining))
        time.sleep(retry_interval)

# ============================================================================
# SERVICE VERIFICATION
# ============================================================================

def verify_ollama():
    """Verify Ollama is running and responding."""
    log_header("VERIFYING OLLAMA (Port 11434)")
    
    # Check port
    if not check_port("localhost", OLLAMA_PORT):
        log_warn("Port 11434 not responding, waiting...")
        if not wait_for_port("localhost", OLLAMA_PORT, max_wait=60):
            log_fail("Ollama port 11434 not responding")
            return False
    
    log_ok("Port 11434 is open")
    
    # Test API
    try:
        print("\nTesting API endpoints...")
        response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=TIMEOUT)
        
        if response.status_code == 200:
            log_ok("✓ /api/tags endpoint responding")
            data = response.json()
            models = data.get("models", [])
            if models:
                log_ok(f"✓ Models available: {len(models)} loaded")
                for model in models[:3]:
                    model_name = model.get("name", "unknown")
                    log_info(f"  - {model_name}")
            return True
        else:
            log_fail(f"Endpoint returned status {response.status_code}")
            return False
    
    except requests.exceptions.Timeout:
        log_fail("Ollama API timeout (still loading)")
        return False
    except Exception as e:
        log_fail(f"Ollama verification failed: {str(e)}")
        return False

def verify_stable_diffusion():
    """Verify Stable Diffusion is running and responding."""
    log_header("VERIFYING STABLE DIFFUSION (Port 7860)")
    
    # Check port
    if not check_port("localhost", SD_PORT):
        log_warn("Port 7860 not responding, waiting...")
        if not wait_for_port("localhost", SD_PORT, max_wait=120):
            log_fail("Stable Diffusion port 7860 not responding")
            return False
    
    log_ok("Port 7860 is open")
    
    # Test API
    try:
        print("\nTesting API endpoints...")
        
        # Test sd-models
        response = requests.get(f"{SD_URL}/api/sd-models", timeout=TIMEOUT)
        
        if response.status_code == 200:
            log_ok("✓ /api/sd-models endpoint responding")
            data = response.json()
            log_info(f"  Models available: {len(data)} loaded")
            return True
        else:
            log_fail(f"Endpoint returned status {response.status_code}")
            log_warn("Service may still be loading models...")
            return False
    
    except requests.exceptions.Timeout:
        log_fail("Stable Diffusion API timeout (models still loading)")
        log_info("This is normal on first startup - wait 1-2 more minutes")
        return False
    except Exception as e:
        log_fail(f"Stable Diffusion verification failed: {str(e)}")
        return False

# ============================================================================
# MAIN ORCHESTRATION CHECK
# ============================================================================

def main():
    log_header("ORCHESTRATION VERIFICATION")
    
    print("This script verifies both services are running and responding")
    print("Before attempting video generation pipeline\n")
    
    # Verify Ollama
    ollama_ok = verify_ollama()
    
    # Verify Stable Diffusion
    sd_ok = verify_stable_diffusion()
    
    # ========================================================================
    # Summary
    # ========================================================================
    
    log_header("VERIFICATION SUMMARY")
    
    status_ollama = "[OK]" if ollama_ok else "[FAIL]"
    status_sd = "[OK]" if sd_ok else "[FAIL]"
    
    print(f"{status_ollama} Ollama (port 11434)")
    print(f"{status_sd} Stable Diffusion (port 7860)")
    
    if ollama_ok and sd_ok:
        log_header("SUCCESS - ORCHESTRATION READY")
        
        print("✓ Both services responding")
        print("✓ API endpoints accessible")
        print("✓ Video generation can proceed")
        
        print("\nNext step:")
        print("  python auto_generate.py \"your topic\"")
        
        return 0
    else:
        log_header("VERIFICATION FAILED")
        
        if not ollama_ok:
            log_warn("Ollama not responding")
            print("  → Ensure: ollama serve is running")
            print("  → Check: http://localhost:11434/api/tags in browser")
        
        if not sd_ok:
            log_warn("Stable Diffusion not responding")
            print("  → Ensure: webui-user.bat is running")
            print("  → Check: http://localhost:7860 in browser")
            print("  → Wait: Models may still be loading (1-3 minutes)")
        
        print("\nRetry after fixing services:")
        print("  python verify_orchestration.py")
        
        return 1

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        log_fail("Verification interrupted")
        sys.exit(1)
    except Exception as e:
        log_fail(f"Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
