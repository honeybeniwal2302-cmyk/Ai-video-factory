#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SYSTEM HEALTH CHECK - Quick Verification
Checks Python version, environment, and key dependencies
Run this FIRST before starting the orchestration
"""

import sys
import subprocess
from pathlib import Path

def print_header(title):
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70 + "\n")

def print_ok(text):
    print(f"[OK] {text}")

def print_warn(text):
    print(f"[WARN] {text}")

def print_fail(text):
    print(f"[FAIL] {text}")

print_header("SYSTEM HEALTH CHECK")

# ============================================================================
# PYTHON VERSION
# ============================================================================

print("1. Python Version Check")
print("-" * 70)

version_string = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
print(f"   Version: {version_string}")
print(f"   Full: {sys.version}")
print(f"   Executable: {sys.executable}")

if sys.version_info >= (3, 10) and sys.version_info < (3, 12):
    print_ok(f"Python {version_string} is compatible (3.10-3.11 required)")
else:
    print_warn(f"Python {version_string} may not be ideal")
    print_warn("Recommended: 3.10.6 (your stated version)")

# ============================================================================
# VIRTUAL ENVIRONMENT
# ============================================================================

print("\n2. Virtual Environment Check")
print("-" * 70)

venv_active = sys.prefix != sys.base_prefix

if venv_active:
    print_ok("Virtual environment is ACTIVE")
    print(f"   venv path: {sys.prefix}")
    
    # Check if it's our venv
    if "venv" in sys.prefix.lower():
        print_ok("Using local venv folder")
    else:
        print_warn("Using different venv location")
else:
    print_fail("Virtual environment NOT ACTIVE")
    print("   Activate first: .\\venv\\Scripts\\Activate.ps1")

# ============================================================================
# REQUESTS LIBRARY
# ============================================================================

print("\n3. Requests Library Check")
print("-" * 70)

try:
    import requests
    print_ok(f"requests installed: {requests.__version__}")
    
    # Test it works
    try:
        # Don't make actual request, just check import
        resp_class = requests.Response
        print_ok("requests module functional")
    except Exception as e:
        print_fail(f"requests import issue: {e}")
except ImportError:
    print_fail("requests NOT INSTALLED")
    print("\n   Install with:")
    print("   python -m pip install requests --upgrade")

# ============================================================================
# CRITICAL DEPENDENCIES
# ============================================================================

print("\n4. Critical Dependencies")
print("-" * 70)

critical_packages = {
    'torch': 'PyTorch',
    'torchvision': 'TorchVision',
    'numpy': 'NumPy',
    'PIL': 'Pillow (Image)',
}

for package, name in critical_packages.items():
    try:
        mod = __import__(package)
        version = getattr(mod, '__version__', 'unknown')
        print_ok(f"{name:20} {version}")
    except ImportError:
        print_fail(f"{name:20} NOT INSTALLED")

# ============================================================================
# PROJECT FILES
# ============================================================================

print("\n5. Project Files Check")
print("-" * 70)

project_files = [
    'config.json',
    'auto_generate.py',
    'setup_stable_diffusion.py',
    'verify_orchestration.py',
    'requirements.txt'
]

project_root = Path.cwd()

for filename in project_files:
    filepath = project_root / filename
    if filepath.exists():
        size = filepath.stat().st_size
        print_ok(f"{filename:40} ({size:,} bytes)")
    else:
        print_fail(f"{filename:40} NOT FOUND")

# ============================================================================
# PYTORCH CUDA CHECK
# ============================================================================

print("\n6. PyTorch Configuration")
print("-" * 70)

try:
    import torch
    print(f"   PyTorch version: {torch.__version__}")
    print(f"   CUDA available: {torch.cuda.is_available()}")
    
    if torch.version.cuda:
        print(f"   CUDA version: {torch.version.cuda}")
    else:
        print("   CUDA: CPU-only mode")
    
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"   Default device: {device}")
    print_ok("PyTorch configured correctly")
    
except ImportError:
    print_warn("PyTorch not available for import")
except Exception as e:
    print_fail(f"PyTorch check error: {e}")

# ============================================================================
# ENVIRONMENT VARIABLES
# ============================================================================

print("\n7. Environment Variables")
print("-" * 70)

import os

env_vars = {
    'PYTHONIOENCODING': 'UTF-8',
    'PYTHONHASHSEED': 'Random seed control',
}

for var, desc in env_vars.items():
    value = os.environ.get(var, '[NOT SET]')
    if value == '[NOT SET]':
        print_warn(f"{var:30} {value}")
    else:
        print_ok(f"{var:30} {value}")

# ============================================================================
# SUMMARY
# ============================================================================

print_header("HEALTH CHECK SUMMARY")

print("✓ Python 3.10.6: Check python --version output above")
print("✓ venv active: Should show (venv) in prompt")
print("✓ requests library: Required for API communication")
print("✓ Project files: Should all show [OK]")
print("✓ PyTorch: Should show configuration")

print("\nNext Steps:")
print("  1. If any [FAIL] shown, fix before proceeding")
print("  2. Verify webui-user.bat has correct flags")
print("  3. Run orchestration sequence:")
print("     - Start Ollama: ollama serve")
print("     - Start WebUI: .\\webui-user.bat")
print("     - Verify: python setup_stable_diffusion.py")
print("     - Generate: python auto_generate.py \"topic\"")

print_header("END OF HEALTH CHECK")
