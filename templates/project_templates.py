"""
Project Templates and Case Library for Tamaas GUI
Provides predefined project templates for common contact mechanics scenarios
"""

import json
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
from dataclasses import dataclass
from enum import Enum


class TemplateCategory(Enum):
    """Categories for project templates"""
    BASIC_CONTACT = "basic_contact"
    ROUGH_SURFACE = "rough_surface"
    ELASTOPLASTIC = "elastoplastic"
    ADHESIVE = "adhesive"
    FRICTIONAL = "frictional"
    INDUSTRIAL = "industrial"


@dataclass
class ProjectTemplate:
    """Represents a project template"""
    name: str
    category: TemplateCategory
    description: str
    configuration: Dict[str, Any]
    thumbnail_path: Optional[str] = None
    tags: List[str] = None

    def __post_init__(self):
        if self.tags is None:
            self.tags = []


class CaseLibrary:
    """Manages project templates and case studies"""

    def __init__(self):
        self.templates = self._create_default_templates()
        self.user_templates = []

    def _create_default_templates(self) -> List[ProjectTemplate]:
        """Create default project templates"""
        return [
            # Basic Hertzian Contact
            ProjectTemplate(
                name="赫兹接触",
                category=TemplateCategory.BASIC_CONTACT,
                description="球体与平面之间的经典赫兹接触问题",
                configuration={
                    "materials": [
                        {
                            "name": "钢球",
                            "elastic_modulus": 200e9,
                            "poisson_ratio": 0.3,
                            "material_type": "elastic"
                        },
                        {
                            "name": "钢平面",
                            "elastic_modulus": 200e9,
                            "poisson_ratio": 0.3,
                            "material_type": "elastic"
                        }
                    ],
                    "geometry": {
                        "type": "sphere_plane",
                        "sphere_radius": 0.01,  # 10mm radius
                        "domain_size": [0.02, 0.02]  # 20mm x 20mm
                    },
                    "loading": {
                        "applied_force": 1000.0  # 1kN
                    },
                    "solver": {
                        "tolerance": 1e-6,
                        "max_iterations": 100
                    }
                },
                tags=["赫兹", "球体", "经典"]
            ),

            # Rough Surface Contact
            ProjectTemplate(
                name="粗糙表面接触",
                category=TemplateCategory.ROUGH_SURFACE,
                description="具有粗糙表面的接触问题",
                configuration={
                    "materials": [
                        {
                            "name": "粗糙表面",
                            "elastic_modulus": 70e9,
                            "poisson_ratio": 0.33,
                            "material_type": "elastic"
                        },
                        {
                            "name": "刚性平面",
                            "elastic_modulus": 1e12,
                            "poisson_ratio": 0.3,
                            "material_type": "elastic"
                        }
                    ],
                    "geometry": {
                        "type": "rough_surface",
                        "domain_size": [0.01, 0.01],  # 10mm x 10mm
                        "grid_resolution": [256, 256]
                    },
                    "surface": {
                        "rms_roughness": 1e-6,  # 1μm
                        "hurst_exponent": 0.8,
                        "rolloff_wavelength": 1e-4  # 0.1mm
                    },
                    "loading": {
                        "pressure": 10e6  # 10MPa
                    },
                    "solver": {
                        "tolerance": 1e-6,
                        "max_iterations": 200
                    }
                },
                tags=["粗糙度", "分形", "表面形貌"]
            ),

            # Elastoplastic Contact
            ProjectTemplate(
                name="弹塑性接触",
                category=TemplateCategory.ELASTOPLASTIC,
                description="考虑材料塑性的接触问题",
                configuration={
                    "materials": [
                        {
                            "name": "弹塑性材料",
                            "elastic_modulus": 200e9,
                            "poisson_ratio": 0.3,
                            "material_type": "elastoplastic",
                            "yield_stress": 500e6,  # 500MPa
                            "hardening_modulus": 2e9
                        },
                        {
                            "name": "刚性压头",
                            "elastic_modulus": 1e12,
                            "poisson_ratio": 0.3,
                            "material_type": "elastic"
                        }
                    ],
                    "geometry": {
                        "type": "sphere_plane",
                        "sphere_radius": 0.005,  # 5mm radius
                        "domain_size": [0.01, 0.01]
                    },
                    "loading": {
                        "applied_force": 5000.0  # 5kN
                    },
                    "solver": {
                        "tolerance": 1e-6,
                        "max_iterations": 150
                    }
                },
                tags=["塑性", "屈服", "硬化"]
            ),

            # Adhesive Contact
            ProjectTemplate(
                name="粘着接触",
                category=TemplateCategory.ADHESIVE,
                description="考虑表面粘着效应的接触问题",
                configuration={
                    "materials": [
                        {
                            "name": "弹性体",
                            "elastic_modulus": 2e6,
                            "poisson_ratio": 0.49,
                            "material_type": "elastic"
                        },
                        {
                            "name": "刚性平面",
                            "elastic_modulus": 1e12,
                            "poisson_ratio": 0.3,
                            "material_type": "elastic"
                        }
                    ],
                    "geometry": {
                        "type": "sphere_plane",
                        "sphere_radius": 0.001,  # 1mm radius
                        "domain_size": [0.002, 0.002]
                    },
                    "contact": {
                        "adhesion_energy": 0.1,  # 0.1 J/m²
                        "contact_type": "adhesive"
                    },
                    "loading": {
                        "applied_force": 0.1  # 0.1N
                    },
                    "solver": {
                        "tolerance": 1e-8,
                        "max_iterations": 200
                    }
                },
                tags=["粘着", "JKR", "DMT"]
            ),

            # Frictional Contact
            ProjectTemplate(
                name="摩擦接触",
                category=TemplateCategory.FRICTIONAL,
                description="考虑摩擦效应的滑动接触问题",
                configuration={
                    "materials": [
                        {
                            "name": "钢",
                            "elastic_modulus": 200e9,
                            "poisson_ratio": 0.3,
                            "material_type": "elastic"
                        },
                        {
                            "name": "铝",
                            "elastic_modulus": 70e9,
                            "poisson_ratio": 0.33,
                            "material_type": "elastic"
                        }
                    ],
                    "geometry": {
                        "type": "sphere_plane",
                        "sphere_radius": 0.005,
                        "domain_size": [0.01, 0.01]
                    },
                    "contact": {
                        "friction_coefficient": 0.3,
                        "contact_type": "frictional"
                    },
                    "loading": {
                        "normal_force": 1000.0,
                        "tangential_displacement": 1e-5
                    },
                    "solver": {
                        "tolerance": 1e-6,
                        "max_iterations": 100
                    }
                },
                tags=["摩擦", "滑动", "库伦"]
            ),

            # Industrial Application: Gear Contact
            ProjectTemplate(
                name="齿轮接触",
                category=TemplateCategory.INDUSTRIAL,
                description="齿轮齿面接触应力分析",
                configuration={
                    "materials": [
                        {
                            "name": "齿轮钢",
                            "elastic_modulus": 210e9,
                            "poisson_ratio": 0.3,
                            "material_type": "elastic"
                        }
                    ],
                    "geometry": {
                        "type": "gear_contact",
                        "module": 2e-3,  # 2mm module
                        "pressure_angle": 20,  # degrees
                        "teeth_number": 20
                    },
                    "loading": {
                        "torque": 100.0,  # 100Nm
                        "rotational_speed": 1000  # RPM
                    },
                    "solver": {
                        "tolerance": 1e-6,
                        "max_iterations": 150
                    }
                },
                tags=["齿轮", "工业", "传动"]
            ),

            # Industrial Application: Bearing Contact
            ProjectTemplate(
                name="轴承接触",
                category=TemplateCategory.INDUSTRIAL,
                description="滚动轴承接触应力分析",
                configuration={
                    "materials": [
                        {
                            "name": "轴承钢",
                            "elastic_modulus": 210e9,
                            "poisson_ratio": 0.3,
                            "material_type": "elastic"
                        }
                    ],
                    "geometry": {
                        "type": "bearing_contact",
                        "ball_diameter": 0.01,  # 10mm
                        "race_curvature": 0.0052
                    },
                    "loading": {
                        "radial_load": 5000.0  # 5kN
                    },
                    "solver": {
                        "tolerance": 1e-6,
                        "max_iterations": 100
                    }
                },
                tags=["轴承", "滚动", "工业"]
            )
        ]

    def get_templates_by_category(self, category: TemplateCategory) -> List[ProjectTemplate]:
        """Get templates filtered by category"""
        return [template for template in self.templates if template.category == category]

    def get_templates_by_tag(self, tag: str) -> List[ProjectTemplate]:
        """Get templates filtered by tag"""
        return [template for template in self.templates if tag in template.tags]

    def search_templates(self, query: str) -> List[ProjectTemplate]:
        """Search templates by name, description, or tags"""
        query = query.lower()
        results = []

        for template in self.templates:
            if (query in template.name.lower() or
                query in template.description.lower() or
                any(query in tag.lower() for tag in template.tags)):
                results.append(template)

        return results

    def create_project_from_template(self, template: ProjectTemplate, project_name: str = None) -> Dict[str, Any]:
        """Create a new project from a template"""
        project_data = template.configuration.copy()

        # Set project metadata
        project_data["name"] = project_name or template.name
        project_data["created_time"] = datetime.now().isoformat()
        project_data["modified_time"] = datetime.now().isoformat()
        project_data["template_source"] = template.name

        return project_data

    def save_template(self, template: ProjectTemplate, filepath: str) -> bool:
        """Save a template to file"""
        try:
            data = {
                "name": template.name,
                "category": template.category.value,
                "description": template.description,
                "configuration": template.configuration,
                "thumbnail_path": template.thumbnail_path,
                "tags": template.tags
            }

            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            return True

        except Exception as e:
            print(f"保存模板失败: {e}")
            return False

    def load_template(self, filepath: str) -> Optional[ProjectTemplate]:
        """Load a template from file"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)

            template = ProjectTemplate(
                name=data["name"],
                category=TemplateCategory(data["category"]),
                description=data["description"],
                configuration=data["configuration"],
                thumbnail_path=data.get("thumbnail_path"),
                tags=data.get("tags", [])
            )

            return template

        except Exception as e:
            print(f"加载模板失败: {e}")
            return None

    def export_template_library(self, directory: str) -> bool:
        """Export all templates to a directory"""
        try:
            os.makedirs(directory, exist_ok=True)

            for template in self.templates:
                filename = f"{template.name.replace(' ', '_')}.json"
                filepath = os.path.join(directory, filename)
                self.save_template(template, filepath)

            return True

        except Exception as e:
            print(f"导出模板库失败: {e}")
            return False

    def import_template_library(self, directory: str) -> bool:
        """Import templates from a directory"""
        try:
            imported_templates = []

            for filename in os.listdir(directory):
                if filename.endswith('.json'):
                    filepath = os.path.join(directory, filename)
                    template = self.load_template(filepath)
                    if template:
                        imported_templates.append(template)

            self.user_templates.extend(imported_templates)
            return True

        except Exception as e:
            print(f"导入模板库失败: {e}")
            return False

    def get_all_templates(self) -> List[ProjectTemplate]:
        """Get all templates including user templates"""
        return self.templates + self.user_templates

    def get_template_categories(self) -> List[TemplateCategory]:
        """Get all available template categories"""
        return list(TemplateCategory)

    def get_popular_tags(self) -> List[str]:
        """Get list of popular tags from all templates"""
        all_tags = []
        for template in self.get_all_templates():
            all_tags.extend(template.tags)

        # Count tag frequency and return top tags
        from collections import Counter
        tag_counts = Counter(all_tags)
        return [tag for tag, count in tag_counts.most_common(10)]