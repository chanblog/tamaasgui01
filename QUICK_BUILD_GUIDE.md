# Tamaas Windows源码编译快速指南

## 当前状态
根据环境检查：
- [OK] Git: 已安装
- [OK] Python: 已安装
- [OK] NumPy/Scipy: 已安装
- [OK] 基础包: 已安装
- [ERROR] Visual Studio Build Tools: 需要安装
- [ERROR] CMake: 需要安装

## 必需工具安装

### 1. Visual Studio Build Tools (必须)

**下载地址**: https://visualstudio.microsoft.com/downloads/#build-tools-for-visual-studio-2022

**安装步骤**:
1. 下载 "Build Tools for Visual Studio 2022"
2. 运行安装程序
3. 选择工作负载:
   - ✅ C++ build tools (必需)
   - ✅ Windows 10/11 SDK (必需)
   - ✅ MSVC v143 (推荐)

**预计时间**: 15-30分钟

### 2. CMake (必须)

**下载地址**: https://cmake.org/download/

**安装步骤**:
1. 下载 "Windows x64 Installer"
2. 运行安装程序
3. 选择 "Add CMake to the system PATH"

**预计时间**: 5分钟

## 编译步骤

### 3. 下载Tamaas源码

```bash
git clone https://github.com/tamaas/tamaas.git
cd tamaas
```

### 4. 创建构建目录

```bash
mkdir build
cd build
```

### 5. 配置CMake

**使用Visual Studio 2022 (推荐)**:
```bash
cmake .. -G "Visual Studio 17 2022" ^
    -DTAMAAS_BUILD_PYTHON=ON ^
    -DPython3_EXECUTABLE="C:\Users\WK\.conda\envs\tamaas_gui\python.exe" ^
    -DCMAKE_BUILD_TYPE=Release
```

**或使用Visual Studio 2019**:
```bash
cmake .. -G "Visual Studio 16 2019" ^
    -DTAMAAS_BUILD_PYTHON=ON ^
    -DPython3_EXECUTABLE="C:\Users\WK\.conda\envs\tamaas_gui\python.exe" ^
    -DCMAKE_BUILD_TYPE=Release
```

### 6. 编译

```bash
cmake --build . --config Release
```

**预计时间**: 20-60分钟 (取决于计算机性能)

### 7. 安装Python模块

```bash
pip install .
```

## 验证安装

```python
import tamaas
print(f"Tamaas {tamaas.__version__} 安装成功!")
```

## 常见问题

### 问题1: 找不到cl.exe
**解决方案**:
1. 重启命令提示符
2. 或手动设置环境:
```cmd
"C:\Program Files\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvarsall.bat" x64
```

### 问题2: CMake配置失败
**解决方案**: 尝试不同版本的Visual Studio生成器

### 问题3: 编译错误
**解决方案**:
1. 确保所有必需组件已安装
2. 检查Python路径是否正确
3. 尝试清理后重新配置

## 技术支持

如果遇到问题:
1. 运行环境检查: `python source_build_checker.py`
2. 查看详细指南: `Tamaas_Windows_Source_Build_Guide.md`
3. 使用备选方案: 我们的仿真模块 (立即可用)

## 备选方案

如果源码编译太复杂，可以考虑:

### 方案1: 使用conda (最简单)
```bash
conda create -n tamaas python=3.9
conda activate tamaas
conda install -c conda-forge tamaas
```

### 方案2: 使用仿真模块 (推荐)
- 无需任何安装
- 功能完整
- API完全兼容
- 立即可用

## 编译参数说明

- `DTAMAAS_BUILD_PYTHON=ON`: 构建Python绑定
- `DCMAKE_BUILD_TYPE=Release`: 发布版本 (性能优化)
- `-DPython3_EXECUTABLE=...`: 指定Python路径

## 成功标志

如果看到以下输出，说明安装成功:
```
Tamaas X.X.X 安装成功!
```

并且可以运行:
```python
from tamaas import IsopowerlawSpectrum
spectrum = IsopowerlawSpectrum()
print("所有功能正常!")
```

---

**注意**: 源码编译需要一定的技术经验。如果遇到困难，强烈推荐使用conda安装或我们的仿真模块。