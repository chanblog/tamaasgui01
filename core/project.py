"""
Project Management Module for Tamaas GUI
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional
from PyQt5.QtCore import QObject, pyqtSignal
from materials.contact_pairs import ContactPairManager


class Material:
    """Material data class"""

    def __init__(self, name: str = "", material_id: str = ""):
        self.name = name
        self.id = material_id or f"material_{int(datetime.now().timestamp())}"
        self.elastic_modulus = 200e9  # Pa
        self.poisson_ratio = 0.3
        self.material_type = "elastic"  # elastic / elastoplastic
        self.yield_stress = 0.0  # Pa (for elastoplastic)
        self.hardening_modulus = 0.0  # Pa (for elastoplastic)

    def to_dict(self) -> Dict[str, Any]:
        """Convert material to dictionary for serialization"""
        return {
            "name": self.name,
            "id": self.id,
            "elastic_modulus": self.elastic_modulus,
            "poisson_ratio": self.poisson_ratio,
            "material_type": self.material_type,
            "yield_stress": self.yield_stress,
            "hardening_modulus": self.hardening_modulus
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Material':
        """Create material from dictionary"""
        material = cls(data.get("name", ""), data.get("id", ""))
        material.elastic_modulus = data.get("elastic_modulus", 200e9)
        material.poisson_ratio = data.get("poisson_ratio", 0.3)
        material.material_type = data.get("material_type", "elastic")
        material.yield_stress = data.get("yield_stress", 0.0)
        material.hardening_modulus = data.get("hardening_modulus", 0.0)
        return material


class ProjectManager(QObject):
    """Manages project data and file operations"""

    # Signals
    project_modified = pyqtSignal()
    project_saved = pyqtSignal(str)  # filepath
    project_loaded = pyqtSignal(str)  # filepath

    def __init__(self):
        super().__init__()
        self.current_project_path: Optional[str] = None
        self.is_modified = False

        # Project data
        self.project_data = {
            "name": "未命名项目",
            "created_time": datetime.now().isoformat(),
            "modified_time": datetime.now().isoformat(),
            "materials": [],
            "geometry": {},
            "solver_settings": {},
            "solver_results": [],
            "contact_pairs": []
        }

        # Contact pair manager
        self.contact_pair_manager = ContactPairManager()

    def new_project(self, name: str = "未命名项目") -> bool:
        """Create a new project"""
        self.project_data = {
            "name": name,
            "created_time": datetime.now().isoformat(),
            "modified_time": datetime.now().isoformat(),
            "materials": [],
            "geometry": {},
            "solver_settings": {},
            "solver_results": [],
            "contact_pairs": []
        }
        self.contact_pair_manager = ContactPairManager()
        self.current_project_path = None
        self.is_modified = False

        # Ensure materials list is properly initialized
        if "materials" in self.project_data and isinstance(self.project_data["materials"], list):
            for i, material in enumerate(self.project_data["materials"]):
                if isinstance(material, dict):
                    self.project_data["materials"][i] = Material.from_dict(material)

        self.project_modified.emit()
        return True

    def save_project(self, filepath: Optional[str] = None) -> bool:
        """Save project to file"""
        if filepath:
            self.current_project_path = filepath

        if not self.current_project_path:
            return False

        try:
            # Update modification time
            self.project_data["modified_time"] = datetime.now().isoformat()

            # Prepare data for serialization
            save_data = {
                "version": "1.0",
                "project": self.project_data,
                "materials": [material.to_dict() for material in self.project_data["materials"]]
            }

            with open(self.current_project_path, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, indent=2, ensure_ascii=False)

            self.is_modified = False
            self.project_saved.emit(self.current_project_path)
            return True

        except Exception as e:
            print(f"保存项目失败: {e}")
            return False

    def save_project_as(self, filepath: str) -> bool:
        """Save project to a new file"""
        self.current_project_path = filepath
        return self.save_project()

    def load_project(self, filepath: str) -> bool:
        """Load project from file"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Load project data
            self.project_data = data.get("project", {})

            # Load materials
            materials_data = data.get("materials", [])
            self.project_data["materials"] = [Material.from_dict(mat_data) for mat_data in materials_data]

            # Ensure materials are properly loaded as Material objects
            if "materials" in self.project_data and isinstance(self.project_data["materials"], list):
                for i, material in enumerate(self.project_data["materials"]):
                    if isinstance(material, dict):
                        self.project_data["materials"][i] = Material.from_dict(material)

            self.current_project_path = filepath
            self.is_modified = False
            self.project_loaded.emit(filepath)
            return True

        except Exception as e:
            print(f"加载项目失败: {e}")
            return False

    def add_material(self, material: Material) -> bool:
        """Add a material to the project"""
        self.project_data["materials"].append(material)
        self.mark_modified()
        return True

    def remove_material(self, material_id: str) -> bool:
        """Remove a material from the project"""
        self.project_data["materials"] = [
            mat for mat in self.project_data["materials"] if mat.id != material_id
        ]
        self.mark_modified()
        return True

    def get_material(self, material_id: str) -> Optional[Material]:
        """Get material by ID"""
        for material in self.project_data["materials"]:
            if hasattr(material, 'id'):
                # Material object
                if material.id == material_id:
                    return material
            elif isinstance(material, dict) and 'id' in material:
                # Material dictionary
                if material['id'] == material_id:
                    return Material.from_dict(material)
        return None

    def update_material(self, material_id: str, updated_material: Material) -> bool:
        """Update existing material"""
        for i, material in enumerate(self.project_data["materials"]):
            if material.id == material_id:
                self.project_data["materials"][i] = updated_material
                self.mark_modified()
                return True
        return False

    def mark_modified(self):
        """Mark project as modified"""
        self.is_modified = True
        self.project_modified.emit()

    def get_project_info(self) -> Dict[str, Any]:
        """Get project information"""
        return {
            "name": self.project_data["name"],
            "created_time": self.project_data["created_time"],
            "modified_time": self.project_data["modified_time"],
            "material_count": len(self.project_data["materials"]),
            "filepath": self.current_project_path,
            "is_modified": self.is_modified
        }

    def add_solver_results(self, results: Dict[str, Any]) -> bool:
        """Add solver results to project"""
        try:
            # Add timestamp to results
            results_with_time = results.copy()
            results_with_time['timestamp'] = datetime.now().isoformat()

            self.project_data["solver_results"].append(results_with_time)
            self.mark_modified()
            return True

        except Exception as e:
            print(f"Error adding solver results: {e}")
            return False

    def get_solver_results(self) -> List[Dict[str, Any]]:
        """Get all solver results"""
        return self.project_data.get("solver_results", [])

    def get_latest_solver_results(self) -> Optional[Dict[str, Any]]:
        """Get the most recent solver results"""
        results = self.get_solver_results()
        if results:
            return results[-1]
        return None

    # Contact pair management methods
    def add_contact_pair(self, pair) -> bool:
        """Add a contact pair to the project"""
        success = self.contact_pair_manager.add_contact_pair(pair)
        if success:
            self.mark_modified()
        return success

    def remove_contact_pair(self, pair_id: str) -> bool:
        """Remove a contact pair from the project"""
        success = self.contact_pair_manager.remove_contact_pair(pair_id)
        if success:
            self.mark_modified()
        return success

    def get_contact_pair(self, pair_id: str):
        """Get contact pair by ID"""
        return self.contact_pair_manager.get_contact_pair(pair_id)

    def get_all_contact_pairs(self):
        """Get all contact pairs"""
        return self.contact_pair_manager.contact_pairs

    def get_contact_pairs_for_material(self, material_id: str):
        """Get contact pairs involving a specific material"""
        return self.contact_pair_manager.get_contact_pairs_for_material(material_id)

    def find_contact_pair(self, material1_id: str, material2_id: str):
        """Find contact pair between two materials"""
        return self.contact_pair_manager.find_contact_pair(material1_id, material2_id)

    def get_predefined_contact_pairs(self):
        """Get predefined contact pairs"""
        return self.contact_pair_manager.get_predefined_pairs()

    def validate_contact_pairs(self):
        """Validate all contact pairs with available materials"""
        return self.contact_pair_manager.validate_all_pairs(self)

    def get_predefined_materials(self) -> List[Material]:
        """Get list of predefined common materials"""
        predefined = [
            Material("钢", "steel"),
            Material("铝", "aluminum"),
            Material("铜", "copper"),
            Material("橡胶", "rubber"),
            Material("玻璃", "glass")
        ]

        # Set realistic properties
        steel = predefined[0]
        steel.elastic_modulus = 200e9
        steel.poisson_ratio = 0.3

        aluminum = predefined[1]
        aluminum.elastic_modulus = 70e9
        aluminum.poisson_ratio = 0.33

        copper = predefined[2]
        copper.elastic_modulus = 110e9
        copper.poisson_ratio = 0.34

        rubber = predefined[3]
        rubber.elastic_modulus = 1e6
        rubber.poisson_ratio = 0.49

        glass = predefined[4]
        glass.elastic_modulus = 70e9
        glass.poisson_ratio = 0.23

        return predefined