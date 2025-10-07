"""
Packaging System for Tamaas GUI
Handles cross-platform packaging and distribution
"""

import os
import sys
import platform
import subprocess
import shutil
from pathlib import Path
from typing import Dict, List, Optional


class PackageBuilder:
    """Cross-platform package builder for Tamaas GUI"""

    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.build_dir = self.project_root / "build"
        self.dist_dir = self.project_root / "dist"
        self.platform = platform.system().lower()

    def build_package(self, package_type: str = "executable") -> bool:
        """
        Build package for current platform

        Args:
            package_type: Type of package to build (executable, installer, portable)

        Returns:
            True if build successful
        """
        try:
            # Create build directories
            self._create_build_directories()

            # Platform-specific packaging
            if self.platform == "windows":
                return self._build_windows_package(package_type)
            elif self.platform == "darwin":
                return self._build_macos_package(package_type)
            elif self.platform == "linux":
                return self._build_linux_package(package_type)
            else:
                print(f"Unsupported platform: {self.platform}")
                return False

        except Exception as e:
            print(f"Package build failed: {e}")
            return False

    def _create_build_directories(self):
        """Create necessary build directories"""
        self.build_dir.mkdir(exist_ok=True)
        self.dist_dir.mkdir(exist_ok=True)

    def _build_windows_package(self, package_type: str) -> bool:
        """Build Windows package"""
        if package_type == "executable":
            return self._build_windows_exe()
        elif package_type == "installer":
            return self._build_windows_installer()
        elif package_type == "portable":
            return self._build_windows_portable()
        else:
            print(f"Unsupported package type for Windows: {package_type}")
            return False

    def _build_windows_exe(self) -> bool:
        """Build Windows executable using PyInstaller"""
        try:
            # Create PyInstaller spec file
            spec_content = self._generate_pyinstaller_spec()
            spec_file = self.build_dir / "tamaas_gui.spec"
            spec_file.write_text(spec_content)

            # Run PyInstaller
            cmd = [
                sys.executable, "-m", "PyInstaller",
                str(spec_file),
                "--distpath", str(self.dist_dir),
                "--workpath", str(self.build_dir / "pyinstaller")
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.project_root)

            if result.returncode == 0:
                print("Windows executable built successfully")
                return True
            else:
                print(f"PyInstaller failed: {result.stderr}")
                return False

        except Exception as e:
            print(f"Windows executable build failed: {e}")
            return False

    def _build_windows_installer(self) -> bool:
        """Build Windows installer using Inno Setup"""
        try:
            # First build the executable
            if not self._build_windows_exe():
                return False

            # Create Inno Setup script
            iss_content = self._generate_innosetup_script()
            iss_file = self.build_dir / "tamaas_gui.iss"
            iss_file.write_text(iss_content)

            # Run Inno Setup compiler
            # Note: This requires Inno Setup to be installed
            innosetup_path = self._find_innosetup_compiler()
            if not innosetup_path:
                print("Inno Setup compiler not found")
                return False

            cmd = [innosetup_path, str(iss_file)]
            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0:
                print("Windows installer built successfully")
                return True
            else:
                print(f"Inno Setup failed: {result.stderr}")
                return False

        except Exception as e:
            print(f"Windows installer build failed: {e}")
            return False

    def _build_windows_portable(self) -> bool:
        """Build Windows portable package"""
        try:
            # Build executable first
            if not self._build_windows_exe():
                return False

            # Create portable package structure
            portable_dir = self.dist_dir / "TamaasGUI_Portable"
            portable_dir.mkdir(exist_ok=True)

            # Copy executable and dependencies
            exe_source = self.dist_dir / "tamaas_gui" / "tamaas_gui.exe"
            exe_dest = portable_dir / "TamaasGUI.exe"

            if exe_source.exists():
                shutil.copy2(exe_source, exe_dest)

            # Copy required DLLs and resources
            self._copy_portable_dependencies(portable_dir)

            # Create portable configuration
            self._create_portable_config(portable_dir)

            # Create ZIP archive
            shutil.make_archive(
                str(self.dist_dir / "TamaasGUI_Portable"),
                'zip',
                str(portable_dir)
            )

            print("Windows portable package built successfully")
            return True

        except Exception as e:
            print(f"Windows portable build failed: {e}")
            return False

    def _build_macos_package(self, package_type: str) -> bool:
        """Build macOS package"""
        if package_type == "app":
            return self._build_macos_app()
        elif package_type == "dmg":
            return self._build_macos_dmg()
        else:
            print(f"Unsupported package type for macOS: {package_type}")
            return False

    def _build_macos_app(self) -> bool:
        """Build macOS application bundle"""
        try:
            # Use PyInstaller for macOS app bundle
            cmd = [
                sys.executable, "-m", "PyInstaller",
                "--name", "TamaasGUI",
                "--windowed",
                "--icon", str(self.project_root / "assets" / "app_icon.icns"),
                "--osx-bundle-identifier", "com.tamaas.gui",
                str(self.project_root / "main.py"),
                "--distpath", str(self.dist_dir),
                "--workpath", str(self.build_dir / "pyinstaller")
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.project_root)

            if result.returncode == 0:
                print("macOS app bundle built successfully")
                return True
            else:
                print(f"macOS app build failed: {result.stderr}")
                return False

        except Exception as e:
            print(f"macOS app build failed: {e}")
            return False

    def _build_macos_dmg(self) -> bool:
        """Build macOS disk image"""
        try:
            # First build the app bundle
            if not self._build_macos_app():
                return False

            # Use create-dmg to create disk image
            # Note: This requires create-dmg to be installed
            app_path = self.dist_dir / "TamaasGUI.app"
            dmg_path = self.dist_dir / "TamaasGUI.dmg"

            cmd = [
                "create-dmg",
                "--volname", "Tamaas GUI",
                "--window-pos", "200", "120",
                "--window-size", "800", "400",
                "--icon-size", "100",
                "--icon", "TamaasGUI.app", "200", "190",
                "--hide-extension", "TamaasGUI.app",
                "--app-drop-link", "600", "185",
                str(dmg_path),
                str(app_path)
            ]

            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0:
                print("macOS disk image built successfully")
                return True
            else:
                print(f"create-dmg failed: {result.stderr}")
                return False

        except Exception as e:
            print(f"macOS disk image build failed: {e}")
            return False

    def _build_linux_package(self, package_type: str) -> bool:
        """Build Linux package"""
        if package_type == "appimage":
            return self._build_linux_appimage()
        elif package_type == "deb":
            return self._build_linux_deb()
        elif package_type == "snap":
            return self._build_linux_snap()
        else:
            print(f"Unsupported package type for Linux: {package_type}")
            return False

    def _build_linux_appimage(self) -> bool:
        """Build Linux AppImage"""
        try:
            # Use PyInstaller to build executable
            cmd = [
                sys.executable, "-m", "PyInstaller",
                "--name", "tamaas-gui",
                str(self.project_root / "main.py"),
                "--distpath", str(self.dist_dir),
                "--workpath", str(self.build_dir / "pyinstaller")
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.project_root)

            if result.returncode != 0:
                print(f"PyInstaller failed: {result.stderr}")
                return False

            # Use linuxdeploy to create AppImage
            # Note: This requires linuxdeploy to be installed
            appdir = self.dist_dir / "tamaas-gui.AppDir"

            # Create AppDir structure
            self._create_appdir_structure(appdir)

            # Run linuxdeploy
            cmd = [
                "linuxdeploy",
                "--appdir", str(appdir),
                "--output", "appimage"
            ]

            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0:
                print("Linux AppImage built successfully")
                return True
            else:
                print(f"linuxdeploy failed: {result.stderr}")
                return False

        except Exception as e:
            print(f"Linux AppImage build failed: {e}")
            return False

    def _generate_pyinstaller_spec(self) -> str:
        """Generate PyInstaller spec file"""
        return f"""
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None


a = Analysis(
    ['{self.project_root / "main.py"}'],
    pathex=[],
    binaries=[],
    datas=[
        ('{self.project_root / "ui"}', 'ui'),
        ('{self.project_root / "core"}', 'core'),
        ('{self.project_root / "solver"}', 'solver'),
        ('{self.project_root / "visualization"}', 'visualization'),
        ('{self.project_root / "analysis"}', 'analysis'),
        ('{self.project_root / "postprocessing"}', 'postprocessing'),
        ('{self.project_root / "utils"}', 'utils'),
        ('{self.project_root / "help"}', 'help'),
        ('{self.project_root / "deployment"}', 'deployment'),
        ('{self.project_root / "assets"}', 'assets'),
    ],
    hiddenimports=[
        'PyQt5', 'PyQt5.QtCore', 'PyQt5.QtGui', 'PyQt5.QtWidgets',
        'numpy', 'scipy', 'matplotlib', 'pyvista', 'psutil'
    ],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='tamaas_gui',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
"""

    def _generate_innosetup_script(self) -> str:
        """Generate Inno Setup script"""
        return """
#define MyAppName "Tamaas GUI"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Tamaas Project"
#define MyAppURL "https://github.com/tamaas/tamaas"
#define MyAppExeName "tamaas_gui.exe"

[Setup]
AppId={{{MyAppName}}}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={{autopf}}\\{#MyAppName}
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
OutputDir=..\\dist
OutputBaseFilename=TamaasGUI_Setup
Compression=lzma
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\\dist\\tamaas_gui\\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\\{#MyAppName}"; Filename: "{app}\\{#MyAppExeName}"
Name: "{autodesktop}\\{#MyAppName}"; Filename: "{app}\\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent
"""

    def _find_innosetup_compiler(self) -> Optional[str]:
        """Find Inno Setup compiler executable"""
        # Common installation paths
        paths = [
            r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe",
            r"C:\Program Files\Inno Setup 6\ISCC.exe",
            r"C:\Program Files (x86)\Inno Setup 5\ISCC.exe",
            r"C:\Program Files\Inno Setup 5\ISCC.exe",
        ]

        for path in paths:
            if os.path.exists(path):
                return path
        return None

    def _copy_portable_dependencies(self, portable_dir: Path):
        """Copy dependencies for portable package"""
        # This would copy required DLLs, configuration files, etc.
        pass

    def _create_portable_config(self, portable_dir: Path):
        """Create portable configuration"""
        config_content = """
[Portable]
AppName=Tamaas GUI
AppVersion=1.0.0
DataDirectory=.\\Data
SettingsFile=settings.ini
"""
        config_file = portable_dir / "portable.ini"
        config_file.write_text(config_content)

    def _create_appdir_structure(self, appdir: Path):
        """Create AppImage AppDir structure"""
        # Create standard AppDir structure
        (appdir / "usr" / "bin").mkdir(parents=True, exist_ok=True)
        (appdir / "usr" / "share" / "applications").mkdir(parents=True, exist_ok=True)
        (appdir / "usr" / "share" / "icons" / "hicolor" / "256x256" / "apps").mkdir(parents=True, exist_ok=True)

        # Create desktop file
        desktop_content = """
[Desktop Entry]
Name=Tamaas GUI
Exec=tamaas-gui
Icon=tamaas-gui
Type=Application
Categories=Science;Engineering;
Comment=Contact Mechanics Analysis Software
"""
        desktop_file = appdir / "usr" / "share" / "applications" / "tamaas-gui.desktop"
        desktop_file.write_text(desktop_content)

    def clean_build(self):
        """Clean build directories"""
        if self.build_dir.exists():
            shutil.rmtree(self.build_dir)
        if self.dist_dir.exists():
            shutil.rmtree(self.dist_dir)

    def get_build_info(self) -> Dict:
        """Get build information"""
        return {
            "platform": self.platform,
            "project_root": str(self.project_root),
            "build_dir": str(self.build_dir),
            "dist_dir": str(self.dist_dir),
            "python_version": sys.version,
        }