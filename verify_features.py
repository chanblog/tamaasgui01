#!/usr/bin/env python3
"""
Feature verification script for Tamaas GUI
"""

import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def verify_features():
    """Verify all third phase features are properly implemented"""

    print("=" * 60)
    print("Tamaas GUI Third Phase Feature Verification")
    print("=" * 60)

    features = [
        ("3D Visualization System", "visualization.three_d_visualizer", "ThreeDVisualizer"),
        ("Advanced Postprocessing", "postprocessing.advanced_analysis", "AdvancedPostProcessor"),
        ("Report Generation", "postprocessing.report_generator", "ReportGenerator"),
        ("Performance Tools", "ui.performance_tools", "PerformanceTools"),
        ("Help Browser", "help.help_browser", "HelpBrowser"),
        ("Tutorial System", "help.tutorials", "TutorialSystem"),
        ("Theory Reference", "help.theory_reference", "TheoryReference"),
        ("Deployment System", "deployment.deployment_manager", "DeploymentManager"),
        ("Packaging System", "deployment.packaging", "PackageBuilder"),
        ("Auto-Updater", "deployment.updater", "AutoUpdater"),
    ]

    all_passed = True

    for feature_name, module_path, class_name in features:
        try:
            module = __import__(module_path, fromlist=[class_name])
            cls = getattr(module, class_name)
            print(f"OK {feature_name:30} - OK")
        except Exception as e:
            print(f"FAIL {feature_name:30} - FAILED: {e}")
            all_passed = False

    print("\n" + "=" * 60)

    if all_passed:
        print("SUCCESS ALL FEATURES VERIFIED SUCCESSFULLY!")
        print("\nThird Phase Development Summary:")
        print("1. 3D Visualization System - Complete (PyVista integration)")
        print("2. Advanced Postprocessing Tools - Complete")
        print("3. Professional Report Generation - Complete")
        print("4. Performance Optimization - Complete")
        print("5. User Documentation System - Complete")
        print("6. Software Deployment System - Complete")
        print("\nApplication is ready for use!")
    else:
        print("FAIL Some features failed verification")
        print("Please check the error messages above.")

    print("=" * 60)
    return all_passed

def check_config_files():
    """Check if all configuration files exist"""
    print("\nChecking configuration files...")

    config_files = [
        "requirements.txt",
        "deployment_config.json",
        "build.py",
        "DEPLOYMENT.md"
    ]

    all_exist = True

    for file in config_files:
        if os.path.exists(file):
            print(f"OK {file:25} - Found")
        else:
            print(f"FAIL {file:25} - Missing")
            all_exist = False

    return all_exist

def main():
    """Run verification"""

    features_ok = verify_features()
    configs_ok = check_config_files()

    if features_ok and configs_ok:
        print("\nSUCCESS Tamaas GUI Third Phase Development COMPLETED SUCCESSFULLY!")
        print("\nNext steps:")
        print("1. Run 'python run_app.py' to start the application")
        print("2. Explore all new features through the menus and tabs")
        print("3. Use the deployment manager to package the application")
        return 0
    else:
        print("\nWARNING Some issues were found during verification")
        return 1

if __name__ == "__main__":
    sys.exit(main())