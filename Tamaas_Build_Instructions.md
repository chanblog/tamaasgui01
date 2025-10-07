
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
    -DPython3_EXECUTABLE="C:\Users\WK\.conda\envs\tamaas_gui\python.exe" ^
    -DCMAKE_BUILD_TYPE=Release

cmake --build . --config Release

#### 方法2: 使用Ninja (更快)
pip install ninja  # 如果尚未安装

mkdir build
cd build

cmake .. -G Ninja ^
    -DTAMAAS_BUILD_PYTHON=ON ^
    -DPython3_EXECUTABLE="C:\Users\WK\.conda\envs\tamaas_gui\python.exe" ^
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
"C:\Program Files\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvarsall.bat" x64

### 问题2: CMake配置失败
**解决方案**: 尝试不同的生成器
- "Visual Studio 16 2019" (VS2019)
- "Visual Studio 17 2022" (VS2022)
- "Ninja" (需要额外安装)

### 问题3: 链接错误
**解决方案**: 确保安装了Windows SDK

### 问题4: Python路径问题
**解决方案**: 使用完整Python路径
-DPython3_EXECUTABLE=C:\path\to\python.exe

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
