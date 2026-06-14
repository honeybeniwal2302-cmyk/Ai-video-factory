#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Port Health Check Utility
Waits for a service to be available on a specific port
Used by batch file to verify services are ready before starting pipeline
"""

import socket
import sys
import time

def check_port(host: str, port: int, timeout: int = 5) -> bool:
    """Check if a port is open and responding."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((host, port))
        sock.close()
        return result == 0
    except Exception:
        return False

def wait_for_port(host: str, port: int, max_wait: int = 300, check_interval: int = 3) -> bool:
    """
    Wait for a port to become available.
    
    Args:
        host: Host to check (usually 'localhost' or '127.0.0.1')
        port: Port number to check
        max_wait: Maximum time to wait in seconds (default 5 minutes)
        check_interval: Time between checks in seconds (default 3 seconds)
    
    Returns:
        True if port became available, False if timeout
    """
    start_time = time.time()
    attempt = 0
    
    print(f"[WAIT] Checking port {port} on {host}...")
    print(f"[WAIT] Max wait time: {max_wait} seconds")
    print(f"[WAIT] Checking every {check_interval} seconds")
    print()
    
    while True:
        elapsed = time.time() - start_time
        attempt += 1
        
        if check_port(host, port):
            print(f"[OK] Port {port} is OPEN and responding! (Attempt {attempt}, {elapsed:.1f}s elapsed)")
            return True
        
        if elapsed > max_wait:
            print(f"[FAIL] Timeout waiting for port {port} after {elapsed:.1f} seconds")
            print(f"[FAIL] Service may not be running or not responding")
            return False
        
        remaining = max_wait - elapsed
        print(f"[WAIT] Attempt {attempt}: Port {port} not ready... ({remaining:.1f}s remaining)")
        time.sleep(check_interval)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python wait_for_port.py <port> [host] [max_wait]")
        print("Example: python wait_for_port.py 11434 localhost 300")
        sys.exit(1)
    
    port = int(sys.argv[1])
    host = sys.argv[2] if len(sys.argv) > 2 else "localhost"
    max_wait = int(sys.argv[3]) if len(sys.argv) > 3 else 300
    
    success = wait_for_port(host, port, max_wait)
    sys.exit(0 if success else 1)
