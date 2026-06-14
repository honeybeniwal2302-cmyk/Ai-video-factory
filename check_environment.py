#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ENVIRONMENT SETUP VERIFICATION SCRIPT
Checks and reports Python environment status
Run this FIRST to diagnose current state
"""

import sys
import subprocess
import os
from pathlib import Path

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

log_header("ENVIRONMENT DIAGNOSTIC")

# ============================================================================
# Python Version
# ============================================================================

log_info(f"Python version: {sys.version}")
log_info(f"Python executable: {sys.executable}")
log_info(f"Python prefix: {sys.prefix}")

if sys.version_info < (3, 8):
    log_fail("Python 3.8+ required")
    sys.exit(1)
else:
    log_ok(f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro} is supported")

# ============================================================================
# Virtual Environment Detection
# ============================================================================

log_header("VIRTUAL ENVIRONMENT CHECK")

venv_active = sys.prefix != sys.base_prefix
if venv_active:
    log_ok("Virtual environment is ACTIVE")
    log_info(f"venv location: {sys.prefix}")
else:
    log_warn("NO virtual environment detected")
    log_warn("Recommended: Activate venv before installing packages")

# ============================================================================
# Package Detection
# ============================================================================

log_header("CHECKING INSTALLED PACKAGES")

packages_to_check = {
    'requests': 'HTTP requests library',
    'torch': 'PyTorch (deep learning)',
    'torchvision': 'PyTorch vision utilities',
    'numpy': 'Numerical computing',
    'PIL': 'Image processing (Pillow)',
    'edge_tts': 'Text-to-speech',
    'moviepy': 'Video editing',
    'psutil': 'System utilities'
}

installed_packages = {}

for package, description in packages_to_check.items():
    try:
        mod = __import__(package)
        version = getattr(mod, '__version__', 'unknown')
        installed_packages[package] = version
        log_ok(f"{package:15} {version:15} - {description}")
    except ImportError:
        log_warn(f"{package:15} NOT INSTALLED - {description}")

# ============================================================================
# PyTorch CUDA Check
# ============================================================================

if 'torch' in installed_packages:
    log_header("PYTORCH CUDA CONFIGURATION")
    
    try:
        import torch
        log_ok(f"PyTorch version: {torch.__version__}")
        log_ok(f"CUDA available: {torch.cuda.is_available()}")
        log_ok(f"CUDA version: {torch.version.cuda if torch.version.cuda else 'CPU only'}")
        log_ok(f"Device: {torch.device('cuda' if torch.cuda.is_available() else 'cpu')}")
    except Exception as e:
        log_fail(f"PyTorch check failed: {e}")
else:
    log_warn("PyTorch not installed - will install with torch and torchvision")

# ============================================================================
# pip Information
# ============================================================================

log_header("PIP CONFIGURATION")

try:
    result = subprocess.run([sys.executable, "-m", "pip", "--version"], 
                          capture_output=True, text=True)
    log_ok(result.stdout.strip())
except Exception as e:
    log_fail(f"pip check failed: {e}")

# ============================================================================
# Project Directory
# ============================================================================

log_header("PROJECT DIRECTORY")

project_dir = Path.cwd()
log_ok(f"Current directory: {project_dir}")

if (project_dir / "config.json").exists():
    log_ok("config.json found")
else:
    log_warn("config.json not found")

if (project_dir / "auto_generate.py").exists():
    log_ok("auto_generate.py found")
else:
    log_warn("auto_generate.py not found")

if (project_dir / "requirements.txt").exists():
    log_ok("requirements.txt found")
else:
    log_warn("requirements.txt not found")

# ============================================================================
# Summary and Recommendations
# ============================================================================

log_header("SUMMARY & NEXT STEPS")

missing_packages = [p for p in packages_to_check.keys() if p not in installed_packages]

if missing_packages:
    log_warn(f"Missing packages: {', '.join(missing_packages)}")
    print("\nRun the environment setup script:")
    print("  python setup_environment.py")
else:
    log_ok("All required packages installed")

print("\nAfter environment is set up:")
print("  1. Ensure Stable Diffusion is installed")
print("  2. Launch webui-user.bat")
print("  3. Verify port 7860 responding")
print("  4. Run: python auto_generate.py \"your topic\"")

log_header("DIAGNOSTIC COMPLETE")
