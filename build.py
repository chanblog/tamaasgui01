#!/usr/bin/env python3
"""
Build script for Tamaas GUI
Handles cross-platform packaging and deployment
"""

import os
import sys
import platform
import argparse
import subprocess
from pathlib import Path


def build_windows_package(package_type="executable"):
    """Build Windows package"""
    print(f"Building Windows {package_type} package...")

    if package_type == "executable":
        cmd = [
            sys.executable, "-m", "PyInstaller",
            "--name", "TamaasGUI",
            "--windowed",
            "--onefile",
            "--add-data", "ui;ui",
            "--add-data", "core;core",
            "--add-data", "solver;solver",
            "--add-data", "visualization;visualization",
            "--add-data", "analysis;analysis",
            "--add-data", "postprocessing;postprocessing",
            "--add-data", "utils;utils",
            "--add-data", "help;help",
            "--add-data", "deployment;deployment",
            "--add-data", "assets;assets",
            "--hidden-import", "PyQt5",
            "--hidden-import", "PyQt5.QtCore",
            "--hidden-import", "PyQt5.QtGui",
            "--hidden-import", "PyQt5.QtWidgets",
            "--hidden-import", "numpy",
            "--hidden-import", "scipy",
            "--hidden-import", "matplotlib",
            "--hidden-import", "pyvista",
            "--hidden-import", "psutil",
            "--hidden-import", "requests",
            "main.py"
        ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print("Windows package built successfully!")
            return True
        else:
            print(f"Build failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"Build error: {e}")
        return False


def build_macos_package(package_type="app"):
    """Build macOS package"""
    print(f"Building macOS {package_type} package...")

    if package_type == "app":
        cmd = [
            sys.executable, "-m", "PyInstaller",
            "--name", "TamaasGUI",
            "--windowed",
            "--osx-bundle-identifier", "com.tamaas.gui",
            "--add-data", "ui:ui",
            "--add-data", "core:core",
            "--add-data", "solver:solver",
            "--add-data", "visualization:visualization",
            "--add-data", "analysis:analysis",
            "--add-data", "postprocessing:postprocessing",
            "--add-data", "utils:utils",
            "--add-data", "help:help",
            "--add-data", "deployment:deployment",
            "--add-data", "assets:assets",
            "main.py"
        ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print("macOS package built successfully!")
            return True
        else:
            print(f"Build failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"Build error: {e}")
        return False


def build_linux_package(package_type="appimage"):
    """Build Linux package"""
    print(f"Building Linux {package_type} package...")

    if package_type == "appimage":
        cmd = [
            sys.executable, "-m", "PyInstaller",
            "--name", "tamaas-gui",
            "--add-data", "ui:ui",
            "--add-data", "core:core",
            "--add-data", "solver:solver",
            "--add-data", "visualization:visualization",
            "--add-data", "analysis:analysis",
            "--add-data", "postprocessing:postprocessing",
            "--add-data", "utils:utils",
            "--add-data", "help:help",
            "--add-data", "deployment:deployment",
            "--add-data", "assets:assets",
            "main.py"
        ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print("Linux package built successfully!")
            return True
        else:
            print(f"Build failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"Build error: {e}")
        return False


def main():
    """Main build function"""
    parser = argparse.ArgumentParser(description="Build Tamaas GUI packages")
    parser.add_argument(
        "--type",
        choices=["executable", "installer", "portable", "app", "dmg", "appimage", "deb", "snap"],
        default="executable",
        help="Package type to build"
    )
    parser.add_argument(
        "--platform",
        choices=["windows", "macos", "linux"],
        default=platform.system().lower(),
        help="Target platform"
    )
    parser.add_argument(
        "--clean",
        action="store_true",
        help="Clean build directories before building"
    )

    args = parser.parse_args()

    print(f"Building Tamaas GUI for {args.platform} ({args.type})")

    # Clean build directories if requested
    if args.clean:
        print("Cleaning build directories...")
        build_dir = Path("build")
        dist_dir = Path("dist")
        if build_dir.exists():
            import shutil
            shutil.rmtree(build_dir)
        if dist_dir.exists():
            import shutil
            shutil.rmtree(dist_dir)

    # Build for target platform
    if args.platform == "windows":
        success = build_windows_package(args.type)
    elif args.platform == "macos":
        success = build_macos_package(args.type)
    elif args.platform == "linux":
        success = build_linux_package(args.type)
    else:
        print(f"Unsupported platform: {args.platform}")
        success = False

    if success:
        print("Build completed successfully!")
        print("Output files are in the 'dist' directory")
    else:
        print("Build failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()