#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
COMPLETE ENVIRONMENT SETUP SCRIPT
Installs all dependencies with proper CUDA support
Run this after activating your venv
"""

import subprocess
import sys
import time

def run_command(cmd, description=""):
    """Run a shell command and report status."""
    print(f"\n{'='*80}")
    if description:
        print(f"  {description}")
    print(f"  Command: {cmd}")
    print(f"{'='*80}\n")
    
    try:
        result = subprocess.run(cmd, shell=True, timeout=600)
        if result.returncode == 0:
            print(f"\n[OK] {description or cmd} completed successfully")
            return True
        else:
            print(f"\n[FAIL] {description or cmd} failed with code {result.returncode}")
            return False
    except subprocess.TimeoutExpired:
        print(f"\n[FAIL] {description or cmd} timed out")
        return False
    except Exception as e:
        print(f"\n[FAIL] {description or cmd} error: {e}")
        return False

def main():
    print("\n" + "=" * 80)
    print("  ENVIRONMENT SETUP - COMPLETE DEPENDENCY INSTALLATION")
    print("=" * 80)
    
    print(f"\nPython: {sys.version}")
    print(f"Executable: {sys.executable}")
    
    # ========================================================================
    # STEP 1: Upgrade pip, setuptools, wheel
    # ========================================================================
    
    print("\n" + "=" * 80)
    print("  STEP 1: UPGRADE PIP & TOOLS")
    print("=" * 80)
    
    if not run_command(
        f"{sys.executable} -m pip install --upgrade pip setuptools wheel",
        "Upgrading pip, setuptools, wheel"
    ):
        print("[WARN] pip upgrade had issues, but continuing...")
    
    # ========================================================================
    # STEP 2: Install PyTorch with CUDA 12.1 support
    # ========================================================================
    
    print("\n" + "=" * 80)
    print("  STEP 2: INSTALL PYTORCH WITH CUDA 12.1")
    print("=" * 80)
    
    print("\nInstalling PyTorch and TorchVision from cu121 index...")
    print("(This targets CUDA 12.1 explicitly)")
    
    torch_cmd = (
        f"{sys.executable} -m pip install "
        "torch torchvision torchaudio "
        "--index-url https://download.pytorch.org/whl/cu121"
    )
    
    if not run_command(torch_cmd, "Installing PyTorch with CUDA 12.1"):
        print("[WARN] PyTorch installation had issues")
        print("Retrying with fallback...")
        
        fallback_cmd = (
            f"{sys.executable} -m pip install "
            "torch torchvision torchaudio --upgrade"
        )
        run_command(fallback_cmd, "PyTorch fallback installation")
    
    # ========================================================================
    # STEP 3: Install core dependencies
    # ========================================================================
    
    print("\n" + "=" * 80)
    print("  STEP 3: INSTALL CORE DEPENDENCIES")
    print("=" * 80)
    
    core_packages = [
        "requests",
        "numpy",
        "Pillow",
        "edge-tts",
        "moviepy",
        "psutil"
    ]
    
    for package in core_packages:
        print(f"\nInstalling {package}...")
        cmd = f"{sys.executable} -m pip install {package} --upgrade"
        
        if not run_command(cmd, f"Install {package}"):
            print(f"[WARN] {package} installation had issues but continuing...")
            time.sleep(2)
    
    # ========================================================================
    # STEP 4: Install from requirements.txt if present
    # ========================================================================
    
    import os
    from pathlib import Path
    
    req_file = Path.cwd() / "requirements.txt"
    
    if req_file.exists():
        print("\n" + "=" * 80)
        print("  STEP 4: INSTALL FROM REQUIREMENTS.TXT")
        print("=" * 80)
        
        run_command(
            f"{sys.executable} -m pip install -r {req_file}",
            "Installing from requirements.txt"
        )
    
    # ========================================================================
    # VERIFICATION
    # ========================================================================
    
    print("\n" + "=" * 80)
    print("  STEP 5: VERIFY INSTALLATION")
    print("=" * 80)
    
    verification_script = """
import sys
print(f"Python: {sys.version}")

try:
    import torch
    print(f"PyTorch: {torch.__version__}")
    print(f"CUDA available: {torch.cuda.is_available()}")
    print(f"CUDA version: {torch.version.cuda}")
except ImportError:
    print("PyTorch: NOT INSTALLED")

packages = ['requests', 'numpy', 'PIL', 'edge_tts', 'moviepy', 'psutil']
for pkg in packages:
    try:
        mod = __import__(pkg)
        version = getattr(mod, '__version__', 'installed')
        print(f"{pkg}: {version}")
    except ImportError:
        print(f"{pkg}: NOT INSTALLED")
"""
    
    run_command(
        f"{sys.executable} -c \"{verification_script}\"",
        "Verifying all packages"
    )
    
    # ========================================================================
    # Summary
    # ========================================================================
    
    print("\n" + "=" * 80)
    print("  SETUP COMPLETE")
    print("=" * 80)
    
    print("\n✓ Environment setup is complete!")
    print("\nNext steps:")
    print("  1. Locate webui-user.bat in stable-diffusion-webui")
    print("  2. Launch it: webui-user.bat")
    print("  3. Wait for port 7860 to respond")
    print("  4. Resume orchestration")
    print("\nTo verify environment:")
    print(f"  python check_environment.py")

if __name__ == "__main__":
    main()
