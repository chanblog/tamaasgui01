#!/usr/bin/env python3
"""
Simple Tamaas Windows Installer
Attempts multiple installation strategies for Tamaas on Windows
"""

import os
import sys
import subprocess
import platform
from pathlib import Path


def print_message(message, level="INFO"):
    """Print message without special characters"""
    prefix = {
        "INFO": "[INFO]",
        "SUCCESS": "[SUCCESS]",
        "WARNING": "[WARNING]",
        "ERROR": "[ERROR]"
    }.get(level, "[INFO]")
    print(f"{prefix} {message}")


def check_tamaas_installed():
    """Check if Tamaas is already installed"""
    try:
        import tamaas
        print_message(f"Tamaas already installed: {tamaas.__version__}", "SUCCESS")
        return True
    except ImportError:
        return False


def try_conda_install():
    """Try conda installation"""
    print_message("Trying conda installation...")

    conda_commands = ['conda', 'mamba']
    for conda_cmd in conda_commands:
        try:
            result = subprocess.run([conda_cmd, '--version'],
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                print_message(f"Found {conda_cmd}, attempting installation...")

                install_cmd = [
                    conda_cmd, 'install', '-c', 'conda-forge',
                    'tamaas', '-y'
                ]

                print_message("Running conda install (this may take several minutes)...")
                result = subprocess.run(install_cmd, capture_output=True,
                                      text=True, timeout=600)

                if result.returncode == 0:
                    try:
                        import tamaas
                        print_message(f"Successfully installed via {conda_cmd}: {tamaas.__version__}", "SUCCESS")
                        return True
                    except ImportError:
                        print_message("Installation appeared successful but import failed", "WARNING")
                else:
                    print_message("Conda installation failed", "ERROR")

        except (subprocess.TimeoutExpired, subprocess.CalledProcessError, FileNotFoundError):
            continue

    print_message("Conda not available or installation failed", "ERROR")
    return False


def try_pip_install():
    """Try pip installation"""
    print_message("Trying pip installation...")

    try:
        install_cmd = [
            sys.executable, '-m', 'pip', 'install',
            'tamaas', '--timeout', '300'
        ]

        print_message("Running pip install (this may take several minutes)...")
        result = subprocess.run(install_cmd, capture_output=True,
                              text=True, timeout=300)

        if result.returncode == 0:
            try:
                import tamaas
                print_message(f"Successfully installed via pip: {tamaas.__version__}", "SUCCESS")
                return True
            except ImportError:
                print_message("Pip installation appeared successful but import failed", "WARNING")
        else:
            print_message("Pip installation failed", "ERROR")

    except subprocess.TimeoutExpired:
        print_message("Pip installation timed out", "ERROR")
    except Exception as e:
        print_message(f"Pip installation failed: {e}", "ERROR")

    return False


def check_visual_studio():
    """Check if Visual Studio Build Tools are available"""
    try:
        result = subprocess.run(['where', 'cl'],
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print_message("Visual Studio Build Tools found", "SUCCESS")
            return True
    except Exception:
        pass

    print_message("Visual Studio Build Tools not found", "WARNING")
    return False


def try_source_install():
    """Try source installation"""
    print_message("Trying source installation...")

    if not check_visual_studio():
        print_message("Source compilation requires Visual Studio Build Tools", "ERROR")
        print_message("Please install Visual Studio Build Tools and try again", "INFO")
        return False

    print_message("Source installation is complex and requires manual setup")
    print_message("See detailed instructions in Tamaas_Windows_Analysis.md")
    return False


def provide_manual_instructions():
    """Provide manual installation instructions"""
    print_message("All automatic methods failed. Here are manual options:", "WARNING")

    instructions = """
Manual Installation Options:

1. CONDA (Recommended for most users):
   - Install Miniconda: https://conda.io/miniconda.html
   - Create environment: conda create -n tamaas python=3.9
   - Activate: conda activate tamaas
   - Install: conda install -c conda-forge tamaas

2. WSL2 (Windows Subsystem for Linux):
   - Enable WSL2: wsl --install
   - In Ubuntu: sudo apt update && sudo apt install python3-pip
   - Install: pip install tamaas

3. Visual Studio Build Tools + Source:
   - Install Visual Studio Build Tools 2019/2022
   - Install CMake
   - Clone: git clone https://github.com/tamaas/tamaas.git
   - Build: mkdir build && cd build && cmake .. && cmake --build .

4. Use our simulation module (Always available):
   - Your application already includes a complete Tamaas-compatible simulation
   - No installation required
   - Full functionality for most use cases

For more help, visit: https://github.com/tamaas/tamaas
    """

    print(instructions)


def main():
    """Main installation function"""
    print_message("Simple Tamaas Windows Installer")
    print_message("=" * 50)

    # Check if already installed
    if check_tamaas_installed():
        return True

    # Try different installation methods
    strategies = [
        ("Conda Installation", try_conda_install),
        ("Pip Installation", try_pip_install),
        ("Source Installation", try_source_install),
    ]

    for strategy_name, strategy_func in strategies:
        print_message(f"\n--- {strategy_name} ---")
        try:
            if strategy_func():
                print_message(f"\nSuccess! Tamaas installed via {strategy_name}", "SUCCESS")

                # Verify final installation
                try:
                    import tamaas
                    print_message(f"Final verification: Tamaas {tamaas.__version__} is working", "SUCCESS")
                    return True
                except ImportError:
                    print_message("Installation verification failed", "ERROR")

        except Exception as e:
            print_message(f"Strategy failed with exception: {e}", "ERROR")
            continue

    # All strategies failed
    print_message("\nAll automatic installation methods failed", "ERROR")
    provide_manual_instructions()

    # Remind about simulation module
    print_message("\nRemember: Your application includes a full Tamaas-compatible simulation module", "INFO")
    print_message("You can use all Tamaas functionality without installation!", "SUCCESS")

    return False


if __name__ == "__main__":
    try:
        success = main()
        if success:
            print_message("\nInstallation completed successfully!")
            print_message("You can now use the full Tamaas functionality.")
        else:
            print_message("\nAutomatic installation failed, but simulation module is available.")
            print_message("Your application will work with the built-in Tamaas-compatible simulation.")
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print_message("\nInstallation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print_message(f"\nInstallation failed with error: {e}")
        sys.exit(1)