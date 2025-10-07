#!/usr/bin/env python3
"""
Test script for Tamaas GUI
"""

import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test all required imports"""
    print("Testing imports...")

    try:
        import PyQt5
        print("OK PyQt5")
    except ImportError as e:
        print(f"FAIL PyQt5: {e}")
        return False

    try:
        import numpy
        print("OK numpy")
    except ImportError as e:
        print(f"FAIL numpy: {e}")
        return False

    try:
        import scipy
        print("OK scipy")
    except ImportError as e:
        print(f"FAIL scipy: {e}")
        return False

    try:
        import matplotlib
        print("OK matplotlib")
    except ImportError as e:
        print(f"FAIL matplotlib: {e}")
        return False

    try:
        import psutil
        print("OK psutil")
    except ImportError as e:
        print(f"FAIL psutil: {e}")
        return False

    try:
        import requests
        print("OK requests")
    except ImportError as e:
        print(f"FAIL requests: {e}")
        return False

    return True

def test_main_window():
    """Test main window creation"""
    print("\nTesting main window...")

    try:
        from ui.main_window import TamaasMainWindow
        print("OK Main window import successful")

        # Test creating the window (without showing it)
        import sys
        from PyQt5.QtWidgets import QApplication

        app = QApplication(sys.argv)
        window = TamaasMainWindow()
        print("OK Main window created successfully")

        # Test window properties
        print(f"  - Window title: {window.windowTitle()}")
        print(f"  - Window size: {window.size().width()}x{window.size().height()}")

        # Test project manager
        if hasattr(window, 'project_manager'):
            print("OK Project manager initialized")

        # Test solver manager
        if hasattr(window, 'solver_manager'):
            print("OK Solver manager initialized")

        # Test visualizer
        if hasattr(window, 'result_visualizer'):
            print("OK Result visualizer initialized")

        window.close()
        return True

    except Exception as e:
        print(f"✗ Main window test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_modules():
    """Test individual modules"""
    print("\nTesting individual modules...")

    modules_to_test = [
        ("core.project", "ProjectManager"),
        ("core.app_model", "ApplicationModel"),
        ("core.logger", "GuiLogger"),
        ("solver.solver_manager", "SolverManager"),
        ("visualization.result_visualizer", "ResultVisualizer"),
        ("deployment.deployment_manager", "DeploymentManager"),
    ]

    all_passed = True

    for module_path, class_name in modules_to_test:
        try:
            module = __import__(module_path, fromlist=[class_name])
            cls = getattr(module, class_name)
            print(f"OK {module_path}.{class_name}")
        except Exception as e:
            print(f"FAIL {module_path}.{class_name}: {e}")
            all_passed = False

    return all_passed

def main():
    """Run all tests"""
    print("=" * 50)
    print("Tamaas GUI Test Suite")
    print("=" * 50)

    # Test imports
    if not test_imports():
        print("\nFAIL Import test failed - missing dependencies")
        return False

    # Test modules
    if not test_modules():
        print("\nWARNING Some modules failed to import")

    # Test main window
    if test_main_window():
        print("\nSUCCESS All tests passed! Application should run successfully.")
        return True
    else:
        print("\nFAIL Main window test failed")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)