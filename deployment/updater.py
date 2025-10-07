"""
Auto-Updater System for Tamaas GUI
Handles automatic updates and version management
"""

import os
import json
import requests
import hashlib
import zipfile
import tempfile
from pathlib import Path
from typing import Dict, Optional, List
from PyQt5.QtCore import QThread, pyqtSignal, QObject
from PyQt5.QtWidgets import QProgressDialog, QMessageBox


class UpdateChecker(QObject):
    """Background thread for checking updates"""

    update_available = pyqtSignal(dict)
    check_completed = pyqtSignal()
    error_occurred = pyqtSignal(str)

    def __init__(self, current_version: str, update_url: str):
        super().__init__()
        self.current_version = current_version
        self.update_url = update_url

    def run(self):
        """Check for updates"""
        try:
            response = requests.get(self.update_url, timeout=10)
            response.raise_for_status()

            update_info = response.json()
            latest_version = update_info.get('latest_version')

            if self._is_newer_version(latest_version, self.current_version):
                self.update_available.emit(update_info)
            else:
                self.check_completed.emit()

        except Exception as e:
            self.error_occurred.emit(f"Update check failed: {e}")

    def _is_newer_version(self, new_version: str, current_version: str) -> bool:
        """Check if new version is newer than current version"""
        try:
            new_parts = list(map(int, new_version.split('.')))
            current_parts = list(map(int, current_version.split('.')))

            for new_part, current_part in zip(new_parts, current_parts):
                if new_part > current_part:
                    return True
                elif new_part < current_part:
                    return False

            return False  # Versions are equal

        except (ValueError, AttributeError):
            return False


class UpdateDownloader(QThread):
    """Background thread for downloading updates"""

    progress_updated = pyqtSignal(int)
    download_completed = pyqtSignal(str)
    download_failed = pyqtSignal(str)

    def __init__(self, download_url: str, target_path: Path):
        super().__init__()
        self.download_url = download_url
        self.target_path = target_path

    def run(self):
        """Download update file"""
        try:
            response = requests.get(self.download_url, stream=True, timeout=30)
            response.raise_for_status()

            total_size = int(response.headers.get('content-length', 0))
            downloaded_size = 0

            with open(self.target_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded_size += len(chunk)

                        if total_size > 0:
                            progress = int((downloaded_size / total_size) * 100)
                            self.progress_updated.emit(progress)

            self.download_completed.emit(str(self.target_path))

        except Exception as e:
            self.download_failed.emit(f"Download failed: {e}")


class UpdateInstaller(QThread):
    """Background thread for installing updates"""

    progress_updated = pyqtSignal(int)
    installation_completed = pyqtSignal()
    installation_failed = pyqtSignal(str)

    def __init__(self, update_file: str, install_dir: Path, backup_dir: Path):
        super().__init__()
        self.update_file = update_file
        self.install_dir = install_dir
        self.backup_dir = backup_dir

    def run(self):
        """Install update"""
        try:
            # Create backup
            self._create_backup()
            self.progress_updated.emit(25)

            # Extract update
            self._extract_update()
            self.progress_updated.emit(75)

            # Verify installation
            self._verify_installation()
            self.progress_updated.emit(100)

            self.installation_completed.emit()

        except Exception as e:
            # Restore from backup on failure
            self._restore_backup()
            self.installation_failed.emit(f"Installation failed: {e}")

    def _create_backup(self):
        """Create backup of current installation"""
        if self.backup_dir.exists():
            import shutil
            shutil.rmtree(self.backup_dir)

        shutil.copytree(self.install_dir, self.backup_dir)

    def _extract_update(self):
        """Extract update package"""
        with zipfile.ZipFile(self.update_file, 'r') as zip_ref:
            zip_ref.extractall(self.install_dir)

    def _verify_installation(self):
        """Verify that installation was successful"""
        # Check if main executable exists
        main_exe = self.install_dir / "tamaas_gui.exe"
        if not main_exe.exists():
            raise FileNotFoundError("Main executable not found after installation")

        # Verify file integrity (simplified)
        expected_files = ["tamaas_gui.exe", "ui", "core", "solver"]
        for file in expected_files:
            if not (self.install_dir / file).exists():
                raise FileNotFoundError(f"Required file missing: {file}")

    def _restore_backup(self):
        """Restore from backup"""
        if self.backup_dir.exists():
            import shutil
            if self.install_dir.exists():
                shutil.rmtree(self.install_dir)
            shutil.copytree(self.backup_dir, self.install_dir)


class AutoUpdater:
    """Main auto-updater class"""

    def __init__(self, parent=None):
        self.parent = parent
        self.current_version = "1.0.0"
        self.update_url = "https://api.tamaas.org/updates/latest"
        self.install_dir = Path(__file__).parent.parent
        self.backup_dir = self.install_dir / "backup"

        # Create temporary directory for downloads
        self.temp_dir = Path(tempfile.gettempdir()) / "tamaas_updates"
        self.temp_dir.mkdir(exist_ok=True)

    def check_for_updates(self, silent: bool = False):
        """Check for available updates"""
        self.update_checker = UpdateChecker(self.current_version, self.update_url)
        self.update_checker.update_available.connect(
            lambda info: self._on_update_available(info, silent)
        )
        self.update_checker.check_completed.connect(
            lambda: self._on_no_updates(silent)
        )
        self.update_checker.error_occurred.connect(
            lambda error: self._on_check_error(error, silent)
        )

        self.update_checker.run()

    def _on_update_available(self, update_info: Dict, silent: bool):
        """Handle available update"""
        if silent:
            # Just log the available update
            print(f"Update available: {update_info['latest_version']}")
            return

        # Show update dialog
        reply = QMessageBox.question(
            self.parent,
            "更新可用",
            f"发现新版本 {update_info['latest_version']}\n\n"
            f"更新内容:\n{update_info.get('changelog', '暂无详细信息')}\n\n"
            f"是否立即下载并安装？",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self._download_update(update_info)

    def _on_no_updates(self, silent: bool):
        """Handle no updates available"""
        if not silent:
            QMessageBox.information(
                self.parent,
                "检查更新",
                "您使用的是最新版本。"
            )

    def _on_check_error(self, error: str, silent: bool):
        """Handle update check error"""
        if not silent:
            QMessageBox.warning(
                self.parent,
                "检查更新",
                f"检查更新时出错:\n{error}"
            )

    def _download_update(self, update_info: Dict):
        """Download update package"""
        download_url = update_info['download_url']
        file_name = download_url.split('/')[-1]
        target_path = self.temp_dir / file_name

        # Create progress dialog
        self.progress_dialog = QProgressDialog("下载更新...", "取消", 0, 100, self.parent)
        self.progress_dialog.setWindowTitle("下载更新")
        self.progress_dialog.setModal(True)

        self.downloader = UpdateDownloader(download_url, target_path)
        self.downloader.progress_updated.connect(self.progress_dialog.setValue)
        self.downloader.download_completed.connect(
            lambda path: self._on_download_completed(path, update_info)
        )
        self.downloader.download_failed.connect(self._on_download_failed)

        self.progress_dialog.canceled.connect(self.downloader.terminate)
        self.downloader.start()
        self.progress_dialog.exec_()

    def _on_download_completed(self, file_path: str, update_info: Dict):
        """Handle download completion"""
        self.progress_dialog.close()

        # Verify download integrity
        if not self._verify_download(file_path, update_info.get('checksum')):
            QMessageBox.warning(
                self.parent,
                "下载验证",
                "下载文件验证失败，请重试。"
            )
            return

        # Ask for installation
        reply = QMessageBox.question(
            self.parent,
            "安装更新",
            f"更新下载完成。\n\n"
            f"版本: {update_info['latest_version']}\n"
            f"大小: {os.path.getsize(file_path) // (1024*1024)} MB\n\n"
            f"是否立即安装？应用程序将在安装后重启。",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self._install_update(file_path)

    def _on_download_failed(self, error: str):
        """Handle download failure"""
        self.progress_dialog.close()
        QMessageBox.warning(
            self.parent,
            "下载失败",
            f"下载更新失败:\n{error}"
        )

    def _verify_download(self, file_path: str, expected_checksum: Optional[str]) -> bool:
        """Verify downloaded file integrity"""
        if not expected_checksum:
            return True  # Skip verification if no checksum provided

        with open(file_path, 'rb') as f:
            file_hash = hashlib.sha256(f.read()).hexdigest()

        return file_hash == expected_checksum

    def _install_update(self, update_file: str):
        """Install update"""
        # Create installation progress dialog
        self.install_progress = QProgressDialog("安装更新...", None, 0, 100, self.parent)
        self.install_progress.setWindowTitle("安装更新")
        self.install_progress.setModal(True)

        self.installer = UpdateInstaller(update_file, self.install_dir, self.backup_dir)
        self.installer.progress_updated.connect(self.install_progress.setValue)
        self.installer.installation_completed.connect(self._on_installation_completed)
        self.installer.installation_failed.connect(self._on_installation_failed)

        self.installer.start()
        self.install_progress.exec_()

    def _on_installation_completed(self):
        """Handle installation completion"""
        self.install_progress.close()

        # Clean up backup
        if self.backup_dir.exists():
            import shutil
            shutil.rmtree(self.backup_dir)

        # Ask for restart
        reply = QMessageBox.question(
            self.parent,
            "安装完成",
            "更新安装完成。需要重启应用程序以应用更改。\n\n是否立即重启？",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self._restart_application()

    def _on_installation_failed(self, error: str):
        """Handle installation failure"""
        self.install_progress.close()
        QMessageBox.critical(
            self.parent,
            "安装失败",
            f"更新安装失败:\n{error}\n\n应用程序已从备份恢复。"
        )

    def _restart_application(self):
        """Restart the application"""
        # This would restart the application
        # Implementation depends on the platform and packaging
        QMessageBox.information(
            self.parent,
            "重启",
            "应用程序将重启以完成更新。"
        )

        # For now, just close the application
        # In a real implementation, this would restart the app
        if self.parent:
            self.parent.close()

    def get_update_settings(self) -> Dict:
        """Get update settings"""
        settings_file = self.install_dir / "update_settings.json"
        if settings_file.exists():
            with open(settings_file, 'r') as f:
                return json.load(f)
        else:
            return {
                "auto_check": True,
                "auto_download": False,
                "check_interval": 7,  # days
                "last_check": None
            }

    def save_update_settings(self, settings: Dict):
        """Save update settings"""
        settings_file = self.install_dir / "update_settings.json"
        with open(settings_file, 'w') as f:
            json.dump(settings, f, indent=2)

    def cleanup_temp_files(self):
        """Clean up temporary files"""
        if self.temp_dir.exists():
            import shutil
            shutil.rmtree(self.temp_dir)