#!/usr/bin/env python3
"""
DJ Music Bot - Startup Script
This script checks dependencies and starts the music bot.
"""

import sys
import subprocess
import os

def check_dependency(package_name, import_name=None):
    """Check if a Python package is installed."""
    if import_name is None:
        import_name = package_name
    
    try:
        __import__(import_name)
        print(f"✅ {package_name} is installed")
        return True
    except ImportError:
        print(f"❌ {package_name} is not installed")
        return False

def check_ffmpeg():
    """Check if FFmpeg is available in PATH."""
    try:
        result = subprocess.run(['ffmpeg', '-version'], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("✅ FFmpeg is available")
            return True
        else:
            print("❌ FFmpeg is not working properly")
            return False
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print("❌ FFmpeg is not installed or not in PATH")
        return False

def check_discord_token():
    """Check if Discord token is set."""
    token = os.getenv("DISCORD_TOKEN")
    if token:
        print("✅ Discord token is set")
        return True
    else:
        print("❌ DISCORD_TOKEN environment variable is not set")
        print("   Please set it with: export DISCORD_TOKEN='your_token_here'")
        return False

def main():
    """Main startup function."""
    print("🎵 DJ Music Bot - Dependency Check")
    print("=" * 40)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ is required")
        print(f"   Current version: {sys.version}")
        return False
    else:
        print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} is compatible")
    
    # Check dependencies
    dependencies_ok = True
    
    if not check_dependency("discord", "discord"):
        dependencies_ok = False
    
    if not check_dependency("yt_dlp"):
        dependencies_ok = False
    
    if not check_dependency("nacl", "nacl"):
        dependencies_ok = False
    
    if not check_ffmpeg():
        dependencies_ok = False
    
    if not check_discord_token():
        dependencies_ok = False
    
    print("=" * 40)
    
    if dependencies_ok:
        print("🎉 All dependencies are satisfied!")
        print("🚀 Starting the bot...")
        print()
        
        # Import and run the bot
        try:
            from bot import bot
            bot.run(os.getenv("DISCORD_TOKEN"))
        except Exception as e:
            print(f"❌ Error starting bot: {e}")
            return False
    else:
        print("❌ Some dependencies are missing.")
        print("   Please install them with: pip install -r requirements.txt")
        print("   And ensure FFmpeg is installed on your system.")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)

