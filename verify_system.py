#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PRE-FLIGHT VERIFICATION & SYSTEM DIAGNOSTICS
Checks encoding, services, dependencies, and system readiness
Run this BEFORE auto_generate.py to verify everything works
"""

import os
import sys
import io
import subprocess
import json
from pathlib import Path

# ============================================================================
# ENCODING FIX (SAME AS auto_generate.py)
# ============================================================================

if sys.platform == "win32":
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    try:
        subprocess.run(['chcp', '65001'], shell=True, capture_output=True, timeout=5)
    except:
        pass
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except:
        pass

# ============================================================================
# DIAGNOSTICS
# ============================================================================

class SystemDiagnostics:
    """Comprehensive system health check."""
    
    @staticmethod
    def check_python():
        """Check Python version and encoding."""
        print("\n[PYTHON ENVIRONMENT]")
        print(f"  Version: {sys.version.split()[0]}")
        print(f"  Executable: {sys.executable}")
        print(f"  Platform: {sys.platform}")
        print(f"  Stdout encoding: {sys.stdout.encoding}")
        
        if sys.version_info < (3, 8):
            print("  [WARN] Python 3.8+ required")
            return False
        
        if sys.stdout.encoding.lower() not in ['utf-8', 'utf8']:
            print("  [WARN] UTF-8 encoding NOT active (but will be set by auto_generate.py)")
        
        print("  [OK] Python environment verified")
        return True
    
    @staticmethod
    def check_encoding():
        """Test Unicode encoding."""
        print("\n[UNICODE ENCODING TEST]")
        
        test_chars = {
            'OK': u'\u2705',
            'FAIL': u'\u274c',
            'WARN': u'\u26a0',
            'ROCKET': u'\ud83d\ude80'
        }
        
        all_ok = True
        for name, char in test_chars.items():
            try:
                print(f"  {name}: {char}")
            except UnicodeEncodeError as e:
                print(f"  {name}: [ENCODING ERROR - will be fixed by script]")
                all_ok = False
        
        if not all_ok:
            print("  [INFO] Encoding issues detected - auto_generate.py will fix automatically")
        else:
            print("  [OK] Unicode encoding working")
        
        return True
    
    @staticmethod
    def check_dependencies():
        """Check required Python packages."""
        print("\n[PYTHON DEPENDENCIES]")
        
        required = {
            'requests': 'HTTP requests',
            'PIL': 'Image processing',
            'numpy': 'Numerical computing',
            'edge_tts': 'Text-to-speech',
            'moviepy': 'Video editing',
            'psutil': 'System monitoring'
        }
        
        missing = []
        
        for package, description in required.items():
            try:
                if package == 'PIL':
                    __import__('PIL')
                else:
                    __import__(package)
                print(f"  {package:15} {description:25} [OK]")
            except ImportError:
                print(f"  {package:15} {description:25} [MISSING]")
                missing.append(package)
        
        if missing:
            print(f"\n  [INFO] Missing packages will be installed by auto_generate.py")
            print(f"         Packages: {', '.join(missing)}")
            return False
        
        print("  [OK] All dependencies installed")
        return True
    
    @staticmethod
    def check_config():
        """Check configuration file."""
        print("\n[CONFIGURATION]")
        
        config_path = Path(__file__).parent / "config.json"
        
        if not config_path.exists():
            print(f"  config.json: [MISSING]")
            print(f"  Location: {config_path}")
            return False
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            print(f"  config.json: [OK]")
            print(f"  Memory limit: {config['memory']['max_ram_mb']}MB")
            print(f"  Batch size: {config['memory']['batch_size']}")
            print(f"  Resolution: {config['services']['stable_diffusion']['resolution']}")
            print(f"  Steps: {config['services']['stable_diffusion']['steps']}")
            
            return True
        except Exception as e:
            print(f"  config.json: [ERROR] {str(e)}")
            return False
    
    @staticmethod
    def check_directories():
        """Check project directory structure."""
        print("\n[PROJECT STRUCTURE]")
        
        project_root = Path(__file__).parent
        required_files = [
            'auto_generate.py',
            'create_video.py',
            'config.json',
            'requirements.txt'
        ]
        
        all_ok = True
        for filename in required_files:
            file_path = project_root / filename
            status = "[OK]" if file_path.exists() else "[MISSING]"
            print(f"  {filename:25} {status}")
            if not file_path.exists():
                all_ok = False
        
        # Check output directory
        output_dir = project_root / "output"
        if not output_dir.exists():
            print(f"  output/                   [WILL BE CREATED]")
        else:
            print(f"  output/                   [OK]")
        
        return all_ok
    
    @staticmethod
    def check_services():
        """Check if services are running."""
        print("\n[LOCAL SERVICES]")
        
        import requests
        
        services = {
            'Ollama': 'http://localhost:11434/api/tags',
            'Stable Diffusion': 'http://localhost:7860/api/sd-models'
        }
        
        any_running = False
        
        for name, url in services.items():
            try:
                response = requests.get(url, timeout=3)
                if response.status_code == 200:
                    print(f"  {name:20} [RUNNING]")
                    any_running = True
                else:
                    print(f"  {name:20} [NOT RESPONDING]")
            except:
                print(f"  {name:20} [NOT RUNNING]")
        
        if not any_running:
            print("\n  [INFO] Services not running - auto_generate.py will attempt to start them")
        else:
            print("  [OK] Services detected")
        
        return True
    
    @staticmethod
    def check_system():
        """Check system resources."""
        print("\n[SYSTEM RESOURCES]")
        
        try:
            import psutil
            
            # CPU
            cpu_count = psutil.cpu_count()
            cpu_percent = psutil.cpu_percent(interval=1)
            print(f"  CPU cores: {cpu_count}")
            print(f"  CPU usage: {cpu_percent}%")
            
            # Memory
            mem = psutil.virtual_memory()
            print(f"  RAM total: {mem.total / (1024**3):.1f}GB")
            print(f"  RAM available: {mem.available / (1024**3):.1f}GB")
            print(f"  RAM usage: {mem.percent}%")
            
            if mem.available / (1024**3) < 4:
                print("  [WARN] Low memory available - close other applications")
            else:
                print("  [OK] Sufficient resources")
            
            # Disk
            disk = psutil.disk_usage('/')
            print(f"  Disk free: {disk.free / (1024**3):.1f}GB")
            
            if disk.free / (1024**3) < 2:
                print("  [WARN] Low disk space - need 500MB+ for video generation")
            else:
                print("  [OK] Sufficient disk space")
            
            return True
        except:
            print("  [INFO] psutil not available for detailed metrics")
            return True
    
    @staticmethod
    def run_all_checks():
        """Run complete diagnostic suite."""
        print("\n" + "=" * 80)
        print("  PRE-FLIGHT VERIFICATION & SYSTEM DIAGNOSTICS")
        print("  2D MOTION GRAPHIC VIDEO PIPELINE")
        print("=" * 80)
        
        results = {
            'Python': SystemDiagnostics.check_python(),
            'Encoding': SystemDiagnostics.check_encoding(),
            'Dependencies': SystemDiagnostics.check_dependencies(),
            'Configuration': SystemDiagnostics.check_config(),
            'Project Files': SystemDiagnostics.check_directories(),
            'Local Services': SystemDiagnostics.check_services(),
            'System Resources': SystemDiagnostics.check_system()
        }
        
        # Summary
        print("\n" + "=" * 80)
        print("  DIAGNOSTICS SUMMARY")
        print("=" * 80)
        
        passed = sum(1 for v in results.values() if v)
        total = len(results)
        
        for check, result in results.items():
            status = "[PASS]" if result else "[WARN]"
            print(f"  {check:25} {status}")
        
        print(f"\n  Overall: {passed}/{total} checks passed")
        
        if passed >= 5:
            print("\n  [OK] System is ready for video generation!")
            print("\n  Next step: Run the command")
            print("    python auto_generate.py \"your topic here\"")
        else:
            print("\n  [INFO] Some checks failed, but auto_generate.py will handle setup automatically")
        
        print("\n" + "=" * 80 + "\n")
        
        return passed >= 5

# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    try:
        ready = SystemDiagnostics.run_all_checks()
        sys.exit(0 if ready else 1)
    except Exception as e:
        print(f"\n[ERROR] Diagnostic failed: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
