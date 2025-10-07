import sysconfig
#!/usr/bin/env python3
"""
Tamaas Source Build Checker for Windows
检查Windows环境和依赖工具是否满足源码编译要求
"""

import os
import sys
import subprocess
import platform
from pathlib import Path


class SystemChecker:
    """检查系统环境和工具"""

    def __init__(self):
        self.system_info = {
            'platform': platform.system(),
            'architecture': platform.machine(),
            'python_version': sys.version,
            'python_executable': sys.executable
        }

    def check_visual_studio(self):
        """检查Visual Studio Build Tools"""
        print("=" * 60)
        print("检查Visual Studio Build Tools")
        print("=" * 60)

        vs_found = False
        vs_versions = []

        # 检查常见的Visual Studio安装路径
        vs_paths = [
            r"C:\Program Files\Microsoft Visual Studio\2022",
            r"C:\Program Files (x86)\Microsoft Visual Studio\2022",
            r"C:\Program Files\Microsoft Visual Studio\2019",
            r"C:\Program Files (x86)\Microsoft Visual Studio\2019",
            r"C:\Program Files\Microsoft Visual Studio\2017",
            r"C:\Program Files (x86)\Microsoft Visual Studio\2017",
        ]

        for vs_path in vs_paths:
            if Path(vs_path).exists():
                print(f"[OK] 找到Visual Studio: {vs_path}")
                vs_found = True

                # 检查具体版本和组件
                for edition in ['Enterprise', 'Professional', 'Community', 'BuildTools']:
                    edition_path = Path(vs_path) / edition
                    if edition_path.exists():
                        print(f"  - 版本: {edition}")
                        vs_versions.append(f"{Path(vs_path).name}_{edition}")

        # 检查cl.exe编译器
        try:
            result = subprocess.run(['where', 'cl'], capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                cl_path = result.stdout.strip().split('\n')[0]
                print(f"[OK] 找到cl.exe编译器: {cl_path}")
                vs_found = True
            else:
                print("[ERROR] 未找到cl.exe编译器")
        except Exception as e:
            print(f"[ERROR] 检查cl.exe时出错: {e}")

        # 检查vcvarsall.bat
        vcvarsall_paths = []
        for vs_path in vs_paths:
            if Path(vs_path).exists():
                vcvarsall = list(Path(vs_path).rglob("vcvarsall.bat"))
                vcvarsall_paths.extend(vcvarsall)

        if vcvarsall_paths:
            print("[OK] 找到vcvarsall.bat文件:")
            for vcv in vcvarsall_paths[:3]:  # 只显示前3个
                print(f"  - {vcv}")

        return {
            'found': vs_found,
            'versions': vs_versions,
            'vcvarsall_paths': vcvarsall_paths
        }

    def check_cmake(self):
        """检查CMake"""
        print("\n" + "=" * 60)
        print("检查CMake")
        print("=" * 60)

        try:
            result = subprocess.run(['cmake', '--version'],
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                first_line = result.stdout.split('\n')[0]
                print(f"[OK] CMake已安装: {first_line}")
                return {
                    'found': True,
                    'version': first_line
                }
            else:
                print("[ERROR] CMake未正确安装")
                return {'found': False}
        except FileNotFoundError:
            print("[ERROR] CMake未找到")
            return {'found': False}
        except Exception as e:
            print(f"[ERROR] 检查CMake时出错: {e}")
            return {'found': False}

    def check_git(self):
        """检查Git"""
        print("\n" + "=" * 60)
        print("检查Git")
        print("=" * 60)

        try:
            result = subprocess.run(['git', '--version'],
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                version = result.stdout.strip()
                print(f"[OK] Git已安装: {version}")
                return {
                    'found': True,
                    'version': version
                }
            else:
                print("[ERROR] Git未正确安装")
                return {'found': False}
        except FileNotFoundError:
            print("[ERROR] Git未找到")
            return {'found': False}
        except Exception as e:
            print(f"[ERROR] 检查Git时出错: {e}")
            return {'found': False}

    def check_python_dev(self):
        """检查Python开发环境"""
        print("\n" + "=" * 60)
        print("检查Python开发环境")
        print("=" * 60)

        python_info = {
            'executable': sys.executable,
            'version': sys.version,
            'include_dir': sysconfig.get_paths()['include'],
            'libs_dir': sysconfig.get_config_vars().get('LIBDIR', 'Unknown')
        }

        print(f"[OK] Python可执行文件: {python_info['executable']}")
        print(f"[OK] Python版本: {python_info['version'].split()[0]}")
        print(f"[OK] Include目录: {python_info['include_dir']}")
        print(f"[OK] 库目录: {python_info['libs_dir']}")

        # 检查必需的Python包
        required_packages = ['numpy', 'scipy', 'setuptools', 'wheel', 'pybind11']
        package_status = {}

        for package in required_packages:
            try:
                __import__(package)
                print(f"[OK] {package} 已安装")
                package_status[package] = True
            except ImportError:
                print(f"[ERROR] {package} 未安装")
                package_status[package] = False

        python_info['packages'] = package_status
        return python_info

    def check_dependencies(self):
        """检查其他依赖"""
        print("\n" + "=" * 60)
        print("检查其他依赖")
        print("=" * 60)

        deps = {}

        # 检查BLAS/LAPACK
        blas_paths = [
            r"C:\Program Files\Intel\oneAPI\mkl\latest",
            r"C:\Program Files (x86)\IntelSWTools\compilers_and_libraries\windows\mkl",
        ]

        blas_found = False
        for blas_path in blas_paths:
            if Path(blas_path).exists():
                print(f"[OK] 找到BLAS库: {blas_path}")
                blas_found = True

        if not blas_found:
            print("[WARNING] 未找到BLAS库，Tamaas将使用内置实现")

        deps['blas_found'] = blas_found

        return deps

    def generate_report(self):
        """生成完整报告"""
        print("\n" + "=" * 60)
        print("系统环境检查报告")
        print("=" * 60)

        print(f"操作系统: {self.system_info['platform']}")
        print(f"架构: {self.system_info['architecture']}")
        print(f"Python版本: {self.system_info['python_version'].split()[0]}")

        # 运行各项检查
        vs_status = self.check_visual_studio()
        cmake_status = self.check_cmake()
        git_status = self.check_git()
        python_status = self.check_python_dev()
        deps_status = self.check_dependencies()

        # 评估编译就绪状态
        print("\n" + "=" * 60)
        print("编译就绪状态评估")
        print("=" * 60)

        ready_issues = []

        if not vs_status['found']:
            ready_issues.append("[ERROR] 需要安装Visual Studio Build Tools")
        else:
            print("[OK] Visual Studio Build Tools 就绪")

        if not cmake_status['found']:
            ready_issues.append("[ERROR] 需要安装CMake")
        else:
            print("[OK] CMake 就绪")

        if not git_status['found']:
            ready_issues.append("[ERROR] 需要安装Git")
        else:
            print("[OK] Git 就绪")

        missing_packages = [pkg for pkg, installed in python_status['packages'].items() if not installed]
        if missing_packages:
            ready_issues.append(f"[ERROR] 需要安装Python包: {', '.join(missing_packages)}")
        else:
            print("[OK] Python包就绪")

        # 给出建议
        print("\n" + "=" * 60)
        print("安装建议")
        print("=" * 60)

        if ready_issues:
            print("需要解决以下问题才能编译Tamaas:")
            for issue in ready_issues:
                print(f"  {issue}")

            print("\n推荐安装步骤:")
            print("1. 安装Visual Studio Build Tools 2019/2022")
            print("2. 安装CMake 3.15+")
            print("3. 安装Git")
            print("4. 安装Python开发包")
            return False
        else:
            print("🎉 系统环境已准备就绪，可以开始编译Tamaas！")
            return True


def main():
    """主检查函数"""
    print("Tamaas Windows源码编译环境检查器")
    print("=" * 60)

    # 尝试导入sysconfig
    try:
        import sysconfig
    except ImportError:
        print("[ERROR] 无法导入sysconfig，请确保Python完整安装")
        return False

    checker = SystemChecker()
    return checker.generate_report()


if __name__ == "__main__":
    success = main()
    input("\n按回车键退出...")
    sys.exit(0 if success else 1)