"""
Deployment Manager for Tamaas GUI
Manages deployment configurations and settings
"""

import os
import json
import platform
from pathlib import Path
from typing import Dict, List, Optional
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QGroupBox, QCheckBox, QComboBox,
                             QLineEdit, QSpinBox, QTextEdit, QMessageBox,
                             QTabWidget, QProgressBar, QFileDialog)
from PyQt5.QtCore import Qt

from .packaging import PackageBuilder
from .updater import AutoUpdater


class DeploymentManager(QWidget):
    """Deployment management interface"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.project_root = Path(__file__).parent.parent
        self.package_builder = PackageBuilder(self.project_root)
        self.auto_updater = AutoUpdater(parent)

        self._create_widgets()
        self._create_layout()
        self._connect_signals()

        # Load settings
        self._load_settings()

    def _create_widgets(self):
        """Create deployment manager widgets"""
        # Packaging controls
        self.package_type_combo = QComboBox()
        self._populate_package_types()

        self.build_button = QPushButton("构建包")
        self.clean_button = QPushButton("清理构建")

        # Build output
        self.build_output = QTextEdit()
        self.build_output.setReadOnly(True)
        self.build_output.setMaximumHeight(200)

        # Update controls
        self.auto_check_updates = QCheckBox("自动检查更新")
        self.auto_check_updates.setChecked(True)

        self.auto_download_updates = QCheckBox("自动下载更新")
        self.auto_download_updates.setChecked(False)

        self.check_interval_spin = QSpinBox()
        self.check_interval_spin.setRange(1, 30)
        self.check_interval_spin.setValue(7)
        self.check_interval_spin.setSuffix(" 天")

        self.check_now_button = QPushButton("立即检查")
        self.update_settings_button = QPushButton("保存设置")

        # Update status
        self.update_status_label = QLabel("更新状态: 未检查")

        # Progress indicator
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)

    def _create_layout(self):
        """Create deployment manager layout"""
        main_layout = QVBoxLayout(self)

        # Create tab widget
        self.tab_widget = QTabWidget()

        # Packaging tab
        packaging_tab = QWidget()
        packaging_layout = QVBoxLayout(packaging_tab)

        # Packaging configuration
        packaging_config_group = QGroupBox("打包配置")
        packaging_config_layout = QVBoxLayout(packaging_config_group)

        packaging_config_layout.addWidget(QLabel("包类型:"))
        packaging_config_layout.addWidget(self.package_type_combo)

        packaging_buttons_layout = QHBoxLayout()
        packaging_buttons_layout.addWidget(self.build_button)
        packaging_buttons_layout.addWidget(self.clean_button)
        packaging_config_layout.addLayout(packaging_buttons_layout)

        packaging_layout.addWidget(packaging_config_group)

        # Build output
        packaging_layout.addWidget(QLabel("构建输出:"))
        packaging_layout.addWidget(self.build_output)

        # Update tab
        update_tab = QWidget()
        update_layout = QVBoxLayout(update_tab)

        # Update configuration
        update_config_group = QGroupBox("更新配置")
        update_config_layout = QVBoxLayout(update_config_group)

        update_config_layout.addWidget(self.auto_check_updates)
        update_config_layout.addWidget(self.auto_download_updates)

        interval_layout = QHBoxLayout()
        interval_layout.addWidget(QLabel("检查间隔:"))
        interval_layout.addWidget(self.check_interval_spin)
        update_config_layout.addLayout(interval_layout)

        update_buttons_layout = QHBoxLayout()
        update_buttons_layout.addWidget(self.check_now_button)
        update_buttons_layout.addWidget(self.update_settings_button)
        update_config_layout.addLayout(update_buttons_layout)

        update_layout.addWidget(update_config_group)

        # Update status
        update_status_group = QGroupBox("更新状态")
        update_status_layout = QVBoxLayout(update_status_group)
        update_status_layout.addWidget(self.update_status_label)
        update_layout.addWidget(update_status_group)

        update_layout.addStretch()

        # Add tabs
        self.tab_widget.addTab(packaging_tab, "打包")
        self.tab_widget.addTab(update_tab, "更新")

        main_layout.addWidget(self.tab_widget)
        main_layout.addWidget(self.progress_bar)

    def _connect_signals(self):
        """Connect signals to slots"""
        self.build_button.clicked.connect(self._build_package)
        self.clean_button.clicked.connect(self._clean_build)
        self.check_now_button.clicked.connect(self._check_for_updates)
        self.update_settings_button.clicked.connect(self._save_update_settings)

    def _populate_package_types(self):
        """Populate package types based on platform"""
        system = platform.system().lower()

        if system == "windows":
            self.package_type_combo.addItems([
                "可执行文件 (exe)",
                "安装程序 (installer)",
                "便携版 (portable)"
            ])
        elif system == "darwin":
            self.package_type_combo.addItems([
                "应用程序包 (app)",
                "磁盘映像 (dmg)"
            ])
        elif system == "linux":
            self.package_type_combo.addItems([
                "AppImage",
                "Debian 包 (deb)",
                "Snap 包 (snap)"
            ])

    def _load_settings(self):
        """Load deployment settings"""
        settings = self.auto_updater.get_update_settings()

        self.auto_check_updates.setChecked(settings.get("auto_check", True))
        self.auto_download_updates.setChecked(settings.get("auto_download", False))
        self.check_interval_spin.setValue(settings.get("check_interval", 7))

    def _build_package(self):
        """Build package"""
        package_type = self.package_type_combo.currentText()
        package_type_map = {
            "可执行文件 (exe)": "executable",
            "安装程序 (installer)": "installer",
            "便携版 (portable)": "portable",
            "应用程序包 (app)": "app",
            "磁盘映像 (dmg)": "dmg",
            "AppImage": "appimage",
            "Debian 包 (deb)": "deb",
            "Snap 包 (snap)": "snap"
        }

        build_type = package_type_map.get(package_type, "executable")

        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)

        try:
            # Show build info
            build_info = self.package_builder.get_build_info()
            self._append_build_output(f"开始构建 {package_type}...")
            self._append_build_output(f"平台: {build_info['platform']}")
            self._append_build_output(f"Python 版本: {build_info['python_version']}")

            self.progress_bar.setValue(25)

            # Build package
            success = self.package_builder.build_package(build_type)

            if success:
                self.progress_bar.setValue(100)
                self._append_build_output(f"{package_type} 构建成功！")
                self._append_build_output(f"输出目录: {build_info['dist_dir']}")

                QMessageBox.information(
                    self,
                    "构建成功",
                    f"{package_type} 构建完成。\n\n"
                    f"输出文件位于: {build_info['dist_dir']}"
                )
            else:
                self._append_build_output("构建失败！")
                QMessageBox.warning(
                    self,
                    "构建失败",
                    f"{package_type} 构建失败。请检查构建输出。"
                )

        except Exception as e:
            self._append_build_output(f"构建错误: {e}")
            QMessageBox.critical(
                self,
                "构建错误",
                f"构建过程中发生错误:\n{e}"
            )

        finally:
            self.progress_bar.setVisible(False)

    def _clean_build(self):
        """Clean build directories"""
        reply = QMessageBox.question(
            self,
            "清理构建",
            "确定要清理所有构建文件吗？此操作不可撤销。",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            try:
                self.package_builder.clean_build()
                self._append_build_output("构建文件已清理")
                QMessageBox.information(self, "清理完成", "构建文件已成功清理。")
            except Exception as e:
                self._append_build_output(f"清理失败: {e}")
                QMessageBox.warning(self, "清理失败", f"清理构建文件时出错:\n{e}")

    def _check_for_updates(self):
        """Check for updates"""
        self.update_status_label.setText("更新状态: 检查中...")
        self.auto_updater.check_for_updates(silent=False)

    def _save_update_settings(self):
        """Save update settings"""
        settings = {
            "auto_check": self.auto_check_updates.isChecked(),
            "auto_download": self.auto_download_updates.isChecked(),
            "check_interval": self.check_interval_spin.value(),
            "last_check": None
        }

        self.auto_updater.save_update_settings(settings)
        QMessageBox.information(self, "设置已保存", "更新设置已保存。")

    def _append_build_output(self, message: str):
        """Append message to build output"""
        self.build_output.append(message)
        # Auto-scroll to bottom
        self.build_output.verticalScrollBar().setValue(
            self.build_output.verticalScrollBar().maximum()
        )

    def get_deployment_info(self) -> Dict:
        """Get deployment information"""
        return {
            "platform": platform.system(),
            "project_root": str(self.project_root),
            "package_builder": self.package_builder.get_build_info(),
            "update_settings": self.auto_updater.get_update_settings()
        }

    def export_deployment_config(self):
        """Export deployment configuration"""
        filepath, _ = QFileDialog.getSaveFileName(
            self, "导出配置", "deployment_config.json", "JSON 文件 (*.json)"
        )

        if filepath:
            try:
                config = self.get_deployment_info()
                with open(filepath, 'w') as f:
                    json.dump(config, f, indent=2)

                QMessageBox.information(self, "导出成功", f"配置已导出到: {filepath}")
            except Exception as e:
                QMessageBox.warning(self, "导出失败", f"导出配置时出错:\n{e}")

    def import_deployment_config(self):
        """Import deployment configuration"""
        filepath, _ = QFileDialog.getOpenFileName(
            self, "导入配置", "", "JSON 文件 (*.json)"
        )

        if filepath:
            try:
                with open(filepath, 'r') as f:
                    config = json.load(f)

                # Apply configuration
                if "update_settings" in config:
                    self.auto_updater.save_update_settings(config["update_settings"])
                    self._load_settings()  # Reload settings

                QMessageBox.information(self, "导入成功", "配置已导入。")
            except Exception as e:
                QMessageBox.warning(self, "导入失败", f"导入配置时出错:\n{e}")

    def closeEvent(self, event):
        """Clean up when widget is closed"""
        self.auto_updater.cleanup_temp_files()
        super().closeEvent(event)