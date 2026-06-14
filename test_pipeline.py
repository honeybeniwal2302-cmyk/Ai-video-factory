#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quick-start test script for AI Video Factory
Tests the pipeline with mock provider (no API keys needed)
"""

import sys
import os
from pathlib import Path

# Add project to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

def test_pipeline():
    """Test the complete pipeline with mock provider."""
    
    print("\n" + "=" * 70)
    print("AI VIDEO FACTORY - QUICK-START TEST")
    print("=" * 70)
    print("\nThis test will generate a sample video using MOCK provider")
    print("(No API keys required)\n")
    
    # Set mock provider
    os.environ['VIDEO_PROVIDER'] = 'mock'
    
    # Import after setting environment
    import asyncio
    from core.pipeline import orchestrate_pipeline
    
    # Test with a simple topic
    topic = "mysterious shadow in the woods"
    
    print(f"Topic: {topic}")
    print("\nStarting pipeline...\n")
    
    try:
        # Run async pipeline
        asyncio.run(orchestrate_pipeline(topic))
        
        print("\n" + "=" * 70)
        print("TEST COMPLETED SUCCESSFULLY!")
        print("=" * 70)
        print("\nNext steps:")
        print("1. Check output folder for final video: output/*_final.mp4")
        print("2. Play video to verify visuals and audio sync")
        print("3. Update API keys in environment variables")
        print("4. Try real providers: runway or replicate")
        print("\nDocumentation: API_INTEGRATION_GUIDE.md")
        print("=" * 70 + "\n")
        
        return True
        
    except Exception as e:
        print("\n" + "=" * 70)
        print("TEST FAILED")
        print("=" * 70)
        print(f"\nError: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Check that Ollama is running (for script generation)")
        print("   docker-compose up -d")
        print("2. Ensure all dependencies are installed")
        print("   pip install -r requirements.txt")
        print("3. Check internet connection (for TTS)")
        print("\n" + "=" * 70 + "\n")
        
        import traceback
        traceback.print_exc()
        return False

def test_components():
    """Test individual components."""
    
    print("\n" + "=" * 70)
    print("COMPONENT TESTS")
    print("=" * 70)
    
    tests_passed = 0
    tests_failed = 0
    
    # Test 1: MoviePy
    print("\n[TEST 1] MoviePy Installation")
    try:
        from moviepy import VideoFileClip
        print("  [PASS] MoviePy is installed")
        tests_passed += 1
    except ImportError:
        print("  [FAIL] MoviePy not installed: pip install moviepy")
        tests_failed += 1
    
    # Test 2: Edge TTS
    print("\n[TEST 2] Edge-TTS Installation")
    try:
        import edge_tts
        print("  [PASS] Edge-TTS is installed")
        tests_passed += 1
    except ImportError:
        print("  [FAIL] Edge-TTS not installed: pip install edge-tts")
        tests_failed += 1
    
    # Test 3: Ollama connectivity
    print("\n[TEST 3] Ollama API Connectivity")
    try:
        import requests
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            print("  [PASS] Ollama is running")
            tests_passed += 1
        else:
            print("  [FAIL] Ollama returned error: docker-compose up -d")
            tests_failed += 1
    except Exception as e:
        print(f"  [FAIL] Ollama not reachable: {str(e)}")
        print("         Run: docker-compose up -d")
        tests_failed += 1
    
    # Test 4: FFmpeg
    print("\n[TEST 4] FFmpeg Installation")
    try:
        import subprocess
        result = subprocess.run(['ffmpeg', '-version'], 
                              capture_output=True, 
                              timeout=5)
        if result.returncode == 0:
            print("  [PASS] FFmpeg is installed")
            tests_passed += 1
        else:
            print("  [FAIL] FFmpeg not working properly")
            tests_failed += 1
    except FileNotFoundError:
        print("  [FAIL] FFmpeg not found in PATH")
        print("         Install from: https://ffmpeg.org/download.html")
        tests_failed += 1
    except Exception as e:
        print(f"  [FAIL] FFmpeg test error: {str(e)}")
        tests_failed += 1
    
    # Test 5: Project structure
    print("\n[TEST 5] Project Structure")
    required_files = [
        "create_video.py",
        "worker.py",
        "video_assembly.py",
        "requirements.txt",
        "API_INTEGRATION_GUIDE.md"
    ]
    
    all_exist = True
    for filename in required_files:
        filepath = PROJECT_ROOT / filename
        if filepath.exists():
            print(f"  [OK] {filename}")
        else:
            print(f"  [MISSING] {filename}")
            all_exist = False
    
    if all_exist:
        print("  [PASS] All required files present")
        tests_passed += 1
    else:
        print("  [FAIL] Some files missing")
        tests_failed += 1
    
    # Summary
    print("\n" + "-" * 70)
    print(f"Tests Passed: {tests_passed}/5")
    print(f"Tests Failed: {tests_failed}/5")
    
    if tests_failed == 0:
        print("\n[OK] All components ready! Run full pipeline test next.")
    else:
        print(f"\n[WARN] Fix {tests_failed} component(s) before running pipeline.")
    
    print("=" * 70 + "\n")
    
    return tests_failed == 0

def main():
    """Main entry point."""
    
    if len(sys.argv) > 1 and sys.argv[1] == "components":
        # Run component tests only
        success = test_components()
        sys.exit(0 if success else 1)
    else:
        # Run full pipeline test (after components pass)
        print("\nRunning component checks first...\n")
        if not test_components():
            print("\nFix issues above before running full test.\n")
            sys.exit(1)
        
        # Run full test
        success = test_pipeline()
        sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
