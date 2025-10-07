"""
Unit tests for Tamaas GUI core modules
"""

import unittest
import os
import tempfile
import json

from core.project import ProjectManager, Material


class TestMaterial(unittest.TestCase):
    """Test Material class"""

    def test_material_creation(self):
        """Test material creation and default values"""
        material = Material("Test Material", "test_id")

        self.assertEqual(material.name, "Test Material")
        self.assertEqual(material.id, "test_id")
        self.assertEqual(material.elastic_modulus, 200e9)
        self.assertEqual(material.poisson_ratio, 0.3)
        self.assertEqual(material.material_type, "elastic")

    def test_material_to_dict(self):
        """Test material serialization to dictionary"""
        material = Material("Test Material", "test_id")
        material.elastic_modulus = 100e9
        material.poisson_ratio = 0.25

        material_dict = material.to_dict()

        self.assertEqual(material_dict["name"], "Test Material")
        self.assertEqual(material_dict["id"], "test_id")
        self.assertEqual(material_dict["elastic_modulus"], 100e9)
        self.assertEqual(material_dict["poisson_ratio"], 0.25)

    def test_material_from_dict(self):
        """Test material creation from dictionary"""
        material_data = {
            "name": "Test Material",
            "id": "test_id",
            "elastic_modulus": 150e9,
            "poisson_ratio": 0.28,
            "material_type": "elastoplastic",
            "yield_stress": 500e6,
            "hardening_modulus": 10e9
        }

        material = Material.from_dict(material_data)

        self.assertEqual(material.name, "Test Material")
        self.assertEqual(material.id, "test_id")
        self.assertEqual(material.elastic_modulus, 150e9)
        self.assertEqual(material.poisson_ratio, 0.28)
        self.assertEqual(material.material_type, "elastoplastic")
        self.assertEqual(material.yield_stress, 500e6)
        self.assertEqual(material.hardening_modulus, 10e9)


class TestProjectManager(unittest.TestCase):
    """Test ProjectManager class"""

    def setUp(self):
        """Set up test environment"""
        self.project_manager = ProjectManager()
        self.temp_dir = tempfile.mkdtemp()

    def test_new_project(self):
        """Test creating new project"""
        self.project_manager.new_project("Test Project")

        project_info = self.project_manager.get_project_info()

        self.assertEqual(project_info["name"], "Test Project")
        self.assertEqual(project_info["material_count"], 0)
        self.assertFalse(project_info["is_modified"])

    def test_add_material(self):
        """Test adding material to project"""
        self.project_manager.new_project("Test Project")
        material = Material("Test Material", "test_id")

        self.project_manager.add_material(material)

        project_info = self.project_manager.get_project_info()
        self.assertEqual(project_info["material_count"], 1)
        self.assertTrue(project_info["is_modified"])

        retrieved_material = self.project_manager.get_material("test_id")
        self.assertEqual(retrieved_material.name, "Test Material")

    def test_save_and_load_project(self):
        """Test saving and loading project"""
        self.project_manager.new_project("Test Project")
        material = Material("Test Material", "test_id")
        self.project_manager.add_material(material)

        # Save project
        test_file = os.path.join(self.temp_dir, "test_project.tamaas")
        self.assertTrue(self.project_manager.save_project_as(test_file))

        # Create new project manager and load
        new_project_manager = ProjectManager()
        self.assertTrue(new_project_manager.load_project(test_file))

        project_info = new_project_manager.get_project_info()
        self.assertEqual(project_info["name"], "Test Project")
        self.assertEqual(project_info["material_count"], 1)

        loaded_material = new_project_manager.get_material("test_id")
        self.assertEqual(loaded_material.name, "Test Material")

    def test_remove_material(self):
        """Test removing material from project"""
        self.project_manager.new_project("Test Project")
        material = Material("Test Material", "test_id")
        self.project_manager.add_material(material)

        self.assertTrue(self.project_manager.remove_material("test_id"))

        project_info = self.project_manager.get_project_info()
        self.assertEqual(project_info["material_count"], 0)
        self.assertIsNone(self.project_manager.get_material("test_id"))

    def test_predefined_materials(self):
        """Test predefined materials"""
        predefined = self.project_manager.get_predefined_materials()

        self.assertGreater(len(predefined), 0)

        # Check that predefined materials have realistic properties
        for material in predefined:
            self.assertGreater(material.elastic_modulus, 0)
            self.assertGreater(material.poisson_ratio, 0)
            self.assertLess(material.poisson_ratio, 0.5)

    def tearDown(self):
        """Clean up test environment"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)


if __name__ == "__main__":
    unittest.main()