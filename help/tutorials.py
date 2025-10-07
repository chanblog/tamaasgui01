"""
Interactive Tutorial System for Tamaas GUI
Provides step-by-step tutorials for learning the software
"""

import os
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QTextEdit, QListWidget, QListWidgetItem,
                             QProgressBar, QGroupBox, QCheckBox, QMessageBox,
                             QSplitter, QFrame)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QPixmap


class TutorialSystem(QWidget):
    """Interactive tutorial system"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_tutorial = None
        self.current_step = 0
        self.tutorials = self._load_tutorials()

        self._create_widgets()
        self._create_layout()
        self._connect_signals()

        # Load first tutorial
        self._load_tutorial_list()

    def _create_widgets(self):
        """Create tutorial system widgets"""
        # Tutorial list
        self.tutorial_list = QListWidget()

        # Tutorial content
        self.tutorial_title = QLabel("选择教程开始学习")
        self.tutorial_title.setFont(QFont("", 14, QFont.Bold))

        self.tutorial_description = QTextEdit()
        self.tutorial_description.setReadOnly(True)

        self.step_content = QTextEdit()
        self.step_content.setReadOnly(True)

        # Navigation controls
        self.prev_button = QPushButton("上一步")
        self.next_button = QPushButton("下一步")
        self.restart_button = QPushButton("重新开始")
        self.complete_button = QPushButton("标记完成")

        # Progress
        self.progress_bar = QProgressBar()
        self.progress_label = QLabel("进度: 0%")

        # Completion status
        self.completion_status = QLabel("")

    def _create_layout(self):
        """Create tutorial system layout"""
        main_layout = QHBoxLayout(self)

        # Left panel - tutorial list
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)

        left_layout.addWidget(QLabel("可用教程:"))
        left_layout.addWidget(self.tutorial_list)

        # Right panel - tutorial content
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)

        # Tutorial header
        right_layout.addWidget(self.tutorial_title)
        right_layout.addWidget(self.tutorial_description)

        # Step content
        right_layout.addWidget(QLabel("当前步骤:"))
        right_layout.addWidget(self.step_content)

        # Navigation controls
        nav_layout = QHBoxLayout()
        nav_layout.addWidget(self.prev_button)
        nav_layout.addWidget(self.next_button)
        nav_layout.addWidget(self.restart_button)
        nav_layout.addWidget(self.complete_button)
        nav_layout.addStretch()
        right_layout.addLayout(nav_layout)

        # Progress
        progress_layout = QHBoxLayout()
        progress_layout.addWidget(self.progress_bar)
        progress_layout.addWidget(self.progress_label)
        right_layout.addLayout(progress_layout)

        # Completion status
        right_layout.addWidget(self.completion_status)

        right_layout.addStretch()

        # Splitter for resizable layout
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([300, 700])

        main_layout.addWidget(splitter)

    def _connect_signals(self):
        """Connect signals to slots"""
        self.tutorial_list.itemClicked.connect(self._on_tutorial_selected)
        self.prev_button.clicked.connect(self._previous_step)
        self.next_button.clicked.connect(self._next_step)
        self.restart_button.clicked.connect(self._restart_tutorial)
        self.complete_button.clicked.connect(self._mark_completed)

    def _load_tutorials(self):
        """Load tutorial data"""
        return {
            "getting_started": {
                "title": "开始使用 Tamaas GUI",
                "description": "学习基本界面和创建第一个项目",
                "difficulty": "初级",
                "duration": "15 分钟",
                "steps": [
                    {
                        "title": "欢迎",
                        "content": "欢迎使用 Tamaas GUI 教程系统。本教程将引导您完成软件的基本使用。",
                        "action": "无"
                    },
                    {
                        "title": "界面概览",
                        "content": "了解主界面的各个组成部分：项目树、属性面板、可视化区域和输出控制台。",
                        "action": "观察界面布局"
                    },
                    {
                        "title": "创建新项目",
                        "content": "点击文件菜单 → 新建，或使用快捷键 Ctrl+N 创建新项目。",
                        "action": "创建新项目"
                    },
                    {
                        "title": "定义材料",
                        "content": "在项目树中右键点击'材料'，选择'添加材料'，输入材料属性。",
                        "action": "添加一个材料"
                    },
                    {
                        "title": "设置几何",
                        "content": "导入或生成表面几何数据。您可以使用内置的几何生成器。",
                        "action": "生成一个简单表面"
                    },
                    {
                        "title": "运行分析",
                        "content": "切换到求解器标签页，配置参数并点击'求解'按钮。",
                        "action": "运行一次分析"
                    },
                    {
                        "title": "查看结果",
                        "content": "在可视化标签页查看分析结果，包括压力分布和接触特性。",
                        "action": "查看分析结果"
                    }
                ]
            },
            "basic_contact_analysis": {
                "title": "基础接触分析",
                "description": "学习如何进行基本的接触力学分析",
                "difficulty": "初级",
                "duration": "20 分钟",
                "steps": [
                    {
                        "title": "分析目标",
                        "content": "学习计算两个弹性体之间的接触压力分布。",
                        "action": "理解分析目标"
                    },
                    {
                        "title": "材料设置",
                        "content": "定义接触对的材料属性，包括弹性模量和泊松比。",
                        "action": "设置材料参数"
                    },
                    {
                        "title": "几何定义",
                        "content": "创建或导入接触表面的几何形状。",
                        "action": "定义接触几何"
                    },
                    {
                        "title": "边界条件",
                        "content": "设置载荷和约束条件。",
                        "action": "应用边界条件"
                    },
                    {
                        "title": "求解设置",
                        "content": "配置求解器参数和收敛准则。",
                        "action": "配置求解器"
                    },
                    {
                        "title": "结果解释",
                        "content": "理解接触压力、接触面积等关键指标。",
                        "action": "分析结果"
                    }
                ]
            },
            "advanced_analysis": {
                "title": "高级分析技术",
                "description": "学习使用高级分析功能",
                "difficulty": "中级",
                "duration": "30 分钟",
                "steps": [
                    {
                        "title": "统计分析",
                        "content": "使用统计工具分析压力分布特性。",
                        "action": "运行统计分析"
                    },
                    {
                        "title": "疲劳预测",
                        "content": "基于接触结果预测疲劳寿命。",
                        "action": "进行疲劳分析"
                    },
                    {
                        "title": "磨损分析",
                        "content": "评估接触表面的磨损特性。",
                        "action": "计算磨损量"
                    },
                    {
                        "title": "参数敏感性",
                        "content": "分析关键参数对结果的影响。",
                        "action": "敏感性分析"
                    }
                ]
            },
            "parametric_study": {
                "title": "参数研究",
                "description": "学习如何进行参数化研究",
                "difficulty": "中级",
                "duration": "25 分钟",
                "steps": [
                    {
                        "title": "研究目标",
                        "content": "定义参数研究的目标和范围。",
                        "action": "设定研究目标"
                    },
                    {
                        "title": "参数定义",
                        "content": "选择要研究的参数和变化范围。",
                        "action": "定义参数"
                    },
                    {
                        "title": "实验设计",
                        "content": "设计参数组合的实验方案。",
                        "action": "创建实验设计"
                    },
                    {
                        "title": "批量运行",
                        "content": "自动运行所有参数组合的分析。",
                        "action": "执行批量分析"
                    },
                    {
                        "title": "结果分析",
                        "content": "分析参数对结果的影响规律。",
                        "action": "分析参数影响"
                    }
                ]
            }
        }

    def _load_tutorial_list(self):
        """Load tutorial list"""
        self.tutorial_list.clear()

        for tutorial_id, tutorial_info in self.tutorials.items():
            item_text = f"{tutorial_info['title']}\n"
            item_text += f"难度: {tutorial_info['difficulty']} | "
            item_text += f"时长: {tutorial_info['duration']}"

            item = QListWidgetItem(item_text)
            item.setData(Qt.UserRole, tutorial_id)
            self.tutorial_list.addItem(item)

    def _on_tutorial_selected(self, item):
        """Handle tutorial selection"""
        tutorial_id = item.data(Qt.UserRole)
        self.current_tutorial = self.tutorials.get(tutorial_id)

        if self.current_tutorial:
            self._start_tutorial()

    def _start_tutorial(self):
        """Start selected tutorial"""
        self.current_step = 0
        self._update_tutorial_display()

    def _update_tutorial_display(self):
        """Update tutorial display with current step"""
        if not self.current_tutorial:
            return

        # Update title and description
        self.tutorial_title.setText(self.current_tutorial['title'])
        self.tutorial_description.setText(self.current_tutorial['description'])

        # Update step content
        if self.current_step < len(self.current_tutorial['steps']):
            step = self.current_tutorial['steps'][self.current_step]

            content_html = f"""
            <h2>{step['title']}</h2>
            <p>{step['content']}</p>
            """

            if step['action'] != "无":
                content_html += f"""
                <div style="background-color: #f8f9fa; padding: 10px; border-left: 4px solid #007bff;">
                    <strong>操作要求:</strong> {step['action']}
                </div>
                """

            self.step_content.setHtml(content_html)

        # Update navigation buttons
        self.prev_button.setEnabled(self.current_step > 0)
        self.next_button.setEnabled(self.current_step < len(self.current_tutorial['steps']) - 1)

        # Update progress
        total_steps = len(self.current_tutorial['steps'])
        progress = int((self.current_step / total_steps) * 100) if total_steps > 0 else 0
        self.progress_bar.setValue(progress)
        self.progress_label.setText(f"进度: {progress}%")

        # Update completion status
        if self.current_step == total_steps - 1:
            self.completion_status.setText("教程即将完成！")
            self.completion_status.setStyleSheet("color: green; font-weight: bold;")
        else:
            self.completion_status.setText("")

    def _previous_step(self):
        """Go to previous step"""
        if self.current_step > 0:
            self.current_step -= 1
            self._update_tutorial_display()

    def _next_step(self):
        """Go to next step"""
        if self.current_tutorial and self.current_step < len(self.current_tutorial['steps']) - 1:
            self.current_step += 1
            self._update_tutorial_display()

    def _restart_tutorial(self):
        """Restart current tutorial"""
        if self.current_tutorial:
            reply = QMessageBox.question(
                self, "重新开始",
                "确定要重新开始当前教程吗？",
                QMessageBox.Yes | QMessageBox.No
            )

            if reply == QMessageBox.Yes:
                self._start_tutorial()

    def _mark_completed(self):
        """Mark tutorial as completed"""
        if self.current_tutorial:
            QMessageBox.information(
                self, "教程完成",
                f"恭喜！您已完成 '{self.current_tutorial['title']}' 教程。"
            )

    def get_tutorial_progress(self) -> dict:
        """Get tutorial progress information"""
        return {
            "current_tutorial": self.current_tutorial['title'] if self.current_tutorial else None,
            "current_step": self.current_step,
            "total_steps": len(self.current_tutorial['steps']) if self.current_tutorial else 0,
            "progress_percent": self.progress_bar.value()
        }

    def show_tutorial(self, tutorial_id: str):
        """Show specific tutorial"""
        tutorial = self.tutorials.get(tutorial_id)
        if tutorial:
            self.current_tutorial = tutorial
            self._start_tutorial()

    def get_available_tutorials(self) -> list:
        """Get list of available tutorials"""
        return [
            {
                "id": tutorial_id,
                "title": info["title"],
                "description": info["description"],
                "difficulty": info["difficulty"],
                "duration": info["duration"]
            }
            for tutorial_id, info in self.tutorials.items()
        ]