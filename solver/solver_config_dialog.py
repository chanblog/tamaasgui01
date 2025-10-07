"""
Solver Configuration Dialog for Tamaas GUI
Provides UI for configuring solver parameters
"""

from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QGroupBox, QFormLayout, QSpinBox,
                             QDoubleSpinBox, QComboBox, QCheckBox, QTabWidget,
                             QTextEdit, QDialogButtonBox, QWidget)
from PyQt5.QtCore import Qt


class SolverConfigDialog(QDialog):
    """Dialog for configuring solver parameters"""

    def __init__(self, solver_manager, parent=None):
        super().__init__(parent)
        self.solver_manager = solver_manager
        self.current_config = solver_manager.get_solver_config()

        self.setWindowTitle("求解器配置")
        self.setMinimumWidth(600)

        self._create_widgets()
        self._create_layout()
        self._connect_signals()
        self._load_current_config()

    def _create_widgets(self):
        """Create configuration widgets"""
        # Solver type selection
        self.solver_type_combo = QComboBox()
        self.solver_type_combo.addItems([
            "FFT弹性接触",
            "FFT弹塑性接触",
            "边界元法",
            "有限元法"
        ])

        # Convergence parameters
        self.tolerance_spin = QDoubleSpinBox()
        self.tolerance_spin.setRange(1e-12, 1e-3)
        self.tolerance_spin.setValue(1e-6)
        self.tolerance_spin.setDecimals(12)
        self.tolerance_spin.setSingleStep(1e-6)

        self.max_iterations_spin = QSpinBox()
        self.max_iterations_spin.setRange(10, 10000)
        self.max_iterations_spin.setValue(1000)

        self.relaxation_spin = QDoubleSpinBox()
        self.relaxation_spin.setRange(0.1, 1.0)
        self.relaxation_spin.setValue(0.7)
        self.relaxation_spin.setSingleStep(0.05)

        # Contact type
        self.contact_type_combo = QComboBox()
        self.contact_type_combo.addItems([
            "法向接触",
            "切向接触",
            "粘滑接触",
            "滚动接触"
        ])

        # Friction parameters
        self.friction_coefficient_spin = QDoubleSpinBox()
        self.friction_coefficient_spin.setRange(0.0, 2.0)
        self.friction_coefficient_spin.setValue(0.0)
        self.friction_coefficient_spin.setSingleStep(0.05)

        # Output parameters
        self.output_frequency_spin = QSpinBox()
        self.output_frequency_spin.setRange(1, 1000)
        self.output_frequency_spin.setValue(10)

        # Units
        self.pressure_units_combo = QComboBox()
        self.pressure_units_combo.addItems(["Pa", "kPa", "MPa", "GPa"])
        self.pressure_units_combo.setCurrentText("MPa")

        self.length_units_combo = QComboBox()
        self.length_units_combo.addItems(["nm", "μm", "mm", "m"])
        self.length_units_combo.setCurrentText("mm")

        # Advanced options
        self.use_multigrid_check = QCheckBox("使用多重网格法")
        self.use_multigrid_check.setChecked(True)

        self.parallel_computation_check = QCheckBox("并行计算")
        self.parallel_computation_check.setChecked(False)

        # Buttons
        self.button_box = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel | QDialogButtonBox.RestoreDefaults
        )

    def _create_layout(self):
        """Create dialog layout"""
        main_layout = QVBoxLayout(self)

        # Tab widget for different configuration categories
        tab_widget = QTabWidget()

        # Basic settings tab
        basic_tab = QWidget()
        basic_layout = QFormLayout(basic_tab)

        basic_layout.addRow("求解器类型:", self.solver_type_combo)
        basic_layout.addRow("接触类型:", self.contact_type_combo)
        basic_layout.addRow("收敛容差:", self.tolerance_spin)
        basic_layout.addRow("最大迭代次数:", self.max_iterations_spin)
        basic_layout.addRow("松弛因子:", self.relaxation_spin)

        # Contact parameters tab
        contact_tab = QWidget()
        contact_layout = QFormLayout(contact_tab)

        contact_layout.addRow("摩擦系数:", self.friction_coefficient_spin)
        contact_layout.addRow("压力单位:", self.pressure_units_combo)
        contact_layout.addRow("长度单位:", self.length_units_combo)

        # Advanced settings tab
        advanced_tab = QWidget()
        advanced_layout = QVBoxLayout(advanced_tab)

        advanced_group = QGroupBox("高级选项")
        advanced_group_layout = QVBoxLayout(advanced_group)
        advanced_group_layout.addWidget(self.use_multigrid_check)
        advanced_group_layout.addWidget(self.parallel_computation_check)

        output_group = QGroupBox("输出设置")
        output_layout = QFormLayout(output_group)
        output_layout.addRow("输出频率:", self.output_frequency_spin)

        advanced_layout.addWidget(advanced_group)
        advanced_layout.addWidget(output_group)
        advanced_layout.addStretch()

        # Add tabs
        tab_widget.addTab(basic_tab, "基本设置")
        tab_widget.addTab(contact_tab, "接触参数")
        tab_widget.addTab(advanced_tab, "高级设置")

        main_layout.addWidget(tab_widget)
        main_layout.addWidget(self.button_box)

    def _connect_signals(self):
        """Connect signals to slots"""
        self.button_box.accepted.connect(self.accept)
        self.button_box.rejected.connect(self.reject)
        self.button_box.button(QDialogButtonBox.RestoreDefaults).clicked.connect(self._restore_defaults)

        # Connect parameter changes to validation
        self.tolerance_spin.valueChanged.connect(self._validate_parameters)
        self.max_iterations_spin.valueChanged.connect(self._validate_parameters)

    def _load_current_config(self):
        """Load current solver configuration"""
        config = self.current_config

        # Map solver types
        solver_type_map = {
            'fft_elastic': "FFT弹性接触",
            'fft_elastoplastic': "FFT弹塑性接触",
            'boundary_element': "边界元法",
            'finite_element': "有限元法"
        }

        contact_type_map = {
            'normal': "法向接触",
            'tangential': "切向接触",
            'stick_slip': "粘滑接触",
            'rolling': "滚动接触"
        }

        self.solver_type_combo.setCurrentText(
            solver_type_map.get(config.get('solver_type', 'fft_elastic'), "FFT弹性接触")
        )
        self.contact_type_combo.setCurrentText(
            contact_type_map.get(config.get('contact_type', 'normal'), "法向接触")
        )

        self.tolerance_spin.setValue(config.get('tolerance', 1e-6))
        self.max_iterations_spin.setValue(config.get('max_iterations', 1000))
        self.relaxation_spin.setValue(config.get('relaxation', 0.7))
        self.friction_coefficient_spin.setValue(config.get('friction_coefficient', 0.0))
        self.output_frequency_spin.setValue(config.get('output_frequency', 10))

        self.pressure_units_combo.setCurrentText(config.get('pressure_units', 'MPa'))
        self.length_units_combo.setCurrentText(config.get('length_units', 'mm'))

    def _validate_parameters(self):
        """Validate parameter values"""
        # Enable/disable OK button based on validation
        tolerance = self.tolerance_spin.value()
        max_iterations = self.max_iterations_spin.value()

        is_valid = (tolerance > 0) and (max_iterations > 0)
        self.button_box.button(QDialogButtonBox.Ok).setEnabled(is_valid)

    def _restore_defaults(self):
        """Restore default configuration"""
        default_config = self.solver_manager._get_default_config()
        self.current_config = default_config
        self._load_current_config()

    def get_configuration(self) -> dict:
        """Get current configuration from dialog"""
        # Map solver types back to internal representation
        solver_type_map = {
            "FFT弹性接触": 'fft_elastic',
            "FFT弹塑性接触": 'fft_elastoplastic',
            "边界元法": 'boundary_element',
            "有限元法": 'finite_element'
        }

        contact_type_map = {
            "法向接触": 'normal',
            "切向接触": 'tangential',
            "粘滑接触": 'stick_slip',
            "滚动接触": 'rolling'
        }

        config = {
            'solver_type': solver_type_map.get(self.solver_type_combo.currentText(), 'fft_elastic'),
            'contact_type': contact_type_map.get(self.contact_type_combo.currentText(), 'normal'),
            'tolerance': self.tolerance_spin.value(),
            'max_iterations': self.max_iterations_spin.value(),
            'relaxation': self.relaxation_spin.value(),
            'friction_coefficient': self.friction_coefficient_spin.value(),
            'output_frequency': self.output_frequency_spin.value(),
            'pressure_units': self.pressure_units_combo.currentText(),
            'length_units': self.length_units_combo.currentText(),
            'use_multigrid': self.use_multigrid_check.isChecked(),
            'parallel_computation': self.parallel_computation_check.isChecked()
        }

        return config

    def accept(self):
        """Accept configuration and close dialog"""
        if self._validate_parameters():
            super().accept()

    def reject(self):
        """Reject configuration changes"""
        super().reject()