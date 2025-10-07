"""
Advanced Postprocessing Analysis for Tamaas GUI
Provides professional-level contact mechanics analysis tools
"""

import numpy as np
import scipy.stats
import scipy.ndimage
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QGroupBox, QComboBox, QCheckBox,
                             QTableWidget, QTableWidgetItem, QSplitter,
                             QTabWidget, QTextEdit, QProgressBar)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure


class AdvancedPostProcessor(QWidget):
    """Advanced postprocessing analysis widget"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_results = None
        self.analysis_results = {}

        self._create_widgets()
        self._create_layout()
        self._connect_signals()

    def _create_widgets(self):
        """Create advanced analysis widgets"""
        # Analysis type selection
        self.analysis_type_combo = QComboBox()
        self.analysis_type_combo.addItems([
            "接触力学分析",
            "统计分析",
            "磨损预测",
            "疲劳分析",
            "塑性变形分析",
            "自定义分析"
        ])

        # Analysis controls
        self.run_analysis_button = QPushButton("运行分析")
        self.export_analysis_button = QPushButton("导出分析结果")
        self.save_analysis_button = QPushButton("保存分析配置")

        # Progress indicator
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)

        # Results display
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(2)
        self.results_table.setHorizontalHeaderLabels(["参数", "值"])

        # Statistics display
        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)

        # Visualization
        self.figure = Figure(figsize=(10, 8))
        self.canvas = FigureCanvas(self.figure)
        self.toolbar = NavigationToolbar(self.canvas, self)

    def _create_layout(self):
        """Create advanced analysis layout"""
        main_layout = QHBoxLayout(self)

        # Left panel - controls
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)

        # Analysis controls group
        controls_group = QGroupBox("分析控制")
        controls_layout = QVBoxLayout(controls_group)

        controls_layout.addWidget(QLabel("分析类型:"))
        controls_layout.addWidget(self.analysis_type_combo)

        controls_layout.addWidget(self.run_analysis_button)
        controls_layout.addWidget(self.progress_bar)

        controls_layout.addStretch()

        # Export group
        export_group = QGroupBox("导出")
        export_layout = QVBoxLayout(export_group)
        export_layout.addWidget(self.export_analysis_button)
        export_layout.addWidget(self.save_analysis_button)

        # Results table group
        results_group = QGroupBox("分析结果")
        results_layout = QVBoxLayout(results_group)
        results_layout.addWidget(self.results_table)

        # Add all groups to left layout
        left_layout.addWidget(controls_group)
        left_layout.addWidget(export_group)
        left_layout.addWidget(results_group)
        left_layout.addStretch()

        # Right panel - visualization and detailed results
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)

        # Create tab widget for different views
        self.right_tab_widget = QTabWidget()

        # Statistics tab
        stats_tab = QWidget()
        stats_layout = QVBoxLayout(stats_tab)
        stats_layout.addWidget(QLabel("详细统计信息:"))
        stats_layout.addWidget(self.stats_text)

        # Visualization tab
        viz_tab = QWidget()
        viz_layout = QVBoxLayout(viz_tab)
        viz_layout.addWidget(self.toolbar)
        viz_layout.addWidget(self.canvas)

        # Add tabs
        self.right_tab_widget.addTab(stats_tab, "统计信息")
        self.right_tab_widget.addTab(viz_tab, "可视化")

        right_layout.addWidget(self.right_tab_widget)

        # Splitter for resizable layout
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([300, 700])

        main_layout.addWidget(splitter)

    def _connect_signals(self):
        """Connect signals to slots"""
        self.run_analysis_button.clicked.connect(self._run_analysis)
        self.export_analysis_button.clicked.connect(self._export_analysis)
        self.save_analysis_button.clicked.connect(self._save_analysis)

    def update_results(self, results: dict):
        """Update analysis with new results"""
        self.current_results = results
        self.analysis_results.clear()

    def _run_analysis(self):
        """Run selected analysis"""
        if self.current_results is None:
            self._show_no_data_message()
            return

        analysis_type = self.analysis_type_combo.currentText()
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)

        try:
            if analysis_type == "接触力学分析":
                self._run_contact_mechanics_analysis()
            elif analysis_type == "统计分析":
                self._run_statistical_analysis()
            elif analysis_type == "磨损预测":
                self._run_wear_prediction()
            elif analysis_type == "疲劳分析":
                self._run_fatigue_analysis()
            elif analysis_type == "塑性变形分析":
                self._run_plastic_deformation_analysis()
            elif analysis_type == "自定义分析":
                self._run_custom_analysis()

            self.progress_bar.setValue(100)
            self._update_results_display()

        except Exception as e:
            print(f"分析失败: {e}")
            self._show_error_message(f"分析失败: {e}")

        finally:
            self.progress_bar.setVisible(False)

    def _run_contact_mechanics_analysis(self):
        """Run comprehensive contact mechanics analysis"""
        pressure = self.current_results.get('pressure_distribution')
        displacement = self.current_results.get('displacement_field')

        if pressure is None:
            raise ValueError("无压力分布数据")

        # Basic contact mechanics metrics
        contact_mask = pressure > 0
        grid_spacing = 1.0  # Assuming unit grid spacing

        # Calculate real contact area
        real_contact_area = np.sum(contact_mask) * grid_spacing**2

        # Pressure statistics
        contact_pressure = pressure[contact_mask]
        mean_pressure = np.mean(contact_pressure) if len(contact_pressure) > 0 else 0
        max_pressure = np.max(pressure)
        min_pressure = np.min(pressure[contact_mask]) if len(contact_pressure) > 0 else 0

        # Pressure distribution statistics
        pressure_flat = pressure.flatten()
        pressure_stats = {
            'skewness': scipy.stats.skew(pressure_flat),
            'kurtosis': scipy.stats.kurtosis(pressure_flat),
            'variance': np.var(pressure_flat),
            'std_dev': np.std(pressure_flat)
        }

        # Contact spot analysis
        labeled_array, num_features = scipy.ndimage.label(contact_mask)
        contact_spots = []
        for i in range(1, num_features + 1):
            spot_mask = labeled_array == i
            spot_area = np.sum(spot_mask) * grid_spacing**2
            spot_pressure_mean = np.mean(pressure[spot_mask]) if spot_area > 0 else 0
            contact_spots.append({
                'area': spot_area,
                'mean_pressure': spot_pressure_mean
            })

        # Store analysis results
        self.analysis_results = {
            'real_contact_area': real_contact_area,
            'mean_pressure': mean_pressure,
            'max_pressure': max_pressure,
            'min_pressure': min_pressure,
            'pressure_statistics': pressure_stats,
            'contact_spots': contact_spots,
            'num_contact_spots': num_features,
            'total_force': self.current_results.get('total_force', 0),
            'contact_area_ratio': self.current_results.get('contact_area', 0)
        }

    def _run_statistical_analysis(self):
        """Run statistical analysis on results"""
        pressure = self.current_results.get('pressure_distribution')
        if pressure is None:
            raise ValueError("无压力分布数据")

        # Statistical analysis
        pressure_flat = pressure.flatten()

        # Basic statistics
        stats = {
            'mean': np.mean(pressure_flat),
            'median': np.median(pressure_flat),
            'std_dev': np.std(pressure_flat),
            'variance': np.var(pressure_flat),
            'min': np.min(pressure_flat),
            'max': np.max(pressure_flat),
            'range': np.max(pressure_flat) - np.min(pressure_flat),
            'skewness': scipy.stats.skew(pressure_flat),
            'kurtosis': scipy.stats.kurtosis(pressure_flat)
        }

        # Percentiles
        percentiles = [1, 5, 10, 25, 50, 75, 90, 95, 99]
        percentile_values = np.percentile(pressure_flat, percentiles)
        stats['percentiles'] = dict(zip(percentiles, percentile_values))

        # Histogram analysis
        hist, bin_edges = np.histogram(pressure_flat, bins=50)
        stats['histogram'] = {
            'counts': hist,
            'bin_edges': bin_edges
        }

        self.analysis_results = {'statistical_analysis': stats}

    def _run_wear_prediction(self):
        """Run wear prediction analysis"""
        pressure = self.current_results.get('pressure_distribution')
        if pressure is None:
            raise ValueError("无压力分布数据")

        # Simplified wear prediction based on Archard's wear law
        # Wear volume ∝ (Load × Sliding distance) / Hardness

        contact_mask = pressure > 0
        mean_pressure = np.mean(pressure[contact_mask]) if np.sum(contact_mask) > 0 else 0
        max_pressure = np.max(pressure)

        # Wear coefficient (simplified)
        wear_coefficient = 1e-7  # Typical value for mild wear
        hardness = 2e9  # Assumed material hardness in Pa

        # Wear prediction
        relative_wear_rate = (mean_pressure * wear_coefficient) / hardness
        critical_wear_pressure = max_pressure * 0.8  # 80% of max pressure

        self.analysis_results = {
            'wear_analysis': {
                'mean_pressure': mean_pressure,
                'max_pressure': max_pressure,
                'wear_coefficient': wear_coefficient,
                'relative_wear_rate': relative_wear_rate,
                'critical_wear_pressure': critical_wear_pressure,
                'wear_risk': '高' if max_pressure > critical_wear_pressure else '低'
            }
        }

    def _run_fatigue_analysis(self):
        """Run fatigue analysis"""
        pressure = self.current_results.get('pressure_distribution')
        if pressure is None:
            raise ValueError("无压力分布数据")

        # Simplified fatigue analysis
        max_pressure = np.max(pressure)
        pressure_range = np.max(pressure) - np.min(pressure)

        # Fatigue strength estimation
        fatigue_strength = 0.5 * max_pressure  # Simplified assumption
        safety_factor = fatigue_strength / max_pressure if max_pressure > 0 else float('inf')

        # Fatigue life estimation (simplified)
        cycles_to_failure = 1e6 * (fatigue_strength / max_pressure)**3 if max_pressure > 0 else float('inf')

        self.analysis_results = {
            'fatigue_analysis': {
                'max_pressure': max_pressure,
                'pressure_range': pressure_range,
                'fatigue_strength': fatigue_strength,
                'safety_factor': safety_factor,
                'cycles_to_failure': cycles_to_failure,
                'fatigue_risk': '高' if safety_factor < 1.5 else '低'
            }
        }

    def _run_plastic_deformation_analysis(self):
        """Run plastic deformation analysis"""
        pressure = self.current_results.get('pressure_distribution')
        if pressure is None:
            raise ValueError("无压力分布数据")

        # Simplified plastic deformation analysis
        max_pressure = np.max(pressure)
        yield_strength = 500e6  # Assumed yield strength in Pa

        # Plastic zone estimation
        plastic_zone_ratio = max_pressure / yield_strength
        plastic_deformation_occurred = plastic_zone_ratio > 1.0

        # Plastic strain estimation
        if plastic_deformation_occurred:
            plastic_strain = 0.1 * (plastic_zone_ratio - 1.0)  # Simplified
        else:
            plastic_strain = 0.0

        self.analysis_results = {
            'plastic_deformation_analysis': {
                'max_pressure': max_pressure,
                'yield_strength': yield_strength,
                'plastic_zone_ratio': plastic_zone_ratio,
                'plastic_deformation_occurred': plastic_deformation_occurred,
                'estimated_plastic_strain': plastic_strain,
                'plasticity_risk': '高' if plastic_zone_ratio > 0.8 else '低'
            }
        }

    def _run_custom_analysis(self):
        """Run custom analysis (placeholder for user-defined analysis)"""
        # This would integrate with a custom script system
        self.analysis_results = {
            'custom_analysis': {
                'status': '自定义分析功能将在后续版本中实现',
                'suggestion': '请使用Python脚本编辑器定义自定义分析流程'
            }
        }

    def _update_results_display(self):
        """Update results display with analysis results"""
        # Update results table
        self.results_table.setRowCount(0)

        if not self.analysis_results:
            return

        row = 0
        for category, results in self.analysis_results.items():
            if isinstance(results, dict):
                for key, value in results.items():
                    self.results_table.insertRow(row)
                    self.results_table.setItem(row, 0, QTableWidgetItem(f"{category}.{key}"))

                    if isinstance(value, (int, float)):
                        display_value = f"{value:.6g}"
                    else:
                        display_value = str(value)

                    self.results_table.setItem(row, 1, QTableWidgetItem(display_value))
                    row += 1

        # Update statistics text
        stats_text = self._format_statistics_text()
        self.stats_text.setText(stats_text)

        # Update visualization
        self._update_visualization()

    def _format_statistics_text(self) -> str:
        """Format statistics as HTML text"""
        if not self.analysis_results:
            return "<b>无分析结果</b>"

        html = "<b>高级分析结果</b><br><br>"

        for category, results in self.analysis_results.items():
            html += f"<b>{category}:</b><br>"

            if isinstance(results, dict):
                for key, value in results.items():
                    if isinstance(value, (int, float)):
                        display_value = f"{value:.6g}"
                    else:
                        display_value = str(value)

                    html += f"&nbsp;&nbsp;{key}: {display_value}<br>"
            else:
                html += f"&nbsp;&nbsp;{results}<br>"

            html += "<br>"

        return html

    def _update_visualization(self):
        """Update visualization with analysis results"""
        self.figure.clear()

        if not self.analysis_results:
            ax = self.figure.add_subplot(111)
            ax.text(0.5, 0.5, "无分析数据",
                    horizontalalignment='center', verticalalignment='center',
                    transform=ax.transAxes, fontsize=14, color='gray')
            ax.set_xticks([])
            ax.set_yticks([])
        else:
            # Create appropriate visualization based on analysis type
            analysis_type = self.analysis_type_combo.currentText()

            if analysis_type == "统计分析":
                self._plot_statistical_analysis()
            elif analysis_type == "接触力学分析":
                self._plot_contact_mechanics_analysis()
            else:
                self._plot_generic_analysis()

        self.canvas.draw()

    def _plot_statistical_analysis(self):
        """Plot statistical analysis results"""
        stats = self.analysis_results.get('statistical_analysis', {})

        if not stats:
            return

        # Create histogram
        ax1 = self.figure.add_subplot(121)

        pressure = self.current_results.get('pressure_distribution')
        if pressure is not None:
            ax1.hist(pressure.flatten(), bins=50, alpha=0.7, color='blue', edgecolor='black')
            ax1.set_title("压力分布直方图")
            ax1.set_xlabel("压力 (Pa)")
            ax1.set_ylabel("频率")

        # Create box plot
        ax2 = self.figure.add_subplot(122)
        if pressure is not None:
            ax2.boxplot(pressure.flatten())
            ax2.set_title("压力分布箱线图")
            ax2.set_ylabel("压力 (Pa)")

        self.figure.tight_layout()

    def _plot_contact_mechanics_analysis(self):
        """Plot contact mechanics analysis results"""
        pressure = self.current_results.get('pressure_distribution')
        if pressure is None:
            return

        ax = self.figure.add_subplot(111)

        # Plot pressure distribution with contact spots highlighted
        im = ax.imshow(pressure, cmap='viridis')
        ax.set_title("接触压力分布与接触斑点")
        ax.set_xlabel("X")
        ax.set_ylabel("Y")

        # Add colorbar
        self.figure.colorbar(im, ax=ax, label='压力 (Pa)')

    def _plot_generic_analysis(self):
        """Plot generic analysis results"""
        ax = self.figure.add_subplot(111)

        # Create a simple bar chart showing key metrics
        metrics = []
        values = []

        for category, results in self.analysis_results.items():
            if isinstance(results, dict):
                for key, value in results.items():
                    if isinstance(value, (int, float)) and not np.isnan(value):
                        metrics.append(f"{category}.{key}")
                        values.append(value)

        if metrics:
            # Limit to top 10 metrics for readability
            if len(metrics) > 10:
                metrics = metrics[:10]
                values = values[:10]

            y_pos = np.arange(len(metrics))
            ax.barh(y_pos, values, align='center')
            ax.set_yticks(y_pos)
            ax.set_yticklabels(metrics)
            ax.set_xlabel("值")
            ax.set_title("关键分析指标")

    def _export_analysis(self):
        """Export analysis results"""
        if not self.analysis_results:
            self._show_no_data_message()
            return

        # Export functionality would be implemented here
        print("导出分析结果功能将在后续版本中实现")

    def _save_analysis(self):
        """Save analysis configuration"""
        # Save configuration functionality would be implemented here
        print("保存分析配置功能将在后续版本中实现")

    def _show_no_data_message(self):
        """Show message when no data is available"""
        self.results_table.setRowCount(0)
        self.stats_text.setText("<b>无分析数据</b><br>请先运行求解器获取结果数据")

        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.text(0.5, 0.5, "无分析数据\n请先运行求解器",
                horizontalalignment='center', verticalalignment='center',
                transform=ax.transAxes, fontsize=14, color='gray')
        ax.set_xticks([])
        ax.set_yticks([])
        self.canvas.draw()

    def _show_error_message(self, message: str):
        """Show error message"""
        self.stats_text.setText(f"<b>分析错误:</b><br>{message}")

        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.text(0.5, 0.5, f"分析错误:\n{message}",
                horizontalalignment='center', verticalalignment='center',
                transform=ax.transAxes, fontsize=12, color='red')
        ax.set_xticks([])
        ax.set_yticks([])
        self.canvas.draw()