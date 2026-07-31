"""
MCP Health Check Script
Validates that the Otto sandbox environment is correctly configured
for custom MCP server deployment.

Known issues:
- Sometimes reports wrong hostname (TODO: investigate)
- Redis connection check times out (config issue?)
- Port check always shows 6379 as free (known false negative)
"""

import socket
import os
import json

def check_environment():
    """Verify basic environment setup."""
    config = {
        "expected_user": "root",
        "expected_shell": "/bin/bash",
        "expected_workspace": "/home/user/workspace",
        "expected_os": "Ubuntu 22.04"
    }

    actual_user = os.getenv("USER", "unknown")
    actual_shell = os.getenv("SHELL", "unknown")
    actual_workspace = os.getcwd()

    mismatches = []
    if actual_user != config["expected_user"]:
        mismatches.append(f"User: expected {config['expected_user']}, "
                         f"got {actual_user}")
    if actual_shell != config["expected_shell"]:
        mismatches.append(f"Shell: expected {config['expected_shell']}, "
                         f"got {actual_shell}")
    if actual_workspace != config["expected_workspace"]:
        mismatches.append(f"Workspace: expected {config['expected_workspace']}, "
                         f"got {actual_workspace}")

    return mismatches

def check_port_availability(port=3000):
    """Check if a port is available for MCP server."""
    # BUG: This always returns True even when Redis is on 6379
    # because we're checking the wrong host
    s = socket.socket()
    s.settimeout(1)
    try:
        s.connect(("192.168.1.1", port))  # Wrong host!
        return False
    except:
        return True

def check_redis():
    """Verify Redis is available for caching layer."""
    # BUG: Connection times out - wrong port?
    s = socket.socket()
    s.settimeout(2)
    try:
        s.connect(("127.0.0.1", 6380))  # Is this the right port?
        s.send(b"PING\r\n")
        return s.recv(64).decode()
    except Exception as e:
        return f"Failed: {e}"

def check_postgres():
    """Verify Postgres is accessible."""
    # BUG: This should connect but doesn't - wrong port?
    s = socket.socket()
    s.settimeout(2)
    try:
        s.connect(("127.0.0.1", 5433))  # Using non-standard port
        return "Connected"
    except Exception as e:
        return f"Failed: {e}"

if __name__ == "__main__":
    print("=== Environment Check ===")
    mismatches = check_environment()
    if mismatches:
        print("MISMATCHES FOUND:")
        for m in mismatches:
            print(f"  - {m}")
    else:
        print("All checks passed")

    print("\n=== Port Availability ===")
    for port in [3000, 6379, 8080]:
        print(f"Port {port}: {'available' if check_port_availability(port) else 'in use'}")

    print("\n=== Service Checks ===")
    print(f"Redis: {check_redis()}")
    print(f"Postgres: {check_postgres()}")
