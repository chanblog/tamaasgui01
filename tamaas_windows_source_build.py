#!/usr/bin/env python3
"""
Tamaas Windows Source Build Script
在Windows上从源码编译安装Tamaas
"""

import os
import sys
import subprocess
import urllib.request
import zipfile
import shutil
from pathlib import Path
import tempfile


class TamaasWindowsBuilder:
    """Tamaas Windows源码编译器"""

    def __init__(self):
        self.python_exe = sys.executable
        self.install_dir = Path.cwd() / "tamaas_build"
        self.temp_dir = Path.cwd() / "temp_build"
        self.temp_dir.mkdir(exist_ok=True)

    def print_status(self, message, level="INFO"):
        """打印状态信息"""
        prefix = {
            "INFO": "[INFO]",
            "SUCCESS": "[SUCCESS]",
            "WARNING": "[WARNING]",
            "ERROR": "[ERROR]"
        }.get(level, "[INFO]")
        print(f"{prefix} {message}")

    def install_missing_packages(self):
        """安装缺失的Python包"""
        self.print_status("安装缺失的Python包...")

        missing_packages = ['setuptools', 'wheel', 'pybind11', 'build', 'ninja']

        for package in missing_packages:
            try:
                __import__(package)
                self.print_status(f"{package} 已安装")
            except ImportError:
                self.print_status(f"安装 {package}...")
                try:
                    subprocess.run([
                        self.python_exe, '-m', 'pip', 'install', package
                    ], check=True, capture_output=True)
                    self.print_status(f"{package} 安装成功")
                except subprocess.CalledProcessError as e:
                    self.print_status(f"{package} 安装失败: {e}", "ERROR")
                    return False

        return True

    def download_cmake(self):
        """下载CMake"""
        self.print_status("检查CMake...")

        try:
            result = subprocess.run(['cmake', '--version'],
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                self.print_status("CMake已安装")
                return True
        except FileNotFoundError:
            pass

        self.print_status("下载CMake...")

        # CMake Windows下载链接
        cmake_url = "https://github.com/Kitware/CMake/releases/download/v3.29.3/cmake-3.29.3-windows-x86_64.zip"
        cmake_zip = self.temp_dir / "cmake.zip"

        try:
            self.print_status("正在下载CMake (约40MB)...")
            urllib.request.urlretrieve(cmake_url, cmake_zip)

            self.print_status("解压CMake...")
            with zipfile.ZipFile(cmake_zip, 'r') as zip_ref:
                zip_ref.extractall(self.temp_dir)

            # 添加CMake到PATH
            cmake_dir = self.temp_dir / "cmake-3.29.3-windows-x86_64" / "bin"
            os.environ["PATH"] = str(cmake_dir) + os.pathsep + os.environ["PATH"]

            self.print_status("CMake安装完成")
            return True

        except Exception as e:
            self.print_status(f"CMake下载失败: {e}", "ERROR")
            self.print_status("请手动安装CMake: https://cmake.org/download/")
            return False

    def check_visual_studio(self):
        """检查Visual Studio Build Tools"""
        self.print_status("检查Visual Studio Build Tools...")

        # 检查常见的Visual Studio安装路径
        vs_paths = [
            r"C:\Program Files\Microsoft Visual Studio\2022",
            r"C:\Program Files (x86)\Microsoft Visual Studio\2022",
            r"C:\Program Files\Microsoft Visual Studio\2019",
            r"C:\Program Files (x86)\Microsoft Visual Studio\2019",
        ]

        for vs_path in vs_paths:
            if Path(vs_path).exists():
                self.print_status(f"找到Visual Studio: {vs_path}")

                # 查找vcvarsall.bat
                vcvarsall_files = list(Path(vs_path).rglob("vcvarsall.bat"))
                if vcvarsall_files:
                    self.print_status("找到vcvarsall.bat")
                    return str(vcvarsall_files[0])

        # 检查BuildTools
        buildtools_paths = [
            r"C:\Program Files (x86)\Microsoft Visual Studio\2019\BuildTools",
            r"C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools",
        ]

        for bt_path in buildtools_paths:
            if Path(bt_path).exists():
                self.print_status(f"找到Visual Studio Build Tools: {bt_path}")
                vcvarsall_files = list(Path(bt_path).rglob("vcvarsall.bat"))
                if vcvarsall_files:
                    self.print_status("找到vcvarsall.bat")
                    return str(vcvarsall_files[0])

        self.print_status("未找到Visual Studio Build Tools", "ERROR")
        return None

    def setup_build_environment(self, vcvarsall_path):
        """设置构建环境"""
        self.print_status("设置构建环境...")

        try:
            # 运行vcvarsall.bat设置环境
            result = subprocess.run([
                vcvarsall_path, '&&', 'set'
            ], shell=True, capture_output=True, text=True, timeout=30)

            if result.returncode == 0:
                self.print_status("构建环境设置成功")
                return True
            else:
                self.print_status("构建环境设置失败", "ERROR")
                return False

        except Exception as e:
            self.print_status(f"构建环境设置失败: {e}", "ERROR")
            return False

    def download_tamaas_source(self):
        """下载Tamaas源码"""
        self.print_status("下载Tamaas源码...")

        try:
            # 清理旧的源码目录
            source_dir = self.temp_dir / "tamaas"
            if source_dir.exists():
                shutil.rmtree(source_dir)

            # 克隆仓库
            result = subprocess.run([
                'git', 'clone',
                'https://github.com/tamaas/tamaas.git',
                str(source_dir)
            ], capture_output=True, text=True, timeout=120)

            if result.returncode == 0:
                self.print_status("Tamaas源码下载成功")
                return source_dir
            else:
                self.print_status(f"Git clone失败: {result.stderr}", "ERROR")
                return None

        except Exception as e:
            self.print_status(f"下载Tamaas源码失败: {e}", "ERROR")
            return None

    def configure_cmake(self, source_dir):
        """配置CMake"""
        self.print_status("配置CMake...")

        build_dir = source_dir / "build"
        build_dir.mkdir(exist_ok=True)

        try:
            # 尝试不同的CMake生成器
            generators = [
                ("Visual Studio 17 2022", "Visual Studio 17 2022"),
                ("Visual Studio 16 2019", "Visual Studio 16 2019"),
                ("Ninja", "Ninja"),
            ]

            for gen_name, cmake_gen in generators:
                try:
                    self.print_status(f"尝试 {gen_name}...")

                    cmake_config = [
                        'cmake', '..',
                        '-G', cmake_gen,
                        '-DTAMAAS_BUILD_PYTHON=ON',
                        f'-DPython3_EXECUTABLE={self.python_exe}',
                        '-DCMAKE_BUILD_TYPE=Release',
                        '-DCMAKE_INSTALL_PREFIX=' + str(self.install_dir)
                    ]

                    # 如果使用Ninja，添加额外配置
                    if cmake_gen == "Ninja":
                        cmake_config.extend([
                            '-DCMAKE_C_COMPILER=cl',
                            '-DCMAKE_CXX_COMPILER=cl'
                        ])

                    result = subprocess.run(
                        cmake_config, cwd=build_dir,
                        capture_output=True, text=True, timeout=120
                    )

                    if result.returncode == 0:
                        self.print_status(f"CMake配置成功 ({gen_name})")
                        return build_dir
                    else:
                        self.print_status(f"CMake配置失败 ({gen_name}): {result.stderr}", "WARNING")

                except subprocess.TimeoutExpired:
                    self.print_status(f"CMake配置超时 ({gen_name})", "WARNING")
                    continue
                except Exception as e:
                    self.print_status(f"CMake配置异常 ({gen_name}): {e}", "WARNING")
                    continue

            self.print_status("所有CMake配置尝试都失败了", "ERROR")
            return None

        except Exception as e:
            self.print_status(f"CMake配置失败: {e}", "ERROR")
            return None

    def build_tamaas(self, build_dir):
        """编译Tamaas"""
        self.print_status("编译Tamaas...")

        try:
            # 编译
            build_cmd = ['cmake', '--build', '.', '--config', 'Release']

            self.print_status("开始编译 (这可能需要10-30分钟)...")
            result = subprocess.run(
                build_cmd, cwd=build_dir,
                capture_output=True, text=True, timeout=1800  # 30分钟超时
            )

            if result.returncode == 0:
                self.print_status("Tamaas编译成功")
                return True
            else:
                self.print_status(f"Tamaas编译失败: {result.stderr}", "ERROR")
                return False

        except subprocess.TimeoutExpired:
            self.print_status("Tamaas编译超时", "ERROR")
            return False
        except Exception as e:
            self.print_status(f"Tamaas编译异常: {e}", "ERROR")
            return False

    def install_python_module(self, build_dir):
        """安装Python模块"""
        self.print_status("安装Python模块...")

        try:
            # 尝试从build目录安装
            install_cmd = [self.python_exe, '-m', 'pip', 'install', '.']
            result = subprocess.run(
                install_cmd, cwd=build_dir,
                capture_output=True, text=True, timeout=300
            )

            if result.returncode == 0:
                self.print_status("Python模块安装成功")
                return True
            else:
                self.print_status(f"Python模块安装失败: {result.stderr}", "ERROR")
                return False

        except Exception as e:
            self.print_status(f"Python模块安装异常: {e}", "ERROR")
            return False

    def verify_installation(self):
        """验证安装"""
        self.print_status("验证安装...")

        try:
            import tamaas
            self.print_status(f"SUCCESS! Tamaas {tamaas.__version__} 安装成功", "SUCCESS")

            # 测试基本功能
            from tamaas import IsopowerlawSpectrum, ModelFactory
            self.print_status("基本功能测试通过")

            return True

        except ImportError as e:
            self.print_status(f"安装验证失败: {e}", "ERROR")
            return False

    def build(self):
        """主构建流程"""
        self.print_status("Tamaas Windows源码编译开始")
        self.print_status("=" * 60)

        # 1. 安装缺失的Python包
        if not self.install_missing_packages():
            return False

        # 2. 下载CMake
        if not self.download_cmake():
            return False

        # 3. 检查Visual Studio
        vcvarsall_path = self.check_visual_studio()
        if not vcvarsall_path:
            self.print_status("请先安装Visual Studio Build Tools 2019/2022", "ERROR")
            self.print_status("下载地址: https://visualstudio.microsoft.com/downloads/#build-tools-for-visual-studio-2022")
            return False

        # 4. 下载Tamaas源码
        source_dir = self.download_tamaas_source()
        if not source_dir:
            return False

        # 5. 配置CMake
        build_dir = self.configure_cmake(source_dir)
        if not build_dir:
            return False

        # 6. 编译Tamaas
        if not self.build_tamaas(build_dir):
            return False

        # 7. 安装Python模块
        if not self.install_python_module(build_dir):
            return False

        # 8. 验证安装
        if self.verify_installation():
            self.print_status("=" * 60)
            self.print_status("SUCCESS! Tamaas源码编译安装完成", "SUCCESS")
            return True
        else:
            self.print_status("安装验证失败，但编译可能已完成", "WARNING")
            return False

    def cleanup(self):
        """清理临时文件"""
        try:
            if self.temp_dir.exists():
                shutil.rmtree(self.temp_dir)
                self.print_status("临时文件清理完成")
        except Exception as e:
            self.print_status(f"清理失败: {e}", "WARNING")


def main():
    """主函数"""
    try:
        builder = TamaasWindowsBuilder()
        success = builder.build()
        builder.cleanup()
        return success

    except KeyboardInterrupt:
        print("\n编译被用户中断")
        return 1
    except Exception as e:
        print(f"\n编译失败: {e}")
        return 1


if __name__ == "__main__":
    success = main()
    input("\n按回车键退出...")
    sys.exit(0 if success else 1)