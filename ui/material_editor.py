"""
Material Property Editor Dialog for Tamaas GUI
"""

from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
                             QLineEdit, QComboBox, QDoubleSpinBox, QLabel,
                             QPushButton, QGroupBox, QTextEdit, QMessageBox)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont

from core.project import Material


class MaterialEditorDialog(QDialog):
    """Dialog for editing material properties"""

    material_saved = pyqtSignal(Material)

    def __init__(self, material: Material = None, parent=None):
        super().__init__(parent)
        self.material = material or Material()
        self.is_new_material = material is None

        self.setWindowTitle("材料编辑器" if self.is_new_material else f"编辑材料: {material.name}")
        self.setMinimumWidth(500)
        self.setModal(True)

        self._create_widgets()
        self._create_layout()
        self._connect_signals()
        self._load_material_data()

    def _create_widgets(self):
        """Create dialog widgets"""
        # Basic info
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("输入材料名称")

        self.material_type_combo = QComboBox()
        self.material_type_combo.addItems(["弹性", "弹塑性"])

        # Elastic properties
        self.elastic_modulus_spin = QDoubleSpinBox()
        self.elastic_modulus_spin.setRange(1e6, 1e12)
        self.elastic_modulus_spin.setDecimals(0)
        self.elastic_modulus_spin.setSuffix(" Pa")

        self.poisson_ratio_spin = QDoubleSpinBox()
        self.poisson_ratio_spin.setRange(0.0, 0.5)
        self.poisson_ratio_spin.setDecimals(3)
        self.poisson_ratio_spin.setSingleStep(0.01)

        # Plastic properties (initially hidden)
        self.yield_stress_spin = QDoubleSpinBox()
        self.yield_stress_spin.setRange(0, 1e9)
        self.yield_stress_spin.setDecimals(0)
        self.yield_stress_spin.setSuffix(" Pa")

        self.hardening_modulus_spin = QDoubleSpinBox()
        self.hardening_modulus_spin.setRange(0, 1e9)
        self.hardening_modulus_spin.setDecimals(0)
        self.hardening_modulus_spin.setSuffix(" Pa")

        # Buttons
        self.save_button = QPushButton("保存")
        self.save_button.setDefault(True)
        self.cancel_button = QPushButton("取消")

        # Preview
        self.preview_text = QTextEdit()
        self.preview_text.setReadOnly(True)
        self.preview_text.setMaximumHeight(100)

    def _create_layout(self):
        """Create dialog layout"""
        layout = QVBoxLayout(self)

        # Basic info group
        basic_group = QGroupBox("基本信息")
        basic_layout = QFormLayout(basic_group)
        basic_layout.addRow("名称:", self.name_edit)
        basic_layout.addRow("材料类型:", self.material_type_combo)

        # Elastic properties group
        elastic_group = QGroupBox("弹性属性")
        elastic_layout = QFormLayout(elastic_group)
        elastic_layout.addRow("弹性模量 (E):", self.elastic_modulus_spin)
        elastic_layout.addRow("泊松比 (ν):", self.poisson_ratio_spin)

        # Plastic properties group
        self.plastic_group = QGroupBox("塑性属性")
        plastic_layout = QFormLayout(self.plastic_group)
        plastic_layout.addRow("屈服应力:", self.yield_stress_spin)
        plastic_layout.addRow("硬化模量:", self.hardening_modulus_spin)

        # Preview group
        preview_group = QGroupBox("预览")
        preview_layout = QVBoxLayout(preview_group)
        preview_layout.addWidget(self.preview_text)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.cancel_button)

        # Add all groups to main layout
        layout.addWidget(basic_group)
        layout.addWidget(elastic_group)
        layout.addWidget(self.plastic_group)
        layout.addWidget(preview_group)
        layout.addLayout(button_layout)

        # Initially hide plastic properties for elastic materials
        self._update_plastic_visibility()

    def _connect_signals(self):
        """Connect signals to slots"""
        self.material_type_combo.currentTextChanged.connect(self._on_material_type_changed)
        self.name_edit.textChanged.connect(self._update_preview)
        self.elastic_modulus_spin.valueChanged.connect(self._update_preview)
        self.poisson_ratio_spin.valueChanged.connect(self._update_preview)
        self.yield_stress_spin.valueChanged.connect(self._update_preview)
        self.hardening_modulus_spin.valueChanged.connect(self._update_preview)

        self.save_button.clicked.connect(self._save_material)
        self.cancel_button.clicked.connect(self.reject)

    def _load_material_data(self):
        """Load current material data into form"""
        self.name_edit.setText(self.material.name)

        # Set material type
        if self.material.material_type == "elastoplastic":
            self.material_type_combo.setCurrentText("弹塑性")
        else:
            self.material_type_combo.setCurrentText("弹性")

        # Set elastic properties
        self.elastic_modulus_spin.setValue(self.material.elastic_modulus)
        self.poisson_ratio_spin.setValue(self.material.poisson_ratio)

        # Set plastic properties
        self.yield_stress_spin.setValue(self.material.yield_stress)
        self.hardening_modulus_spin.setValue(self.material.hardening_modulus)

        self._update_preview()

    def _on_material_type_changed(self, material_type: str):
        """Handle material type change"""
        self._update_plastic_visibility()
        self._update_preview()

    def _update_plastic_visibility(self):
        """Show/hide plastic properties based on material type"""
        is_elastoplastic = self.material_type_combo.currentText() == "弹塑性"
        self.plastic_group.setVisible(is_elastoplastic)

    def _update_preview(self):
        """Update material preview"""
        name = self.name_edit.text().strip() or "未命名材料"
        material_type = self.material_type_combo.currentText()
        elastic_modulus = self.elastic_modulus_spin.value()
        poisson_ratio = self.poisson_ratio_spin.value()

        preview_text = f"名称: {name}\n"
        preview_text += f"类型: {material_type}\n"
        preview_text += f"弹性模量: {elastic_modulus:.0f} Pa\n"
        preview_text += f"泊松比: {poisson_ratio:.3f}"

        if material_type == "弹塑性":
            yield_stress = self.yield_stress_spin.value()
            hardening_modulus = self.hardening_modulus_spin.value()
            preview_text += f"\n屈服应力: {yield_stress:.0f} Pa"
            preview_text += f"\n硬化模量: {hardening_modulus:.0f} Pa"

        self.preview_text.setPlainText(preview_text)

    def _save_material(self):
        """Save material data"""
        # Validate inputs
        name = self.name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "错误", "请输入材料名称")
            self.name_edit.setFocus()
            return

        # Update material object
        self.material.name = name
        self.material.material_type = "elastoplastic" if self.material_type_combo.currentText() == "弹塑性" else "elastic"
        self.material.elastic_modulus = self.elastic_modulus_spin.value()
        self.material.poisson_ratio = self.poisson_ratio_spin.value()
        self.material.yield_stress = self.yield_stress_spin.value()
        self.material.hardening_modulus = self.hardening_modulus_spin.value()

        # Emit signal and close
        self.material_saved.emit(self.material)
        self.accept()

    def get_material(self) -> Material:
        """Get the edited material"""
        return self.material