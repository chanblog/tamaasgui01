"""
Theory Reference Manual for Tamaas GUI
Provides comprehensive theoretical background for contact mechanics
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QTextBrowser, QTreeWidget, QTreeWidgetItem,
                             QSplitter, QFrame, QScrollArea)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont


class TheoryReference(QWidget):
    """Theory reference manual for contact mechanics"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.theory_content = self._load_theory_content()

        self._create_widgets()
        self._create_layout()
        self._connect_signals()

        # Load initial content
        self._load_theory_tree()

    def _create_widgets(self):
        """Create theory reference widgets"""
        # Content tree
        self.content_tree = QTreeWidget()
        self.content_tree.setHeaderLabel("理论目录")
        self.content_tree.setColumnCount(1)

        # Content display
        self.content_browser = QTextBrowser()
        self.content_browser.setOpenExternalLinks(True)

        # Navigation buttons
        self.back_button = QPushButton("返回")
        self.forward_button = QPushButton("前进")
        self.home_button = QPushButton("首页")

    def _create_layout(self):
        """Create theory reference layout"""
        main_layout = QHBoxLayout(self)

        # Left panel - navigation
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)

        left_layout.addWidget(QLabel("理论章节:"))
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

        # Splitter for resizable layout
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([300, 700])

        main_layout.addWidget(splitter)

    def _connect_signals(self):
        """Connect signals to slots"""
        self.content_tree.itemClicked.connect(self._on_tree_item_clicked)
        self.back_button.clicked.connect(self.content_browser.backward)
        self.forward_button.clicked.connect(self.content_browser.forward)
        self.home_button.clicked.connect(self._go_home)

    def _load_theory_content(self):
        """Load theory content structure"""
        return {
            "fundamentals": {
                "title": "接触力学基础",
                "sections": {
                    "introduction": "引言",
                    "hertz_theory": "赫兹接触理论",
                    "non_hertzian": "非赫兹接触",
                    "rough_surfaces": "粗糙表面接触"
                }
            },
            "numerical_methods": {
                "title": "数值方法",
                "sections": {
                    "boundary_element": "边界元法",
                    "finite_element": "有限元法",
                    "multigrid": "多重网格方法",
                    "convergence": "收敛性分析"
                }
            },
            "material_models": {
                "title": "材料模型",
                "sections": {
                    "elastic": "弹性材料",
                    "elastoplastic": "弹塑性材料",
                    "viscoelastic": "粘弹性材料",
                    "composite": "复合材料"
                }
            },
            "advanced_topics": {
                "title": "高级主题",
                "sections": {
                    "adhesion": "粘附效应",
                    "friction": "摩擦接触",
                    "wear": "磨损分析",
                    "fatigue": "接触疲劳"
                }
            },
            "validation": {
                "title": "验证方法",
                "sections": {
                    "analytical_solutions": "解析解验证",
                    "experimental_validation": "实验验证",
                    "benchmark_cases": "基准案例",
                    "uncertainty_analysis": "不确定性分析"
                }
            }
        }

    def _load_theory_tree(self):
        """Load theory content into tree"""
        self.content_tree.clear()

        for category_key, category_info in self.theory_content.items():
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
        <h1>接触力学理论参考</h1>

        <h2>欢迎使用理论参考手册</h2>
        <p>本手册提供接触力学的理论基础和数值方法的详细说明。</p>

        <h3>主要内容</h3>
        <ul>
            <li><strong>接触力学基础</strong> - 经典理论和现代发展</li>
            <li><strong>数值方法</strong> - 边界元法和有限元法</li>
            <li><strong>材料模型</strong> - 各种材料的本构关系</li>
            <li><strong>高级主题</strong> - 粘附、摩擦、磨损等</li>
            <li><strong>验证方法</strong> - 数值解验证和实验验证</li>
        </ul>

        <h3>使用建议</h3>
        <ul>
            <li>在左侧目录中选择感兴趣的主题</li>
            <li>参考相关文献进行深入学习</li>
            <li>结合软件功能理解理论应用</li>
        </ul>

        <h3>推荐阅读</h3>
        <ul>
            <li>Johnson, K.L. (1985) - Contact Mechanics</li>
            <li>Popov, V.L. (2010) - Contact Mechanics and Friction</li>
            <li>Persson, B.N.J. (2000) - Sliding Friction</li>
        </ul>

        <p style="color: #666; font-style: italic;">
            本参考手册基于最新的接触力学研究成果编写。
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
        content_templates = {
            "fundamentals": {
                "introduction": self._get_introduction_content(),
                "hertz_theory": self._get_hertz_theory_content(),
                "non_hertzian": self._get_non_hertzian_content(),
                "rough_surfaces": self._get_rough_surfaces_content()
            },
            "numerical_methods": {
                "boundary_element": self._get_boundary_element_content(),
                "finite_element": self._get_finite_element_content(),
                "multigrid": self._get_multigrid_content(),
                "convergence": self._get_convergence_content()
            }
        }

        # Get content from templates or return default
        category_content = content_templates.get(category_key, {})
        return category_content.get(section_key, self._get_default_content(category_key, section_key))

    def _get_introduction_content(self) -> str:
        """Get introduction to contact mechanics"""
        return """
        <h1>接触力学引言</h1>

        <h2>什么是接触力学？</h2>
        <p>接触力学是研究两个或多个物体在接触时相互作用的力学分支。它涉及接触压力分布、变形、应力和应变的分析。</p>

        <h2>历史发展</h2>
        <ul>
            <li><strong>1882年</strong> - 赫兹发表经典接触理论</li>
            <li><strong>20世纪中期</strong> - 数值方法开始应用</li>
            <li><strong>现代</strong> - 考虑粗糙度、粘附等复杂效应</li>
        </ul>

        <h2>基本概念</h2>
        <h3>接触区域</h3>
        <p>两个物体实际接触的区域，通常小于名义接触面积。</p>

        <h3>接触压力</h3>
        <p>在接触区域内分布的应力，通常呈现不均匀分布。</p>

        <h3>变形</h3>
        <p>接触引起的物体形状变化，包括弹性变形和塑性变形。</p>

        <h2>应用领域</h2>
        <ul>
            <li>机械工程 - 轴承、齿轮设计</li>
            <li>材料科学 - 表面性能研究</li>
            <li>生物力学 - 关节接触分析</li>
            <li>微机电系统 - 微型接触</li>
        </ul>

        <h2>数学描述</h2>
        <p>接触问题通常用偏微分方程描述，需要满足:</p>
        <ul>
            <li>平衡方程</li>
            <li>本构关系</li>
            <li>接触条件（不可穿透性）</li>
            <li>边界条件</li>
        </ul>

        <p style="color: #666; font-style: italic;">
            接触力学是连接理论力学和工程应用的重要桥梁。
        </p>
        """

    def _get_hertz_theory_content(self) -> str:
        """Get Hertz contact theory content"""
        return """
        <h1>赫兹接触理论</h1>

        <h2>理论背景</h2>
        <p>赫兹接触理论由海因里希·赫兹于1882年提出，是接触力学的经典理论。</p>

        <h2>基本假设</h2>
        <ul>
            <li>接触体为弹性材料</li>
            <li>接触区域远小于物体尺寸</li>
            <li>表面光滑</li>
            <li>无摩擦</li>
            <li>小变形</li>
        </ul>

        <h2>球面接触</h2>
        <h3>接触半径</h3>
        <p>对于两个球体的接触，接触半径 a 为:</p>
        <p style="text-align: center;">
            a = ∛(3FR/4E*)
        </p>

        <h3>最大压力</h3>
        <p>最大接触压力 p₀ 为:</p>
        <p style="text-align: center;">
            p₀ = (6FE*²/π³R²)^(1/3)
        </p>

        <h3>接近量</h3>
        <p>两个球体的接近量 δ 为:</p>
        <p style="text-align: center;">
            δ = a²/R
        </p>

        <h2>等效参数</h2>
        <h3>等效半径</h3>
        <p>1/R = 1/R₁ + 1/R₂</p>

        <h3>等效弹性模量</h3>
        <p>1/E* = (1-ν₁²)/E₁ + (1-ν₂²)/E₂</p>

        <h2>压力分布</h2>
        <p>赫兹接触的压力分布为半椭球分布:</p>
        <p style="text-align: center;">
            p(r) = p₀√(1 - (r/a)²)
        </p>

        <h2>局限性</h2>
        <ul>
            <li>不适用于粗糙表面</li>
            <li>忽略粘附效应</li>
            <li>假设完全弹性</li>
            <li>限于简单几何形状</li>
        </ul>

        <h2>现代扩展</h2>
        <p>现代接触理论在赫兹理论基础上考虑了:</p>
        <ul>
            <li>表面粗糙度</li>
            <li>塑性变形</li>
            <li>粘附力</li>
            <li>摩擦效应</li>
        </ul>

        <p style="color: #666; font-style: italic;">
            赫兹理论仍然是接触力学的基础，为更复杂的接触问题提供了参考。
        </p>
        """

    def _get_default_content(self, category: str, section: str) -> str:
        """Get default content for sections"""
        return f"""
        <h1>{section.replace('_', ' ').title()}</h1>

        <p>此部分理论内容正在建设中。</p>

        <p>类别: {category}<br>
        章节: {section}</p>

        <p style="color: #666; font-style: italic;">
            详细的理论内容将在后续版本中提供。
        </p>
        """

    def _go_home(self):
        """Go to theory reference home page"""
        self._show_welcome_content()

    # Placeholder content methods for other sections
    def _get_non_hertzian_content(self):
        return self._get_default_content("fundamentals", "non_hertzian")

    def _get_rough_surfaces_content(self):
        return self._get_default_content("fundamentals", "rough_surfaces")

    def _get_boundary_element_content(self):
        return self._get_default_content("numerical_methods", "boundary_element")

    def _get_finite_element_content(self):
        return self._get_default_content("numerical_methods", "finite_element")

    def _get_multigrid_content(self):
        return self._get_default_content("numerical_methods", "multigrid")

    def _get_convergence_content(self):
        return self._get_default_content("numerical_methods", "convergence")

    def show_section(self, category: str, section: str):
        """Show specific theory section"""
        self._show_section_content(category, section)