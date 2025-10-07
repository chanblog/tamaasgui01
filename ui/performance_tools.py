"""
Performance Tools Interface for Tamaas GUI
Provides UI for performance monitoring and optimization
"""

import time
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QGroupBox, QComboBox, QCheckBox,
                             QTableWidget, QTableWidgetItem, QProgressBar,
                             QSplitter, QTabWidget, QTextEdit, QSpinBox,
                             QDoubleSpinBox, QSlider)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure

from utils.performance import (PerformanceMonitor, DataChunker,
                              ParallelProcessor, MemoryManager, CacheManager)


class PerformanceTools(QWidget):
    """Performance monitoring and optimization tools"""

    def __init__(self, parent=None):
        super().__init__(parent)

        # Initialize performance components
        self.performance_monitor = PerformanceMonitor()
        self.data_chunker = DataChunker()
        self.parallel_processor = ParallelProcessor()
        self.memory_manager = MemoryManager()
        self.cache_manager = CacheManager()

        self.monitoring_timer = QTimer()
        self.monitoring_timer.timeout.connect(self._update_performance_display)

        self._create_widgets()
        self._create_layout()
        self._connect_signals()

        # Connect performance monitor signals
        self.performance_monitor.performance_updated.connect(self._on_performance_updated)

    def _create_widgets(self):
        """Create performance tools widgets"""
        # Monitoring controls
        self.start_monitoring_button = QPushButton("开始监控")
        self.stop_monitoring_button = QPushButton("停止监控")
        self.stop_monitoring_button.setEnabled(False)

        self.monitoring_interval_spin = QDoubleSpinBox()
        self.monitoring_interval_spin.setRange(0.1, 10.0)
        self.monitoring_interval_spin.setValue(1.0)
        self.monitoring_interval_spin.setSuffix(" 秒")

        # Performance metrics display
        self.cpu_label = QLabel("CPU: --%")
        self.memory_label = QLabel("内存: --%")
        self.process_memory_label = QLabel("进程内存: -- MB")

        # Optimization controls
        self.enable_caching_check = QCheckBox("启用结果缓存")
        self.enable_caching_check.setChecked(True)

        self.enable_parallel_check = QCheckBox("启用并行计算")
        self.enable_parallel_check.setChecked(True)

        self.chunk_size_spin = QSpinBox()
        self.chunk_size_spin.setRange(64, 4096)
        self.chunk_size_spin.setValue(1024)
        self.chunk_size_spin.setSuffix(" 像素")

        self.memory_limit_spin = QDoubleSpinBox()
        self.memory_limit_spin.setRange(1.0, 64.0)
        self.memory_limit_spin.setValue(8.0)
        self.memory_limit_spin.setSuffix(" GB")

        # Action buttons
        self.optimize_memory_button = QPushButton("优化内存使用")
        self.clear_cache_button = QPushButton("清空缓存")
        self.generate_report_button = QPushButton("生成性能报告")

        # Progress indicator
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)

        # Performance visualization
        self.figure = Figure(figsize=(10, 8))
        self.canvas = FigureCanvas(self.figure)
        self.toolbar = NavigationToolbar(self.canvas, self)

        # Statistics table
        self.stats_table = QTableWidget()
        self.stats_table.setColumnCount(2)
        self.stats_table.setHorizontalHeaderLabels(["指标", "值"])

        # Log display
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(150)

    def _create_layout(self):
        """Create performance tools layout"""
        main_layout = QHBoxLayout(self)

        # Left panel - controls
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)

        # Monitoring group
        monitoring_group = QGroupBox("性能监控")
        monitoring_layout = QVBoxLayout(monitoring_group)

        monitoring_controls_layout = QHBoxLayout()
        monitoring_controls_layout.addWidget(self.start_monitoring_button)
        monitoring_controls_layout.addWidget(self.stop_monitoring_button)
        monitoring_layout.addLayout(monitoring_controls_layout)

        monitoring_layout.addWidget(QLabel("监控间隔:"))
        monitoring_layout.addWidget(self.monitoring_interval_spin)

        # Current metrics
        metrics_layout = QVBoxLayout()
        metrics_layout.addWidget(self.cpu_label)
        metrics_layout.addWidget(self.memory_label)
        metrics_layout.addWidget(self.process_memory_label)
        monitoring_layout.addLayout(metrics_layout)

        monitoring_layout.addStretch()

        # Optimization group
        optimization_group = QGroupBox("性能优化")
        optimization_layout = QVBoxLayout(optimization_group)

        optimization_layout.addWidget(self.enable_caching_check)
        optimization_layout.addWidget(self.enable_parallel_check)

        optimization_layout.addWidget(QLabel("数据分块大小:"))
        optimization_layout.addWidget(self.chunk_size_spin)

        optimization_layout.addWidget(QLabel("内存限制:"))
        optimization_layout.addWidget(self.memory_limit_spin)

        optimization_layout.addStretch()

        # Actions group
        actions_group = QGroupBox("操作")
        actions_layout = QVBoxLayout(actions_group)

        actions_layout.addWidget(self.optimize_memory_button)
        actions_layout.addWidget(self.clear_cache_button)
        actions_layout.addWidget(self.generate_report_button)
        actions_layout.addWidget(self.progress_bar)

        actions_layout.addStretch()

        # Add all groups to left layout
        left_layout.addWidget(monitoring_group)
        left_layout.addWidget(optimization_group)
        left_layout.addWidget(actions_group)
        left_layout.addStretch()

        # Right panel - visualization and statistics
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)

        # Create tab widget for different views
        self.right_tab_widget = QTabWidget()

        # Visualization tab
        viz_tab = QWidget()
        viz_layout = QVBoxLayout(viz_tab)

        viz_layout.addWidget(self.toolbar)
        viz_layout.addWidget(self.canvas)

        # Statistics tab
        stats_tab = QWidget()
        stats_layout = QVBoxLayout(stats_tab)

        stats_layout.addWidget(QLabel("性能统计:"))
        stats_layout.addWidget(self.stats_table)

        # Log tab
        log_tab = QWidget()
        log_layout = QVBoxLayout(log_tab)

        log_layout.addWidget(QLabel("性能日志:"))
        log_layout.addWidget(self.log_text)

        # Add tabs
        self.right_tab_widget.addTab(viz_tab, "可视化")
        self.right_tab_widget.addTab(stats_tab, "统计")
        self.right_tab_widget.addTab(log_tab, "日志")

        right_layout.addWidget(self.right_tab_widget)

        # Splitter for resizable layout
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([300, 700])

        main_layout.addWidget(splitter)

    def _connect_signals(self):
        """Connect signals to slots"""
        self.start_monitoring_button.clicked.connect(self._start_monitoring)
        self.stop_monitoring_button.clicked.connect(self._stop_monitoring)

        self.optimize_memory_button.clicked.connect(self._optimize_memory)
        self.clear_cache_button.clicked.connect(self._clear_cache)
        self.generate_report_button.clicked.connect(self._generate_report)

        self.memory_limit_spin.valueChanged.connect(self._update_memory_limit)
        self.chunk_size_spin.valueChanged.connect(self._update_chunk_size)

    def _start_monitoring(self):
        """Start performance monitoring"""
        interval = self.monitoring_interval_spin.value()
        self.performance_monitor.start_monitoring(interval)

        self.start_monitoring_button.setEnabled(False)
        self.stop_monitoring_button.setEnabled(True)

        self._log_message("性能监控已启动")

    def _stop_monitoring(self):
        """Stop performance monitoring"""
        self.performance_monitor.stop_monitoring()

        self.start_monitoring_button.setEnabled(True)
        self.stop_monitoring_button.setEnabled(False)

        self._log_message("性能监控已停止")

    def _on_performance_updated(self, metrics: dict):
        """Handle performance metrics update"""
        # Update labels
        self.cpu_label.setText(f"CPU: {metrics['cpu_percent']:.1f}%")
        self.memory_label.setText(f"内存: {metrics['memory_percent']:.1f}%")
        self.process_memory_label.setText(f"进程内存: {metrics['process_memory_mb']:.1f} MB")

        # Update visualization
        self._update_performance_plot(metrics)

        # Update statistics table periodically
        if len(self.performance_monitor.metrics_history['cpu_percent']) % 10 == 0:
            self._update_statistics_table()

    def _update_performance_plot(self, metrics: dict):
        """Update performance visualization plot"""
        self.figure.clear()

        # Create subplots for different metrics
        ax1 = self.figure.add_subplot(221)  # CPU
        ax2 = self.figure.add_subplot(222)  # Memory
        ax3 = self.figure.add_subplot(223)  # Process memory
        ax4 = self.figure.add_subplot(224)  # Disk I/O

        # Plot CPU usage
        cpu_history = self.performance_monitor.metrics_history['cpu_percent']
        if cpu_history:
            ax1.plot(cpu_history, 'b-', linewidth=1)
            ax1.set_title("CPU使用率")
            ax1.set_ylabel("百分比 (%)")
            ax1.grid(True, alpha=0.3)

        # Plot memory usage
        memory_history = self.performance_monitor.metrics_history['memory_percent']
        if memory_history:
            ax2.plot(memory_history, 'r-', linewidth=1)
            ax2.set_title("系统内存使用率")
            ax2.set_ylabel("百分比 (%)")
            ax2.grid(True, alpha=0.3)

        # Plot process memory
        process_memory_history = self.performance_monitor.metrics_history['memory_used']
        if process_memory_history:
            ax3.plot(process_memory_history, 'g-', linewidth=1)
            ax3.set_title("进程内存使用")
            ax3.set_ylabel("内存 (GB)")
            ax3.grid(True, alpha=0.3)

        # Plot disk I/O (simplified)
        disk_history = self.performance_monitor.metrics_history['disk_io']
        if disk_history:
            # This would need proper disk I/O data
            ax4.text(0.5, 0.5, "磁盘I/O监控\n(需要更多数据)",
                    horizontalalignment='center', verticalalignment='center',
                    transform=ax4.transAxes, fontsize=12)
        else:
            ax4.text(0.5, 0.5, "磁盘I/O监控\n(数据不足)",
                    horizontalalignment='center', verticalalignment='center',
                    transform=ax4.transAxes, fontsize=12)

        ax4.set_title("磁盘I/O")

        self.figure.tight_layout()
        self.canvas.draw()

    def _update_statistics_table(self):
        """Update performance statistics table"""
        summary = self.performance_monitor.get_performance_summary()
        cache_stats = self.cache_manager.get_cache_stats()
        memory_report = self.memory_manager.get_memory_usage_report()

        self.stats_table.setRowCount(0)

        # Add performance statistics
        stats = [
            ("监控时长", f"{len(self.performance_monitor.metrics_history['cpu_percent'])} 样本"),
            ("平均CPU使用率", f"{summary.get('cpu_percent_mean', 0):.1f}%"),
            ("最大CPU使用率", f"{summary.get('cpu_percent_max', 0):.1f}%"),
            ("平均内存使用率", f"{summary.get('memory_percent_mean', 0):.1f}%"),
            ("最大内存使用率", f"{summary.get('memory_percent_max', 0):.1f}%"),
        ]

        # Add cache statistics
        stats.extend([
            ("缓存项目数", f"{cache_stats.get('num_items', 0)}"),
            ("缓存大小", f"{cache_stats.get('total_size_mb', 0):.1f} MB"),
            ("最大缓存大小", f"{cache_stats.get('max_size_mb', 0):.1f} MB"),
        ])

        # Add memory management statistics
        stats.extend([
            ("管理内存", f"{memory_report.get('total_managed_memory_gb', 0):.2f} GB"),
            ("管理数组数", f"{memory_report.get('num_managed_arrays', 0)}"),
            ("系统可用内存", f"{memory_report.get('system_available_gb', 0):.2f} GB"),
        ])

        for row, (name, value) in enumerate(stats):
            self.stats_table.insertRow(row)
            self.stats_table.setItem(row, 0, QTableWidgetItem(name))
            self.stats_table.setItem(row, 1, QTableWidgetItem(value))

    def _update_performance_display(self):
        """Update performance display (for timer-based updates)"""
        # This method can be used for periodic updates
        pass

    def _optimize_memory(self):
        """Optimize memory usage"""
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)

        try:
            # Clean up unused arrays
            self.memory_manager.cleanup_unused_arrays()
            self.progress_bar.setValue(50)

            # Clear cache if needed
            if self.performance_monitor.check_memory_threshold(80.0):
                self.cache_manager.clear()
                self._log_message("内存使用过高，已清空缓存")

            self.progress_bar.setValue(100)
            self._log_message("内存优化完成")

        except Exception as e:
            self._log_message(f"内存优化失败: {e}")

        finally:
            self.progress_bar.setVisible(False)

    def _clear_cache(self):
        """Clear all cache"""
        self.cache_manager.clear()
        self._log_message("缓存已清空")
        self._update_statistics_table()

    def _generate_report(self):
        """Generate performance report"""
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)

        try:
            # Collect performance data
            summary = self.performance_monitor.get_performance_summary()
            cache_stats = self.cache_manager.get_cache_stats()
            memory_report = self.memory_manager.get_memory_usage_report()

            self.progress_bar.setValue(50)

            # Generate report content
            report = self._format_performance_report(summary, cache_stats, memory_report)

            # Show in log
            self.log_text.setText(report)
            self.progress_bar.setValue(100)

            self._log_message("性能报告已生成")

        except Exception as e:
            self._log_message(f"报告生成失败: {e}")

        finally:
            self.progress_bar.setVisible(False)

    def _format_performance_report(self, summary: dict, cache_stats: dict, memory_report: dict) -> str:
        """Format performance report as text"""
        report = "=== 性能分析报告 ===\n\n"

        report += "系统性能统计:\n"
        report += f"  平均CPU使用率: {summary.get('cpu_percent_mean', 0):.1f}%\n"
        report += f"  最大CPU使用率: {summary.get('cpu_percent_max', 0):.1f}%\n"
        report += f"  平均内存使用率: {summary.get('memory_percent_mean', 0):.1f}%\n"
        report += f"  最大内存使用率: {summary.get('memory_percent_max', 0):.1f}%\n\n"

        report += "缓存统计:\n"
        report += f"  缓存项目数: {cache_stats.get('num_items', 0)}\n"
        report += f"  缓存大小: {cache_stats.get('total_size_mb', 0):.1f} MB\n"
        report += f"  最大缓存大小: {cache_stats.get('max_size_mb', 0):.1f} MB\n\n"

        report += "内存管理:\n"
        report += f"  管理内存: {memory_report.get('total_managed_memory_gb', 0):.2f} GB\n"
        report += f"  管理数组数: {memory_report.get('num_managed_arrays', 0)}\n"
        report += f"  系统可用内存: {memory_report.get('system_available_gb', 0):.2f} GB\n\n"

        report += "优化建议:\n"
        if summary.get('cpu_percent_mean', 0) > 80:
            report += "  - CPU使用率较高，建议减少并行计算线程数\n"
        if summary.get('memory_percent_mean', 0) > 80:
            report += "  - 内存使用率较高，建议增加内存或优化数据分块\n"
        if cache_stats.get('total_size_mb', 0) > cache_stats.get('max_size_mb', 0) * 0.8:
            report += "  - 缓存接近上限，建议清理不常用数据\n"

        report += f"\n生成时间: {time.strftime('%Y-%m-%d %H:%M:%S')}"

        return report

    def _update_memory_limit(self):
        """Update memory limit setting"""
        limit_gb = self.memory_limit_spin.value()
        self.memory_manager.memory_limit_bytes = limit_gb * 1024**3
        self._log_message(f"内存限制已更新为 {limit_gb} GB")

    def _update_chunk_size(self):
        """Update chunk size setting"""
        chunk_size = self.chunk_size_spin.value()
        self.data_chunker.chunk_size = chunk_size
        self._log_message(f"数据分块大小已更新为 {chunk_size} 像素")

    def _log_message(self, message: str):
        """Add message to log"""
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")

    def get_performance_components(self):
        """Get performance components for use by other modules"""
        return {
            'performance_monitor': self.performance_monitor,
            'data_chunker': self.data_chunker,
            'parallel_processor': self.parallel_processor,
            'memory_manager': self.memory_manager,
            'cache_manager': self.cache_manager
        }

    def closeEvent(self, event):
        """Clean up when widget is closed"""
        self._stop_monitoring()
        super().closeEvent(event)