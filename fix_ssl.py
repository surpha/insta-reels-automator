#!/usr/bin/env python3
"""
SSL Certificate Fix for macOS
This script helps fix SSL certificate verification issues that can prevent 
Whisper from downloading model files.
"""

import subprocess
import sys
import os

def install_certificates_macos():
    """
    Install SSL certificates on macOS using the built-in certificate installer.
    """
    print("🔐 Attempting to fix SSL certificates on macOS...")
    
    try:
        # Try to run the certificate installer that comes with Python on macOS
        cert_command = "/Applications/Python*/Install\\ Certificates.command"
        result = subprocess.run(f"ls {cert_command} 2>/dev/null | head -1", 
                              shell=True, capture_output=True, text=True)
        
        if result.stdout.strip():
            cert_installer = result.stdout.strip()
            print(f"Found certificate installer: {cert_installer}")
            print("Running certificate installer...")
            subprocess.run(cert_installer, shell=True)
            print("✅ Certificate installation completed")
            return True
        else:
            print("⚠️  Certificate installer not found")
            return False
            
    except Exception as e:
        print(f"❌ Error installing certificates: {e}")
        return False

def install_certifi():
    """
    Install/upgrade certifi package which provides SSL certificates.
    """
    print("📦 Installing/upgrading certifi...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "certifi"])
        print("✅ certifi installed/upgraded successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install certifi: {e}")
        return False

def main():
    print("=== SSL Certificate Fix Tool ===")
    print("This tool will attempt to fix SSL certificate issues.")
    print()
    
    # First try installing/upgrading certifi
    if install_certifi():
        print("✅ Step 1 completed: certifi package updated")
    else:
        print("⚠️  Step 1 failed: could not update certifi package")
    
    # Then try macOS certificate installer (if on macOS)
    if sys.platform == "darwin":  # macOS
        if install_certificates_macos():
            print("✅ Step 2 completed: macOS certificates installed")
        else:
            print("⚠️  Step 2 failed: could not install macOS certificates")
    
    print("\n🔄 Please restart your terminal and try running the main script again.")
    print("If issues persist, you can also try:")
    print("1. pip install --upgrade openai-whisper")
    print("2. pip install --upgrade urllib3 certifi")

if __name__ == "__main__":
    main()
