"""
Quick Start Guide
=================

This script guides you through setting up and running the project.
"""

import os
import subprocess
import sys


def print_header(text):
    """Print formatted header."""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)


def check_sumo():
    """Check if SUMO is installed."""
    try:
        result = subprocess.run(["netconvert", "--version"], 
                              capture_output=True, text=True)
        print("✓ SUMO is installed")
        return True
    except FileNotFoundError:
        print("✗ SUMO not found!")
        print("\nPlease install SUMO:")
        print("  Windows: https://sumo.dlr.de/docs/Downloads.php")
        print("  Linux:   sudo apt-get install sumo sumo-tools")
        print("  Mac:     brew install sumo")
        return False


def check_python_packages():
    """Check if required packages are installed."""
    try:
        import traci
        import numpy
        print("✓ Python packages installed")
        return True
    except ImportError as e:
        print(f"✗ Missing package: {e.name}")
        print("\nPlease run: pip install -r requirements.txt")
        return False


def build_network():
    """Build SUMO network."""
    print("\nBuilding SUMO network...")
    result = subprocess.run([sys.executable, "build_network.py"])
    return result.returncode == 0


def generate_routes():
    """Generate traffic routes."""
    print("\nGenerating traffic routes...")
    result = subprocess.run([sys.executable, "src/generate_routes.py"])
    return result.returncode == 0


def main():
    """Run setup checks and build process."""
    
    print_header("Traffic Signal RL Project - Quick Start")
    
    print("\n📋 Checking prerequisites...")
    print("-"*60)
    
    sumo_ok = check_sumo()
    packages_ok = check_python_packages()
    
    if not sumo_ok or not packages_ok:
        print("\n❌ Please fix the issues above before continuing.")
        return False
    
    print("\n✅ All prerequisites met!")
    
    print_header("Building Project")
    
    # Build network
    if not build_network():
        print("\n❌ Network build failed!")
        return False
    
    # Generate routes
    if not generate_routes():
        print("\n❌ Route generation failed!")
        return False
    
    print_header("Setup Complete!")
    
    print("\n🎉 Project is ready to run!")
    print("\n📚 Next steps:")
    print("-"*60)
    print("1. Run Phase 1 (Fixed-time baseline):")
    print("   python src/phase1_baseline.py")
    print()
    print("2. Run Phase 2 (RL environment structure):")
    print("   python src/phase2_rl_environment.py")
    print()
    print("3. Check the data/ folder for CSV outputs")
    print()
    print("📖 Read README.md for detailed explanations")
    print("="*60)
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
