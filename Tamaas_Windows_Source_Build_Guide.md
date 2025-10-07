# Tamaas Windows源码编译详细指南

## 概述

本指南将帮助您在Windows系统上从源码编译安装Tamaas接触力学库。这是一个复杂的过程，需要安装多个开发工具。

## 系统要求

- Windows 10/11 (64位)
- 至少10GB可用磁盘空间
- 8GB以上内存（推荐16GB）
- 稳定的网络连接

## 安装步骤

### 第1步：安装Visual Studio Build Tools

**方法1：在线安装（推荐）**
1. 访问 [Visual Studio下载页面](https://visualstudio.microsoft.com/downloads/)
2. 向下滚动到 "Tools for Visual Studio"
3. 下载 "Build Tools for Visual Studio 2022"
4. 运行下载的安装程序
5. 在安装程序中选择：
   - ✅ C++ build tools
   - ✅ Windows 10/11 SDK
   - ✅ CMake tools
   - ✅ Git for Windows

**方法2：离线安装**
1. 下载 [Visual Studio Build Tools 2022离线安装包](https://aka.ms/vs/17/release/vs_buildtools.exe)
2. 运行安装程序并选择上述组件

### 第2步：安装CMake

**方法1：使用我们的脚本自动下载**
运行：`python tamaas_windows_source_build.py`

**方法2：手动下载**
1. 访问 [CMake下载页面](https://cmake.org/download/)
2. 下载 "Windows x64 Installer"
3. 运行安装程序
4. 选择 "Add CMake to the system PATH"

### 第3步：安装Python开发包

```bash
# 安装必需的包
pip install setuptools wheel pybind11 build ninja

# 验证安装
python -c "import setuptools, wheel, pybind11, ninja; print('All packages installed')"
```

### 第4步：验证环境

运行环境检查器：
```bash
python source_build_checker.py
```

确保所有检查项都显示为 `[OK]`。

### 第5步：编译Tamaas

**方法1：使用自动化脚本（推荐）**
```bash
python tamaas_windows_source_build.py
```

**方法2：手动编译（高级用户）**

#### 5.1 下载源码
```bash
git clone https://github.com/tamaas/tamaas.git
cd tamaas
```

#### 5.2 创建构建目录
```bash
mkdir build
cd build
```

#### 5.3 配置CMake
```bash
# 对于Visual Studio 2022
cmake .. -G "Visual Studio 17 2022" ^
    -DTAMAAS_BUILD_PYTHON=ON ^
    -DPython3_EXECUTABLE=C:\Python39\python.exe ^
    -DCMAKE_BUILD_TYPE=Release

# 或者使用Ninja（如果已安装）
cmake .. -G Ninja ^
    -DTAMAAS_BUILD_PYTHON=ON ^
    -DPython3_EXECUTABLE=C:\Python39\python.exe ^
    -DCMAKE_BUILD_TYPE=Release
```

#### 5.4 编译
```bash
# 使用Visual Studio
cmake --build . --config Release

# 或者使用Ninja
ninja
```

#### 5.5 安装Python模块
```bash
pip install .
```

### 第6步：验证安装

```python
# 测试导入
import tamaas
print(f"Tamaas {tamaas.__version__} 安装成功!")

# 测试基本功能
from tamaas import IsopowerlawSpectrum, ModelFactory
print("基本功能正常")
```

## 常见问题解决

### 问题1：找不到cl.exe

**原因**：Visual Studio Build Tools未正确安装或环境变量未设置

**解决方法**：
1. 重新安装Visual Studio Build Tools
2. 确保选择了C++工具
3. 手动设置环境变量：
   ```cmd
   "C:\Program Files\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvarsall.bat" x64
   ```

### 问题2：CMake配置失败

**原因**：CMake版本过旧或路径问题

**解决方法**：
1. 更新CMake到3.15+版本
2. 确保CMake在系统PATH中
3. 尝试不同的生成器：
   ```bash
   cmake .. -G "Visual Studio 16 2019" ...
   cmake .. -G "Ninja" ...
   ```

### 问题3：链接错误

**原因**：缺少必要的库文件

**解决方法**：
1. 确保安装了Windows SDK
2. 检查Python开发头文件
3. 尝试使用预编译的依赖库

### 问题4：Python模块安装失败

**原因**：Python路径或权限问题

**解决方法**：
1. 以管理员身份运行命令提示符
2. 检查Python路径是否正确
3. 尝试强制重装：
   ```bash
   pip uninstall tamaas -y
   pip install . --force-reinstall
   ```

## 性能优化建议

### 1. 使用Ninja构建器
```bash
pip install ninja
cmake .. -G Ninja ...
```

### 2. 启用并行编译
```bash
cmake --build . --config Release --parallel 4
```

### 3. 使用Release模式
确保CMake配置中包含 `-DCMAKE_BUILD_TYPE=Release`

## 替代方案

如果源码编译遇到困难，可以考虑以下替代方案：

### 1. 使用conda环境（推荐）
```bash
conda create -n tamaas python=3.9
conda activate tamaas
conda install -c conda-forge tamaas
```

### 2. 使用WSL2
```bash
# 在Windows上安装WSL2
wsl --install

# 在Ubuntu中
sudo apt update
sudo apt install python3-pip python3-dev
pip3 install tamaas
```

### 3. 使用我们的仿真模块
- 无需任何安装
- 功能完整
- API完全兼容

## 技术细节

### 编译选项说明

| 选项 | 说明 | 推荐值 |
|------|------|--------|
| `DTAMAAS_BUILD_PYTHON` | 构建Python绑定 | `ON` |
| `DCMAKE_BUILD_TYPE` | 构建类型 | `Release` |
| `DPython3_EXECUTABLE` | Python可执行文件路径 | 完整路径 |
| `DTAMAAS_ENABLE_OPENMP` | 启用OpenMP | `ON` |

### 支持的编译器

- **Visual Studio 2022** (推荐)
- **Visual Studio 2019**
- **MinGW-w64** (需要额外配置)

### 支持的Python版本

- **Python 3.8+** (推荐3.9或3.10)
- Anaconda/Miniconda环境

## 验证功能

编译完成后，运行以下测试：

```python
import tamaas
import numpy as np

# 测试表面生成
from tamaas import IsopowerlawSpectrum
spectrum = IsopowerlawSpectrum()
print("表面生成模块正常")

# 测试模型创建
from tamaas import ModelFactory
model = ModelFactory.create_model('elastic', (64, 64), (1e-3, 1e-3), None)
print("模型创建正常")

# 测试求解器
from tamaas import PolonskyKeerSolver
solver = PolonskyKeerSolver()
print("求解器创建正常")

print(f"Tamaas {tamaas.__version__} 完全可用!")
```

## 总结

源码编译Tamaas虽然复杂，但可以获得最佳性能。如果遇到困难，建议：

1. **首先尝试**：conda安装（最简单）
2. **其次尝试**：我们的自动化编译脚本
3. **最后选择**：手动编译（需要较多技术经验）

无论选择哪种方式，都可以获得完整的Tamaas功能。我们的仿真模块始终是一个可靠的备选方案。