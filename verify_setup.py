"""
Project Verification Script
============================

Quick check to ensure all files are present and ready.
"""

import os


def check_file(filepath, description):
    """Check if a file exists."""
    exists = os.path.exists(filepath)
    status = "✓" if exists else "✗"
    print(f"{status} {description}: {filepath}")
    return exists


def main():
    print("="*60)
    print("  Project Structure Verification")
    print("="*60)
    print()
    
    all_ok = True
    
    # Check SUMO configuration files
    print("📁 SUMO Configuration Files:")
    print("-"*60)
    all_ok &= check_file("sumo_files/intersection.nod.xml", "Node definitions")
    all_ok &= check_file("sumo_files/intersection.edg.xml", "Edge definitions")
    all_ok &= check_file("sumo_files/intersection.con.xml", "Connections")
    all_ok &= check_file("sumo_files/config.sumocfg", "SUMO config")
    print()
    
    # Check source files
    print("📁 Source Code:")
    print("-"*60)
    all_ok &= check_file("src/generate_routes.py", "Route generator")
    all_ok &= check_file("src/phase1_baseline.py", "Phase 1: Fixed-time")
    all_ok &= check_file("src/phase2_rl_environment.py", "Phase 2: RL environment")
    print()
    
    # Check utility files
    print("📁 Utility Scripts:")
    print("-"*60)
    all_ok &= check_file("build_network.py", "Network builder")
    all_ok &= check_file("quickstart.py", "Quick start guide")
    all_ok &= check_file("requirements.txt", "Dependencies")
    print()
    
    # Check documentation
    print("📁 Documentation:")
    print("-"*60)
    all_ok &= check_file("README.md", "Main README")
    all_ok &= check_file("PROJECT_SUMMARY.md", "Project summary")
    print()
    
    # Check directories
    print("📁 Directories:")
    print("-"*60)
    all_ok &= check_file("data", "Data output folder")
    all_ok &= check_file("src", "Source code folder")
    all_ok &= check_file("sumo_files", "SUMO files folder")
    print()
    
    # Check optional generated files
    print("📁 Generated Files (Optional - will be created during setup):")
    print("-"*60)
    network_exists = check_file("sumo_files/intersection.net.xml", "SUMO network")
    routes_exist = check_file("sumo_files/traffic.rou.xml", "Traffic routes")
    print()
    
    # Summary
    print("="*60)
    if all_ok:
        print("✅ All required files present!")
        print()
        if not network_exists or not routes_exist:
            print("⚠️  Generated files missing. Run setup:")
            print("   python quickstart.py")
        else:
            print("🎉 Project is fully ready!")
            print()
            print("Next steps:")
            print("  1. python src/phase1_baseline.py")
            print("  2. python src/phase2_rl_environment.py")
    else:
        print("❌ Some files are missing!")
        print("   This shouldn't happen. Check project creation.")
    print("="*60)


if __name__ == "__main__":
    main()
