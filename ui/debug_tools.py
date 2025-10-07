"""
Debugging tools for Tamaas GUI
"""

from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTabWidget,
                             QTextEdit, QPushButton, QLabel, QTableWidget,
                             QTableWidgetItem, QGroupBox, QFormLayout,
                             QSpinBox, QCheckBox, QWidget)
from PyQt5.QtCore import Qt, QTimer
import psutil
import os
from core.project import Material


class DebugDialog(QDialog):
    """Debug tools dialog"""

    def __init__(self, project_manager, app_model, logger, parent=None):
        super().__init__(parent)
        self.project_manager = project_manager
        self.app_model = app_model
        self.logger = logger

        self.setWindowTitle("调试工具")
        self.setMinimumSize(800, 600)

        self._create_widgets()
        self._create_layout()
        self._connect_signals()

        # Start performance monitoring
        self.performance_timer = QTimer()
        self.performance_timer.timeout.connect(self._update_performance)
        self.performance_timer.start(1000)  # Update every second

    def _create_widgets(self):
        """Create debug dialog widgets"""
        # Create tab widget
        self.tab_widget = QTabWidget()

        # Performance tab
        self.performance_tab = QWidget()
        self._create_performance_tab()

        # Project info tab
        self.project_tab = QWidget()
        self._create_project_tab()

        # Log viewer tab
        self.log_tab = QWidget()
        self._create_log_tab()

        # Add tabs
        self.tab_widget.addTab(self.performance_tab, "性能监控")
        self.tab_widget.addTab(self.project_tab, "项目信息")
        self.tab_widget.addTab(self.log_tab, "日志查看器")

        # Buttons
        self.refresh_button = QPushButton("刷新")
        self.close_button = QPushButton("关闭")

    def _create_performance_tab(self):
        """Create performance monitoring tab"""
        layout = QVBoxLayout(self.performance_tab)

        # System info
        system_group = QGroupBox("系统信息")
        system_layout = QFormLayout(system_group)

        self.cpu_label = QLabel("0%")
        self.memory_label = QLabel("0 MB")
        self.process_label = QLabel("0")

        system_layout.addRow("CPU使用率:", self.cpu_label)
        system_layout.addRow("内存使用:", self.memory_label)
        system_layout.addRow("进程数:", self.process_label)

        # Application info
        app_group = QGroupBox("应用程序信息")
        app_layout = QFormLayout(app_group)

        self.theme_label = QLabel("")
        self.language_label = QLabel("")
        self.recent_projects_label = QLabel("0")

        app_layout.addRow("当前主题:", self.theme_label)
        app_layout.addRow("当前语言:", self.language_label)
        app_layout.addRow("最近项目数:", self.recent_projects_label)

        layout.addWidget(system_group)
        layout.addWidget(app_group)
        layout.addStretch()

    def _create_project_tab(self):
        """Create project information tab"""
        layout = QVBoxLayout(self.project_tab)

        # Project info table
        self.project_table = QTableWidget()
        self.project_table.setColumnCount(2)
        self.project_table.setHorizontalHeaderLabels(["属性", "值"])

        layout.addWidget(self.project_table)

        # Debug actions
        actions_group = QGroupBox("调试操作")
        actions_layout = QHBoxLayout(actions_group)

        self.create_test_project_button = QPushButton("创建测试项目")
        self.clear_recent_button = QPushButton("清除最近项目")

        actions_layout.addWidget(self.create_test_project_button)
        actions_layout.addWidget(self.clear_recent_button)
        actions_layout.addStretch()

        layout.addWidget(actions_group)

    def _create_log_tab(self):
        """Create log viewer tab"""
        layout = QVBoxLayout(self.log_tab)

        # Log display
        self.log_display = QTextEdit()
        self.log_display.setReadOnly(True)
        self.log_display.setFontFamily("Consolas")
        self.log_display.setFontPointSize(9)

        # Log actions
        log_actions_layout = QHBoxLayout()

        self.clear_log_button = QPushButton("清除日志")
        self.export_log_button = QPushButton("导出日志")

        log_actions_layout.addWidget(self.clear_log_button)
        log_actions_layout.addWidget(self.export_log_button)
        log_actions_layout.addStretch()

        layout.addWidget(self.log_display)
        layout.addLayout(log_actions_layout)

    def _create_layout(self):
        """Create dialog layout"""
        layout = QVBoxLayout(self)

        layout.addWidget(self.tab_widget)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(self.refresh_button)
        button_layout.addWidget(self.close_button)

        layout.addLayout(button_layout)

    def _connect_signals(self):
        """Connect signals to slots"""
        self.refresh_button.clicked.connect(self.refresh_all)
        self.close_button.clicked.connect(self.accept)

        self.create_test_project_button.clicked.connect(self._create_test_project)
        self.clear_recent_button.clicked.connect(self._clear_recent_projects)
        self.clear_log_button.clicked.connect(self._clear_log)
        self.export_log_button.clicked.connect(self._export_log)

    def refresh_all(self):
        """Refresh all debug information"""
        self._update_performance()
        self._update_project_info()
        self._update_log_display()

    def _update_performance(self):
        """Update performance information"""
        # System performance
        cpu_percent = psutil.cpu_percent()
        memory_info = psutil.virtual_memory()
        process_count = len(psutil.pids())

        self.cpu_label.setText(f"{cpu_percent:.1f}%")
        self.memory_label.setText(f"{memory_info.used // (1024 * 1024)} MB")
        self.process_label.setText(str(process_count))

        # Application info
        app_info = self.app_model.get_application_info()
        self.theme_label.setText(app_info["theme"])
        self.language_label.setText(app_info["language"])
        self.recent_projects_label.setText(str(app_info["recent_projects_count"]))

    def _update_project_info(self):
        """Update project information"""
        project_info = self.project_manager.get_project_info()

        # Clear and populate table
        self.project_table.setRowCount(len(project_info))

        for row, (key, value) in enumerate(project_info.items()):
            self.project_table.setItem(row, 0, QTableWidgetItem(str(key)))
            self.project_table.setItem(row, 1, QTableWidgetItem(str(value)))

        self.project_table.resizeColumnsToContents()

    def _update_log_display(self):
        """Update log display"""
        # This would normally read from the actual log file
        # For now, we'll just show a placeholder
        log_file = self.logger.get_log_file_path()
        if log_file and os.path.exists(log_file):
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    log_content = f.read()
                self.log_display.setPlainText(log_content)
            except:
                self.log_display.setPlainText("无法读取日志文件")
        else:
            self.log_display.setPlainText("日志文件不可用")

    def _create_test_project(self):
        """Create a test project with sample data"""
        self.project_manager.new_project("测试项目")

        # Add some test materials
        materials = [
            ("钢", 200e9, 0.3),
            ("铝", 70e9, 0.33),
            ("橡胶", 1e6, 0.49)
        ]

        for name, elastic_modulus, poisson_ratio in materials:
            material = Material(name)
            material.elastic_modulus = elastic_modulus
            material.poisson_ratio = poisson_ratio
            self.project_manager.add_material(material)

        self._update_project_info()
        self.logger.info("创建测试项目")

    def _clear_recent_projects(self):
        """Clear recent projects list"""
        self.app_model.clear_recent_projects()
        self._update_performance()
        self.logger.info("清除最近项目列表")

    def _clear_log(self):
        """Clear log display"""
        self.log_display.clear()

    def _export_log(self):
        """Export log to file"""
        # This would normally implement file export
        # For now, just log the action
        self.logger.info("导出日志文件")

    def closeEvent(self, event):
        """Handle dialog close"""
        self.performance_timer.stop()
        event.accept()