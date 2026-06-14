#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI VIDEO FACTORY - COMPLETE AUTOMATED SETUP & GENERATION
One-click setup and video generation for Windows/Mac/Linux
Handles: Ollama, Stable Diffusion, dependencies, and full pipeline
UNICODE FIX: Handles Windows cp1252 encoding issues
"""

import os
import sys
import subprocess
import time
import requests
import json
from pathlib import Path
from typing import Tuple, Optional
import io

# ============================================================================
# CRITICAL: FIX WINDOWS UNICODE ENCODING
# ============================================================================

if sys.platform == "win32":
    # Set environment variable FIRST
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    
    # Set console code page to UTF-8 (65001)
    try:
        subprocess.run(['chcp', '65001'], shell=True, capture_output=True, timeout=5)
    except:
        pass
    
    # Force UTF-8 encoding on stdout/stderr
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except:
        pass

# ============================================================================
# CONFIGURATION
# ============================================================================

PROJECT_ROOT = Path(__file__).parent
CONFIG_FILE = PROJECT_ROOT / "config.json"
LOG_FILE = PROJECT_ROOT / "setup_log.txt"

OLLAMA_URL = "http://localhost:11434"
SD_URL = "http://localhost:7860"
OLLAMA_MODEL = "llama3"

# ============================================================================
# LOGGING WITH ENCODING SAFETY
# ============================================================================

def sanitize_output(text: str) -> str:
    """Remove problematic characters for Windows console."""
    replacements = {
        u'\u2705': '[OK]',      # ✅
        u'\u274c': '[FAIL]',    # ❌
        u'\u26a0': '[WARN]',    # ⚠️
        u'\ud83c\udfac': '[VIDEO]',  # 🎬
        u'\ud83d\ude80': '[ROCKET]',  # 🚀
    }
    
    result = text
    for emoji, replacement in replacements.items():
        result = result.replace(emoji, replacement)
    
    return result

def log_message(message: str, level: str = "INFO"):
    """Log message to console and file with encoding safety."""
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    
    # Sanitize the message for Windows console
    safe_message = sanitize_output(str(message))
    log_entry = f"[{timestamp}] [{level}] {safe_message}"
    
    # Print to console with encoding error handling
    try:
        print(log_entry)
    except UnicodeEncodeError:
        # Fallback: encode and decode with error replacement
        print(log_entry.encode('ascii', errors='replace').decode('ascii'))
    except Exception:
        pass
    
    # Write to log file with UTF-8
    try:
        with open(LOG_FILE, "a", encoding='utf-8', errors='replace') as f:
            f.write(log_entry + "\n")
    except Exception:
        pass

def log_header(title: str):
    """Log section header."""
    safe_title = sanitize_output(str(title))
    print("\n" + "=" * 80)
    print(f"  {safe_title}")
    print("=" * 80 + "\n")
    log_message(f"=== {safe_title} ===")

# ============================================================================
# SYSTEM DETECTION
# ============================================================================

def detect_os() -> str:
    """Detect operating system."""
    if sys.platform == "win32":
        return "windows"
    elif sys.platform == "darwin":
        return "macos"
    else:
        return "linux"

def run_command(cmd: str, description: str = "", timeout: int = 30) -> Tuple[bool, str]:
    """Run shell command and capture output."""
    try:
        log_message(f"Running: {cmd}")
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding='utf-8',
            errors='replace'
        )
        
        if result.returncode == 0:
            log_message(f"{description or cmd} succeeded")
            return True, result.stdout
        else:
            log_message(f"{description or cmd} failed: {result.stderr}", "ERROR")
            return False, result.stderr
    
    except subprocess.TimeoutExpired:
        log_message(f"{description or cmd} timed out after {timeout}s", "ERROR")
        return False, "Timeout"
    except Exception as e:
        log_message(f"{description or cmd} error: {str(e)}", "ERROR")
        return False, str(e)

# ============================================================================
# SERVICE DETECTION
# ============================================================================

class ServiceChecker:
    """Check if services are running."""
    
    @staticmethod
    def check_ollama(attempts: int = 5) -> bool:
        """Check if Ollama is running."""
        log_message("Checking Ollama...")
        
        for attempt in range(attempts):
            try:
                response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
                if response.status_code == 200:
                    log_message("Ollama is running and responding")
                    return True
            except:
                if attempt < attempts - 1:
                    log_message(f"  Attempt {attempt + 1}/{attempts} - waiting 3 seconds...")
                    time.sleep(3)
        
        log_message("Ollama is not responding", "ERROR")
        return False
    
    @staticmethod
    def check_sd(attempts: int = 10) -> bool:
        """Check if Stable Diffusion is running."""
        log_message("Checking Stable Diffusion...")
        
        for attempt in range(attempts):
            try:
                response = requests.get(f"{SD_URL}/api/sd-models", timeout=5)
                if response.status_code == 200:
                    log_message("Stable Diffusion is running and responding")
                    return True
            except:
                if attempt < attempts - 1:
                    elapsed = (attempt + 1) * 3
                    remaining = attempts * 3 - elapsed
                    log_message(f"  Attempt {attempt + 1}/{attempts} - SD loading (waiting {remaining}s more)...")
                    time.sleep(3)
        
        log_message("Stable Diffusion is not responding", "ERROR")
        return False
    
    @staticmethod
    def check_ollama_model() -> bool:
        """Check if llama3 model is loaded."""
        log_message(f"Checking {OLLAMA_MODEL} model...")
        
        try:
            response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
            if response.status_code == 200:
                data = response.json()
                models = [m.get("name", "") for m in data.get("models", [])]
                
                if any(OLLAMA_MODEL in m for m in models):
                    log_message(f"{OLLAMA_MODEL} model is loaded")
                    return True
                else:
                    log_message(f"Model {OLLAMA_MODEL} not loaded. Available: {models}", "WARN")
                    return False
        except:
            pass
        
        return False

# ============================================================================
# SERVICE STARTUP
# ============================================================================

class ServiceStarter:
    """Start required services."""
    
    @staticmethod
    def start_ollama() -> bool:
        """Start Ollama service."""
        log_message("Starting Ollama...")
        os_type = detect_os()
        
        if os_type == "windows":
            # Check if installed
            result = run_command("where ollama", "Checking Ollama installation")
            if not result[0]:
                log_message("Ollama not installed. Download from: https://ollama.ai")
                log_message("Then run: ollama serve")
                return False
            
            # Start Ollama
            log_message("Ollama found, starting...")
            subprocess.Popen("ollama serve", shell=True)
        
        elif os_type == "macos":
            result = run_command("which ollama", "Checking Ollama installation")
            if not result[0]:
                log_message("Ollama not installed. Download from: https://ollama.ai")
                return False
            
            subprocess.Popen(["ollama", "serve"])
        
        else:  # linux
            result = run_command("which ollama", "Checking Ollama installation")
            if not result[0]:
                log_message("Ollama not installed. Install from: https://ollama.ai")
                return False
            
            subprocess.Popen(["ollama", "serve"])
        
        # Wait for startup
        log_message("Waiting 5 seconds for Ollama to start...")
        time.sleep(5)
        
        return ServiceChecker.check_ollama()
    
    @staticmethod
    def start_stable_diffusion() -> bool:
        """Start Stable Diffusion WebUI."""
        log_message("Starting Stable Diffusion WebUI...")
        os_type = detect_os()
        
        # Check if installed
        sd_dir = Path.home() / "stable-diffusion-webui"
        
        if not sd_dir.exists():
            log_message("Stable Diffusion not installed at ~/stable-diffusion-webui", "ERROR")
            log_message("Clone from: git clone https://github.com/AUTOMATIC1111/stable-diffusion-webui")
            log_message("Then run: python launch.py --listen 127.0.0.1")
            return False
        
        # Start WebUI
        log_message("SD directory found, starting WebUI...")
        
        if os_type == "windows":
            subprocess.Popen("python launch.py --listen 127.0.0.1", cwd=str(sd_dir), shell=True)
        else:
            subprocess.Popen(["python", "launch.py", "--listen", "127.0.0.1"], cwd=str(sd_dir))
        
        # Wait for startup
        log_message("Waiting 30 seconds for Stable Diffusion to load...")
        time.sleep(30)
        
        return ServiceChecker.check_sd()

# ============================================================================
# DEPENDENCIES
# ============================================================================

def install_dependencies() -> bool:
    """Install Python dependencies."""
    log_header("INSTALLING PYTHON DEPENDENCIES")
    
    log_message("Installing packages from requirements.txt...")
    
    success, output = run_command(
        f"{sys.executable} -m pip install -r requirements.txt",
        "Installing dependencies",
        timeout=120
    )
    
    if success:
        log_message("Dependencies installed successfully")
        return True
    else:
        log_message("Dependency installation failed", "ERROR")
        return False

# ============================================================================
# VIDEO GENERATION
# ============================================================================

def generate_video(topic: str) -> bool:
    """Generate video using the pipeline."""
    log_header("GENERATING VIDEO")
    
    log_message(f"Topic: {topic}")
    log_message(f"Starting video generation pipeline...")
    
    success, output = run_command(
        f"{sys.executable} create_video.py \"{topic}\"",
        "Video generation",
        timeout=600
    )
    
    if success:
        log_message("Video generation completed successfully")
        
        # Look for output file
        output_dir = PROJECT_ROOT / "output"
        if output_dir.exists():
            mp4_files = list(output_dir.glob("*_final.mp4"))
            if mp4_files:
                latest = max(mp4_files, key=lambda p: p.stat().st_mtime)
                file_size = latest.stat().st_size / (1024*1024)
                log_message(f"Final video: {latest.name} ({file_size:.1f} MB)")
                return True
    
    log_message("Video generation failed", "ERROR")
    return False

# ============================================================================
# MAIN ORCHESTRATOR
# ============================================================================

def main():
    """Main orchestration function."""
    
    print("\n" + "=" * 80)
    print("  AI VIDEO FACTORY - COMPLETE AUTOMATED SETUP & GENERATION")
    print("  One-click end-to-end pipeline for 2D motion-graphic videos")
    print("=" * 80 + "\n")
    
    log_message("Starting complete automated setup and generation")
    log_message(f"Operating System: {detect_os()}")
    log_message(f"Python: {sys.version.split()[0]}")
    log_message(f"Default encoding: {sys.stdout.encoding}")
    
    # Get topic
    if len(sys.argv) > 1:
        topic = " ".join(sys.argv[1:])
    else:
        topic = "haunted mansion mystery"
        log_message(f"No topic provided, using default: {topic}")
    
    # ========================================================================
    # PHASE 1: CHECK SERVICES
    # ========================================================================
    
    log_header("PHASE 1: SERVICE DETECTION")
    
    ollama_ok = ServiceChecker.check_ollama(attempts=3)
    sd_ok = ServiceChecker.check_sd(attempts=3)
    
    if not ollama_ok:
        log_header("PHASE 2A: STARTING OLLAMA")
        ollama_ok = ServiceStarter.start_ollama()
    
    if not sd_ok:
        log_header("PHASE 2B: STARTING STABLE DIFFUSION")
        sd_ok = ServiceStarter.start_stable_diffusion()
    
    if not ollama_ok or not sd_ok:
        log_message("SETUP FAILED: Required services could not start", "ERROR")
        log_message("\nManual startup required:")
        
        if not ollama_ok:
            log_message("  1. Open a terminal and run: ollama serve")
            log_message("     (Download Ollama first if needed: https://ollama.ai)")
        
        if not sd_ok:
            log_message("  2. Open another terminal and run:")
            log_message("     cd ~/stable-diffusion-webui")
            log_message("     python launch.py --listen 127.0.0.1")
            log_message("     (Clone if needed: git clone https://github.com/AUTOMATIC1111/stable-diffusion-webui)")
        
        log_message("\n  Then re-run this script when both are running.")
        sys.exit(1)
    
    # ========================================================================
    # PHASE 3: INSTALL DEPENDENCIES
    # ========================================================================
    
    log_header("PHASE 3: DEPENDENCY INSTALLATION")
    
    if not install_dependencies():
        log_message("SETUP FAILED: Could not install dependencies", "ERROR")
        sys.exit(1)
    
    # ========================================================================
    # PHASE 4: VERIFY SERVICES
    # ========================================================================
    
    log_header("PHASE 4: FINAL SERVICE VERIFICATION")
    
    if not ServiceChecker.check_ollama():
        log_message("Ollama verification failed", "ERROR")
        sys.exit(1)
    
    if not ServiceChecker.check_sd():
        log_message("Stable Diffusion verification failed", "ERROR")
        sys.exit(1)
    
    if not ServiceChecker.check_ollama_model():
        log_message(f"{OLLAMA_MODEL} model may need loading", "WARN")
        log_message("Continuing anyway - model will load on first use...")
    
    # ========================================================================
    # PHASE 5: GENERATE VIDEO
    # ========================================================================
    
    if not generate_video(topic):
        log_message("GENERATION FAILED", "ERROR")
        sys.exit(1)
    
    # ========================================================================
    # SUCCESS
    # ========================================================================
    
    log_header("COMPLETE SUCCESS")
    
    print("\nYour video is ready!")
    print(f"Check: ./output/ folder")
    print(f"Topic: {topic}")
    print(f"\nYou can now:")
    print("  • Play the video in any media player")
    print("  • Upload to YouTube/TikTok/Instagram")
    print("  • Edit further in video editing software")
    print("\nFor more videos, run again with a different topic:")
    print('  python auto_generate.py "your new topic here"')
    print("\n" + "=" * 80 + "\n")
    
    log_message("COMPLETE SUCCESS - Video generation pipeline finished")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log_message("Process interrupted by user", "ERROR")
        sys.exit(1)
    except UnicodeEncodeError as e:
        log_message(f"Unicode encoding error: {str(e)}", "ERROR")
        print("[ENCODING ERROR] Check setup_log.txt for details")
        sys.exit(1)
    except Exception as e:
        log_message(f"Unexpected error: {str(e)}", "ERROR")
        import traceback
        traceback.print_exc()
        sys.exit(1)
