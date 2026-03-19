#!/usr/bin/env python3
"""
Pre-flight checks before YouTube Weekly Report installation.
Verifies system meets all requirements.
"""

import sys
import subprocess
import os
import shutil
from pathlib import Path

class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    END = '\033[0m'

def check(label, passed, message=""):
    """Print check result with color."""
    if passed:
        print(f"{Colors.GREEN}✅ {label}{Colors.END}")
        if message:
            print(f"   {message}")
    else:
        print(f"{Colors.RED}❌ {label}{Colors.END}")
        if message:
            print(f"   {message}")
    return passed

def warning(label, message=""):
    """Print warning."""
    print(f"{Colors.YELLOW}⚠️  {label}{Colors.END}")
    if message:
        print(f"   {message}")

def info(message):
    """Print info."""
    print(f"{Colors.BLUE}ℹ️  {message}{Colors.END}")

def main():
    print("\n" + "="*60)
    print("YouTube Weekly Report - Pre-flight Checks")
    print("="*60 + "\n")
    
    all_passed = True
    warnings_count = 0
    
    # Check 1: Python version
    info("Checking Python version...")
    py_version = sys.version_info
    py_ok = py_version >= (3, 8)
    all_passed &= check(
        "Python 3.8+",
        py_ok,
        f"Found: Python {py_version.major}.{py_version.minor}.{py_version.micro}"
    )
    if not py_ok:
        print(f"   {Colors.RED}Install Python 3.8 or newer: https://python.org{Colors.END}\n")
    
    # Check 2: pip3
    info("Checking pip3...")
    pip_exists = shutil.which('pip3') is not None
    all_passed &= check(
        "pip3 installed",
        pip_exists,
        f"Found: {shutil.which('pip3')}" if pip_exists else "pip3 not found in PATH"
    )
    if not pip_exists:
        print(f"   {Colors.RED}Install pip3: python3 -m ensurepip --upgrade{Colors.END}\n")
    
    # Check 3: OpenClaw Gateway
    info("Checking OpenClaw Gateway...")
    try:
        result = subprocess.run(
            ['openclaw', 'status'],
            capture_output=True,
            text=True,
            timeout=5
        )
        gateway_running = result.returncode == 0
        all_passed &= check(
            "OpenClaw Gateway running",
            gateway_running,
            "Gateway is active" if gateway_running else "Gateway not responding"
        )
        if not gateway_running:
            print(f"   {Colors.RED}Start Gateway: openclaw gateway start{Colors.END}\n")
    except (FileNotFoundError, subprocess.TimeoutExpired):
        all_passed &= check("OpenClaw Gateway running", False, "openclaw command not found")
        print(f"   {Colors.RED}Install OpenClaw: https://docs.openclaw.ai{Colors.END}\n")
    
    # Check 4: Disk space
    info("Checking disk space...")
    workspace = Path('/data/.openclaw/workspace')
    if workspace.exists():
        stat = os.statvfs(workspace)
        free_mb = (stat.f_bavail * stat.f_frsize) / (1024**2)
        disk_ok = free_mb >= 500
        check(
            "Disk space ≥500MB",
            disk_ok,
            f"Available: {int(free_mb)}MB"
        )
        if not disk_ok:
            warning("Low disk space", "Skill may fail during data storage")
            warnings_count += 1
    else:
        warning("OpenClaw workspace not found", f"Expected: {workspace}")
        warnings_count += 1
    
    # Check 5: Memory
    info("Checking available memory...")
    try:
        with open('/proc/meminfo') as f:
            meminfo = f.read()
            for line in meminfo.split('\n'):
                if 'MemAvailable' in line:
                    mem_kb = int(line.split()[1])
                    mem_mb = mem_kb / 1024
                    mem_ok = mem_mb >= 500
                    check(
                        "Memory ≥500MB",
                        mem_ok,
                        f"Available: {int(mem_mb)}MB"
                    )
                    if not mem_ok:
                        warning("Low memory", "OAuth flow may fail")
                        warnings_count += 1
                    break
    except Exception:
        warning("Could not check memory", "Skipping (not Linux)")
        warnings_count += 1
    
    # Check 6: Required Python packages (if pip3 exists)
    if pip_exists:
        info("Checking Python packages...")
        required = [
            'google-api-python-client',
            'google-auth',
            'google-auth-oauthlib',
            'requests'
        ]
        missing = []
        for pkg in required:
            try:
                __import__(pkg.replace('-', '_'))
            except ImportError:
                missing.append(pkg)
        
        if missing:
            warning(
                f"{len(missing)} packages missing",
                f"Will install: {', '.join(missing)}"
            )
            warnings_count += 1
        else:
            check("Required packages", True, "All installed")
    
    # Check 7: Git (for cloning repo)
    info("Checking Git...")
    git_exists = shutil.which('git') is not None
    all_passed &= check(
        "Git installed",
        git_exists,
        f"Found: {shutil.which('git')}" if git_exists else "git not found in PATH"
    )
    if not git_exists:
        print(f"   {Colors.RED}Install Git: apt install git (Ubuntu) or brew install git (macOS){Colors.END}\n")
    
    # Check 8: Network connectivity (optional)
    info("Checking network connectivity...")
    try:
        result = subprocess.run(
            ['ping', '-c', '1', '-W', '2', 'googleapis.com'],
            capture_output=True,
            timeout=3
        )
        network_ok = result.returncode == 0
        if network_ok:
            check("Network connectivity", True, "Can reach googleapis.com")
        else:
            warning("Network connectivity", "Cannot reach googleapis.com")
            warnings_count += 1
    except Exception:
        warning("Network check skipped", "ping not available")
        warnings_count += 1
    
    # Summary
    print("\n" + "="*60)
    if all_passed and warnings_count == 0:
        print(f"{Colors.GREEN}✅ All checks passed! Ready to install.{Colors.END}")
        print("\nNext steps:")
        print("1. Clone repository:")
        print("   git clone https://github.com/mail44bit-a11y/openclaw-yt-weekly-report.git")
        print("2. Follow setup-guide.md")
        return 0
    elif all_passed:
        print(f"{Colors.YELLOW}⚠️  All critical checks passed, but {warnings_count} warning(s).{Colors.END}")
        print("You can proceed, but address warnings if possible.")
        return 0
    else:
        print(f"{Colors.RED}❌ {sum(1 for _ in range(8)) - all_passed} critical check(s) failed.{Colors.END}")
        print("\nFix the issues above before installing.")
        return 1

if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Interrupted by user.{Colors.END}")
        sys.exit(130)
