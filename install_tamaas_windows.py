#!/usr/bin/env python3
"""
Tamaas Windows Installation Script
Provides automated installation of Tamaas on Windows systems
"""

import os
import sys
import subprocess
import urllib.request
import zipfile
import shutil
from pathlib import Path


class TamaasWindowsInstaller:
    """Windows installer for Tamaas library"""

    def __init__(self):
        self.install_dir = Path("tamaas_install")
        self.python_dir = Path(sys.executable).parent
        self.temp_dir = Path("temp_install")

    def check_dependencies(self):
        """Check if required dependencies are installed"""
        print("检查安装依赖...")

        required_tools = {
            'git': 'git --version',
            'cmake': 'cmake --version',
            'make': 'make --version' if os.name != 'nt' else 'where make',
        }

        missing_tools = []

        for tool, command in required_tools.items():
            try:
                result = subprocess.run(command, shell=True, capture_output=True, text=True)
                if result.returncode == 0:
                    print(f"✓ {tool} 已安装")
                else:
                    print(f"✗ {tool} 未找到")
                    missing_tools.append(tool)
            except FileNotFoundError:
                print(f"✗ {tool} 未找到")
                missing_tools.append(tool)

        # Check for Visual Studio Build Tools
        try:
            result = subprocess.run('cl', shell=True, capture_output=True, text=True)
            if result.returncode == 0:
                print("✓ Visual Studio Build Tools 已安装")
            else:
                print("✗ Visual Studio Build Tools 未找到")
                missing_tools.append("Visual Studio Build Tools")
        except FileNotFoundError:
            print("✗ Visual Studio Build Tools 未找到")
            missing_tools.append("Visual Studio Build Tools")

        return missing_tools

    def install_dependencies(self, missing_tools):
        """Provide instructions for installing missing dependencies"""
        if not missing_tools:
            return True

        print("\n以下工具需要安装:")
        instructions = {
            'git': '1. 安装 Git for Windows: https://git-scm.com/download/win',
            'cmake': '2. 安装 CMake: https://cmake.org/download/',
            'make': '3. 安装 Make (可通过 MSYS2 或 WSL)',
            'Visual Studio Build Tools': '4. 安装 Visual Studio Build Tools: https://visualstudio.microsoft.com/downloads/#build-tools-for-visual-studio-2022'
        }

        for tool in missing_tools:
            if tool in instructions:
                print(instructions[tool])

        print("\n安装完成后，请重新运行此脚本")
        return False

    def install_python_dependencies(self):
        """Install required Python packages"""
        print("\n安装Python依赖...")

        packages = [
            'numpy>=1.21.0',
            'scipy>=1.7.0',
            'matplotlib>=3.5.0',
            'ninja',  # For faster builds
            'pybind11',  # For Python bindings
        ]

        for package in packages:
            print(f"安装 {package}...")
            try:
                subprocess.run([sys.executable, '-m', 'pip', 'install', package],
                             check=True, capture_output=True)
                print(f"✓ {package} 安装成功")
            except subprocess.CalledProcessError as e:
                print(f"✗ {package} 安装失败: {e}")
                return False

        return True

    def download_tamaas_source(self):
        """Download Tamaas source code from GitHub"""
        print("\n下载Tamaas源代码...")

        # Clean up any existing directories
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)
        self.temp_dir.mkdir()

        try:
            # Clone from GitHub
            repo_url = "https://github.com/tamaas/tamaas.git"
            result = subprocess.run(['git', 'clone', repo_url, str(self.temp_dir / 'tamaas')],
                                  capture_output=True, text=True)

            if result.returncode == 0:
                print("✓ Tamaas源代码下载成功")
                return True
            else:
                print(f"✗ Git克隆失败: {result.stderr}")
                return False

        except Exception as e:
            print(f"✗ 下载失败: {e}")
            return False

    def build_tamaas(self):
        """Build Tamaas from source on Windows"""
        print("\n编译Tamaas...")

        build_dir = self.temp_dir / 'tamaas' / 'build'
        build_dir.mkdir(exist_ok=True)

        try:
            # Configure with CMake
            cmake_config = [
                'cmake',
                '..',
                '-DCMAKE_BUILD_TYPE=Release',
                '-DBUILD_SHARED_LIBS=ON',
                '-DTAMAAS_BUILD_PYTHON=ON',
                '-DPython3_EXECUTABLE=' + str(sys.executable),
                '-G', 'Ninja'  # Use Ninja for faster builds
            ]

            print("配置CMake...")
            result = subprocess.run(cmake_config, cwd=build_dir, capture_output=True, text=True)
            if result.returncode != 0:
                print(f"✗ CMake配置失败: {result.stderr}")
                return False

            # Build
            print("编译中...")
            result = subprocess.run(['cmake', '--build', '.'], cwd=build_dir,
                                  capture_output=True, text=True)
            if result.returncode != 0:
                print(f"✗ 编译失败: {result.stderr}")
                return False

            print("✓ Tamaas编译成功")
            return True

        except Exception as e:
            print(f"✗ 编译失败: {e}")
            return False

    def install_tamaas(self):
        """Install Tamaas to Python environment"""
        print("\n安装Tamaas到Python环境...")

        build_dir = self.temp_dir / 'tamaas' / 'build'

        try:
            # Install using pip
            result = subprocess.run([sys.executable, '-m', 'pip', 'install', '.'],
                                  cwd=build_dir, capture_output=True, text=True)

            if result.returncode == 0:
                print("✓ Tamaas安装成功")
                return True
            else:
                print(f"✗ 安装失败: {result.stderr}")
                return False

        except Exception as e:
            print(f"✗ 安装失败: {e}")
            return False

    def verify_installation(self):
        """Verify Tamaas installation"""
        print("\n验证Tamaas安装...")

        try:
            import tamaas
            print(f"✓ Tamaas {tamaas.__version__} 安装成功")

            # Test basic functionality
            import numpy as np
            from tamaas import IsopowerlawSpectrum, ModelFactory

            # Create a simple surface spectrum
            spectrum = IsopowerlawSpectrum()
            print("✓ Tamaas基本功能测试通过")

            return True

        except ImportError as e:
            print(f"✗ Tamaas导入失败: {e}")
            return False
        except Exception as e:
            print(f"✗ 功能测试失败: {e}")
            return False

    def cleanup(self):
        """Clean up temporary files"""
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)
            print("✓ 清理临时文件完成")

    def install(self):
        """Main installation process"""
        print("Tamaas Windows 安装程序")
        print("=" * 40)

        # Check dependencies
        missing_tools = self.check_dependencies()
        if missing_tools:
            if not self.install_dependencies(missing_tools):
                return False

        # Install Python dependencies
        if not self.install_python_dependencies():
            return False

        # Download source
        if not self.download_tamaas_source():
            return False

        # Build
        if not self.build_tamaas():
            return False

        # Install
        if not self.install_tamaas():
            return False

        # Verify
        if not self.verify_installation():
            return False

        # Cleanup
        self.cleanup()

        print("\n🎉 Tamaas安装完成！")
        return True


def main():
    """Main installation function"""
    installer = TamaasWindowsInstaller()

    try:
        success = installer.install()
        if success:
            print("\n安装成功！现在可以使用Tamaas进行接触力学计算。")
            print("请重新启动Tamaas GUI应用程序以使用新安装的库。")
        else:
            print("\n安装失败。请检查错误信息并重试。")
            return 1
    except KeyboardInterrupt:
        print("\n安装被用户中断")
        return 1
    except Exception as e:
        print(f"\n安装过程中发生错误: {e}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())