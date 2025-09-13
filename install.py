#!/usr/bin/env python3
"""
Installation script for xReminder application
"""
import subprocess
import sys
import os

def install_dependencies():
    """Install optional dependencies"""
    print("Installing xReminder dependencies...")
    
    dependencies = [
        "pyttsx3>=2.90",
        "mysql-connector-python>=8.0.0", 
        "python-dateutil>=2.8.0"
    ]
    
    for dep in dependencies:
        try:
            print(f"Installing {dep}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", dep])
            print(f"✓ {dep} installed successfully")
        except subprocess.CalledProcessError as e:
            print(f"✗ Failed to install {dep}: {e}")
            print(f"  You can install it manually with: pip install {dep}")
    
    print("\nInstallation complete!")
    print("Note: Some dependencies are optional and the application will work without them:")
    print("- pyttsx3: Required for text-to-speech functionality")
    print("- mysql-connector-python: Required for MariaDB database support")
    print("- python-dateutil: Provides enhanced date parsing features")

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 7):
        print("Error: Python 3.7 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    return True

def main():
    """Main installation function"""
    print("xReminder Installation Script")
    print("=" * 40)
    
    if not check_python_version():
        sys.exit(1)
    
    print(f"Python version: {sys.version}")
    print("Installing dependencies...")
    
    install_dependencies()
    
    print("\n" + "=" * 40)
    print("Installation complete!")
    print("\nTo run xReminder:")
    print("  python3 main.py")
    print("\nTo run tests:")
    print("  python3 test_reminder.py")

if __name__ == "__main__":
    main()
