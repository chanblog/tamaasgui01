"""
Template Selection Dialog for Tamaas GUI
Provides UI for selecting and creating projects from templates
"""

from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QGridLayout,
                             QLabel, QLineEdit, QComboBox, QPushButton,
                             QListWidget, QListWidgetItem, QTextEdit,
                             QGroupBox, QTabWidget, QScrollArea, QWidget,
                             QMessageBox, QCheckBox, QFrame)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QFont, QPixmap, QIcon

from templates.project_templates import CaseLibrary, TemplateCategory, ProjectTemplate


class TemplateCard(QFrame):
    """Custom widget for displaying template information"""

    def __init__(self, template: ProjectTemplate, parent=None):
        super().__init__(parent)
        self.template = template
        self.setup_ui()

    def setup_ui(self):
        """Setup the template card UI"""
        self.setFrameStyle(QFrame.Box)
        self.setLineWidth(1)
        self.setMinimumHeight(120)
        self.setMaximumHeight(150)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)

        # Template name
        name_label = QLabel(self.template.name)
        name_label.setFont(QFont("", 12, QFont.Bold))
        layout.addWidget(name_label)

        # Category
        category_label = QLabel(f"类别: {self._get_category_display_name(self.template.category)}")
        category_label.setStyleSheet("color: #666;")
        layout.addWidget(category_label)

        # Description
        desc_label = QLabel(self.template.description)
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet("color: #444;")
        layout.addWidget(desc_label)

        # Tags
        if self.template.tags:
            tags_label = QLabel(f"标签: {', '.join(self.template.tags)}")
            tags_label.setStyleSheet("color: #888; font-size: 10px;")
            layout.addWidget(tags_label)

        layout.addStretch()

    def _get_category_display_name(self, category: TemplateCategory) -> str:
        """Get display name for template category"""
        category_names = {
            TemplateCategory.BASIC_CONTACT: "基础接触",
            TemplateCategory.ROUGH_SURFACE: "粗糙表面",
            TemplateCategory.ELASTOPLASTIC: "弹塑性",
            TemplateCategory.ADHESIVE: "粘着接触",
            TemplateCategory.FRICTIONAL: "摩擦接触",
            TemplateCategory.INDUSTRIAL: "工业应用"
        }
        return category_names.get(category, str(category))


class TemplateSelectionDialog(QDialog):
    """Dialog for selecting project templates"""

    def __init__(self, project_manager, parent=None):
        super().__init__(parent)
        self.project_manager = project_manager
        self.case_library = CaseLibrary()
        self.selected_template = None

        self.setup_ui()
        self.load_templates()

    def setup_ui(self):
        """Setup the dialog UI"""
        self.setWindowTitle("项目模板")
        self.setMinimumSize(900, 600)

        layout = QVBoxLayout(self)

        # Search and filter section
        filter_layout = QHBoxLayout()

        # Search box
        filter_layout.addWidget(QLabel("搜索:"))
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("搜索模板...")
        self.search_edit.textChanged.connect(self.filter_templates)
        filter_layout.addWidget(self.search_edit)

        # Category filter
        filter_layout.addWidget(QLabel("类别:"))
        self.category_combo = QComboBox()
        self.category_combo.addItem("所有类别", None)
        for category in self.case_library.get_template_categories():
            display_name = self._get_category_display_name(category)
            self.category_combo.addItem(display_name, category)
        self.category_combo.currentIndexChanged.connect(self.filter_templates)
        filter_layout.addWidget(self.category_combo)

        # Tag filter
        filter_layout.addWidget(QLabel("标签:"))
        self.tag_combo = QComboBox()
        self.tag_combo.addItem("所有标签", None)
        for tag in self.case_library.get_popular_tags():
            self.tag_combo.addItem(tag, tag)
        self.tag_combo.currentIndexChanged.connect(self.filter_templates)
        filter_layout.addWidget(self.tag_combo)

        filter_layout.addStretch()
        layout.addLayout(filter_layout)

        # Template display area
        self.template_scroll = QScrollArea()
        self.template_widget = QWidget()
        self.template_layout = QGridLayout(self.template_widget)
        self.template_scroll.setWidget(self.template_widget)
        self.template_scroll.setWidgetResizable(True)
        layout.addWidget(self.template_scroll)

        # Template details section
        details_group = QGroupBox("模板详情")
        details_layout = QVBoxLayout(details_group)

        self.details_text = QTextEdit()
        self.details_text.setReadOnly(True)
        self.details_text.setMaximumHeight(150)
        details_layout.addWidget(self.details_text)

        layout.addWidget(details_group)

        # Project name section
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel("项目名称:"))
        self.project_name_edit = QLineEdit()
        self.project_name_edit.setPlaceholderText("输入项目名称...")
        name_layout.addWidget(self.project_name_edit)
        layout.addLayout(name_layout)

        # Control buttons
        button_layout = QHBoxLayout()

        self.create_button = QPushButton("创建项目")
        self.create_button.setEnabled(False)
        self.create_button.clicked.connect(self.create_project)

        self.cancel_button = QPushButton("取消")
        self.cancel_button.clicked.connect(self.reject)

        button_layout.addWidget(self.create_button)
        button_layout.addStretch()
        button_layout.addWidget(self.cancel_button)

        layout.addLayout(button_layout)

    def _get_category_display_name(self, category: TemplateCategory) -> str:
        """Get display name for template category"""
        category_names = {
            TemplateCategory.BASIC_CONTACT: "基础接触",
            TemplateCategory.ROUGH_SURFACE: "粗糙表面",
            TemplateCategory.ELASTOPLASTIC: "弹塑性",
            TemplateCategory.ADHESIVE: "粘着接触",
            TemplateCategory.FRICTIONAL: "摩擦接触",
            TemplateCategory.INDUSTRIAL: "工业应用"
        }
        return category_names.get(category, str(category))

    def load_templates(self):
        """Load and display templates"""
        self.templates = self.case_library.get_all_templates()
        self.display_templates(self.templates)

    def display_templates(self, templates: list):
        """Display templates in the grid layout"""
        # Clear existing templates
        for i in reversed(range(self.template_layout.count())):
            widget = self.template_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        # Add templates in grid
        row, col = 0, 0
        max_cols = 3

        for template in templates:
            card = TemplateCard(template)
            card.setCursor(Qt.PointingHandCursor)
            card.mousePressEvent = lambda event, t=template: self.select_template(t)

            self.template_layout.addWidget(card, row, col)

            col += 1
            if col >= max_cols:
                col = 0
                row += 1

    def filter_templates(self):
        """Filter templates based on search and filter criteria"""
        search_text = self.search_edit.text().lower()
        selected_category = self.category_combo.currentData()
        selected_tag = self.tag_combo.currentData()

        filtered_templates = []

        for template in self.templates:
            # Search filter
            if search_text and not (
                search_text in template.name.lower() or
                search_text in template.description.lower() or
                any(search_text in tag.lower() for tag in template.tags)
            ):
                continue

            # Category filter
            if selected_category and template.category != selected_category:
                continue

            # Tag filter
            if selected_tag and selected_tag not in template.tags:
                continue

            filtered_templates.append(template)

        self.display_templates(filtered_templates)

    def select_template(self, template: ProjectTemplate):
        """Select a template and show details"""
        self.selected_template = template

        # Update details
        details_text = f"""
<h3>{template.name}</h3>
<p><strong>类别:</strong> {self._get_category_display_name(template.category)}</p>
<p><strong>描述:</strong> {template.description}</p>
<p><strong>标签:</strong> {', '.join(template.tags) if template.tags else '无'}</p>

<h4>配置概览:</h4>
<ul>
"""

        # Add configuration overview
        config = template.configuration
        if "materials" in config:
            details_text += f"<li>材料数量: {len(config['materials'])}</li>"
        if "geometry" in config:
            details_text += f"<li>几何类型: {config['geometry'].get('type', '未知')}</li>"
        if "loading" in config:
            details_text += f"<li>载荷类型: {', '.join(config['loading'].keys())}</li>"

        details_text += "</ul>"

        self.details_text.setHtml(details_text)

        # Enable create button
        self.create_button.setEnabled(True)

        # Suggest project name
        if not self.project_name_edit.text():
            self.project_name_edit.setText(f"基于{template.name}的项目")

    def create_project(self):
        """Create a new project from the selected template"""
        if not self.selected_template:
            QMessageBox.warning(self, "警告", "请选择一个模板")
            return

        project_name = self.project_name_edit.text().strip()
        if not project_name:
            QMessageBox.warning(self, "警告", "请输入项目名称")
            return

        # Create project from template
        project_data = self.case_library.create_project_from_template(
            self.selected_template, project_name
        )

        # Update project manager
        self.project_manager.project_data = project_data
        self.project_manager.current_project_path = None
        self.project_manager.is_modified = True
        self.project_manager.project_modified.emit()

        QMessageBox.information(
            self,
            "成功",
            f"项目 '{project_name}' 已从模板创建成功"
        )

        self.accept()

    def get_selected_template(self) -> ProjectTemplate:
        """Get the selected template"""
        return self.selected_template