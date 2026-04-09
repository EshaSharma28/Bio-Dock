#!/usr/bin/env python3
"""
Bio-Dock Launcher
Start both the backend API and frontend dashboard
"""

import subprocess
import sys
import os
import time
import webbrowser
from threading import Thread

def start_backend():
    """Start the backend server"""
    try:
        # Import here to avoid circular imports
        import api_server
        print("🚀 Starting backend server...")
        api_server.app.run(host='0.0.0.0', port=5001, debug=False, use_reloader=False)
    except Exception as e:
        print(f"❌ Failed to start backend: {e}")
        import traceback
        traceback.print_exc()

def start_frontend():
    """Open HTML dashboard in browser"""
    print("🌐 Opening Bio-Dock Complete Platform...")
    
    # Wait a moment for backend to start
    time.sleep(2)
    
    # Open HTML file in browser
    dashboard_path = os.path.abspath("dashboard_complete.html")
    file_url = f"file://{dashboard_path}"
    
    try:
        webbrowser.open(file_url)
        print(f"✅ Complete Dashboard opened: {file_url}")
    except Exception as e:
        print(f"❌ Failed to open dashboard: {e}")
        print(f"📁 Please open manually: {dashboard_path}")

def check_dependencies():
    """Check if required dependencies are available"""
    print("🔍 Checking dependencies...")
    
    required_modules = [
        'flask', 'rdkit', 'pandas', 'Bio', 'requests'
    ]
    
    missing_modules = []
    for module in required_modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError:
            missing_modules.append(module)
            print(f"❌ {module}")
    
    if missing_modules:
        print(f"\n❌ Missing modules: {', '.join(missing_modules)}")
        print("Please install with: pip3 install -r requirements.txt")
        return False
    
    # Check and download Vina if missing
    vina_path = "./vina"
    if not os.path.exists(vina_path):
        print(f"\n⚠️ AutoDock Vina not found: {vina_path}")
        print("🔄 Attempting to download AutoDock Vina...")
        
        try:
            import requests
            import platform
            
            system = platform.system()
            if system == "Linux":
                url = "https://github.com/ccsb-scripps/AutoDock-Vina/releases/download/v1.2.7/vina_1.2.7_linux_x86_64"
            elif system == "Darwin":  # macOS
                url = "https://github.com/ccsb-scripps/AutoDock-Vina/releases/download/v1.2.7/vina_1.2.7_mac_x86_64"
            else:
                print("❌ AutoDock Vina auto-download not supported for Windows")
                print("Please download Vina manually from: https://github.com/ccsb-scripps/AutoDock-Vina/releases")
                return False
            
            print(f"📥 Downloading from: {url}")
            response = requests.get(url, stream=True)
            response.raise_for_status()
            
            with open(vina_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            os.chmod(vina_path, 0o755)  # Make executable
            print(f"✅ AutoDock Vina downloaded successfully: {vina_path}")
            
        except Exception as e:
            print(f"❌ Failed to download AutoDock Vina: {e}")
            print("Please download Vina manually from: https://github.com/ccsb-scripps/AutoDock-Vina/releases")
            return False
    else:
        print(f"✅ AutoDock Vina found: {vina_path}")
    
    print("✅ All dependencies satisfied")
    return True

def main():
    """Main launcher function"""
    print("🧬 Bio-Dock: Molecular Docking Platform")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        return
    
    # Check if Vina exists
    vina_path = "./vina"
    if os.path.exists(vina_path):
        print(f"✅ AutoDock Vina found: {vina_path}")
    else:
        print(f"⚠️ AutoDock Vina not found: {vina_path}")
        print("   Docking functionality will be limited")
    
    print("\n🎯 Starting Bio-Dock Complete Platform...")
    print("   Backend: http://localhost:5001")
    print("   Frontend: dashboard_complete.html")
    print("\nPress Ctrl+C to stop")
    print("=" * 50)
    
    # Start frontend in separate thread
    frontend_thread = Thread(target=start_frontend)
    frontend_thread.daemon = True
    frontend_thread.start()
    
    try:
        # Start backend in main thread
        start_backend()
    except KeyboardInterrupt:
        print("\n👋 Bio-Dock stopped")

if __name__ == "__main__":
    main()
