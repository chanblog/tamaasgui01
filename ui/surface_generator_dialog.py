"""
Surface Generator Dialog for Tamaas GUI
Provides user interface for surface generation and configuration
"""

import numpy as np
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QComboBox, QSpinBox, QDoubleSpinBox,
                             QGroupBox, QTabWidget, QWidget, QSlider,
                             QProgressBar, QTextEdit, QFileDialog, QCheckBox,
                             QGridLayout, QFormLayout, QSplitter)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QFont
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from surface.surface_generator import SurfaceGenerator
from surface.surface_preview import SurfacePreviewWidget


class SurfaceGeneratorDialog(QDialog):
    """Dialog for surface generation configuration and preview"""

    surface_generated = pyqtSignal(dict)  # surface data

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("表面生成器")
        self.setModal(True)
        self.resize(1000, 700)

        # Initialize surface generator
        self.surface_generator = SurfaceGenerator()
        self.current_surface = None
        self.current_surface_data = None

        # Create UI
        self._create_widgets()
        self._create_layout()
        self._connect_signals()

        # Set default values
        self._set_default_values()

    def _create_widgets(self):
        """Create dialog widgets"""
        # Surface type selection
        self.surface_type_combo = QComboBox()
        self.surface_type_combo.addItems([
            "分形表面",
            "高斯随机表面",
            "从文件导入"
        ])

        # Tabs for different surface types
        self.parameter_tabs = QTabWidget()

        # Fractal surface tab
        self.fractal_tab = QWidget()
        self._create_fractal_tab()

        # Gaussian surface tab
        self.gaussian_tab = QWidget()
        self._create_gaussian_tab()

        # Import tab
        self.import_tab = QWidget()
        self._create_import_tab()

        self.parameter_tabs.addTab(self.fractal_tab, "分形参数")
        self.parameter_tabs.addTab(self.gaussian_tab, "高斯参数")
        self.parameter_tabs.addTab(self.import_tab, "文件导入")

        # Preview widget
        self.preview_widget = SurfacePreviewWidget()

        # Statistics display
        self.stats_text = QTextEdit()
        self.stats_text.setMaximumHeight(150)
        self.stats_text.setReadOnly(True)
        self.stats_text.setFont(QFont("Consolas", 9))

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)

        # Buttons
        self.generate_button = QPushButton("生成表面")
        self.generate_button.setFont(QFont("", 10, QFont.Bold))
        self.apply_button = QPushButton("应用到项目")
        self.apply_button.setEnabled(False)
        self.cancel_button = QPushButton("取消")

    def _create_fractal_tab(self):
        """Create fractal surface parameter controls"""
        layout = QFormLayout(self.fractal_tab)

        # Grid size
        self.grid_size_spin = QSpinBox()
        self.grid_size_spin.setRange(64, 2048)
        self.grid_size_spin.setValue(512)
        self.grid_size_spin.setSingleStep(64)
        layout.addRow("网格尺寸:", self.grid_size_spin)

        # Hurst exponent
        self.hurst_spin = QDoubleSpinBox()
        self.hurst_spin.setRange(0.1, 1.0)
        self.hurst_spin.setValue(0.8)
        self.hurst_spin.setSingleStep(0.05)
        self.hurst_spin.setDecimals(2)
        layout.addRow("赫斯特指数:", self.hurst_spin)

        # RMS slope
        self.rms_slope_spin = QDoubleSpinBox()
        self.rms_slope_spin.setRange(0.01, 1.0)
        self.rms_slope_spin.setValue(0.1)
        self.rms_slope_spin.setSingleStep(0.01)
        self.rms_slope_spin.setDecimals(3)
        layout.addRow("RMS斜率:", self.rms_slope_spin)

        # Cutoff wavelength
        self.cutoff_spin = QSpinBox()
        self.cutoff_spin.setRange(1, 256)
        self.cutoff_spin.setValue(64)
        layout.addRow("截止波长:", self.cutoff_spin)

        # Random seed
        self.seed_spin = QSpinBox()
        self.seed_spin.setRange(0, 999999)
        self.seed_spin.setValue(42)
        self.seed_spin.setSpecialValueText("随机")
        layout.addRow("随机种子:", self.seed_spin)

        # Auto preview checkbox
        self.auto_preview_check = QCheckBox("自动预览")
        self.auto_preview_check.setChecked(True)
        layout.addRow(self.auto_preview_check)

    def _create_gaussian_tab(self):
        """Create Gaussian surface parameter controls"""
        layout = QFormLayout(self.gaussian_tab)

        # Grid size
        self.gauss_grid_size_spin = QSpinBox()
        self.gauss_grid_size_spin.setRange(64, 2048)
        self.gauss_grid_size_spin.setValue(512)
        self.gauss_grid_size_spin.setSingleStep(64)
        layout.addRow("网格尺寸:", self.gauss_grid_size_spin)

        # RMS height
        self.rms_height_spin = QDoubleSpinBox()
        self.rms_height_spin.setRange(0.01, 100.0)
        self.rms_height_spin.setValue(1.0)
        self.rms_height_spin.setSingleStep(0.1)
        self.rms_height_spin.setDecimals(3)
        layout.addRow("RMS高度:", self.rms_height_spin)

        # Correlation length
        self.correlation_length_spin = QDoubleSpinBox()
        self.correlation_length_spin.setRange(1.0, 200.0)
        self.correlation_length_spin.setValue(32.0)
        self.correlation_length_spin.setSingleStep(1.0)
        self.correlation_length_spin.setDecimals(1)
        layout.addRow("相关长度:", self.correlation_length_spin)

        # Random seed
        self.gauss_seed_spin = QSpinBox()
        self.gauss_seed_spin.setRange(0, 999999)
        self.gauss_seed_spin.setValue(42)
        self.gauss_seed_spin.setSpecialValueText("随机")
        layout.addRow("随机种子:", self.gauss_seed_spin)

        # Auto preview checkbox
        self.gauss_auto_preview_check = QCheckBox("自动预览")
        self.gauss_auto_preview_check.setChecked(True)
        layout.addRow(self.gauss_auto_preview_check)

    def _create_import_tab(self):
        """Create file import controls"""
        layout = QVBoxLayout(self.import_tab)

        # File selection
        file_layout = QHBoxLayout()
        self.file_path_edit = QLabel("未选择文件")
        self.browse_button = QPushButton("浏览...")
        file_layout.addWidget(QLabel("文件路径:"))
        file_layout.addWidget(self.file_path_edit, 1)
        file_layout.addWidget(self.browse_button)
        layout.addLayout(file_layout)

        # File format info
        format_label = QLabel("支持的格式: .txt, .dat, .npy")
        format_label.setStyleSheet("color: #666; font-style: italic;")
        layout.addWidget(format_label)

        # Import options
        options_group = QGroupBox("导入选项")
        options_layout = QFormLayout(options_group)

        self.auto_scale_check = QCheckBox("自动缩放")
        self.auto_scale_check.setChecked(True)
        options_layout.addRow(self.auto_scale_check)

        self.center_data_check = QCheckBox("数据中心化")
        self.center_data_check.setChecked(True)
        options_layout.addRow(self.center_data_check)

        layout.addWidget(options_group)
        layout.addStretch()

    def _create_layout(self):
        """Create dialog layout"""
        main_layout = QVBoxLayout(self)

        # Surface type selection
        type_layout = QHBoxLayout()
        type_layout.addWidget(QLabel("表面类型:"))
        type_layout.addWidget(self.surface_type_combo)
        type_layout.addStretch()
        main_layout.addLayout(type_layout)

        # Main content area with splitter
        splitter = QSplitter(Qt.Horizontal)

        # Left panel - parameters
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.addWidget(self.parameter_tabs)
        left_layout.addWidget(self.stats_text)
        splitter.addWidget(left_panel)

        # Right panel - preview
        splitter.addWidget(self.preview_widget)
        splitter.setSizes([400, 600])

        main_layout.addWidget(splitter)

        # Progress bar
        main_layout.addWidget(self.progress_bar)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(self.generate_button)
        button_layout.addWidget(self.apply_button)
        button_layout.addWidget(self.cancel_button)
        main_layout.addLayout(button_layout)

    def _connect_signals(self):
        """Connect signals to slots"""
        # Surface type change
        self.surface_type_combo.currentIndexChanged.connect(self._on_surface_type_changed)

        # Parameter changes for auto-preview
        self.hurst_spin.valueChanged.connect(self._on_fractal_param_changed)
        self.rms_slope_spin.valueChanged.connect(self._on_fractal_param_changed)
        self.cutoff_spin.valueChanged.connect(self._on_fractal_param_changed)
        self.seed_spin.valueChanged.connect(self._on_fractal_param_changed)
        self.grid_size_spin.valueChanged.connect(self._on_fractal_param_changed)

        self.rms_height_spin.valueChanged.connect(self._on_gaussian_param_changed)
        self.correlation_length_spin.valueChanged.connect(self._on_gaussian_param_changed)
        self.gauss_seed_spin.valueChanged.connect(self._on_gaussian_param_changed)
        self.gauss_grid_size_spin.valueChanged.connect(self._on_gaussian_param_changed)

        # File import
        self.browse_button.clicked.connect(self._browse_file)

        # Buttons
        self.generate_button.clicked.connect(self._generate_surface)
        self.apply_button.clicked.connect(self._apply_surface)
        self.cancel_button.clicked.connect(self.reject)

        # Surface generator signals
        self.surface_generator.surface_generated.connect(self._on_surface_generated)
        self.surface_generator.surface_analysis_complete.connect(self._on_analysis_complete)
        self.surface_generator.generation_progress.connect(self._update_progress)

    def _set_default_values(self):
        """Set default parameter values"""
        self._on_surface_type_changed(0)

    def _on_surface_type_changed(self, index):
        """Handle surface type change"""
        # Enable appropriate tab
        self.parameter_tabs.setCurrentIndex(index)

        # Update apply button state
        self.apply_button.setEnabled(self.current_surface is not None)

    def _on_fractal_param_changed(self):
        """Handle fractal parameter change"""
        if self.auto_preview_check.isChecked() and self.surface_type_combo.currentIndex() == 0:
            self._generate_surface()

    def _on_gaussian_param_changed(self):
        """Handle Gaussian parameter change"""
        if self.gauss_auto_preview_check.isChecked() and self.surface_type_combo.currentIndex() == 1:
            self._generate_surface()

    def _browse_file(self):
        """Browse for surface file"""
        filepath, _ = QFileDialog.getOpenFileName(
            self, "选择表面文件", "",
            "表面文件 (*.txt *.dat *.npy);;所有文件 (*)"
        )

        if filepath:
            self.file_path_edit.setText(filepath)
            self._generate_surface()

    def _generate_surface(self):
        """Generate surface based on current parameters"""
        try:
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(0)
            self.generate_button.setEnabled(False)

            surface_type = self.surface_type_combo.currentIndex()

            if surface_type == 0:  # Fractal
                params = {
                    'shape': [self.grid_size_spin.value(), self.grid_size_spin.value()],
                    'hurst': self.hurst_spin.value(),
                    'rms_slope': self.rms_slope_spin.value(),
                    'cutoff': self.cutoff_spin.value(),
                    'seed': None if self.seed_spin.specialValueText() else self.seed_spin.value()
                }
                self.surface_generator.generate_fractal_surface(params)

            elif surface_type == 1:  # Gaussian
                params = {
                    'shape': [self.gauss_grid_size_spin.value(), self.gauss_grid_size_spin.value()],
                    'rms_height': self.rms_height_spin.value(),
                    'correlation_length': self.correlation_length_spin.value(),
                    'seed': None if self.gauss_seed_spin.specialValueText() else self.gauss_seed_spin.value()
                }
                self.surface_generator.generate_gaussian_surface(params)

            elif surface_type == 2:  # Import
                filepath = self.file_path_edit.text()
                if filepath and filepath != "未选择文件":
                    self.surface_generator.import_surface_from_file(filepath)
                else:
                    self._show_error("请选择要导入的文件")

        except Exception as e:
            self._show_error(f"生成表面失败: {e}")
            self._on_generation_complete()

    def _on_surface_generated(self, surface_data):
        """Handle surface generation completion"""
        self.current_surface_data = surface_data
        self.current_surface = surface_data['topography']

        # Update preview
        self.preview_widget.update_surface(surface_data)

        # Update statistics
        self._update_statistics(surface_data)

        # Enable apply button
        self.apply_button.setEnabled(True)

        # Analyze surface
        self.surface_generator.analyze_surface(self.current_surface)

        self._on_generation_complete()

    def _on_analysis_complete(self, analysis_results):
        """Handle surface analysis completion"""
        # Additional statistics from analysis
        stats_text = self.stats_text.toPlainText()

        if 'statistics' in analysis_results:
            stats = analysis_results['statistics']
            stats_text += f"\n偏度: {stats.get('skewness', 0):.4f}"
            stats_text += f"\n峰度: {stats.get('kurtosis', 0):.4f}"

        self.stats_text.setText(stats_text)

    def _update_statistics(self, surface_data):
        """Update statistics display"""
        metadata = surface_data.get('metadata', {})

        stats_text = f"""表面统计信息:
================
RMS高度: {metadata.get('rms_height', 0):.6f}
RMS斜率: {metadata.get('rms_slope', 0):.6f}
最小高度: {metadata.get('min_height', 0):.6f}
最大高度: {metadata.get('max_height', 0):.6f}
平均高度: {metadata.get('mean_height', 0):.6f}
"""

        self.stats_text.setText(stats_text)

    def _update_progress(self, progress):
        """Update progress bar"""
        self.progress_bar.setValue(int(progress))

    def _on_generation_complete(self):
        """Handle generation completion"""
        self.progress_bar.setVisible(False)
        self.generate_button.setEnabled(True)

    def _apply_surface(self):
        """Apply generated surface to project"""
        if self.current_surface_data:
            self.surface_generated.emit(self.current_surface_data)
            self.accept()

    def _show_error(self, message):
        """Show error message"""
        self.stats_text.setText(f"错误: {message}")
        self.stats_text.setStyleSheet("color: red; background-color: #ffe6e6;")

    def get_surface_data(self):
        """Get current surface data"""
        return self.current_surface_data