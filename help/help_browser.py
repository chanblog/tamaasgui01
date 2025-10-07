"""
Integrated Help Browser for Tamaas GUI
Provides comprehensive documentation with search functionality
"""

import os
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QLineEdit, QTreeWidget, QTreeWidgetItem,
                             QTextBrowser, QSplitter, QTabWidget, QProgressBar,
                             QMessageBox)
from PyQt5.QtCore import Qt, QUrl
from PyQt5.QtGui import QFont, QDesktopServices


class HelpBrowser(QWidget):
    """Integrated help browser with search functionality"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.help_content = self._load_help_content()

        self._create_widgets()
        self._create_layout()
        self._connect_signals()

        # Load initial content
        self._load_initial_content()

    def _create_widgets(self):
        """Create help browser widgets"""
        # Search controls
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("搜索帮助内容...")
        self.search_button = QPushButton("搜索")
        self.clear_search_button = QPushButton("清除")

        # Content tree
        self.content_tree = QTreeWidget()
        self.content_tree.setHeaderLabel("帮助目录")
        self.content_tree.setColumnCount(1)

        # Content display
        self.content_browser = QTextBrowser()
        self.content_browser.setOpenExternalLinks(True)

        # Navigation buttons
        self.back_button = QPushButton("返回")
        self.forward_button = QPushButton("前进")
        self.home_button = QPushButton("首页")

        # Progress indicator
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)

    def _create_layout(self):
        """Create help browser layout"""
        main_layout = QHBoxLayout(self)

        # Left panel - navigation
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)

        # Search controls
        search_layout = QHBoxLayout()
        search_layout.addWidget(self.search_edit)
        search_layout.addWidget(self.search_button)
        search_layout.addWidget(self.clear_search_button)
        left_layout.addLayout(search_layout)

        # Content tree
        left_layout.addWidget(QLabel("目录:"))
        left_layout.addWidget(self.content_tree)

        # Right panel - content
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)

        # Navigation controls
        nav_layout = QHBoxLayout()
        nav_layout.addWidget(self.back_button)
        nav_layout.addWidget(self.forward_button)
        nav_layout.addWidget(self.home_button)
        nav_layout.addStretch()
        right_layout.addLayout(nav_layout)

        # Content browser
        right_layout.addWidget(self.content_browser)
        right_layout.addWidget(self.progress_bar)

        # Splitter for resizable layout
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([300, 700])

        main_layout.addWidget(splitter)

    def _connect_signals(self):
        """Connect signals to slots"""
        self.search_button.clicked.connect(self._search_content)
        self.clear_search_button.clicked.connect(self._clear_search)
        self.content_tree.itemClicked.connect(self._on_tree_item_clicked)

        self.back_button.clicked.connect(self.content_browser.backward)
        self.forward_button.clicked.connect(self.content_browser.forward)
        self.home_button.clicked.connect(self._go_home)

        self.search_edit.returnPressed.connect(self._search_content)

    def _load_help_content(self):
        """Load help content structure"""
        return {
            "getting_started": {
                "title": "开始使用",
                "sections": {
                    "installation": "安装指南",
                    "first_project": "创建第一个项目",
                    "interface_overview": "界面概览",
                    "basic_workflow": "基本工作流程"
                }
            },
            "tutorials": {
                "title": "教程",
                "sections": {
                    "basic_contact": "基础接触分析",
                    "advanced_analysis": "高级分析",
                    "parametric_study": "参数研究",
                    "batch_processing": "批处理"
                }
            },
            "theory_reference": {
                "title": "理论参考",
                "sections": {
                    "contact_mechanics": "接触力学基础",
                    "numerical_methods": "数值方法",
                    "material_models": "材料模型",
                    "validation": "验证方法"
                }
            },
            "user_guide": {
                "title": "用户指南",
                "sections": {
                    "project_management": "项目管理",
                    "material_definition": "材料定义",
                    "solver_settings": "求解器设置",
                    "visualization": "可视化",
                    "postprocessing": "后处理",
                    "report_generation": "报告生成"
                }
            },
            "troubleshooting": {
                "title": "故障排除",
                "sections": {
                    "common_issues": "常见问题",
                    "solver_errors": "求解器错误",
                    "performance_issues": "性能问题",
                    "installation_issues": "安装问题"
                }
            },
            "api_reference": {
                "title": "API参考",
                "sections": {
                    "core_classes": "核心类",
                    "ui_components": "UI组件",
                    "solver_api": "求解器API",
                    "visualization_api": "可视化API"
                }
            }
        }

    def _load_initial_content(self):
        """Load initial help content into tree"""
        self.content_tree.clear()

        for category_key, category_info in self.help_content.items():
            category_item = QTreeWidgetItem(self.content_tree, [category_info["title"]])
            category_item.setData(0, Qt.UserRole, {"type": "category", "key": category_key})

            for section_key, section_title in category_info["sections"].items():
                section_item = QTreeWidgetItem(category_item, [section_title])
                section_item.setData(0, Qt.UserRole, {
                    "type": "section",
                    "category": category_key,
                    "key": section_key
                })

        self.content_tree.expandAll()

        # Load welcome content
        self._show_welcome_content()

    def _show_welcome_content(self):
        """Show welcome content in browser"""
        welcome_html = """
        <h1>Tamaas GUI 帮助系统</h1>

        <h2>欢迎使用 Tamaas GUI</h2>
        <p>Tamaas GUI 是一款专业的接触力学分析软件，基于开源的 Tamaas 库开发。</p>

        <h3>主要功能</h3>
        <ul>
            <li><strong>接触力学分析</strong> - 精确计算接触压力分布</li>
            <li><strong>2D/3D可视化</strong> - 丰富的可视化工具</li>
            <li><strong>高级后处理</strong> - 统计分析、疲劳预测</li>
            <li><strong>参数研究</strong> - 批量分析和优化</li>
            <li><strong>专业报告</strong> - 自动生成分析报告</li>
        </ul>

        <h3>快速开始</h3>
        <ol>
            <li>在左侧目录中选择"开始使用"</li>
            <li>查看"创建第一个项目"教程</li>
            <li>学习基本工作流程</li>
        </ol>

        <h3>获取帮助</h3>
        <ul>
            <li>使用搜索功能快速查找内容</li>
            <li>查看教程学习具体功能</li>
            <li>参考理论文档了解背景知识</li>
            <li>遇到问题查看故障排除指南</li>
        </ul>

        <p style="color: #666; font-style: italic;">
            版本: 1.0.0 | 最后更新: 2024-12-19
        </p>
        """

        self.content_browser.setHtml(welcome_html)

    def _on_tree_item_clicked(self, item, column):
        """Handle tree item click"""
        item_data = item.data(0, Qt.UserRole)
        if not item_data:
            return

        if item_data["type"] == "section":
            self._show_section_content(item_data["category"], item_data["key"])

    def _show_section_content(self, category_key: str, section_key: str):
        """Show section content in browser"""
        content = self._get_section_content(category_key, section_key)
        if content:
            self.content_browser.setHtml(content)

    def _get_section_content(self, category_key: str, section_key: str) -> str:
        """Get content for specific section"""
        # This would typically load from external files or database
        # For now, we'll generate placeholder content

        content_templates = {
            "getting_started": {
                "installation": self._get_installation_content(),
                "first_project": self._get_first_project_content(),
                "interface_overview": self._get_interface_overview_content(),
                "basic_workflow": self._get_basic_workflow_content()
            },
            "tutorials": {
                "basic_contact": self._get_basic_contact_content(),
                "advanced_analysis": self._get_advanced_analysis_content(),
                "parametric_study": self._get_parametric_study_content(),
                "batch_processing": self._get_batch_processing_content()
            },
            "theory_reference": {
                "contact_mechanics": self._get_contact_mechanics_content(),
                "numerical_methods": self._get_numerical_methods_content(),
                "material_models": self._get_material_models_content(),
                "validation": self._get_validation_content()
            }
        }

        # Get content from templates or return default
        category_content = content_templates.get(category_key, {})
        return category_content.get(section_key, self._get_default_content(category_key, section_key))

    def _get_installation_content(self) -> str:
        """Get installation guide content"""
        return """
        <h1>安装指南</h1>

        <h2>系统要求</h2>
        <ul>
            <li><strong>操作系统</strong>: Windows 10/11, macOS 10.15+, Linux (Ubuntu 18.04+)</li>
            <li><strong>内存</strong>: 8 GB 推荐, 16 GB 用于大型项目</li>
            <li><strong>存储</strong>: 2 GB 可用空间</li>
            <li><strong>Python</strong>: 3.8 或更高版本</li>
        </ul>

        <h2>安装步骤</h2>
        <h3>Windows</h3>
        <ol>
            <li>下载 Tamaas GUI 安装程序</li>
            <li>运行安装程序并按照提示操作</li>
            <li>启动 Tamaas GUI</li>
        </ol>

        <h3>macOS</h3>
        <ol>
            <li>下载 .dmg 文件</li>
            <li>拖拽应用到 Applications 文件夹</li>
            <li>从 Applications 启动应用</li>
        </ol>

        <h3>Linux</h3>
        <ol>
            <li>下载 .AppImage 文件</li>
            <li>赋予执行权限: <code>chmod +x TamaasGUI.AppImage</code></li>
            <li>运行: <code>./TamaasGUI.AppImage</code></li>
        </ol>

        <h2>验证安装</h2>
        <p>启动应用后，检查:</p>
        <ul>
            <li>界面正常显示</li>
            <li>可以创建新项目</li>
            <li>基本功能正常工作</li>
        </ul>

        <h2>故障排除</h2>
        <p>如果遇到安装问题:</p>
        <ul>
            <li>检查系统要求是否满足</li>
            <li>确保有足够的磁盘空间</li>
            <li>尝试以管理员权限运行安装程序</li>
            <li>查看日志文件获取详细信息</li>
        </ul>
        """

    def _get_first_project_content(self) -> str:
        """Get first project tutorial content"""
        return """
        <h1>创建第一个项目</h1>

        <h2>项目创建步骤</h2>

        <h3>1. 启动应用</h3>
        <p>启动 Tamaas GUI，您将看到主界面。</p>

        <h3>2. 创建新项目</h3>
        <p>选择 <strong>文件 → 新建</strong> 或点击工具栏上的新建按钮。</p>

        <h3>3. 定义材料</h3>
        <ol>
            <li>在项目树中右键点击"材料"</li>
            <li>选择"添加材料"</li>
            <li>输入材料属性:
                <ul>
                    <li>名称: 钢</li>
                    <li>弹性模量: 200 GPa</li>
                    <li>泊松比: 0.3</li>
                </ul>
            </li>
        </ol>

        <h3>4. 设置几何</h3>
        <p>导入或生成表面几何数据。</p>

        <h3>5. 配置求解器</h3>
        <p>在求解器标签页设置求解参数。</p>

        <h3>6. 运行分析</h3>
        <p>点击"求解"按钮开始计算。</p>

        <h3>7. 查看结果</h3>
        <p>在可视化标签页查看分析结果。</p>

        <h2>示例项目</h2>
        <p>尝试创建一个简单的球面接触分析:</p>
        <ul>
            <li>材料: 钢对钢接触</li>
            <li>几何: 球面半径 10 mm</li>
            <li>载荷: 100 N</li>
            <li>网格: 256x256</li>
        </ul>

        <h2>下一步</h2>
        <p>完成第一个项目后，您可以:</p>
        <ul>
            <li>学习高级分析功能</li>
            <li>尝试参数研究</li>
            <li>生成专业报告</li>
        </ul>
        """

    def _get_default_content(self, category: str, section: str) -> str:
        """Get default content for sections"""
        return f"""
        <h1>{section.replace('_', ' ').title()}</h1>

        <p>此部分文档正在建设中。</p>

        <p>类别: {category}<br>
        章节: {section}</p>

        <p style="color: #666; font-style: italic;">
            内容将在后续版本中提供。
        </p>
        """

    def _search_content(self):
        """Search help content"""
        query = self.search_edit.text().strip()
        if not query:
            return

        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)

        try:
            # Simulate search
            results = self._perform_search(query)
            self._display_search_results(results, query)
            self.progress_bar.setValue(100)
        except Exception as e:
            QMessageBox.warning(self, "搜索错误", f"搜索失败: {e}")
        finally:
            self.progress_bar.setVisible(False)

    def _perform_search(self, query: str) -> list:
        """Perform search across help content"""
        # This would typically search through actual content
        # For now, return placeholder results

        results = []
        for category_key, category_info in self.help_content.items():
            for section_key, section_title in category_info["sections"].items():
                if query.lower() in section_title.lower():
                    results.append({
                        "category": category_info["title"],
                        "section": section_title,
                        "category_key": category_key,
                        "section_key": section_key
                    })

        return results

    def _display_search_results(self, results: list, query: str):
        """Display search results"""
        if not results:
            html = f"""
            <h1>搜索结果</h1>
            <p>未找到与 "{query}" 相关的内容。</p>
            <p>建议:</p>
            <ul>
                <li>检查拼写</li>
                <li>尝试不同的关键词</li>
                <li>浏览目录查找相关内容</li>
            </ul>
            """
        else:
            html = f"""
            <h1>搜索结果: "{query}"</h1>
            <p>找到 {len(results)} 个相关结果:</p>
            <ul>
            """

            for result in results:
                html += f"""
                <li>
                    <a href="#{result['category_key']}/{result['section_key']}"
                       style="color: #007bff; text-decoration: none;">
                        <strong>{result['section']}</strong>
                    </a>
                    <br>
                    <span style="color: #666; font-size: 0.9em;">
                        类别: {result['category']}
                    </span>
                </li>
                """

            html += """
            </ul>
            <p>点击链接查看详细内容。</p>
            """

        self.content_browser.setHtml(html)

    def _clear_search(self):
        """Clear search and return to normal view"""
        self.search_edit.clear()
        self._show_welcome_content()

    def _go_home(self):
        """Go to help home page"""
        self._show_welcome_content()

    def show_section(self, category: str, section: str):
        """Show specific help section"""
        self._show_section_content(category, section)

    # Placeholder content methods for other sections
    def _get_interface_overview_content(self):
        return self._get_default_content("getting_started", "interface_overview")

    def _get_basic_workflow_content(self):
        return self._get_default_content("getting_started", "basic_workflow")

    def _get_basic_contact_content(self):
        return self._get_default_content("tutorials", "basic_contact")

    def _get_advanced_analysis_content(self):
        return self._get_default_content("tutorials", "advanced_analysis")

    def _get_parametric_study_content(self):
        return self._get_default_content("tutorials", "parametric_study")

    def _get_batch_processing_content(self):
        return self._get_default_content("tutorials", "batch_processing")

    def _get_contact_mechanics_content(self):
        return self._get_default_content("theory_reference", "contact_mechanics")

    def _get_numerical_methods_content(self):
        return self._get_default_content("theory_reference", "numerical_methods")

    def _get_material_models_content(self):
        return self._get_default_content("theory_reference", "material_models")

    def _get_validation_content(self):
        return self._get_default_content("theory_reference", "validation")