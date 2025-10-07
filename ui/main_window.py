"""
Tamaas GUI Main Window
"""

import os
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QSplitter, QTreeWidget, QTableWidget, QTextEdit,
                             QMenuBar, QToolBar, QStatusBar, QAction,
                             QTreeWidgetItem, QHeaderView, QLabel, QFileDialog,
                             QMessageBox, QTableWidgetItem, QDialog, QTabWidget)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QIcon, QFont

from core.project import ProjectManager, Material
from core.app_model import ApplicationModel
from core.logger import GuiLogger
from ui.material_editor import MaterialEditorDialog
from ui.debug_tools import DebugDialog
from ui.surface_generator_dialog import SurfaceGeneratorDialog
from solver.solver_manager import SolverManager
from solver.solver_config_dialog import SolverConfigDialog
from solver.solver_control_panel import SolverControlPanel
from visualization.result_visualizer import ResultVisualizer
from analysis.parametric_study import ParametricStudy
from ui.parametric_study_dialog import ParametricStudyDialog
from ui.template_selection_dialog import TemplateSelectionDialog
from help.help_browser import HelpBrowser
from help.tutorials import TutorialSystem
from help.theory_reference import TheoryReference
from deployment.deployment_manager import DeploymentManager


class TamaasMainWindow(QMainWindow):
    """Main window for Tamaas GUI application"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tamaas GUI - Contact Mechanics")
        self.setMinimumSize(1200, 800)

        # Initialize core models
        self.project_manager = ProjectManager()
        self.app_model = ApplicationModel()
        self.logger = GuiLogger()
        self.solver_manager = SolverManager()
        self.parametric_study = ParametricStudy(self.project_manager, self.solver_manager)

        # Surface data for solver
        self.current_surface_data = None

        # Initialize UI components
        self._create_menubar()
        self._create_toolbar()
        self._create_statusbar()
        self._create_central_widget()

        # Connect signals
        self._connect_signals()

        # Connect solver signals
        self._connect_solver_signals()

        # Apply styling
        self._apply_styles()

    def _connect_signals(self):
        """Connect signals to slots"""
        # Project manager signals
        self.project_manager.project_modified.connect(self._on_project_modified)
        self.project_manager.project_saved.connect(self._on_project_saved)
        self.project_manager.project_loaded.connect(self._on_project_loaded)

        # Logger signals
        self.logger.log_message.connect(self._handle_log_message)

        # Application model signals
        self.app_model.theme_changed.connect(self._on_theme_changed)

        # Connect menu actions
        self.new_action.triggered.connect(self._new_project)
        self.new_from_template_action.triggered.connect(self._new_project_from_template)
        self.open_action.triggered.connect(self._open_project)
        self.save_action.triggered.connect(self._save_project)
        self.save_as_action.triggered.connect(self._save_project_as)
        self.exit_action.triggered.connect(self.close)
        self.about_action.triggered.connect(self._show_about)
        self.preferences_action.triggered.connect(self._show_preferences)
        self.debug_tools_action.triggered.connect(self._show_debug_tools)

        # Help menu actions
        self.help_browser_action.triggered.connect(self._show_help_browser)
        self.tutorials_action.triggered.connect(self._show_tutorials)
        self.theory_reference_action.triggered.connect(self._show_theory_reference)

        # Tools menu actions
        self.deployment_manager_action.triggered.connect(self._show_deployment_manager)

        # Analysis menu actions
        self.parametric_study_action.triggered.connect(self._show_parametric_study)

    def _connect_solver_signals(self):
        """Connect solver-related signals"""
        # Solver control panel signals
        self.solver_control_panel.solve_requested.connect(self._on_solve_requested)
        self.solver_control_panel.stop_requested.connect(self._on_stop_requested)
        self.solver_control_panel.configure_requested.connect(self._on_configure_requested)

        # Solver manager signals
        self.solver_manager.solver_started.connect(self._on_solver_started)
        self.solver_manager.solver_finished.connect(self._on_solver_finished)
        self.solver_manager.solver_error.connect(self._on_solver_error)
        # self.solver_manager.solver_stopped.connect(self._on_solver_stopped)  # Signal not available

    def _on_project_modified(self):
        """Handle project modification"""
        self._update_statusbar()
        self._update_project_tree()
        self._log_message("项目已修改")

    def _on_project_saved(self, filepath: str):
        """Handle project save"""
        self._update_statusbar()
        self._update_project_tree()
        self._log_message(f"项目已保存: {os.path.basename(filepath)}")

    def _on_project_loaded(self, filepath: str):
        """Handle project load"""
        self._update_statusbar()
        self._update_project_tree()
        self._log_message(f"项目已加载: {os.path.basename(filepath)}")

    def _new_project(self):
        """Create new project"""
        if self._check_save_changes():
            self.project_manager.new_project("未命名项目")
            self._log_message("创建新项目")

    def _new_project_from_template(self):
        """Create new project from template"""
        if not self._check_save_changes():
            return

        dialog = TemplateSelectionDialog(self.project_manager, parent=self)
        if dialog.exec_() == QDialog.Accepted:
            self._log_message("从模板创建新项目")

    def _open_project(self):
        """Open existing project"""
        if not self._check_save_changes():
            return

        filepath, _ = QFileDialog.getOpenFileName(
            self, "打开项目", "", "Tamaas项目文件 (*.tamaas)")

        if filepath:
            if self.project_manager.load_project(filepath):
                self._log_message(f"成功打开项目: {os.path.basename(filepath)}")
            else:
                QMessageBox.warning(self, "错误", "无法打开项目文件")

    def _save_project(self):
        """Save current project"""
        if self.project_manager.current_project_path:
            if self.project_manager.save_project():
                self._log_message("项目已保存")
            else:
                QMessageBox.warning(self, "错误", "保存项目失败")
        else:
            self._save_project_as()

    def _save_project_as(self):
        """Save project as new file"""
        filepath, _ = QFileDialog.getSaveFileName(
            self, "另存为", "", "Tamaas项目文件 (*.tamaas)")

        if filepath:
            if not filepath.endswith('.tamaas'):
                filepath += '.tamaas'

            if self.project_manager.save_project_as(filepath):
                self._log_message(f"项目已另存为: {os.path.basename(filepath)}")
            else:
                QMessageBox.warning(self, "错误", "保存项目失败")

    def _check_save_changes(self) -> bool:
        """Check if unsaved changes exist and prompt to save"""
        if self.project_manager.is_modified:
            reply = QMessageBox.question(
                self, "保存更改",
                "项目有未保存的更改。是否保存？",
                QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel
            )

            if reply == QMessageBox.Save:
                return self._save_project()
            elif reply == QMessageBox.Cancel:
                return False

        return True

    def _update_statusbar(self):
        """Update status bar with project information"""
        project_info = self.project_manager.get_project_info()

        status_text = f"项目: {project_info['name']}"
        if project_info['filepath']:
            status_text += f" - {os.path.basename(project_info['filepath'])}"

        if project_info['is_modified']:
            status_text += " [已修改]"

        self.project_status_label.setText(status_text)

    def _update_project_tree(self):
        """Update project tree with current project data"""
        self.project_tree.clear()

        project_info = self.project_manager.get_project_info()
        root_item = QTreeWidgetItem(self.project_tree, [project_info['name']])

        # Materials node
        materials_item = QTreeWidgetItem(root_item, ["材料"])
        for material in self.project_manager.project_data["materials"]:
            # Ensure material is a Material object
            if isinstance(material, dict):
                from core.project import Material
                material = Material.from_dict(material)

            if hasattr(material, 'name'):
                material_item = QTreeWidgetItem(materials_item, [material.name])
                material_item.setData(0, Qt.UserRole, material.id)

        # Geometry node
        geometry_item = QTreeWidgetItem(root_item, ["几何"])

        # Solver settings node
        solver_item = QTreeWidgetItem(root_item, ["求解设置"])

        self.project_tree.expandAll()

        # Connect project tree signals
        self.project_tree.itemSelectionChanged.connect(self._on_tree_selection_changed)
        self.project_tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.project_tree.customContextMenuRequested.connect(self._show_tree_context_menu)

    def _on_tree_selection_changed(self):
        """Handle project tree selection change"""
        selected_items = self.project_tree.selectedItems()
        if not selected_items:
            self._clear_properties_table()
            return

        selected_item = selected_items[0]
        item_text = selected_item.text(0)

        # Check if it's a material item
        material_id = selected_item.data(0, Qt.UserRole)
        if material_id:
            material = self.project_manager.get_material(material_id)
            if material:
                self._show_material_properties(material)
        else:
            self._clear_properties_table()

    def _show_tree_context_menu(self, position):
        """Show context menu for project tree"""
        selected_items = self.project_tree.selectedItems()
        if not selected_items:
            return

        selected_item = selected_items[0]
        item_text = selected_item.text(0)

        from PyQt5.QtWidgets import QMenu

        menu = QMenu(self)

        if item_text == "材料":
            add_material_action = menu.addAction("添加材料")
            add_material_action.triggered.connect(self._add_material)

        elif item_text == "几何":
            add_surface_action = menu.addAction("生成表面")
            add_surface_action.triggered.connect(self._generate_surface)

        elif selected_item.data(0, Qt.UserRole):  # Material item
            edit_material_action = menu.addAction("编辑材料")
            delete_material_action = menu.addAction("删除材料")

            edit_material_action.triggered.connect(lambda: self._edit_material(selected_item))
            delete_material_action.triggered.connect(lambda: self._delete_material(selected_item))

        if not menu.isEmpty():
            menu.exec_(self.project_tree.mapToGlobal(position))

    def _add_material(self):
        """Add new material"""
        dialog = MaterialEditorDialog(parent=self)
        if dialog.exec_() == QDialog.Accepted:
            material = dialog.get_material()
            self.project_manager.add_material(material)
            self._log_message(f"添加材料: {material.name}")

    def _edit_material(self, tree_item):
        """Edit existing material"""
        material_id = tree_item.data(0, Qt.UserRole)
        if not material_id:
            return

        material = self.project_manager.get_material(material_id)
        if not material:
            return

        dialog = MaterialEditorDialog(material, parent=self)
        if dialog.exec_() == QDialog.Accepted:
            updated_material = dialog.get_material()
            self.project_manager.update_material(material_id, updated_material)
            self._log_message(f"更新材料: {updated_material.name}")

    def _delete_material(self, tree_item):
        """Delete material"""
        material_id = tree_item.data(0, Qt.UserRole)
        if not material_id:
            return

        material = self.project_manager.get_material(material_id)
        if not material:
            return

        reply = QMessageBox.question(
            self, "确认删除",
            f"确定要删除材料 '{material.name}' 吗？",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.project_manager.remove_material(material_id)
            self._log_message(f"删除材料: {material.name}")

    def _generate_surface(self):
        """Generate surface using surface generator dialog"""
        dialog = SurfaceGeneratorDialog(parent=self)

        # Connect surface generation signal
        dialog.surface_generated.connect(self._on_surface_generated)

        if dialog.exec_() == QDialog.Accepted:
            self._log_message("表面已应用到项目")

    def _on_surface_generated(self, surface_data):
        """Handle surface generation completion"""
        self.current_surface_data = surface_data

        # Store surface data in project
        self.project_manager.project_data["surface"] = surface_data
        self.project_manager.mark_modified()

        # Update solver with surface data
        self.solver_manager.set_surface_data(surface_data)

        self._log_message(f"表面生成完成: {surface_data.get('type', '未知类型')}")

    def _handle_log_message(self, message: str, level: str):
        """Handle log messages from logger"""
        if level == "ERROR":
            self.output_text.append(f"[ERROR] {message}")
        elif level == "WARNING":
            self.output_text.append(f"[WARNING] {message}")
        elif level == "DEBUG":
            self.output_text.append(f"[DEBUG] {message}")
        else:
            self.output_text.append(f"> {message}")

        # Auto-scroll to bottom
        self.output_text.verticalScrollBar().setValue(
            self.output_text.verticalScrollBar().maximum()
        )

    def _on_theme_changed(self, theme: str):
        """Handle theme change"""
        self._apply_styles()
        self._log_message(f"主题已切换为: {theme}")

    def _show_about(self):
        """Show about dialog"""
        app_info = self.app_model.get_application_info()
        about_text = f"""
        <h2>Tamaas GUI</h2>
        <p>版本: {app_info['version']}</p>
        <p>接触力学计算软件</p>
        <p>基于 Tamaas 开源库开发</p>
        <p>主题: {app_info['theme']}</p>
        <p>语言: {app_info['language']}</p>
        <hr>
        <p>© 2024 Tamaas Project</p>
        """

        QMessageBox.about(self, "关于 Tamaas GUI", about_text)

    def _show_preferences(self):
        """Show preferences dialog (placeholder)"""
        QMessageBox.information(
            self,
            "首选项",
            "首选项功能将在后续版本中实现。"
        )

    def _show_debug_tools(self):
        """Show debug tools dialog"""
        dialog = DebugDialog(
            self.project_manager,
            self.app_model,
            self.logger,
            parent=self
        )
        dialog.exec_()

    def _show_parametric_study(self):
        """Show parametric study dialog"""
        dialog = ParametricStudyDialog(
            self.project_manager,
            self.solver_manager,
            parent=self
        )
        dialog.exec_()

    # Help system methods
    def _show_help_browser(self):
        """Show help browser"""
        dialog = HelpBrowser(parent=self)
        dialog.setWindowTitle("Tamaas GUI 帮助浏览器")
        dialog.resize(1000, 700)
        dialog.exec_()

    def _show_tutorials(self):
        """Show interactive tutorials"""
        dialog = TutorialSystem(parent=self)
        dialog.setWindowTitle("Tamaas GUI 交互式教程")
        dialog.resize(1000, 700)
        dialog.exec_()

    def _show_theory_reference(self):
        """Show theory reference manual"""
        dialog = TheoryReference(parent=self)
        dialog.setWindowTitle("Tamaas GUI 理论参考手册")
        dialog.resize(1000, 700)
        dialog.exec_()

    def _show_deployment_manager(self):
        """Show deployment manager"""
        dialog = DeploymentManager(parent=self)
        dialog.setWindowTitle("Tamaas GUI 部署管理器")
        dialog.resize(800, 600)
        dialog.exec_()

    # Solver-related methods
    def _on_solve_requested(self, problem_data: dict):
        """Handle solve request from control panel"""
        # Validate that we have a surface to solve
        if problem_data.get('surface_topography') is None:
            QMessageBox.warning(self, "警告", "请先生成或导入表面数据")
            return

        # Start solver
        if self.solver_manager.solve_contact_problem(problem_data):
            self._log_message("求解器已启动")
        else:
            QMessageBox.warning(self, "错误", "无法启动求解器")

    def _on_stop_requested(self):
        """Handle stop request from control panel"""
        self.solver_manager.stop_solver()

    def _on_configure_requested(self):
        """Handle configure request from control panel"""
        dialog = SolverConfigDialog(self.solver_manager, parent=self)
        if dialog.exec_() == QDialog.Accepted:
            config = dialog.get_configuration()
            if self.solver_manager.configure_solver(config):
                self._log_message("求解器配置已更新")
            else:
                QMessageBox.warning(self, "错误", "求解器配置无效")

    def _on_solver_started(self):
        """Handle solver start"""
        self._log_message("求解器开始计算")

    def _on_solver_finished(self, results: dict):
        """Handle solver completion"""
        self._log_message("求解器计算完成")

        # Store results in project
        self.project_manager.add_solver_results(results)

        # Update visualization with results
        self._update_visualization_with_results(results)

    def _on_solver_error(self, error_message: str):
        """Handle solver errors"""
        self._log_message(f"求解器错误: {error_message}")
        QMessageBox.critical(self, "求解器错误", error_message)

    def _on_solver_stopped(self):
        """Handle solver stop"""
        self._log_message("求解器已停止")

    def _update_visualization_with_results(self, results: dict):
        """Update visualization with solver results"""
        # Update 2D result visualizer
        self.result_visualizer.update_results(results)

        # Update 3D visualizer if available
        if hasattr(self, 'three_d_visualizer'):
            try:
                self.three_d_visualizer.update_results(results)
            except Exception as e:
                print(f"3D可视化更新失败: {e}")

        # Update advanced postprocessor if available
        if hasattr(self, 'advanced_postprocessor'):
            try:
                self.advanced_postprocessor.update_results(results)
            except Exception as e:
                print(f"后处理更新失败: {e}")

        # Update report generator if available
        if hasattr(self, 'report_generator'):
            try:
                self.report_generator.update_results(results)
                # Also update project data for report generation
                self.report_generator.update_project_data(self.project_manager.project_data)
            except Exception as e:
                print(f"报告生成器更新失败: {e}")

        # Log results summary
        total_force = results.get('total_force', 0)
        contact_area = results.get('contact_area', 0)
        self._log_message(f"计算结果: 总力={total_force:.2f}N, 接触面积={contact_area:.4f}")

        # Switch to visualization tab to show results
        self.right_tab_widget.setCurrentIndex(0)  # Switch to visualization tab
        self.viz_tab_widget.setCurrentIndex(0)    # Switch to 2D results tab

    def closeEvent(self, event):
        """Handle window close event"""
        if self._check_save_changes():
            # Save application settings
            self.app_model.save_settings()
            self.logger.info("应用程序设置已保存")
            event.accept()
        else:
            event.ignore()

    def _show_material_properties(self, material: Material):
        """Show material properties in properties table"""
        self.properties_table.setRowCount(6)

        properties = [
            ("名称", material.name),
            ("类型", "弹塑性" if material.material_type == "elastoplastic" else "弹性"),
            ("弹性模量", f"{material.elastic_modulus:.0f} Pa"),
            ("泊松比", f"{material.poisson_ratio:.3f}"),
            ("屈服应力", f"{material.yield_stress:.0f} Pa"),
            ("硬化模量", f"{material.hardening_modulus:.0f} Pa")
        ]

        for row, (prop_name, prop_value) in enumerate(properties):
            self.properties_table.setItem(row, 0, QTableWidgetItem(prop_name))
            self.properties_table.setItem(row, 1, QTableWidgetItem(prop_value))

    def _clear_properties_table(self):
        """Clear properties table"""
        self.properties_table.setRowCount(0)

    def _log_message(self, message: str):
        """Add message to output console"""
        self.output_text.append(f"> {message}")
        # Auto-scroll to bottom
        self.output_text.verticalScrollBar().setValue(
            self.output_text.verticalScrollBar().maximum()
        )


    def _create_menubar(self):
        """Create the menu bar"""
        menubar = self.menuBar()

        # File menu
        file_menu = menubar.addMenu("文件")

        self.new_action = QAction("新建", self)
        self.new_action.setShortcut("Ctrl+N")
        file_menu.addAction(self.new_action)

        self.new_from_template_action = QAction("从模板新建", self)
        self.new_from_template_action.setShortcut("Ctrl+Shift+N")
        file_menu.addAction(self.new_from_template_action)

        self.open_action = QAction("打开", self)
        self.open_action.setShortcut("Ctrl+O")
        file_menu.addAction(self.open_action)

        self.save_action = QAction("保存", self)
        self.save_action.setShortcut("Ctrl+S")
        file_menu.addAction(self.save_action)

        self.save_as_action = QAction("另存为", self)
        self.save_as_action.setShortcut("Ctrl+Shift+S")
        file_menu.addAction(self.save_as_action)

        file_menu.addSeparator()

        self.exit_action = QAction("退出", self)
        self.exit_action.setShortcut("Ctrl+Q")
        file_menu.addAction(self.exit_action)

        # Edit menu
        edit_menu = menubar.addMenu("编辑")

        self.undo_action = QAction("撤销", self)
        self.undo_action.setShortcut("Ctrl+Z")
        edit_menu.addAction(self.undo_action)

        self.redo_action = QAction("重做", self)
        self.redo_action.setShortcut("Ctrl+Y")
        edit_menu.addAction(self.redo_action)

        edit_menu.addSeparator()

        self.preferences_action = QAction("首选项", self)
        edit_menu.addAction(self.preferences_action)

        # View menu
        view_menu = menubar.addMenu("视图")

        self.toolbar_action = QAction("工具栏", self)
        self.toolbar_action.setCheckable(True)
        self.toolbar_action.setChecked(True)
        view_menu.addAction(self.toolbar_action)

        self.statusbar_action = QAction("状态栏", self)
        self.statusbar_action.setCheckable(True)
        self.statusbar_action.setChecked(True)
        view_menu.addAction(self.statusbar_action)

        # Debug menu (only in development)
        debug_menu = menubar.addMenu("调试")

        self.debug_tools_action = QAction("调试工具", self)
        self.debug_tools_action.setShortcut("Ctrl+D")
        debug_menu.addAction(self.debug_tools_action)

        # Tools menu
        tools_menu = menubar.addMenu("工具")

        self.deployment_manager_action = QAction("部署管理器", self)
        tools_menu.addAction(self.deployment_manager_action)

        # Analysis menu
        analysis_menu = menubar.addMenu("分析")

        self.parametric_study_action = QAction("参数研究", self)
        self.parametric_study_action.setShortcut("Ctrl+P")
        analysis_menu.addAction(self.parametric_study_action)

        self.batch_analysis_action = QAction("批处理分析", self)
        analysis_menu.addAction(self.batch_analysis_action)

        # Help menu
        help_menu = menubar.addMenu("帮助")

        self.help_browser_action = QAction("帮助浏览器", self)
        self.help_browser_action.setShortcut("F1")
        help_menu.addAction(self.help_browser_action)

        self.tutorials_action = QAction("交互式教程", self)
        help_menu.addAction(self.tutorials_action)

        self.theory_reference_action = QAction("理论参考", self)
        help_menu.addAction(self.theory_reference_action)

        help_menu.addSeparator()

        self.about_action = QAction("关于", self)
        help_menu.addAction(self.about_action)

        self.docs_action = QAction("文档", self)
        help_menu.addAction(self.docs_action)

    def _create_toolbar(self):
        """Create the toolbar"""
        toolbar = QToolBar("主工具栏")
        toolbar.setIconSize(QSize(24, 24))
        self.addToolBar(toolbar)

        # Add toolbar actions
        toolbar.addAction(self.new_action)
        toolbar.addAction(self.new_from_template_action)
        toolbar.addAction(self.open_action)
        toolbar.addAction(self.save_action)
        toolbar.addSeparator()
        toolbar.addAction(self.undo_action)
        toolbar.addAction(self.redo_action)
        toolbar.addSeparator()
        toolbar.addAction(self.parametric_study_action)

    def _create_statusbar(self):
        """Create the status bar"""
        statusbar = QStatusBar()
        self.setStatusBar(statusbar)

        # Status labels
        self.project_status_label = QLabel("无项目")
        self.modified_status_label = QLabel("")

        statusbar.addWidget(self.project_status_label)
        statusbar.addPermanentWidget(self.modified_status_label)

    def _create_central_widget(self):
        """Create the central widget with splitter layout"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(5, 5, 5, 5)

        # Create splitter
        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)

        # Left panel
        left_panel = self._create_left_panel()
        splitter.addWidget(left_panel)

        # Right panel
        right_panel = self._create_right_panel()
        splitter.addWidget(right_panel)

        # Set splitter proportions
        splitter.setStretchFactor(0, 0)  # Left panel fixed
        splitter.setStretchFactor(1, 1)  # Right panel expands
        splitter.setSizes([300, 700])

    def _create_left_panel(self):
        """Create the left panel with project tree and properties"""
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)

        # Project tree
        project_tree_label = QLabel("项目结构")
        project_tree_label.setFont(QFont("", 10, QFont.Bold))
        left_layout.addWidget(project_tree_label)

        self.project_tree = QTreeWidget()
        self.project_tree.setHeaderLabel("项目")
        self.project_tree.setColumnCount(1)

        # Project tree will be populated by _update_project_tree()
        left_layout.addWidget(self.project_tree)

        # Properties table
        properties_label = QLabel("属性")
        properties_label.setFont(QFont("", 10, QFont.Bold))
        left_layout.addWidget(properties_label)

        self.properties_table = QTableWidget()
        self.properties_table.setColumnCount(2)
        self.properties_table.setHorizontalHeaderLabels(["属性", "值"])
        self.properties_table.horizontalHeader().setStretchLastSection(True)
        self.properties_table.setRowCount(0)
        left_layout.addWidget(self.properties_table)

        # Set proportions
        left_layout.setStretchFactor(self.project_tree, 2)
        left_layout.setStretchFactor(self.properties_table, 1)

        return left_widget

    def _create_right_panel(self):
        """Create the right panel with visualization and output"""
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)

        # Create tab widget for different views
        self.right_tab_widget = QTabWidget()
        right_layout.addWidget(self.right_tab_widget)

        # Visualization tab
        viz_tab = QWidget()
        viz_layout = QVBoxLayout(viz_tab)

        # Create tab widget for different visualization types
        self.viz_tab_widget = QTabWidget()
        viz_layout.addWidget(self.viz_tab_widget)

        # 2D Results tab
        results_2d_tab = QWidget()
        results_2d_layout = QVBoxLayout(results_2d_tab)

        self.result_visualizer = ResultVisualizer()
        results_2d_layout.addWidget(self.result_visualizer)

        # 3D Visualization tab
        viz_3d_tab = QWidget()
        viz_3d_layout = QVBoxLayout(viz_3d_tab)

        # Import 3D visualizer
        try:
            from visualization.three_d_visualizer import ThreeDVisualizer
            self.three_d_visualizer = ThreeDVisualizer()
            viz_3d_layout.addWidget(self.three_d_visualizer)
        except ImportError as e:
            print(f"3D可视化模块导入失败: {e}")
            viz_3d_label = QLabel("3D可视化\n(PyVista依赖未安装)")
            viz_3d_label.setFont(QFont("", 10, QFont.Bold))
            viz_3d_label.setAlignment(Qt.AlignCenter)
            viz_3d_label.setStyleSheet("color: #666; font-style: italic;")
            viz_3d_layout.addWidget(viz_3d_label)

        # Add tabs to visualization tab widget
        self.viz_tab_widget.addTab(results_2d_tab, "2D结果")
        self.viz_tab_widget.addTab(viz_3d_tab, "3D可视化")

        # Solver control tab
        solver_tab = QWidget()
        solver_layout = QVBoxLayout(solver_tab)

        self.solver_control_panel = SolverControlPanel(self.solver_manager)
        solver_layout.addWidget(self.solver_control_panel)

        # Postprocessing tab
        postprocessing_tab = QWidget()
        postprocessing_layout = QVBoxLayout(postprocessing_tab)

        # Create tab widget for different postprocessing tools
        self.postprocessing_tab_widget = QTabWidget()
        postprocessing_layout.addWidget(self.postprocessing_tab_widget)

        # Advanced Analysis tab
        analysis_tab = QWidget()
        analysis_layout = QVBoxLayout(analysis_tab)

        # Import advanced postprocessor
        try:
            from postprocessing.advanced_analysis import AdvancedPostProcessor
            self.advanced_postprocessor = AdvancedPostProcessor()
            analysis_layout.addWidget(self.advanced_postprocessor)
        except ImportError as e:
            print(f"高级后处理模块导入失败: {e}")
            analysis_label = QLabel("高级分析\n(模块导入失败)")
            analysis_label.setFont(QFont("", 10, QFont.Bold))
            analysis_label.setAlignment(Qt.AlignCenter)
            analysis_label.setStyleSheet("color: #666; font-style: italic;")
            analysis_layout.addWidget(analysis_label)

        # Report Generation tab
        report_tab = QWidget()
        report_layout = QVBoxLayout(report_tab)

        # Import report generator
        try:
            from postprocessing.report_generator import ReportGenerator
            self.report_generator = ReportGenerator()
            report_layout.addWidget(self.report_generator)
        except ImportError as e:
            print(f"报告生成模块导入失败: {e}")
            report_label = QLabel("报告生成\n(模块导入失败)")
            report_label.setFont(QFont("", 10, QFont.Bold))
            report_label.setAlignment(Qt.AlignCenter)
            report_label.setStyleSheet("color: #666; font-style: italic;")
            report_layout.addWidget(report_label)

        # Add tabs to postprocessing tab widget
        self.postprocessing_tab_widget.addTab(analysis_tab, "高级分析")
        self.postprocessing_tab_widget.addTab(report_tab, "报告生成")

        # Performance tools tab
        performance_tab = QWidget()
        performance_layout = QVBoxLayout(performance_tab)

        # Import performance tools
        try:
            from ui.performance_tools import PerformanceTools
            self.performance_tools = PerformanceTools()
            performance_layout.addWidget(self.performance_tools)
        except ImportError as e:
            print(f"性能工具模块导入失败: {e}")
            performance_label = QLabel("性能工具\n(模块导入失败)")
            performance_label.setFont(QFont("", 10, QFont.Bold))
            performance_label.setAlignment(Qt.AlignCenter)
            performance_label.setStyleSheet("color: #666; font-style: italic;")
            performance_layout.addWidget(performance_label)

        # Add tabs
        self.right_tab_widget.addTab(viz_tab, "可视化")
        self.right_tab_widget.addTab(solver_tab, "求解器")
        self.right_tab_widget.addTab(postprocessing_tab, "后处理")
        self.right_tab_widget.addTab(performance_tab, "性能工具")

        # Output console
        output_label = QLabel("输出")
        output_label.setFont(QFont("", 10, QFont.Bold))
        right_layout.addWidget(output_label)

        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        self.output_text.setMaximumHeight(200)
        self.output_text.setStyleSheet("background-color: #1e1e1e; color: #d4d4d4; font-family: 'Consolas', monospace;")

        # Add welcome message
        self.output_text.append("Tamaas GUI 已启动")
        self.output_text.append("欢迎使用接触力学计算软件")

        right_layout.addWidget(self.output_text)

        # Set proportions
        right_layout.setStretchFactor(self.right_tab_widget, 3)
        right_layout.setStretchFactor(self.output_text, 1)

        return right_widget

    def _apply_styles(self):
        """Apply professional styling to the application"""
        theme = self.app_model.current_theme

        if theme == "dark":
            style_sheet = self._get_dark_theme()
        else:
            style_sheet = self._get_light_theme()

        self.setStyleSheet(style_sheet)

    def _get_light_theme(self):
        """Get light theme stylesheet"""
        return """
        QMainWindow {
            background-color: #f8f9fa;
        }

        QMenuBar {
            background-color: #ffffff;
            border-bottom: 1px solid #dee2e6;
            color: #212529;
        }

        QMenuBar::item {
            padding: 8px 12px;
            background-color: transparent;
            border-radius: 4px;
            margin: 2px;
        }

        QMenuBar::item:selected {
            background-color: #e9ecef;
        }

        QMenuBar::item:pressed {
            background-color: #dee2e6;
        }

        QToolBar {
            background-color: #ffffff;
            border-bottom: 1px solid #dee2e6;
            spacing: 4px;
            padding: 4px;
        }

        QToolButton {
            background-color: transparent;
            border: 1px solid transparent;
            border-radius: 4px;
            padding: 6px 8px;
            min-width: 32px;
            min-height: 32px;
        }

        QToolButton:hover {
            background-color: #e9ecef;
            border: 1px solid #ced4da;
        }

        QToolButton:pressed {
            background-color: #dee2e6;
        }

        QTreeWidget {
            background-color: white;
            border: 1px solid #ced4da;
            border-radius: 6px;
            outline: none;
        }

        QTreeWidget::item {
            padding: 6px 8px;
            border-bottom: 1px solid #f8f9fa;
        }

        QTreeWidget::item:selected {
            background-color: #007bff;
            color: white;
        }

        QTreeWidget::item:hover {
            background-color: #e9ecef;
        }

        QTableWidget {
            background-color: white;
            border: 1px solid #ced4da;
            border-radius: 6px;
            gridline-color: #f8f9fa;
        }

        QTableWidget::item {
            padding: 6px 8px;
            border-bottom: 1px solid #f8f9fa;
        }

        QTableWidget::item:selected {
            background-color: #007bff;
            color: white;
        }

        QHeaderView::section {
            background-color: #f8f9fa;
            padding: 8px;
            border: none;
            border-right: 1px solid #dee2e6;
            font-weight: bold;
        }

        QTextEdit {
            background-color: white;
            border: 1px solid #ced4da;
            border-radius: 6px;
            padding: 8px;
            font-family: 'Consolas', 'Monaco', monospace;
        }

        QLabel {
            color: #212529;
            font-weight: 500;
        }

        QGroupBox {
            font-weight: bold;
            border: 1px solid #ced4da;
            border-radius: 6px;
            margin-top: 10px;
            padding-top: 10px;
        }

        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
        }

        QPushButton {
            background-color: #007bff;
            color: white;
            border: none;
            border-radius: 4px;
            padding: 8px 16px;
            font-weight: 500;
        }

        QPushButton:hover {
            background-color: #0056b3;
        }

        QPushButton:pressed {
            background-color: #004085;
        }

        QPushButton:disabled {
            background-color: #6c757d;
            color: #adb5bd;
        }
        """

    def _get_dark_theme(self):
        """Get dark theme stylesheet"""
        return """
        QMainWindow {
            background-color: #1a1d23;
        }

        QMenuBar {
            background-color: #2d3239;
            border-bottom: 1px solid #3a3f46;
            color: #e9ecef;
        }

        QMenuBar::item {
            padding: 8px 12px;
            background-color: transparent;
            border-radius: 4px;
            margin: 2px;
        }

        QMenuBar::item:selected {
            background-color: #495057;
        }

        QMenuBar::item:pressed {
            background-color: #343a40;
        }

        QToolBar {
            background-color: #2d3239;
            border-bottom: 1px solid #3a3f46;
            spacing: 4px;
            padding: 4px;
        }

        QToolButton {
            background-color: transparent;
            border: 1px solid transparent;
            border-radius: 4px;
            padding: 6px 8px;
            min-width: 32px;
            min-height: 32px;
            color: #e9ecef;
        }

        QToolButton:hover {
            background-color: #495057;
            border: 1px solid #6c757d;
        }

        QToolButton:pressed {
            background-color: #343a40;
        }

        QTreeWidget {
            background-color: #2d3239;
            border: 1px solid #3a3f46;
            border-radius: 6px;
            outline: none;
            color: #e9ecef;
        }

        QTreeWidget::item {
            padding: 6px 8px;
            border-bottom: 1px solid #3a3f46;
        }

        QTreeWidget::item:selected {
            background-color: #007bff;
            color: white;
        }

        QTreeWidget::item:hover {
            background-color: #495057;
        }

        QTableWidget {
            background-color: #2d3239;
            border: 1px solid #3a3f46;
            border-radius: 6px;
            gridline-color: #3a3f46;
            color: #e9ecef;
        }

        QTableWidget::item {
            padding: 6px 8px;
            border-bottom: 1px solid #3a3f46;
        }

        QTableWidget::item:selected {
            background-color: #007bff;
            color: white;
        }

        QHeaderView::section {
            background-color: #343a40;
            padding: 8px;
            border: none;
            border-right: 1px solid #495057;
            font-weight: bold;
            color: #e9ecef;
        }

        QTextEdit {
            background-color: #2d3239;
            border: 1px solid #3a3f46;
            border-radius: 6px;
            padding: 8px;
            color: #e9ecef;
            font-family: 'Consolas', 'Monaco', monospace;
        }

        QLabel {
            color: #e9ecef;
            font-weight: 500;
        }

        QGroupBox {
            font-weight: bold;
            border: 1px solid #3a3f46;
            border-radius: 6px;
            margin-top: 10px;
            padding-top: 10px;
            color: #e9ecef;
        }

        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
            color: #e9ecef;
        }

        QPushButton {
            background-color: #007bff;
            color: white;
            border: none;
            border-radius: 4px;
            padding: 8px 16px;
            font-weight: 500;
        }

        QPushButton:hover {
            background-color: #0056b3;
        }

        QPushButton:pressed {
            background-color: #004085;
        }

        QPushButton:disabled {
            background-color: #495057;
            color: #6c757d;
        }
        """