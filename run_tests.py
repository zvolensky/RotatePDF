#!/usr/bin/env python3
"""
Test runner script for RotatePDF project.
Install test dependencies and run all tests.
"""

import subprocess
import sys
import os

def install_test_dependencies():
    """Install test dependencies."""
    print("Installing test dependencies...")
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements-test.txt"
        ])
        print("✓ Test dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install test dependencies: {e}")
        return False
    return True

def run_tests():
    """Run the test suite."""
    print("Running tests...")
    try:
        result = subprocess.run([
            sys.executable, "-m", "pytest",
            "--verbose",
            "--tb=short",
            "--cov=rotatepdf_module",
            "--cov-report=term-missing"
        ], capture_output=True, text=True)

        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)

        return result.returncode == 0
    except subprocess.CalledProcessError as e:
        print(f"✗ Tests failed: {e}")
        return False

def main():
    """Main test runner function."""
    print("RotatePDF Test Runner")
    print("=" * 40)

    # Check if we're in the right directory
    if not os.path.exists("requirements-test.txt"):
        print("✗ Please run this script from the RotatePDF project root directory")
        sys.exit(1)

    # Install dependencies
    if not install_test_dependencies():
        sys.exit(1)

    # Run tests
    print()
    if run_tests():
        print("✓ All tests passed!")
        sys.exit(0)
    else:
        print("✗ Some tests failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()</content>
<parameter name="filePath">c:\Users\Thoma\Documents\Python Scripts\RotatePDF\run_tests.py