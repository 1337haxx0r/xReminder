#!/usr/bin/env python3
"""
xReminder - Cross-Platform Reminder Application
Main entry point for the application
"""
import sys
import os
import tkinter as tk
from tkinter import messagebox

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui import ReminderGUI
from config import config

def check_dependencies():
    """Check if all required dependencies are available"""
    missing_deps = []
    
    # Check for tkinter (should be included with Python)
    try:
        import tkinter
    except ImportError:
        missing_deps.append("tkinter")
    
    # Check for pyttsx3 (optional for TTS)
    try:
        import pyttsx3
    except ImportError:
        print("Warning: pyttsx3 not found. TTS functionality will be disabled.")
        print("Install with: pip install pyttsx3")
    
    # Check for mysql-connector-python (optional for MariaDB)
    try:
        import mysql.connector
    except ImportError:
        print("Warning: mysql-connector-python not found. MariaDB support will be disabled.")
        print("Install with: pip install mysql-connector-python")
    
    # Check for python-dateutil (optional)
    try:
        import dateutil
    except ImportError:
        print("Warning: python-dateutil not found. Some date parsing features may be limited.")
        print("Install with: pip install python-dateutil")
    
    if missing_deps:
        print(f"Error: Missing required dependencies: {', '.join(missing_deps)}")
        print("Please install them using: pip install -r requirements.txt")
        return False
    
    return True

def main():
    """Main application entry point"""
    print("Starting xReminder - Cross-Platform Reminder Application")
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    try:
        # Create and run the GUI application
        app = ReminderGUI()
        app.run()
        
    except KeyboardInterrupt:
        print("\nApplication interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"Fatal error: {e}")
        messagebox.showerror("Fatal Error", f"An unexpected error occurred:\n{e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
