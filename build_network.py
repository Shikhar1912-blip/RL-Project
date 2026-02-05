"""
Network Builder Script
======================

This script builds the SUMO network from configuration files.

It uses netconvert to generate the network file (.net.xml) from:
- Node definitions (.nod.xml)
- Edge definitions (.edg.xml)
- Connection definitions (.con.xml)

Usage:
------
python build_network.py
"""

import os
import subprocess
import sys


def build_network():
    """Build SUMO network using netconvert."""
    
    print("="*60)
    print("Building SUMO Network")
    print("="*60)
    
    # Check if in correct directory
    if not os.path.exists("sumo_files"):
        print("Error: sumo_files directory not found!")
        print("Please run this script from the project root directory.")
        sys.exit(1)
    
    # netconvert command with LEFT-HAND TRAFFIC (Indian road system)
    cmd = [
        "netconvert",
        "--node-files=sumo_files/intersection.nod.xml",
        "--edge-files=sumo_files/intersection.edg.xml",
        "--connection-files=sumo_files/intersection.con.xml",
        "--output-file=sumo_files/intersection.net.xml",
        "--lefthand"  # Enable left-hand traffic (India, UK, Japan, etc.)
    ]
    
    print("Running netconvert with LEFT-HAND TRAFFIC (Indian road system)...")
    print(" ".join(cmd))
    print()
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(result.stdout)
        print("✓ Network built successfully!")
        print("✓ Output: sumo_files/intersection.net.xml")
        return True
    except subprocess.CalledProcessError as e:
        print("Error building network:")
        print(e.stderr)
        return False
    except FileNotFoundError:
        print("Error: netconvert not found!")
        print("Please ensure SUMO is installed and added to PATH.")
        print()
        print("Installation instructions:")
        print("- Windows: https://sumo.dlr.de/docs/Downloads.php")
        print("- Linux: sudo apt-get install sumo sumo-tools sumo-doc")
        print("- Mac: brew install sumo")
        return False


if __name__ == "__main__":
    success = build_network()
    sys.exit(0 if success else 1)
