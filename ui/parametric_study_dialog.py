"""
Parametric Study Dialog for Tamaas GUI
Provides UI for setting up and running parametric studies
"""

from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QGridLayout,
                             QLabel, QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox,
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QProgressBar, QGroupBox, QTabWidget, QTextEdit,
                             QHeaderView, QMessageBox, QFileDialog, QCheckBox, QWidget)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont

from analysis.parametric_study import ParametricStudy, ParameterType, ParameterRange


class ParametricStudyDialog(QDialog):
    """Dialog for setting up and running parametric studies"""

    def __init__(self, project_manager, solver_manager, parent=None):
        super().__init__(parent)
        self.project_manager = project_manager
        self.solver_manager = solver_manager

        self.parametric_study = ParametricStudy(project_manager, solver_manager)
        self.setup_ui()
        self.connect_signals()

    def setup_ui(self):
        """Setup the dialog UI"""
        self.setWindowTitle("参数研究")
        self.setMinimumSize(800, 600)

        layout = QVBoxLayout(self)

        # Create tab widget
        tab_widget = QTabWidget()
        layout.addWidget(tab_widget)

        # Setup tab
        setup_tab = self._create_setup_tab()
        tab_widget.addTab(setup_tab, "参数设置")

        # Results tab
        results_tab = self._create_results_tab()
        tab_widget.addTab(results_tab, "结果分析")

        # Control buttons
        button_layout = QHBoxLayout()

        self.run_button = QPushButton("运行研究")
        self.stop_button = QPushButton("停止")
        self.stop_button.setEnabled(False)

        self.export_button = QPushButton("导出结果")
        self.export_button.setEnabled(False)

        self.close_button = QPushButton("关闭")

        button_layout.addWidget(self.run_button)
        button_layout.addWidget(self.stop_button)
        button_layout.addWidget(self.export_button)
        button_layout.addStretch()
        button_layout.addWidget(self.close_button)

        layout.addLayout(button_layout)

    def _create_setup_tab(self):
        """Create the parameter setup tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Study information
        info_group = QGroupBox("研究信息")
        info_layout = QGridLayout(info_group)

        info_layout.addWidget(QLabel("研究名称:"), 0, 0)
        self.study_name_edit = QLineEdit("参数研究_")
        info_layout.addWidget(self.study_name_edit, 0, 1)

        info_layout.addWidget(QLabel("描述:"), 1, 0)
        self.study_description_edit = QTextEdit()
        self.study_description_edit.setMaximumHeight(80)
        info_layout.addWidget(self.study_description_edit, 1, 1)

        layout.addWidget(info_group)

        # Parameter ranges table
        param_group = QGroupBox("参数范围")
        param_layout = QVBoxLayout(param_group)

        # Parameter table
        self.parameter_table = QTableWidget()
        self.parameter_table.setColumnCount(7)
        self.parameter_table.setHorizontalHeaderLabels([
            "参数名", "类型", "最小值", "最大值", "步数", "缩放", "操作"
        ])
        self.parameter_table.horizontalHeader().setStretchLastSection(True)
        param_layout.addWidget(self.parameter_table)

        # Add parameter button
        add_button_layout = QHBoxLayout()
        self.add_parameter_button = QPushButton("添加参数")
        add_button_layout.addWidget(self.add_parameter_button)
        add_button_layout.addStretch()
        param_layout.addLayout(add_button_layout)

        layout.addWidget(param_group)

        # Study summary
        summary_group = QGroupBox("研究摘要")
        summary_layout = QVBoxLayout(summary_group)

        self.summary_label = QLabel("总案例数: 0")
        summary_layout.addWidget(self.summary_label)

        layout.addWidget(summary_group)

        return widget

    def _create_results_tab(self):
        """Create the results analysis tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Progress section
        progress_group = QGroupBox("执行进度")
        progress_layout = QVBoxLayout(progress_group)

        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        progress_layout.addWidget(self.progress_bar)

        self.progress_label = QLabel("")
        progress_layout.addWidget(self.progress_label)

        layout.addWidget(progress_group)

        # Results table
        results_group = QGroupBox("结果")
        results_layout = QVBoxLayout(results_group)

        self.results_table = QTableWidget()
        self.results_table.setColumnCount(0)
        results_layout.addWidget(self.results_table)

        layout.addWidget(results_group)

        # Summary statistics
        stats_group = QGroupBox("统计摘要")
        stats_layout = QVBoxLayout(stats_group)

        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)
        self.stats_text.setMaximumHeight(120)
        stats_layout.addWidget(self.stats_text)

        layout.addWidget(stats_group)

        return widget

    def connect_signals(self):
        """Connect signals to slots"""
        self.run_button.clicked.connect(self.run_study)
        self.stop_button.clicked.connect(self.stop_study)
        self.export_button.clicked.connect(self.export_results)
        self.close_button.clicked.connect(self.close)

        self.add_parameter_button.clicked.connect(self.add_parameter)

        # Connect parametric study signals
        self.parametric_study.study_started.connect(self.on_study_started)
        self.parametric_study.study_progress.connect(self.on_study_progress)
        self.parametric_study.study_finished.connect(self.on_study_finished)
        self.parametric_study.study_error.connect(self.on_study_error)

    def add_parameter(self):
        """Add a new parameter to the table"""
        row = self.parameter_table.rowCount()
        self.parameter_table.insertRow(row)

        # Parameter name
        name_edit = QLineEdit(f"参数_{row + 1}")
        self.parameter_table.setCellWidget(row, 0, name_edit)

        # Parameter type
        type_combo = QComboBox()
        type_combo.addItems([
            "材料属性", "几何", "载荷", "表面", "求解器"
        ])
        self.parameter_table.setCellWidget(row, 1, type_combo)

        # Min value
        min_spin = QDoubleSpinBox()
        min_spin.setRange(-1e12, 1e12)
        min_spin.setValue(0.0)
        self.parameter_table.setCellWidget(row, 2, min_spin)

        # Max value
        max_spin = QDoubleSpinBox()
        max_spin.setRange(-1e12, 1e12)
        max_spin.setValue(1.0)
        self.parameter_table.setCellWidget(row, 3, max_spin)

        # Steps
        steps_spin = QSpinBox()
        steps_spin.setRange(2, 100)
        steps_spin.setValue(5)
        self.parameter_table.setCellWidget(row, 4, steps_spin)

        # Scale type
        scale_combo = QComboBox()
        scale_combo.addItems(["线性", "对数"])
        self.parameter_table.setCellWidget(row, 5, scale_combo)

        # Remove button
        remove_button = QPushButton("删除")
        remove_button.clicked.connect(lambda: self.remove_parameter(row))
        self.parameter_table.setCellWidget(row, 6, remove_button)

        # Update summary
        self.update_study_summary()

    def remove_parameter(self, row: int):
        """Remove a parameter from the table"""
        self.parameter_table.removeRow(row)
        self.update_study_summary()

    def update_study_summary(self):
        """Update the study summary based on current parameters"""
        total_cases = self.calculate_total_cases()
        self.summary_label.setText(f"总案例数: {total_cases}")

    def calculate_total_cases(self) -> int:
        """Calculate total number of parameter combinations"""
        total = 1
        for row in range(self.parameter_table.rowCount()):
            steps_widget = self.parameter_table.cellWidget(row, 4)
            if steps_widget:
                total *= steps_widget.value()
        return total

    def get_parameter_ranges(self) -> list:
        """Get parameter ranges from the table"""
        parameter_ranges = []

        for row in range(self.parameter_table.rowCount()):
            name_widget = self.parameter_table.cellWidget(row, 0)
            type_widget = self.parameter_table.cellWidget(row, 1)
            min_widget = self.parameter_table.cellWidget(row, 2)
            max_widget = self.parameter_table.cellWidget(row, 3)
            steps_widget = self.parameter_table.cellWidget(row, 4)
            scale_widget = self.parameter_table.cellWidget(row, 5)

            if not all([name_widget, type_widget, min_widget, max_widget, steps_widget, scale_widget]):
                continue

            # Map UI types to ParameterType
            type_mapping = {
                "材料属性": ParameterType.MATERIAL_PROPERTY,
                "几何": ParameterType.GEOMETRY,
                "载荷": ParameterType.LOADING,
                "表面": ParameterType.SURFACE,
                "求解器": ParameterType.SOLVER
            }

            param_range = ParameterRange(
                name=name_widget.text(),
                param_type=type_mapping[type_widget.currentText()],
                min_value=min_widget.value(),
                max_value=max_widget.value(),
                steps=steps_widget.value(),
                scale_type="logarithmic" if scale_widget.currentText() == "对数" else "linear"
            )

            parameter_ranges.append(param_range)

        return parameter_ranges

    def run_study(self):
        """Run the parametric study"""
        # Validate inputs
        if self.parameter_table.rowCount() == 0:
            QMessageBox.warning(self, "警告", "请至少添加一个参数")
            return

        # Get base configuration from current project
        base_config = self.get_base_configuration()
        if not base_config:
            QMessageBox.warning(self, "警告", "无法获取基础配置")
            return

        # Get parameter ranges
        parameter_ranges = self.get_parameter_ranges()

        # Create study
        study_name = self.study_name_edit.text() or "参数研究"
        self.parametric_study.create_study(study_name, base_config, parameter_ranges)

        # Run study
        if not self.parametric_study.run_study():
            QMessageBox.critical(self, "错误", "无法启动参数研究")

    def get_base_configuration(self) -> dict:
        """Get base configuration from current project"""
        # This would extract the current project configuration
        # For now, return a basic configuration
        return {
            "materials": [
                {
                    "name": "材料1",
                    "elastic_modulus": 200e9,
                    "poisson_ratio": 0.3,
                    "material_type": "elastic"
                }
            ],
            "loading": {
                "applied_force": 1000.0
            },
            "solver": {
                "tolerance": 1e-6,
                "max_iterations": 100
            }
        }

    def stop_study(self):
        """Stop the running study"""
        self.parametric_study.stop_study()

    def export_results(self):
        """Export results to file"""
        if not self.parametric_study.results:
            QMessageBox.warning(self, "警告", "没有结果可导出")
            return

        filepath, _ = QFileDialog.getSaveFileName(
            self, "导出结果", "", "CSV文件 (*.csv);;JSON文件 (*.json)")

        if filepath:
            if filepath.endswith('.csv'):
                # Export as CSV
                df = self.parametric_study.get_results_dataframe()
                if not df.empty:
                    df.to_csv(filepath, index=False)
                    QMessageBox.information(self, "成功", f"结果已导出到 {filepath}")
                else:
                    QMessageBox.warning(self, "警告", "没有成功的结果可导出")
            else:
                # Export as JSON
                if self.parametric_study.save_results(filepath):
                    QMessageBox.information(self, "成功", f"结果已导出到 {filepath}")
                else:
                    QMessageBox.critical(self, "错误", "导出失败")

    def on_study_started(self):
        """Handle study start"""
        self.run_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.progress_label.setText("研究已开始...")

    def on_study_progress(self, current: int, total: int):
        """Handle study progress"""
        progress = int((current / total) * 100)
        self.progress_bar.setValue(progress)
        self.progress_label.setText(f"进度: {current}/{total} ({progress}%)")

    def on_study_finished(self, results: list):
        """Handle study completion"""
        self.run_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.export_button.setEnabled(True)
        self.progress_label.setText("研究已完成")

        # Update results table
        self.update_results_table()

        # Update statistics
        self.update_statistics()

        QMessageBox.information(self, "完成", f"参数研究已完成，共运行 {len(results)} 个案例")

    def on_study_error(self, error_message: str):
        """Handle study errors"""
        self.run_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.progress_label.setText(f"错误: {error_message}")

        QMessageBox.critical(self, "错误", error_message)

    def update_results_table(self):
        """Update the results table with study results"""
        df = self.parametric_study.get_results_dataframe()

        if df.empty:
            self.results_table.setRowCount(0)
            self.results_table.setColumnCount(0)
            return

        # Set up table
        self.results_table.setRowCount(len(df))
        self.results_table.setColumnCount(len(df.columns))
        self.results_table.setHorizontalHeaderLabels(df.columns.tolist())

        # Populate table
        for row_idx, (_, row) in enumerate(df.iterrows()):
            for col_idx, value in enumerate(row):
                item = QTableWidgetItem(str(value))
                self.results_table.setItem(row_idx, col_idx, item)

        # Resize columns to content
        self.results_table.resizeColumnsToContents()

    def update_statistics(self):
        """Update the statistics display"""
        summary = self.parametric_study.get_study_summary()

        if not summary:
            self.stats_text.setText("没有统计信息")
            return

        stats_text = f"""
总案例数: {summary['total_cases']}
成功案例: {summary['successful_cases']}
失败案例: {summary['failed_cases']}
成功率: {summary['success_rate']:.1%}
平均计算时间: {summary['average_computation_time']:.2f} 秒
        """.strip()

        self.stats_text.setText(stats_text)