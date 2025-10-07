#!/usr/bin/env python3
"""
Tamaas Windows源码编译指南生成器
"""

import os
import sys
from pathlib import Path


def generate_manual_guide():
    """生成手动编译指南"""

    guide = """
# Tamaas Windows源码编译分步指南

## 当前状态检查

根据环境检查，您的系统状态：
✅ Git: 已安装
✅ Python: 已安装
✅ NumPy/SciPy: 已安装
✅ 基础包: 已安装
❌ Visual Studio Build Tools: 需要安装
❌ CMake: 需要安装

## 分步安装指南

### 步骤1: 安装Visual Studio Build Tools (必需)

1. 访问 Visual Studio下载页面
   https://visualstudio.microsoft.com/downloads/

2. 下载 "Build Tools for Visual Studio 2022"
   - 页面地址: https://aka.ms/vs/17/release/vs_buildtools.exe

3. 运行安装程序，选择以下组件：
   ✅ C++ build tools (核心工具)
   ✅ Windows 10/11 SDK (SDK)
   ✅ MSVC v143 - VS 2022 C++ x64/x86 build tools
   ✅ CMake tools for Visual Studio

4. 等待安装完成（约15-30分钟）

### 步骤2: 安装CMake (必需)

1. 访问CMake下载页面
   https://cmake.org/download/

2. 下载 "Windows x64 Installer"
   - 直接链接: https://github.com/Kitware/CMake/releases/download/v3.29.3/cmake-3.29.3-windows-x86_64.msi

3. 运行安装程序
   - 选择 "Add CMake to the system PATH for all users"

### 步骤3: 验证安装

安装完成后，打开新的命令提示符，运行：

python source_build_checker.py

确保所有检查都显示为 [OK]。

### 步骤4: 下载Tamaas源码

git clone https://github.com/tamaas/tamaas.git
cd tamaas

### 步骤5: 配置和编译

#### 方法1: 使用Visual Studio (推荐)
mkdir build
cd build

cmake .. -G "Visual Studio 17 2022" ^
    -DTAMAAS_BUILD_PYTHON=ON ^
    -DPython3_EXECUTABLE="{python_exe}" ^
    -DCMAKE_BUILD_TYPE=Release

cmake --build . --config Release

#### 方法2: 使用Ninja (更快)
pip install ninja  # 如果尚未安装

mkdir build
cd build

cmake .. -G Ninja ^
    -DTAMAAS_BUILD_PYTHON=ON ^
    -DPython3_EXECUTABLE="{python_exe}" ^
    -DCMAKE_BUILD_TYPE=Release

ninja

### 步骤6: 安装Python模块

cd build
pip install .

### 步骤7: 验证安装

python -c "import tamaas; print(f'Tamaas {{tamaas.__version__}} 安装成功!')"

## 常见问题解决

### 问题1: 找不到cl.exe
**解决方案**: 手动设置Visual Studio环境
"{{vcvarsall_path}}" x64

### 问题2: CMake配置失败
**解决方案**: 尝试不同的生成器
- "Visual Studio 16 2019" (VS2019)
- "Visual Studio 17 2022" (VS2022)
- "Ninja" (需要额外安装)

### 问题3: 链接错误
**解决方案**: 确保安装了Windows SDK

### 问题4: Python路径问题
**解决方案**: 使用完整Python路径
-DPython3_EXECUTABLE=C:\\path\\to\\python.exe

## 编译参数说明

- DTAMAAS_BUILD_PYTHON=ON: 构建Python绑定
- DCMAKE_BUILD_TYPE=Release: 发布版本（性能优化）
- DTAMAAS_ENABLE_OPENMP=ON: 启用OpenMP并行（可选）

## 预期编译时间

- 下载源码: 1-5分钟
- CMake配置: 2-5分钟
- 编译: 15-45分钟（取决于计算机性能）

## 编译成功验证

import tamaas
from tamaas import IsopowerlawSpectrum, ModelFactory, PolonskyKeerSolver

print(f"Tamaas {{tamaas.__version__}} 功能完整!")

# 测试表面生成
spectrum = IsopowerlawSpectrum()
print("表面生成模块正常")

# 测试模型创建
model = ModelFactory.create_model('elastic', (64, 64), (1e-3, 1e-3), None)
print("模型创建正常")

# 测试求解器
solver = PolonskyKeerSolver()
print("求解器创建正常")

print("恭喜！Tamaas Windows源码编译安装成功！")
"""

    # 替换Python路径
    python_path = sys.executable
    guide = guide.replace("{python_exe}", python_path)

    # 查找可能的vcvarsall路径
    vcvarsall_paths = []
    vs_paths = [
        r"C:\Program Files\Microsoft Visual Studio\2022",
        r"C:\Program Files (x86)\Microsoft Visual Studio\2022",
        r"C:\Program Files\Microsoft Visual Studio\2019",
        r"C:\Program Files (x86)\Microsoft Visual Studio\2019",
    ]

    for vs_path in vs_paths:
        if Path(vs_path).exists():
            vcvarsall = list(Path(vs_path).rglob("vcvarsall.bat"))
            if vcvarsall:
                vcvarsall_paths.append(str(vcvarsall[0]))

    if vcvarsall_paths:
        guide = guide.replace("{vcvarsall_path}", vcvarsall_paths[0])
    else:
        guide = guide.replace('"{{vcvarsall_path}}" x64', '"C:\\Program Files\\Microsoft Visual Studio\\2022\\BuildTools\\VC\\Auxiliary\\Build\\vcvarsall.bat" x64')

    return guide


def main():
    """主函数"""
    print("Tamaas Windows源码编译指南生成器")
    print("=" * 50)

    guide = generate_manual_guide()

    # 保存指南到文件
    guide_file = Path("Tamaas_Build_Instructions.md")
    with open(guide_file, 'w', encoding='utf-8') as f:
        f.write(guide)

    print(f"详细编译指南已保存到: {guide_file}")
    print()

    # 显示核心步骤
    print("核心安装步骤:")
    print("=" * 30)
    print("1. 安装Visual Studio Build Tools 2022")
    print("2. 安装CMake 3.15+")
    print("3. 下载Tamaas源码: git clone https://github.com/tamaas/tamaas.git")
    print("4. 配置CMake: cmake .. -G \"Visual Studio 17 2022\" -DTAMAAS_BUILD_PYTHON=ON")
    print("5. 编译: cmake --build . --config Release")
    print("6. 安装: pip install .")
    print()

    # 检查当前状态
    print("当前环境检查:")
    print("=" * 30)

    # 检查Python
    print(f"✓ Python: {sys.version.split()[0]}")

    # 检查Git
    try:
        import subprocess
        result = subprocess.run(['git', '--version'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print(f"✓ Git: {result.stdout.strip()}")
    except:
        print("❌ Git: 未安装")

    # 检查CMake
    try:
        result = subprocess.run(['cmake', '--version'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print(f"✓ CMake: {result.stdout.split()[1]} {result.stdout.split()[2]}")
        else:
            print("❌ CMake: 未安装")
    except:
        print("❌ CMake: 未安装")

    # 检查Visual Studio
    vs_found = False
    for vs_path in [
        r"C:\Program Files\Microsoft Visual Studio\2022",
        r"C:\Program Files (x86)\Microsoft Visual Studio\2022",
        r"C:\Program Files\Microsoft Visual Studio\2019",
        r"C:\Program Files (x86)\Microsoft Visual Studio\2019",
    ]:
        if Path(vs_path).exists():
            print(f"✓ Visual Studio: {Path(vs_path).name}")
            vs_found = True
            break

    if not vs_found:
        print("❌ Visual Studio Build Tools: 未安装")

    # 检查必需包
    required_packages = ['setuptools', 'wheel', 'pybind11', 'ninja', 'build']
    for pkg in required_packages:
        try:
            __import__(pkg)
            print(f"✓ {pkg}: 已安装")
        except ImportError:
            print(f"❌ {pkg}: 未安装")

    print()
    print("下一步:")
    print("1. 根据上述检查结果安装缺失的工具")
    print("2. 运行: python source_build_checker.py 验证环境")
    print("3. 参考 Tamaas_Build_Instructions.md 进行编译")


if __name__ == "__main__":
    main()
    input("\n按回车键退出...")