"""
2D Result Visualizer for Tamaas GUI
Provides 2D visualization of solver results
"""

import numpy as np
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QGroupBox, QComboBox, QCheckBox,
                             QSplitter, QTabWidget)
from PyQt5.QtCore import Qt
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure


class ResultVisualizer(QWidget):
    """Widget for 2D visualization of solver results"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_results = None

        self._create_widgets()
        self._create_layout()
        self._connect_signals()

    def _create_widgets(self):
        """Create visualization widgets"""
        # Plot type selection
        self.plot_type_combo = QComboBox()
        self.plot_type_combo.addItems([
            "压力分布",
            "位移场",
            "应力场",
            "接触区域",
            "收敛历史"
        ])

        # View options
        self.show_contours_check = QCheckBox("显示等高线")
        self.show_contours_check.setChecked(True)

        self.show_colorbar_check = QCheckBox("显示颜色条")
        self.show_colorbar_check.setChecked(True)

        self.auto_scale_check = QCheckBox("自动缩放")
        self.auto_scale_check.setChecked(True)

        # Export buttons
        self.export_image_button = QPushButton("导出图像")
        self.export_data_button = QPushButton("导出数据")

        # Matplotlib figure
        self.figure = Figure(figsize=(10, 8))
        self.canvas = FigureCanvas(self.figure)
        self.toolbar = NavigationToolbar(self.canvas, self)

        # Statistics display
        self.stats_text = QLabel("统计信息将在此显示")
        self.stats_text.setWordWrap(True)
        self.stats_text.setAlignment(Qt.AlignTop)

    def _create_layout(self):
        """Create visualization layout"""
        main_layout = QHBoxLayout(self)

        # Left panel - controls
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)

        # Plot controls group
        controls_group = QGroupBox("绘图控制")
        controls_layout = QVBoxLayout(controls_group)

        controls_layout.addWidget(QLabel("绘图类型:"))
        controls_layout.addWidget(self.plot_type_combo)

        controls_layout.addWidget(self.show_contours_check)
        controls_layout.addWidget(self.show_colorbar_check)
        controls_layout.addWidget(self.auto_scale_check)

        controls_layout.addStretch()

        # Export group
        export_group = QGroupBox("导出")
        export_layout = QVBoxLayout(export_group)
        export_layout.addWidget(self.export_image_button)
        export_layout.addWidget(self.export_data_button)

        # Statistics group
        stats_group = QGroupBox("统计信息")
        stats_layout = QVBoxLayout(stats_group)
        stats_layout.addWidget(self.stats_text)

        # Add all groups to left layout
        left_layout.addWidget(controls_group)
        left_layout.addWidget(export_group)
        left_layout.addWidget(stats_group)
        left_layout.addStretch()

        # Right panel - visualization
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)

        right_layout.addWidget(self.toolbar)
        right_layout.addWidget(self.canvas)

        # Splitter for resizable layout
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([300, 700])

        main_layout.addWidget(splitter)

    def _connect_signals(self):
        """Connect signals to slots"""
        self.plot_type_combo.currentTextChanged.connect(self._update_plot)
        self.show_contours_check.stateChanged.connect(self._update_plot)
        self.show_colorbar_check.stateChanged.connect(self._update_plot)
        self.auto_scale_check.stateChanged.connect(self._update_plot)

        self.export_image_button.clicked.connect(self._export_image)
        self.export_data_button.clicked.connect(self._export_data)

    def update_results(self, results: dict):
        """Update visualization with new results"""
        self.current_results = results
        self._update_plot()
        self._update_statistics()

    def _update_plot(self):
        """Update the current plot"""
        if self.current_results is None:
            self._show_placeholder()
            return

        plot_type = self.plot_type_combo.currentText()

        self.figure.clear()
        ax = self.figure.add_subplot(111)

        if plot_type == "压力分布":
            self._plot_pressure_distribution(ax)
        elif plot_type == "位移场":
            self._plot_displacement_field(ax)
        elif plot_type == "应力场":
            self._plot_stress_field(ax)
        elif plot_type == "接触区域":
            self._plot_contact_area(ax)
        elif plot_type == "收敛历史":
            self._plot_convergence_history(ax)

        self.canvas.draw()

    def _plot_pressure_distribution(self, ax):
        """Plot pressure distribution"""
        pressure = self.current_results.get('pressure_distribution')
        if pressure is None:
            self._show_no_data_message(ax, "无压力分布数据")
            return

        im = ax.imshow(pressure, cmap='viridis', aspect='equal')
        ax.set_title("接触压力分布")
        ax.set_xlabel("X")
        ax.set_ylabel("Y")

        if self.show_colorbar_check.isChecked():
            self.figure.colorbar(im, ax=ax, label='压力 (Pa)')

        if self.show_contours_check.isChecked():
            ax.contour(pressure, colors='white', alpha=0.5)

    def _plot_displacement_field(self, ax):
        """Plot displacement field"""
        displacement = self.current_results.get('displacement_field')
        if displacement is None:
            self._show_no_data_message(ax, "无位移场数据")
            return

        im = ax.imshow(displacement, cmap='coolwarm', aspect='equal')
        ax.set_title("位移场")
        ax.set_xlabel("X")
        ax.set_ylabel("Y")

        if self.show_colorbar_check.isChecked():
            self.figure.colorbar(im, ax=ax, label='位移 (m)')

        if self.show_contours_check.isChecked():
            ax.contour(displacement, colors='black', alpha=0.3)

    def _plot_stress_field(self, ax):
        """Plot stress field"""
        stress = self.current_results.get('stress_field')
        if stress is None:
            self._show_no_data_message(ax, "无应力场数据")
            return

        im = ax.imshow(stress, cmap='hot', aspect='equal')
        ax.set_title("应力场")
        ax.set_xlabel("X")
        ax.set_ylabel("Y")

        if self.show_colorbar_check.isChecked():
            self.figure.colorbar(im, ax=ax, label='应力 (Pa)')

        if self.show_contours_check.isChecked():
            ax.contour(stress, colors='white', alpha=0.5)

    def _plot_contact_area(self, ax):
        """Plot contact area"""
        pressure = self.current_results.get('pressure_distribution')
        if pressure is None:
            self._show_no_data_message(ax, "无接触区域数据")
            return

        # Create binary contact mask
        contact_mask = pressure > 0

        im = ax.imshow(contact_mask, cmap='RdYlGn', aspect='equal')
        ax.set_title("接触区域")
        ax.set_xlabel("X")
        ax.set_ylabel("Y")

        contact_area = self.current_results.get('contact_area', 0)
        ax.text(0.02, 0.98, f'接触面积比: {contact_area:.4f}',
                transform=ax.transAxes, bbox=dict(boxstyle="round,pad=0.3",
                facecolor="white", alpha=0.8))

    def _plot_convergence_history(self, ax):
        """Plot convergence history"""
        convergence = self.current_results.get('convergence_history')
        if convergence is None:
            self._show_no_data_message(ax, "无收敛历史数据")
            return

        iterations = convergence.get('iterations', [])
        residuals = convergence.get('residuals', [])

        if not iterations or not residuals:
            self._show_no_data_message(ax, "无收敛历史数据")
            return

        ax.semilogy(iterations, residuals, 'b-o', linewidth=2, markersize=4)
        ax.set_title("收敛历史")
        ax.set_xlabel("迭代次数")
        ax.set_ylabel("残差")
        ax.grid(True, alpha=0.3)

        # Add final iteration info
        final_iter = iterations[-1] if iterations else 0
        final_residual = residuals[-1] if residuals else 0
        ax.text(0.02, 0.98, f'最终迭代: {final_iter}\n最终残差: {final_residual:.2e}',
                transform=ax.transAxes, bbox=dict(boxstyle="round,pad=0.3",
                facecolor="white", alpha=0.8))

    def _show_placeholder(self):
        """Show placeholder when no data is available"""
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.text(0.5, 0.5, "无结果数据\n请先运行求解器",
                horizontalalignment='center', verticalalignment='center',
                transform=ax.transAxes, fontsize=14, color='gray')
        ax.set_xticks([])
        ax.set_yticks([])
        self.canvas.draw()

    def _show_no_data_message(self, ax, message: str):
        """Show message when specific data is not available"""
        ax.text(0.5, 0.5, message,
                horizontalalignment='center', verticalalignment='center',
                transform=ax.transAxes, fontsize=12, color='red')
        ax.set_xticks([])
        ax.set_yticks([])

    def _update_statistics(self):
        """Update statistics display"""
        if self.current_results is None:
            self.stats_text.setText("无结果数据")
            return

        total_force = self.current_results.get('total_force', 0)
        mean_pressure = self.current_results.get('mean_pressure', 0)
        max_pressure = self.current_results.get('max_pressure', 0)
        contact_area = self.current_results.get('contact_area', 0)

        stats = self.current_results.get('solver_statistics', {})
        iterations = stats.get('iterations', 0)
        computation_time = stats.get('computation_time', 0)

        stats_text = f"""
        <b>求解结果统计:</b><br>
        总接触力: {total_force:.2f} N<br>
        平均压力: {mean_pressure:.2f} MPa<br>
        最大压力: {max_pressure:.2f} MPa<br>
        接触面积比: {contact_area:.4f}<br>
        <br>
        <b>求解器统计:</b><br>
        迭代次数: {iterations}<br>
        计算时间: {computation_time:.2f} 秒
        """

        self.stats_text.setText(stats_text)

    def _export_image(self):
        """Export current plot as image"""
        # This would open a file dialog and save the figure
        # For now, just log the action
        print("Export image functionality will be implemented")

    def _export_data(self):
        """Export current data"""
        # This would export the numerical data
        # For now, just log the action
        print("Export data functionality will be implemented")