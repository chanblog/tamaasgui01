"""
Solver Control Panel for Tamaas GUI
Provides UI for controlling solver execution
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QGroupBox, QProgressBar, QTextEdit,
                             QSplitter, QFrame)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont


class SolverControlPanel(QWidget):
    """Control panel for solver execution"""

    # Signals
    solve_requested = pyqtSignal(dict)  # problem_data
    stop_requested = pyqtSignal()
    configure_requested = pyqtSignal()

    def __init__(self, solver_manager, parent=None):
        super().__init__(parent)
        self.solver_manager = solver_manager
        self.is_running = False

        self._create_widgets()
        self._create_layout()
        self._connect_signals()

    def _create_widgets(self):
        """Create control panel widgets"""
        # Control buttons
        self.solve_button = QPushButton("开始求解")
        self.solve_button.setMinimumHeight(40)
        self.solve_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-weight: bold;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)

        self.stop_button = QPushButton("停止求解")
        self.stop_button.setMinimumHeight(40)
        self.stop_button.setEnabled(False)
        self.stop_button.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                font-weight: bold;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)

        self.configure_button = QPushButton("配置求解器")
        self.configure_button.setMinimumHeight(40)

        # Progress indicators
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)

        self.status_label = QLabel("就绪")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("""
            QLabel {
                padding: 8px;
                background-color: #f5f5f5;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
        """)

        # Solver information
        self.info_label = QLabel("求解器信息将在此显示")
        self.info_label.setWordWrap(True)

        # Console output
        self.console_output = QTextEdit()
        self.console_output.setReadOnly(True)
        self.console_output.setFont(QFont("Consolas", 9))
        self.console_output.setMaximumHeight(150)

        # Results summary
        self.results_summary = QTextEdit()
        self.results_summary.setReadOnly(True)
        self.results_summary.setMaximumHeight(120)

    def _create_layout(self):
        """Create control panel layout"""
        main_layout = QVBoxLayout(self)

        # Control buttons row
        button_layout = QHBoxLayout()
        button_layout.addWidget(self.solve_button)
        button_layout.addWidget(self.stop_button)
        button_layout.addWidget(self.configure_button)

        # Progress section
        progress_group = QGroupBox("求解进度")
        progress_layout = QVBoxLayout(progress_group)
        progress_layout.addWidget(self.progress_bar)
        progress_layout.addWidget(self.status_label)

        # Information section
        info_group = QGroupBox("求解器信息")
        info_layout = QVBoxLayout(info_group)
        info_layout.addWidget(self.info_label)

        # Console section
        console_group = QGroupBox("控制台输出")
        console_layout = QVBoxLayout(console_group)
        console_layout.addWidget(self.console_output)

        # Results section
        results_group = QGroupBox("结果摘要")
        results_layout = QVBoxLayout(results_group)
        results_layout.addWidget(self.results_summary)

        # Add all sections to main layout
        main_layout.addLayout(button_layout)
        main_layout.addWidget(progress_group)
        main_layout.addWidget(info_group)
        main_layout.addWidget(console_group)
        main_layout.addWidget(results_group)

    def _connect_signals(self):
        """Connect signals to slots"""
        self.solve_button.clicked.connect(self._on_solve_clicked)
        self.stop_button.clicked.connect(self._on_stop_clicked)
        self.configure_button.clicked.connect(self._on_configure_clicked)

        # Connect to solver manager signals
        self.solver_manager.solver_started.connect(self._on_solver_started)
        self.solver_manager.solver_progress.connect(self._on_solver_progress)
        self.solver_manager.solver_finished.connect(self._on_solver_finished)
        self.solver_manager.solver_error.connect(self._on_solver_error)
        # self.solver_manager.solver_stopped.connect(self._on_solver_stopped)  # Signal not available

    def _on_solve_clicked(self):
        """Handle solve button click"""
        # This would collect problem data from the current project
        # For now, emit signal with placeholder data
        problem_data = self._get_current_problem_data()
        self.solve_requested.emit(problem_data)

    def _on_stop_clicked(self):
        """Handle stop button click"""
        self.stop_requested.emit()

    def _on_configure_clicked(self):
        """Handle configure button click"""
        self.configure_requested.emit()

    def _get_current_problem_data(self) -> dict:
        """Get current problem data (placeholder)"""
        # In production, this would collect data from the current project
        return {
            'surface_topography': None,  # Would be actual surface data
            'material_properties': {
                'youngs_modulus': 200e3,
                'poissons_ratio': 0.3
            },
            'loading_conditions': {
                'applied_force': 1000.0
            }
        }

    def _on_solver_started(self):
        """Handle solver start"""
        self.is_running = True
        self.solve_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.status_label.setText("求解中...")
        self.status_label.setStyleSheet("""
            QLabel {
                padding: 8px;
                background-color: #fff3cd;
                border: 1px solid #ffeaa7;
                border-radius: 4px;
                color: #856404;
            }
        """)

        self._log_message("求解器已启动", "info")

    def _on_solver_progress(self, progress: float):
        """Handle solver progress updates"""
        self.progress_bar.setValue(int(progress))
        self.status_label.setText(f"求解中... {progress:.1f}%")

    def _on_solver_finished(self, results: dict):
        """Handle solver completion"""
        self.is_running = False
        self.solve_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.progress_bar.setValue(100)
        self.status_label.setText("求解完成")
        self.status_label.setStyleSheet("""
            QLabel {
                padding: 8px;
                background-color: #d4edda;
                border: 1px solid #c3e6cb;
                border-radius: 4px;
                color: #155724;
            }
        """)

        self._log_message("求解完成", "success")
        self._display_results_summary(results)

    def _on_solver_error(self, error_message: str):
        """Handle solver errors"""
        self.is_running = False
        self.solve_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.progress_bar.setValue(0)
        self.status_label.setText("求解失败")
        self.status_label.setStyleSheet("""
            QLabel {
                padding: 8px;
                background-color: #f8d7da;
                border: 1px solid #f5c6cb;
                border-radius: 4px;
                color: #721c24;
            }
        """)

        self._log_message(f"求解错误: {error_message}", "error")

    def _on_solver_stopped(self):
        """Handle solver stop"""
        self.is_running = False
        self.solve_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.progress_bar.setValue(0)
        self.status_label.setText("求解已停止")
        self.status_label.setStyleSheet("""
            QLabel {
                padding: 8px;
                background-color: #e2e3e5;
                border: 1px solid #d6d8db;
                border-radius: 4px;
                color: #383d41;
            }
        """)

        self._log_message("求解已停止", "warning")

    def _log_message(self, message: str, level: str = "info"):
        """Add message to console output"""
        timestamp = "[当前时间]"  # Would use actual timestamp
        level_icon = {
            "info": "[INFO]",
            "success": "[SUCCESS]",
            "warning": "[WARNING]",
            "error": "[ERROR]"
        }.get(level, "[INFO]")

        formatted_message = f"{timestamp} {level_icon} {message}"
        self.console_output.append(formatted_message)

        # Auto-scroll to bottom
        self.console_output.verticalScrollBar().setValue(
            self.console_output.verticalScrollBar().maximum()
        )

    def _display_results_summary(self, results: dict):
        """Display results summary"""
        summary_text = f"""
        <b>求解结果摘要:</b><br>
        总接触力: {results.get('total_force', 0):.2f} N<br>
        平均接触压力: {results.get('mean_pressure', 0):.2f} MPa<br>
        最大接触压力: {results.get('max_pressure', 0):.2f} MPa<br>
        接触面积比: {results.get('contact_area', 0):.4f}<br>
        迭代次数: {results.get('solver_statistics', {}).get('iterations', 0)}<br>
        计算时间: {results.get('solver_statistics', {}).get('computation_time', 0):.2f} 秒
        """

        self.results_summary.setHtml(summary_text)

    def update_solver_info(self, info_text: str):
        """Update solver information display"""
        self.info_label.setText(info_text)

    def clear_console(self):
        """Clear console output"""
        self.console_output.clear()

    def clear_results(self):
        """Clear results summary"""
        self.results_summary.clear()
        self.progress_bar.setValue(0)

    def set_solve_enabled(self, enabled: bool):
        """Enable or disable solve button"""
        self.solve_button.setEnabled(enabled and not self.is_running)