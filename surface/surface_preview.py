"""
Surface Preview Widget for Tamaas GUI
Provides real-time surface visualization
"""

import numpy as np
from typing import Dict, Any
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QGroupBox, QFormLayout, QSpinBox,
                             QDoubleSpinBox, QComboBox, QCheckBox, QSlider,
                             QProgressBar, QSplitter)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QPixmap, QImage
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class SurfacePreviewWidget(QWidget):
    """Widget for previewing generated surfaces"""

    # Signals
    surface_parameters_changed = pyqtSignal(dict)
    preview_requested = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.surface_generator = None
        self.current_surface = None

        self._create_widgets()
        self._create_layout()
        self._connect_signals()

    def _create_widgets(self):
        """Create preview widgets"""
        # Surface type selection
        self.surface_type_combo = QComboBox()
        self.surface_type_combo.addItems(["分形表面", "高斯表面", "导入表面"])

        # Grid parameters
        self.grid_size_x_spin = QSpinBox()
        self.grid_size_x_spin.setRange(64, 2048)
        self.grid_size_x_spin.setValue(512)

        self.grid_size_y_spin = QSpinBox()
        self.grid_size_y_spin.setRange(64, 2048)
        self.grid_size_y_spin.setValue(512)

        # Fractal parameters
        self.hurst_spin = QDoubleSpinBox()
        self.hurst_spin.setRange(0.1, 1.0)
        self.hurst_spin.setValue(0.8)
        self.hurst_spin.setSingleStep(0.05)

        self.rms_slope_spin = QDoubleSpinBox()
        self.rms_slope_spin.setRange(0.001, 1.0)
        self.rms_slope_spin.setValue(0.1)
        self.rms_slope_spin.setSingleStep(0.01)

        self.cutoff_spin = QSpinBox()
        self.cutoff_spin.setRange(1, 512)
        self.cutoff_spin.setValue(64)

        # Gaussian parameters
        self.rms_height_spin = QDoubleSpinBox()
        self.rms_height_spin.setRange(0.001, 10.0)
        self.rms_height_spin.setValue(1.0)

        self.correlation_length_spin = QDoubleSpinBox()
        self.correlation_length_spin.setRange(1.0, 100.0)
        self.correlation_length_spin.setValue(32.0)

        # Random seed
        self.seed_spin = QSpinBox()
        self.seed_spin.setRange(0, 999999)
        self.seed_spin.setValue(42)
        self.seed_spin.setSpecialValueText("随机")

        # Preview controls
        self.preview_button = QPushButton("生成预览")
        self.apply_button = QPushButton("应用到项目")
        self.analyze_button = QPushButton("分析表面")

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)

        # Surface statistics
        self.stats_label = QLabel("表面统计信息将在此显示")
        self.stats_label.setWordWrap(True)

        # Matplotlib figure for surface visualization
        self.figure = Figure(figsize=(8, 6))
        self.canvas = FigureCanvas(self.figure)
        self._setup_plot()

    def _create_layout(self):
        """Create preview layout"""
        main_layout = QHBoxLayout(self)

        # Left panel - controls
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)

        # Surface type group
        type_group = QGroupBox("表面类型")
        type_layout = QFormLayout(type_group)
        type_layout.addRow("表面类型:", self.surface_type_combo)

        # Grid parameters group
        grid_group = QGroupBox("网格参数")
        grid_layout = QFormLayout(grid_group)
        grid_layout.addRow("X方向尺寸:", self.grid_size_x_spin)
        grid_layout.addRow("Y方向尺寸:", self.grid_size_y_spin)

        # Fractal parameters group
        self.fractal_group = QGroupBox("分形参数")
        fractal_layout = QFormLayout(self.fractal_group)
        fractal_layout.addRow("赫斯特指数:", self.hurst_spin)
        fractal_layout.addRow("RMS斜率:", self.rms_slope_spin)
        fractal_layout.addRow("截止波长:", self.cutoff_spin)

        # Gaussian parameters group
        self.gaussian_group = QGroupBox("高斯参数")
        gaussian_layout = QFormLayout(self.gaussian_group)
        gaussian_layout.addRow("RMS高度:", self.rms_height_spin)
        gaussian_layout.addRow("相关长度:", self.correlation_length_spin)

        # Random seed group
        seed_group = QGroupBox("随机性控制")
        seed_layout = QFormLayout(seed_group)
        seed_layout.addRow("随机种子:", self.seed_spin)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addWidget(self.preview_button)
        button_layout.addWidget(self.apply_button)
        button_layout.addWidget(self.analyze_button)

        # Statistics group
        stats_group = QGroupBox("表面统计")
        stats_layout = QVBoxLayout(stats_group)
        stats_layout.addWidget(self.stats_label)

        # Add all groups to left layout
        left_layout.addWidget(type_group)
        left_layout.addWidget(grid_group)
        left_layout.addWidget(self.fractal_group)
        left_layout.addWidget(self.gaussian_group)
        left_layout.addWidget(seed_group)
        left_layout.addLayout(button_layout)
        left_layout.addWidget(self.progress_bar)
        left_layout.addWidget(stats_group)
        left_layout.addStretch()

        # Right panel - visualization
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.addWidget(QLabel("表面预览"))
        right_layout.addWidget(self.canvas)

        # Splitter for resizable layout
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([400, 600])

        main_layout.addWidget(splitter)

        # Initially hide Gaussian parameters
        self._update_parameter_visibility()

    def _setup_plot(self):
        """Setup matplotlib plot for surface visualization"""
        self.figure.clear()
        self.ax = self.figure.add_subplot(111)

        # Create initial placeholder
        placeholder = np.zeros((10, 10))
        im = self.ax.imshow(placeholder, cmap='viridis', aspect='equal')
        self.ax.set_title("表面高度分布")
        self.ax.set_xlabel("X")
        self.ax.set_ylabel("Y")

        self.colorbar = self.figure.colorbar(im, ax=self.ax)
        self.colorbar.set_label("高度")

        self.canvas.draw()

    def _connect_signals(self):
        """Connect signals to slots"""
        self.surface_type_combo.currentTextChanged.connect(self._update_parameter_visibility)
        self.preview_button.clicked.connect(self._generate_preview)
        self.apply_button.clicked.connect(self._apply_to_project)
        self.analyze_button.clicked.connect(self._analyze_surface)

        # Connect parameter changes to real-time updates
        params = [
            self.grid_size_x_spin, self.grid_size_y_spin,
            self.hurst_spin, self.rms_slope_spin, self.cutoff_spin,
            self.rms_height_spin, self.correlation_length_spin,
            self.seed_spin
        ]

        for param in params:
            if hasattr(param, 'valueChanged'):
                param.valueChanged.connect(self._on_parameters_changed)

    def _update_parameter_visibility(self):
        """Show/hide parameter groups based on surface type"""
        surface_type = self.surface_type_combo.currentText()

        if surface_type == "分形表面":
            self.fractal_group.setVisible(True)
            self.gaussian_group.setVisible(False)
        elif surface_type == "高斯表面":
            self.fractal_group.setVisible(False)
            self.gaussian_group.setVisible(True)
        else:  # Import surface
            self.fractal_group.setVisible(False)
            self.gaussian_group.setVisible(False)

    def _on_parameters_changed(self):
        """Handle parameter changes"""
        params = self._get_current_parameters()
        self.surface_parameters_changed.emit(params)

    def _get_current_parameters(self) -> Dict[str, Any]:
        """Get current parameter values"""
        surface_type = self.surface_type_combo.currentText()

        params = {
            'type': surface_type,
            'shape': [self.grid_size_x_spin.value(), self.grid_size_y_spin.value()],
            'seed': self.seed_spin.value() if self.seed_spin.value() > 0 else None
        }

        if surface_type == "分形表面":
            params.update({
                'hurst': self.hurst_spin.value(),
                'rms_slope': self.rms_slope_spin.value(),
                'cutoff': self.cutoff_spin.value()
            })
        elif surface_type == "高斯表面":
            params.update({
                'rms_height': self.rms_height_spin.value(),
                'correlation_length': self.correlation_length_spin.value()
            })

        return params

    def _generate_preview(self):
        """Generate surface preview"""
        params = self._get_current_parameters()
        self.preview_requested.emit(params)

    def _apply_to_project(self):
        """Apply current surface to project"""
        if self.current_surface is not None:
            # This would be connected to the main project manager
            print("Applying surface to project")

    def _analyze_surface(self):
        """Analyze current surface"""
        if self.current_surface is not None and self.surface_generator:
            analysis_results = self.surface_generator.analyze_surface(self.current_surface)
            self._display_analysis_results(analysis_results)

    def update_preview(self, surface_data: Dict[str, Any]):
        """Update the surface preview with new data"""
        if surface_data is None:
            return

        self.current_surface = surface_data.get('topography')

        if self.current_surface is not None:
            # Update matplotlib plot
            self.ax.clear()
            im = self.ax.imshow(self.current_surface, cmap='viridis', aspect='equal')
            self.ax.set_title("表面高度分布")
            self.ax.set_xlabel("X")
            self.ax.set_ylabel("Y")

            # Update colorbar
            self.colorbar.update_normal(im)

            self.canvas.draw()

            # Update statistics
            metadata = surface_data.get('metadata', {})
            self._update_statistics_display(metadata)

    def update_surface(self, surface_data: Dict[str, Any]):
        """Alias for update_preview for compatibility"""
        self.update_preview(surface_data)

    def _update_statistics_display(self, stats: Dict[str, float]):
        """Update statistics display"""
        if not stats:
            return

        stats_text = f"""
        <b>表面统计信息:</b><br>
        RMS高度: {stats.get('rms_height', 0):.4f}<br>
        RMS斜率: {stats.get('rms_slope', 0):.4f}<br>
        偏度: {stats.get('skewness', 0):.4f}<br>
        峰度: {stats.get('kurtosis', 0):.4f}<br>
        最小高度: {stats.get('min_height', 0):.4f}<br>
        最大高度: {stats.get('max_height', 0):.4f}<br>
        平均高度: {stats.get('mean_height', 0):.4f}
        """

        self.stats_label.setText(stats_text)

    def _display_analysis_results(self, analysis_results: Dict[str, Any]):
        """Display detailed analysis results"""
        # This would show more detailed analysis in a separate dialog
        # For now, just update the basic statistics
        stats = analysis_results.get('statistics', {})
        self._update_statistics_display(stats)

    def set_surface_generator(self, generator):
        """Set the surface generator instance"""
        self.surface_generator = generator

    def show_progress(self, visible: bool):
        """Show or hide progress bar"""
        self.progress_bar.setVisible(visible)

    def set_progress(self, value: int):
        """Set progress bar value"""
        self.progress_bar.setValue(value)