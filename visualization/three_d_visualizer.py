"""
3D Visualization for Tamaas GUI
Provides 3D visualization using PyVista for contact mechanics results
"""

import numpy as np
from typing import Optional
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QGroupBox, QComboBox, QCheckBox,
                             QSlider, QSpinBox, QDoubleSpinBox, QSplitter,
                             QFileDialog, QMessageBox)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QIcon

# Try to import PyVista
PYVISTA_AVAILABLE = False
try:
    import pyvista as pv
    PYVISTA_AVAILABLE = True
    print("PyVista library found and imported successfully")
except ImportError as e:
    print(f"PyVista library not found: {e}")
    print("3D visualization will run in limited mode")
    PYVISTA_AVAILABLE = False


class ThreeDVisualizer(QWidget):
    """3D visualization widget using PyVista"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_results = None
        self.current_mesh = None
        self.plotter = None
        self.animation_timer = QTimer()
        self.animation_frame = 0
        self.animation_data = None
        self.use_pyvista = PYVISTA_AVAILABLE

        self._create_widgets()
        self._create_layout()
        self._connect_signals()

        # Initialize visualization
        if self.use_pyvista:
            self._initialize_plotter()
        else:
            self._initialize_fallback_visualizer()

    def _create_widgets(self):
        """Create 3D visualization widgets"""
        # Visualization type selection
        self.viz_type_combo = QComboBox()
        self.viz_type_combo.addItems([
            "表面几何",
            "压力分布",
            "位移场",
            "应力场",
            "接触区域",
            "变形动画"
        ])

        # View controls
        self.show_edges_check = QCheckBox("显示网格")
        self.show_edges_check.setChecked(False)

        self.show_axes_check = QCheckBox("显示坐标轴")
        self.show_axes_check.setChecked(True)

        self.show_colorbar_check = QCheckBox("显示颜色条")
        self.show_colorbar_check.setChecked(True)

        # Camera controls
        self.camera_preset_combo = QComboBox()
        self.camera_preset_combo.addItems([
            "默认视角",
            "顶视图",
            "前视图",
            "侧视图",
            "等轴测"
        ])

        # Lighting controls
        self.lighting_combo = QComboBox()
        self.lighting_combo.addItems([
            "默认光照",
            "三点光照",
            "平面光照",
            "无光照"
        ])

        # Animation controls
        self.animation_speed_slider = QSlider(Qt.Horizontal)
        self.animation_speed_slider.setMinimum(1)
        self.animation_speed_slider.setMaximum(100)
        self.animation_speed_slider.setValue(50)

        self.play_animation_button = QPushButton("播放动画")
        self.stop_animation_button = QPushButton("停止动画")
        self.stop_animation_button.setEnabled(False)

        # Analysis tools
        self.cross_section_check = QCheckBox("剖面分析")
        self.isosurface_check = QCheckBox("等值面")

        # Export buttons
        self.export_stl_button = QPushButton("导出STL")
        self.export_vtk_button = QPushButton("导出VTK")
        self.export_screenshot_button = QPushButton("截图")

        # Measurement tools
        self.measure_distance_button = QPushButton("距离测量")
        self.measure_area_button = QPushButton("面积测量")

        # Color map selection
        self.colormap_combo = QComboBox()
        self.colormap_combo.addItems([
            "viridis", "plasma", "inferno", "magma", "jet",
            "hot", "cool", "spring", "summer", "autumn", "winter"
        ])

        # Opacity control
        self.opacity_slider = QSlider(Qt.Horizontal)
        self.opacity_slider.setMinimum(0)
        self.opacity_slider.setMaximum(100)
        self.opacity_slider.setValue(100)

    def _create_layout(self):
        """Create 3D visualization layout"""
        main_layout = QHBoxLayout(self)

        # Left panel - controls
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)

        # Visualization controls group
        viz_controls_group = QGroupBox("可视化控制")
        viz_controls_layout = QVBoxLayout(viz_controls_group)

        viz_controls_layout.addWidget(QLabel("可视化类型:"))
        viz_controls_layout.addWidget(self.viz_type_combo)

        viz_controls_layout.addWidget(QLabel("颜色映射:"))
        viz_controls_layout.addWidget(self.colormap_combo)

        viz_controls_layout.addWidget(QLabel("透明度:"))
        viz_controls_layout.addWidget(self.opacity_slider)

        viz_controls_layout.addWidget(self.show_edges_check)
        viz_controls_layout.addWidget(self.show_axes_check)
        viz_controls_layout.addWidget(self.show_colorbar_check)

        viz_controls_layout.addStretch()

        # Camera controls group
        camera_group = QGroupBox("相机控制")
        camera_layout = QVBoxLayout(camera_group)

        camera_layout.addWidget(QLabel("视角预设:"))
        camera_layout.addWidget(self.camera_preset_combo)

        camera_layout.addWidget(QLabel("光照:"))
        camera_layout.addWidget(self.lighting_combo)

        camera_layout.addStretch()

        # Animation controls group
        animation_group = QGroupBox("动画控制")
        animation_layout = QVBoxLayout(animation_group)

        animation_layout.addWidget(QLabel("动画速度:"))
        animation_layout.addWidget(self.animation_speed_slider)

        animation_buttons_layout = QHBoxLayout()
        animation_buttons_layout.addWidget(self.play_animation_button)
        animation_buttons_layout.addWidget(self.stop_animation_button)
        animation_layout.addLayout(animation_buttons_layout)

        animation_layout.addStretch()

        # Analysis tools group
        analysis_group = QGroupBox("分析工具")
        analysis_layout = QVBoxLayout(analysis_group)

        analysis_layout.addWidget(self.cross_section_check)
        analysis_layout.addWidget(self.isosurface_check)

        measurement_layout = QHBoxLayout()
        measurement_layout.addWidget(self.measure_distance_button)
        measurement_layout.addWidget(self.measure_area_button)
        analysis_layout.addLayout(measurement_layout)

        analysis_layout.addStretch()

        # Export group
        export_group = QGroupBox("导出")
        export_layout = QVBoxLayout(export_group)
        export_layout.addWidget(self.export_stl_button)
        export_layout.addWidget(self.export_vtk_button)
        export_layout.addWidget(self.export_screenshot_button)

        # Add all groups to left layout
        left_layout.addWidget(viz_controls_group)
        left_layout.addWidget(camera_group)
        left_layout.addWidget(animation_group)
        left_layout.addWidget(analysis_group)
        left_layout.addWidget(export_group)
        left_layout.addStretch()

        # Right panel - 3D visualization
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)

        # PyVista plotter will be embedded here
        self.plotter_widget = QWidget()
        self.plotter_widget.setMinimumSize(600, 400)
        self.plotter_widget.setStyleSheet("background-color: #1e1e1e; border: 1px solid #444;")

        plotter_label = QLabel("3D可视化区域\n(正在初始化PyVista...)")
        plotter_label.setAlignment(Qt.AlignCenter)
        plotter_label.setStyleSheet("color: #aaa; font-style: italic;")

        plotter_layout = QVBoxLayout(self.plotter_widget)
        plotter_layout.addWidget(plotter_label)

        right_layout.addWidget(self.plotter_widget)

        # Splitter for resizable layout
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([300, 700])

        main_layout.addWidget(splitter)

    def _connect_signals(self):
        """Connect signals to slots"""
        self.viz_type_combo.currentTextChanged.connect(self._update_visualization)
        self.colormap_combo.currentTextChanged.connect(self._update_visualization)
        self.opacity_slider.valueChanged.connect(self._update_opacity)
        self.show_edges_check.stateChanged.connect(self._update_visualization)
        self.show_axes_check.stateChanged.connect(self._update_axes)
        self.show_colorbar_check.stateChanged.connect(self._update_colorbar)

        self.camera_preset_combo.currentTextChanged.connect(self._set_camera_preset)
        self.lighting_combo.currentTextChanged.connect(self._update_lighting)

        self.play_animation_button.clicked.connect(self._start_animation)
        self.stop_animation_button.clicked.connect(self._stop_animation)
        self.animation_speed_slider.valueChanged.connect(self._update_animation_speed)

        self.cross_section_check.stateChanged.connect(self._toggle_cross_section)
        self.isosurface_check.stateChanged.connect(self._toggle_isosurface)

        self.export_stl_button.clicked.connect(self._export_stl)
        self.export_vtk_button.clicked.connect(self._export_vtk)
        self.export_screenshot_button.clicked.connect(self._export_screenshot)

        self.measure_distance_button.clicked.connect(self._start_distance_measurement)
        self.measure_area_button.clicked.connect(self._start_area_measurement)

    def _initialize_plotter(self):
        """Initialize PyVista plotter"""
        try:
            # Create plotter with Qt backend
            self.plotter = pv.Plotter(off_screen=False)

            # Set up the plotter
            self.plotter.set_background('#1e1e1e')
            self.plotter.show_axes()

            # Add initial message
            self.plotter.add_text("等待数据...", position='upper_left', font_size=12)

            # Embed plotter in Qt widget (this is a simplified approach)
            # In a real implementation, we would use pv.QtInteractor

        except Exception as e:
            print(f"PyVista初始化失败: {e}")
            # Fallback to placeholder
            self.use_pyvista = False
            self._initialize_fallback_visualizer()

    def _initialize_fallback_visualizer(self):
        """Initialize fallback 3D visualizer using Matplotlib"""
        try:
            import matplotlib.pyplot as plt
            from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
            from mpl_toolkits.mplot3d import Axes3D

            # Create matplotlib 3D figure
            self.fig = plt.figure(figsize=(8, 6))
            self.ax = self.fig.add_subplot(111, projection='3d')
            self.ax.set_xlabel('X')
            self.ax.set_ylabel('Y')
            self.ax.set_zlabel('Z')
            self.ax.set_title('3D可视化 (Matplotlib)')

            # Create canvas
            self.canvas = FigureCanvas(self.fig)

            # Replace plotter widget with matplotlib canvas
            if hasattr(self, 'plotter_widget'):
                plotter_layout = self.plotter_widget.layout()
                if plotter_layout:
                    while plotter_layout.count():
                        child = plotter_layout.takeAt(0)
                        if child.widget():
                            child.widget().deleteLater()
                    plotter_layout.addWidget(self.canvas)

            self.use_pyvista = False
            print("使用Matplotlib 3D可视化作为回退")

        except Exception as e:
            print(f"Matplotlib 3D可视化初始化失败: {e}")
            self._show_placeholder()

    def update_results(self, results: dict):
        """Update visualization with new results"""
        self.current_results = results

        # Extract surface data
        surface_data = results.get('surface_topography')
        if surface_data is not None:
            self._create_mesh_from_surface(surface_data)

        self._update_visualization()

    def _create_mesh_from_surface(self, surface_data):
        """Create PyVista mesh from surface topography data"""
        try:
            # Create structured grid from surface data
            nx, ny = surface_data.shape
            x = np.linspace(0, 1, nx)
            y = np.linspace(0, 1, ny)
            X, Y = np.meshgrid(x, y, indexing='ij')

            # Create structured grid
            grid = pv.StructuredGrid(X, Y, surface_data)
            self.current_mesh = grid

        except Exception as e:
            print(f"创建网格失败: {e}")
            self.current_mesh = None

    def _update_visualization(self):
        """Update the 3D visualization"""
        if self.current_mesh is None:
            self._show_placeholder()
            return

        viz_type = self.viz_type_combo.currentText()
        colormap = self.colormap_combo.currentText()
        opacity = self.opacity_slider.value() / 100.0

        # Clear previous visualization
        if self.use_pyvista and self.plotter:
            self.plotter.clear()
        elif not self.use_pyvista and hasattr(self, 'ax'):
            self.ax.clear()

        if self.use_pyvista:
            # Use PyVista visualization
            if viz_type == "表面几何":
                self._visualize_surface_geometry(colormap, opacity)
            elif viz_type == "压力分布":
                self._visualize_pressure_distribution(colormap, opacity)
            elif viz_type == "位移场":
                self._visualize_displacement_field(colormap, opacity)
            elif viz_type == "应力场":
                self._visualize_stress_field(colormap, opacity)
            elif viz_type == "接触区域":
                self._visualize_contact_area(colormap, opacity)
            elif viz_type == "变形动画":
                self._prepare_animation_data()
        else:
            # Use Matplotlib fallback visualization
            self._visualize_matplotlib_fallback(viz_type, colormap, opacity)

    def _visualize_surface_geometry(self, colormap: str, opacity: float):
        """Visualize surface geometry"""
        if self.current_mesh is None:
            return

        # Add surface with height as scalar
        self.plotter.add_mesh(
            self.current_mesh,
            scalars=self.current_mesh.points[:, 2],
            cmap=colormap,
            opacity=opacity,
            show_edges=self.show_edges_check.isChecked(),
            show_scalar_bar=self.show_colorbar_check.isChecked()
        )

        self.plotter.add_text("表面几何", position='upper_left', font_size=12)

    def _visualize_pressure_distribution(self, colormap: str, opacity: float):
        """Visualize pressure distribution"""
        if self.current_mesh is None or self.current_results is None:
            return

        pressure = self.current_results.get('pressure_distribution')
        if pressure is None:
            self._show_no_data_message("无压力分布数据")
            return

        # Add pressure visualization
        self.plotter.add_mesh(
            self.current_mesh,
            scalars=pressure.flatten(),
            cmap=colormap,
            opacity=opacity,
            show_edges=self.show_edges_check.isChecked(),
            show_scalar_bar=self.show_colorbar_check.isChecked()
        )

        self.plotter.add_text("压力分布", position='upper_left', font_size=12)

    def _visualize_displacement_field(self, colormap: str, opacity: float):
        """Visualize displacement field"""
        if self.current_mesh is None or self.current_results is None:
            return

        displacement = self.current_results.get('displacement_field')
        if displacement is None:
            self._show_no_data_message("无位移场数据")
            return

        # Add displacement visualization
        self.plotter.add_mesh(
            self.current_mesh,
            scalars=displacement.flatten(),
            cmap=colormap,
            opacity=opacity,
            show_edges=self.show_edges_check.isChecked(),
            show_scalar_bar=self.show_colorbar_check.isChecked()
        )

        self.plotter.add_text("位移场", position='upper_left', font_size=12)

    def _visualize_stress_field(self, colormap: str, opacity: float):
        """Visualize stress field"""
        if self.current_mesh is None or self.current_results is None:
            return

        stress = self.current_results.get('stress_field')
        if stress is None:
            self._show_no_data_message("无应力场数据")
            return

        # Add stress visualization
        self.plotter.add_mesh(
            self.current_mesh,
            scalars=stress.flatten(),
            cmap=colormap,
            opacity=opacity,
            show_edges=self.show_edges_check.isChecked(),
            show_scalar_bar=self.show_colorbar_check.isChecked()
        )

        self.plotter.add_text("应力场", position='upper_left', font_size=12)

    def _visualize_contact_area(self, colormap: str, opacity: float):
        """Visualize contact area"""
        if self.current_mesh is None or self.current_results is None:
            return

        pressure = self.current_results.get('pressure_distribution')
        if pressure is None:
            self._show_no_data_message("无接触区域数据")
            return

        # Create contact mask
        contact_mask = (pressure > 0).astype(float)

        # Add contact area visualization
        self.plotter.add_mesh(
            self.current_mesh,
            scalars=contact_mask.flatten(),
            cmap='RdYlGn',
            opacity=opacity,
            show_edges=self.show_edges_check.isChecked(),
            show_scalar_bar=self.show_colorbar_check.isChecked()
        )

        contact_area = self.current_results.get('contact_area', 0)
        self.plotter.add_text(
            f"接触区域 (面积比: {contact_area:.4f})",
            position='upper_left', font_size=12
        )

    def _prepare_animation_data(self):
        """Prepare data for deformation animation"""
        if self.current_results is None:
            return

        # For now, create simple animation data
        # In a real implementation, this would use time-dependent results
        self.animation_data = []

        # Create some sample animation frames
        surface_data = self.current_results.get('surface_topography')
        if surface_data is not None:
            for i in range(10):
                # Create animated deformation
                frame_data = surface_data * (1 + 0.1 * i * np.sin(surface_data))
                self.animation_data.append(frame_data)

        self._start_animation()

    def _start_animation(self):
        """Start deformation animation"""
        if not self.animation_data:
            return

        self.play_animation_button.setEnabled(False)
        self.stop_animation_button.setEnabled(True)

        self.animation_frame = 0
        self.animation_timer.timeout.connect(self._update_animation_frame)
        self.animation_timer.start(1000 // self.animation_speed_slider.value())

    def _stop_animation(self):
        """Stop deformation animation"""
        self.animation_timer.stop()
        self.play_animation_button.setEnabled(True)
        self.stop_animation_button.setEnabled(False)

    def _update_animation_frame(self):
        """Update animation frame"""
        if not self.animation_data:
            return

        # Update to next frame
        self.animation_frame = (self.animation_frame + 1) % len(self.animation_data)
        frame_data = self.animation_data[self.animation_frame]

        # Update visualization with current frame
        self._create_mesh_from_surface(frame_data)
        self._visualize_surface_geometry(
            self.colormap_combo.currentText(),
            self.opacity_slider.value() / 100.0
        )

    def _update_animation_speed(self):
        """Update animation speed"""
        if self.animation_timer.isActive():
            self.animation_timer.setInterval(1000 // self.animation_speed_slider.value())

    def _update_opacity(self):
        """Update mesh opacity"""
        self._update_visualization()

    def _update_axes(self):
        """Update axes visibility"""
        if self.plotter:
            if self.show_axes_check.isChecked():
                self.plotter.show_axes()
            else:
                self.plotter.hide_axes()

    def _update_colorbar(self):
        """Update colorbar visibility"""
        self._update_visualization()

    def _set_camera_preset(self, preset: str):
        """Set camera to preset position"""
        if not self.plotter:
            return

        if preset == "顶视图":
            self.plotter.view_vector((0, 0, 1))
        elif preset == "前视图":
            self.plotter.view_vector((0, 1, 0))
        elif preset == "侧视图":
            self.plotter.view_vector((1, 0, 0))
        elif preset == "等轴测":
            self.plotter.view_isometric()
        else:  # 默认视角
            self.plotter.view_vector((1, 1, 1))

    def _update_lighting(self, lighting: str):
        """Update lighting settings"""
        # Lighting configuration would be implemented here
        pass

    def _toggle_cross_section(self):
        """Toggle cross-section analysis"""
        # Cross-section analysis would be implemented here
        pass

    def _toggle_isosurface(self):
        """Toggle isosurface display"""
        # Isosurface analysis would be implemented here
        pass

    def _export_stl(self):
        """Export current mesh as STL"""
        if self.current_mesh is None:
            QMessageBox.warning(self, "警告", "无网格数据可导出")
            return

        filepath, _ = QFileDialog.getSaveFileName(
            self, "导出STL", "", "STL文件 (*.stl)")

        if filepath:
            try:
                self.current_mesh.save(filepath)
                QMessageBox.information(self, "成功", f"STL文件已导出: {filepath}")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"导出失败: {e}")

    def _export_vtk(self):
        """Export current mesh as VTK"""
        if self.current_mesh is None:
            QMessageBox.warning(self, "警告", "无网格数据可导出")
            return

        filepath, _ = QFileDialog.getSaveFileName(
            self, "导出VTK", "", "VTK文件 (*.vtk)")

        if filepath:
            try:
                self.current_mesh.save(filepath)
                QMessageBox.information(self, "成功", f"VTK文件已导出: {filepath}")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"导出失败: {e}")

    def _export_screenshot(self):
        """Export screenshot of current visualization"""
        if not self.plotter:
            QMessageBox.warning(self, "警告", "无可视化数据")
            return

        filepath, _ = QFileDialog.getSaveFileName(
            self, "保存截图", "", "PNG图像 (*.png);;JPEG图像 (*.jpg)")

        if filepath:
            try:
                self.plotter.screenshot(filepath)
                QMessageBox.information(self, "成功", f"截图已保存: {filepath}")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"截图保存失败: {e}")

    def _start_distance_measurement(self):
        """Start distance measurement tool"""
        # Distance measurement would be implemented here
        QMessageBox.information(self, "测量工具", "距离测量功能将在后续版本中实现")

    def _start_area_measurement(self):
        """Start area measurement tool"""
        # Area measurement would be implemented here
        QMessageBox.information(self, "测量工具", "面积测量功能将在后续版本中实现")

    def _show_placeholder(self):
        """Show placeholder when no data is available"""
        if self.use_pyvista and self.plotter:
            self.plotter.clear()
            self.plotter.add_text("等待数据...", position='upper_left', font_size=12)
        elif not self.use_pyvista and hasattr(self, 'ax'):
            self.ax.clear()
            self.ax.text2D(0.5, 0.5, "等待数据...", ha='center', va='center', fontsize=12)
            if hasattr(self, 'canvas'):
                self.canvas.draw()

    def _visualize_matplotlib_fallback(self, viz_type: str, colormap: str, opacity: float):
        """Matplotlib fallback visualization"""
        try:
            if not hasattr(self, 'ax') or self.current_results is None:
                return

            # Get surface data
            surface_data = self.current_results.get('surface_topography')
            if surface_data is None:
                return

            # Create mesh grid
            nx, ny = surface_data.shape
            x = np.linspace(0, 1, nx)
            y = np.linspace(0, 1, ny)
            X, Y = np.meshgrid(x, y)

            # Clear previous plot
            self.ax.clear()

            if viz_type == "表面几何":
                self.ax.plot_surface(X, Y, surface_data, cmap=colormap, alpha=opacity)
                self.ax.set_title("表面几何 (Matplotlib)")
                self.ax.set_zlabel("高度")

            elif viz_type == "压力分布":
                pressure = self.current_results.get('pressure_distribution')
                if pressure is not None:
                    self.ax.plot_surface(X, Y, surface_data, facecolors=plt.cm.get_cmap(colormap)(pressure/np.max(pressure)), alpha=opacity)
                    self.ax.set_title("压力分布 (Matplotlib)")
                else:
                    self.ax.text2D(0.5, 0.5, "无压力分布数据", ha='center', va='center')

            elif viz_type == "位移场":
                displacement = self.current_results.get('displacement_field')
                if displacement is not None:
                    Z_displaced = surface_data + displacement * 10  # Scale for visibility
                    self.ax.plot_surface(X, Y, Z_displaced, cmap=colormap, alpha=opacity)
                    self.ax.set_title("位移场 (Matplotlib)")
                else:
                    self.ax.text2D(0.5, 0.5, "无位移场数据", ha='center', va='center')

            elif viz_type == "接触区域":
                pressure = self.current_results.get('pressure_distribution')
                if pressure is not None:
                    contact_mask = (pressure > 0).astype(float)
                    colors = plt.cm.RdYlGn(contact_mask)
                    self.ax.plot_surface(X, Y, surface_data, facecolors=colors, alpha=opacity)
                    contact_area = self.current_results.get('contact_area', 0)
                    self.ax.set_title(f"接触区域 (Matplotlib) - 面积比: {contact_area:.4f}")
                else:
                    self.ax.text2D(0.5, 0.5, "无接触区域数据", ha='center', va='center')

            else:
                self.ax.plot_surface(X, Y, surface_data, cmap=colormap, alpha=opacity)
                self.ax.set_title(f"{viz_type} (Matplotlib)")

            self.ax.set_xlabel("X")
            self.ax.set_ylabel("Y")

            if hasattr(self, 'canvas'):
                self.canvas.draw()

        except Exception as e:
            print(f"Matplotlib 3D可视化失败: {e}")
            self._show_placeholder()

    def _show_no_data_message(self, message: str):
        """Show message when specific data is not available"""
        if self.plotter:
            self.plotter.clear()
            self.plotter.add_text(message, position='upper_left', font_size=12)

    def closeEvent(self, event):
        """Clean up when widget is closed"""
        self._stop_animation()
        if self.plotter:
            self.plotter.close()
        super().closeEvent(event)