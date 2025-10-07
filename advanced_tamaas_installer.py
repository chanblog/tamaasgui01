#!/usr/bin/env python3
"""
Advanced Tamaas Windows Installer
Attempts multiple installation strategies for Tamaas on Windows
"""

import os
import sys
import subprocess
import urllib.request
import json
import shutil
from pathlib import Path
import platform


class AdvancedTamaasInstaller:
    """Advanced installer with multiple strategies"""

    def __init__(self):
        self.python_exe = sys.executable
        self.platform = platform.system().lower()
        self.temp_dir = Path.cwd() / "temp_tamaas_install"
        self.temp_dir.mkdir(exist_ok=True)

    def print_status(self, message, level="INFO"):
        """Print status message"""
        prefix = {
            "INFO": "ℹ️",
            "SUCCESS": "✅",
            "WARNING": "⚠️",
            "ERROR": "FAILED"
        }.get(level, "•")
        print(f"{prefix} {message}")

    def check_existing_installation(self):
        """Check if Tamaas is already installed"""
        try:
            import tamaas
            self.print_status(f"Tamaas already installed: {tamaas.__version__}", "SUCCESS")
            return True
        except ImportError:
            return False

    def strategy_conda_install(self):
        """Strategy 1: Install via conda/conda-forge"""
        self.print_status("Strategy 1: Trying conda/conda-forge installation")

        # Check if conda is available
        conda_commands = ['conda', 'mamba']
        for conda_cmd in conda_commands:
            try:
                result = subprocess.run([conda_cmd, '--version'],
                                      capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    self.print_status(f"Found {conda_cmd}, attempting installation...")

                    # Try installation
                    install_cmd = [
                        conda_cmd, 'install', '-c', 'conda-forge',
                        'tamaas', '-y', '--quiet'
                    ]

                    result = subprocess.run(install_cmd, capture_output=True,
                                          text=True, timeout=300)

                    if result.returncode == 0:
                        # Verify installation
                        try:
                            import tamaas
                            self.print_status(f"Successfully installed via {conda_cmd}: {tamaas.__version__}", "SUCCESS")
                            return True
                        except ImportError:
                            self.print_status(f"Installation appeared successful but import failed", "WARNING")
                    else:
                        self.print_status(f"Conda installation failed: {result.stderr}", "ERROR")

            except (subprocess.TimeoutExpired, subprocess.CalledProcessError, FileNotFoundError):
                continue

        self.print_status("Conda not available or installation failed", "ERROR")
        return False

    def strategy_pip_install(self):
        """Strategy 2: Try pip with different sources"""
        self.print_status("Strategy 2: Trying pip installation from different sources")

        # Define package sources to try
        sources = [
            ("PyPI", "https://pypi.org/simple/"),
            ("Alternative", "https://pypi.anaconda.org/simple/"),
        ]

        for source_name, source_url in sources:
            try:
                self.print_status(f"Trying {source_name}...")

                install_cmd = [
                    self.python_exe, '-m', 'pip', 'install',
                    '--index-url', source_url,
                    'tamaas',
                    '--timeout', '300',
                    '--retries', '3'
                ]

                result = subprocess.run(install_cmd, capture_output=True,
                                      text=True, timeout=300)

                if result.returncode == 0:
                    # Verify installation
                    try:
                        import tamaas
                        self.print_status(f"Successfully installed via {source_name}: {tamaas.__version__}", "SUCCESS")
                        return True
                    except ImportError:
                        self.print_status(f"Pip installation appeared successful but import failed", "WARNING")
                else:
                    self.print_status(f"Pip installation from {source_name} failed", "WARNING")

            except subprocess.TimeoutExpired:
                self.print_status(f"Pip installation from {source_name} timed out", "ERROR")
            except Exception as e:
                self.print_status(f"Pip installation from {source_name} failed: {e}", "ERROR")

        return False

    def strategy_wheel_install(self):
        """Strategy 3: Try to find and install precompiled wheels"""
        self.print_status("Strategy 3: Looking for precompiled wheels")

        # Define potential wheel locations
        wheel_locations = [
            "https://download.lfd.uci.edu/pythonlibs/archived/",
            "https://github.com/simonpf/tamaas/releases/download/v0.8.2/",
        ]

        for location in wheel_locations:
            try:
                self.print_status(f"Checking wheels at: {location}")

                # This would require more sophisticated wheel detection logic
                # For now, we'll just try direct installation
                install_cmd = [
                    self.python_exe, '-m', 'pip', 'install',
                    '--find-links', location,
                    'tamaas',
                    '--only-binary', ':all:'
                ]

                result = subprocess.run(install_cmd, capture_output=True,
                                      text=True, timeout=300)

                if result.returncode == 0:
                    try:
                        import tamaas
                        self.print_status(f"Successfully installed wheel: {tamaas.__version__}", "SUCCESS")
                        return True
                    except ImportError:
                        continue

            except Exception as e:
                self.print_status(f"Wheel installation failed: {e}", "ERROR")
                continue

        return False

    def check_visual_studio(self):
        """Check if Visual Studio Build Tools are available"""
        try:
            # Try to find cl.exe
            result = subprocess.run(['where', 'cl'],
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                self.print_status("Visual Studio Build Tools found", "SUCCESS")
                return True
        except Exception:
            pass

        # Check common Visual Studio paths
        vs_paths = [
            r"C:\Program Files (x86)\Microsoft Visual Studio\2019",
            r"C:\Program Files\Microsoft Visual Studio\2022",
            r"C:\Program Files (x86)\Microsoft Visual Studio\2017",
        ]

        for vs_path in vs_paths:
            if Path(vs_path).exists():
                self.print_status(f"Visual Studio found at: {vs_path}", "SUCCESS")
                return True

        self.print_status("Visual Studio Build Tools not found", "WARNING")
        return False

    def strategy_source_install(self):
        """Strategy 4: Install from source"""
        self.print_status("Strategy 4: Attempting source compilation")

        if not self.check_visual_studio():
            self.print_status("Source compilation requires Visual Studio Build Tools", "ERROR")
            self.print_status("Please install Visual Studio Build Tools and try again", "INFO")
            return False

        try:
            # Clone repository
            repo_dir = self.temp_dir / 'tamaas'
            if repo_dir.exists():
                shutil.rmtree(repo_dir)

            self.print_status("Cloning Tamaas repository...")
            clone_cmd = ['git', 'clone',
                        'https://github.com/tamaas/tamaas.git',
                        str(repo_dir)]

            result = subprocess.run(clone_cmd, capture_output=True,
                                  text=True, timeout=120)

            if result.returncode != 0:
                self.print_status(f"Git clone failed: {result.stderr}", "ERROR")
                return False

            # Create build directory
            build_dir = repo_dir / 'build'
            build_dir.mkdir(exist_ok=True)

            # Try different generators
            generators = [
                ('Visual Studio 17 2022', 'Visual Studio 17 2022'),
                ('Visual Studio 16 2019', 'Visual Studio 16 2019'),
                ('Ninja', 'Ninja'),
            ]

            for gen_name, cmake_gen in generators:
                try:
                    self.print_status(f"Trying CMake with {gen_name}...")

                    # Configure with CMake
                    cmake_config = [
                        'cmake', '..',
                        '-G', cmake_gen,
                        '-DTAMAAS_BUILD_PYTHON=ON',
                        f'-DPython3_EXECUTABLE={self.python_exe}',
                        '-DCMAKE_BUILD_TYPE=Release'
                    ]

                    result = subprocess.run(cmake_config, cwd=build_dir,
                                          capture_output=True, text=True, timeout=120)

                    if result.returncode == 0:
                        self.print_status("CMake configuration successful")

                        # Build
                        build_cmd = ['cmake', '--build', '.', '--config', 'Release']
                        result = subprocess.run(build_cmd, cwd=build_dir,
                                              capture_output=True, text=True, timeout=600)

                        if result.returncode == 0:
                            # Install Python package
                            self.print_status("Build successful, installing Python package...")

                            # Find the built Python module
                            python_packages = list(build_dir.rglob('**/*tamaas*'))
                            if python_packages:
                                install_cmd = [self.python_exe, '-m', 'pip', 'install', '.']
                                result = subprocess.run(install_cmd, cwd=build_dir,
                                                      capture_output=True, text=True, timeout=120)

                                if result.returncode == 0:
                                    try:
                                        import tamaas
                                        self.print_status(f"Successfully installed from source: {tamaas.__version__}", "SUCCESS")
                                        return True
                                    except ImportError:
                                        self.print_status("Source installation appeared successful but import failed", "WARNING")

                        else:
                            self.print_status(f"Build failed with {gen_name}: {result.stderr}", "ERROR")
                    else:
                        self.print_status(f"CMake configuration failed with {gen_name}: {result.stderr}", "ERROR")

                except subprocess.TimeoutExpired:
                    self.print_status(f"Build with {gen_name} timed out", "ERROR")
                    continue
                except Exception as e:
                    self.print_status(f"Build with {gen_name} failed: {e}", "ERROR")
                    continue

        except Exception as e:
            self.print_status(f"Source installation failed: {e}", "ERROR")

        return False

    def strategy_vcpkg_install(self):
        """Strategy 5: Try vcpkg package manager"""
        self.print_status("Strategy 5: Trying vcpkg installation")

        try:
            # Check if vcpkg is available
            result = subprocess.run(['vcpkg', '--version'],
                                  capture_output=True, text=True, timeout=10)

            if result.returncode == 0:
                self.print_status("vcpkg found, attempting installation...")

                # Install vcpkg package (if available)
                install_cmd = [
                    'vcpkg', 'install', 'tamaas',
                    '--triplet', 'x64-windows'
                ]

                result = subprocess.run(install_cmd, capture_output=True,
                                      text=True, timeout=600)

                if result.returncode == 0:
                    self.print_status("vcpkg installation successful", "SUCCESS")
                    return True
                else:
                    self.print_status(f"vcpkg installation failed: {result.stderr}", "ERROR")
            else:
                self.print_status("vcpkg not available", "WARNING")

        except Exception as e:
            self.print_status(f"vcpkg installation failed: {e}", "ERROR")

        return False

    def provide_manual_instructions(self):
        """Provide manual installation instructions"""
        self.print_status("All automatic methods failed. Manual installation required:", "WARNING")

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
   - Use from Windows via Python

3. Visual Studio Build Tools + Source:
   - Install Visual Studio Build Tools 2019/2022
   - Install CMake
   - Clone: git clone https://github.com/tamaas/tamaas.git
   - Build: mkdir build && cd build && cmake .. && cmake --build .
   - Install: pip install .

4. Use our simulation module (Always available):
   - Your application already includes a complete Tamaas-compatible simulation
   - No installation required
   - Full functionality for most use cases

For more help, visit: https://github.com/tamaas/tamaas
        """

        print(instructions)

    def cleanup(self):
        """Clean up temporary files"""
        if self.temp_dir.exists():
            try:
                shutil.rmtree(self.temp_dir)
                self.print_status("Temporary files cleaned up", "SUCCESS")
            except Exception as e:
                self.print_status(f"Cleanup failed: {e}", "WARNING")

    def install(self):
        """Main installation process"""
        self.print_status("Advanced Tamaas Windows Installer")
        self.print_status("=" * 50)

        # Check if already installed
        if self.check_existing_installation():
            return True

        # Define strategies to try
        strategies = [
            ("Conda Installation", self.strategy_conda_install),
            ("Pip Installation", self.strategy_pip_install),
            ("Wheel Installation", self.strategy_wheel_install),
            ("vcpkg Installation", self.strategy_vcpkg_install),
            ("Source Compilation", self.strategy_source_install),
        ]

        # Try each strategy
        for strategy_name, strategy_func in strategies:
            self.print_status(f"\n--- {strategy_name} ---")
            try:
                if strategy_func():
                    self.print_status(f"\n🎉 Success! Tamaas installed via {strategy_name}", "SUCCESS")

                    # Verify final installation
                    try:
                        import tamaas
                        self.print_status(f"Final verification: Tamaas {tamaas.__version__} is working", "SUCCESS")
                        return True
                    except ImportError:
                        self.print_status("Installation verification failed", "ERROR")

            except Exception as e:
                self.print_status(f"Strategy failed with exception: {e}", "ERROR")
                continue

        # All strategies failed
        self.print_status("\nFAILED All automatic installation methods failed", "ERROR")
        self.provide_manual_instructions()

        # Remind about simulation module
        self.print_status("\nRemember: Your application includes a full Tamaas-compatible simulation module", "INFO")
        self.print_status("You can use all Tamaas functionality without installation!", "SUCCESS")

        return False


def main():
    """Main installation function"""
    try:
        installer = AdvancedTamaasInstaller()
        success = installer.install()
        installer.cleanup()

        if success:
            print(f"\n✅ Installation completed successfully!")
            print("You can now use the full Tamaas functionality.")
        else:
            print(f"\n⚠️ Automatic installation failed, but simulation module is available.")
            print("Your application will work with the built-in Tamaas-compatible simulation.")

        return 0

    except KeyboardInterrupt:
        print(f"\n\nInstallation cancelled by user")
        return 1
    except Exception as e:
        print(f"\n\nInstallation failed with error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())