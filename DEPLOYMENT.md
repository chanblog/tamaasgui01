# Tamaas GUI 部署指南

## 概述

Tamaas GUI 提供了完整的跨平台部署系统，支持 Windows、macOS 和 Linux 平台的打包和自动更新。

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 构建应用

使用构建脚本：

```bash
# Windows 可执行文件
python build.py --platform windows --type executable

# macOS 应用包
python build.py --platform macos --type app

# Linux AppImage
python build.py --platform linux --type appimage
```

### 3. 使用部署管理器

在应用程序中：
1. 打开 "工具" 菜单
2. 选择 "部署管理器"
3. 配置打包和更新设置

## 支持的包类型

### Windows
- **可执行文件 (.exe)** - 单文件可执行程序
- **安装程序 (.exe)** - 使用 Inno Setup 的安装包
- **便携版 (.zip)** - 便携式版本，无需安装

### macOS
- **应用程序包 (.app)** - macOS 原生应用包
- **磁盘映像 (.dmg)** - 安装磁盘映像

### Linux
- **AppImage** - 便携式应用映像
- **Debian 包 (.deb)** - Debian/Ubuntu 包
- **Snap 包 (.snap)** - 通用 Linux 包

## 自动更新系统

### 功能特性
- 后台检查更新
- 下载进度显示
- 完整性验证 (SHA256)
- 安装前备份
- 自动重启应用

### 配置

在 `deployment_config.json` 中配置：

```json
"update_settings": {
  "auto_check": true,
  "auto_download": false,
  "check_interval": 7,
  "update_url": "https://api.tamaas.org/updates/latest"
}
```

## 高级配置

### 自定义打包选项

编辑 `deployment_config.json` 文件来自定义：
- 包名称和版本
- 包含的文件和目录
- 排除的模式
- 依赖项配置

### 构建脚本参数

```bash
# 清理构建目录
python build.py --clean

# 指定包类型
python build.py --type installer

# 跨平台构建
python build.py --platform windows --type portable
```

## 部署流程

### 1. 开发阶段
- 使用 `python main.py` 直接运行
- 调试和测试功能

### 2. 测试阶段
- 构建测试包
- 在不同平台测试
- 验证所有功能

### 3. 发布阶段
- 构建最终包
- 创建安装程序
- 配置自动更新

## 故障排除

### 常见问题

1. **PyInstaller 构建失败**
   - 确保所有依赖已安装
   - 检查隐藏导入是否正确

2. **更新检查失败**
   - 验证网络连接
   - 检查更新 URL 配置

3. **应用启动失败**
   - 检查依赖项完整性
   - 验证文件包含正确

### 调试工具

使用部署管理器中的调试功能：
- 查看构建输出
- 检查更新日志
- 验证文件完整性

## 技术支持

如需技术支持，请参考：
- 应用程序内置帮助系统
- 项目文档
- 开发团队联系方式

---

*最后更新: 2024-01-01*