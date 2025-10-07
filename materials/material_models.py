"""
Advanced Material Models for Tamaas GUI
Provides various material constitutive models
"""

import numpy as np
from typing import Dict, Any, List, Optional
from enum import Enum


class MaterialType(Enum):
    """Material model types"""
    ELASTIC = "elastic"
    ELASTOPLASTIC = "elastoplastic"
    VISCOELASTIC = "viscoelastic"
    HYPERELASTIC = "hyperelastic"


class YieldCriterion(Enum):
    """Yield criteria for plasticity"""
    VON_MISES = "von_mises"
    TRESCA = "tresca"
    DRUCKER_PRAGER = "drucker_prager"


class HardeningRule(Enum):
    """Hardening rules for plasticity"""
    ISOTROPIC = "isotropic"
    KINEMATIC = "kinematic"
    MIXED = "mixed"


class MaterialModel:
    """Base class for material models"""

    def __init__(self, name: str = "", material_type: MaterialType = MaterialType.ELASTIC):
        self.name = name
        self.material_type = material_type
        self.id = f"material_{int(np.random.randint(10000, 99999))}"

    def compute_stress(self, strain: np.ndarray) -> np.ndarray:
        """Compute stress from strain"""
        raise NotImplementedError

    def compute_tangent_modulus(self, strain: np.ndarray) -> np.ndarray:
        """Compute tangent modulus"""
        raise NotImplementedError

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            "name": self.name,
            "id": self.id,
            "material_type": self.material_type.value
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MaterialModel':
        """Create from dictionary"""
        material_type = MaterialType(data.get("material_type", "elastic"))

        if material_type == MaterialType.ELASTIC:
            return ElasticMaterial.from_dict(data)
        elif material_type == MaterialType.ELASTOPLASTIC:
            return ElastoplasticMaterial.from_dict(data)
        elif material_type == MaterialType.VISCOELASTIC:
            return ViscoelasticMaterial.from_dict(data)
        else:
            return ElasticMaterial.from_dict(data)


class ElasticMaterial(MaterialModel):
    """Linear elastic material model"""

    def __init__(self, name: str = "", youngs_modulus: float = 200e9,
                 poissons_ratio: float = 0.3):
        super().__init__(name, MaterialType.ELASTIC)
        self.youngs_modulus = youngs_modulus
        self.poissons_ratio = poissons_ratio

    def compute_stress(self, strain: np.ndarray) -> np.ndarray:
        """Compute stress from strain using Hooke's law"""
        # For 2D plane stress
        if strain.ndim == 2:
            E = self.youngs_modulus
            nu = self.poissons_ratio

            # Plane stress constitutive matrix
            C = E / (1 - nu**2) * np.array([
                [1, nu, 0],
                [nu, 1, 0],
                [0, 0, (1 - nu) / 2]
            ])

            # Convert strain to vector form
            strain_vec = np.array([strain[0, 0], strain[1, 1], 2 * strain[0, 1]])
            stress_vec = C @ strain_vec

            # Convert back to tensor form
            stress = np.array([
                [stress_vec[0], stress_vec[2]],
                [stress_vec[2], stress_vec[1]]
            ])

            return stress
        else:
            raise ValueError("Unsupported strain tensor dimensions")

    def compute_tangent_modulus(self, strain: np.ndarray) -> np.ndarray:
        """Compute elastic tangent modulus (constant for linear elasticity)"""
        E = self.youngs_modulus
        nu = self.poissons_ratio

        return E / (1 - nu**2) * np.array([
            [1, nu, 0],
            [nu, 1, 0],
            [0, 0, (1 - nu) / 2]
        ])

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = super().to_dict()
        data.update({
            "youngs_modulus": self.youngs_modulus,
            "poissons_ratio": self.poissons_ratio
        })
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ElasticMaterial':
        """Create from dictionary"""
        material = cls(
            name=data.get("name", ""),
            youngs_modulus=data.get("youngs_modulus", 200e9),
            poissons_ratio=data.get("poissons_ratio", 0.3)
        )
        material.id = data.get("id", material.id)
        return material


class ElastoplasticMaterial(MaterialModel):
    """Elastoplastic material model with hardening"""

    def __init__(self, name: str = "", youngs_modulus: float = 200e9,
                 poissons_ratio: float = 0.3, yield_stress: float = 200e6,
                 hardening_modulus: float = 0.0, yield_criterion: YieldCriterion = YieldCriterion.VON_MISES,
                 hardening_rule: HardeningRule = HardeningRule.ISOTROPIC):
        super().__init__(name, MaterialType.ELASTOPLASTIC)
        self.youngs_modulus = youngs_modulus
        self.poissons_ratio = poissons_ratio
        self.yield_stress = yield_stress
        self.hardening_modulus = hardening_modulus
        self.yield_criterion = yield_criterion
        self.hardening_rule = hardening_rule

        # Internal state variables
        self.plastic_strain = None
        self.equivalent_plastic_strain = 0.0

    def compute_stress(self, strain: np.ndarray) -> np.ndarray:
        """Compute stress with plasticity"""
        # Simplified implementation - in practice would use return mapping algorithm
        elastic_stress = self._compute_elastic_stress(strain)

        # Check yield condition
        if self._check_yield(elastic_stress):
            # Plastic correction
            return self._compute_plastic_stress(strain, elastic_stress)
        else:
            return elastic_stress

    def _compute_elastic_stress(self, strain: np.ndarray) -> np.ndarray:
        """Compute trial elastic stress"""
        # Simplified elastic computation
        E = self.youngs_modulus
        nu = self.poissons_ratio

        if strain.ndim == 2:
            C = E / (1 - nu**2) * np.array([
                [1, nu, 0],
                [nu, 1, 0],
                [0, 0, (1 - nu) / 2]
            ])

            strain_vec = np.array([strain[0, 0], strain[1, 1], 2 * strain[0, 1]])
            stress_vec = C @ strain_vec

            stress = np.array([
                [stress_vec[0], stress_vec[2]],
                [stress_vec[2], stress_vec[1]]
            ])

            return stress
        else:
            raise ValueError("Unsupported strain tensor dimensions")

    def _check_yield(self, stress: np.ndarray) -> bool:
        """Check yield condition"""
        if self.yield_criterion == YieldCriterion.VON_MISES:
            return self._von_mises_yield(stress)
        else:
            return self._von_mises_yield(stress)

    def _von_mises_yield(self, stress: np.ndarray) -> bool:
        """Von Mises yield criterion"""
        s11, s12 = stress[0, 0], stress[0, 1]
        s21, s22 = stress[1, 0], stress[1, 1]

        # Von Mises equivalent stress for plane stress
        von_mises = np.sqrt(s11**2 - s11*s22 + s22**2 + 3*s12**2)

        current_yield = self.yield_stress + self.hardening_modulus * self.equivalent_plastic_strain

        return von_mises > current_yield

    def _compute_plastic_stress(self, strain: np.ndarray, trial_stress: np.ndarray) -> np.ndarray:
        """Compute plastic stress correction"""
        # Simplified plastic correction
        # In practice, this would use proper return mapping
        current_yield = self.yield_stress + self.hardening_modulus * self.equivalent_plastic_strain

        # Scale stress to yield surface
        scale_factor = current_yield / self._compute_von_mises(trial_stress)

        return trial_stress * scale_factor

    def _compute_von_mises(self, stress: np.ndarray) -> float:
        """Compute von Mises equivalent stress"""
        s11, s12 = stress[0, 0], stress[0, 1]
        s21, s22 = stress[1, 0], stress[1, 1]

        return np.sqrt(s11**2 - s11*s22 + s22**2 + 3*s12**2)

    def compute_tangent_modulus(self, strain: np.ndarray) -> np.ndarray:
        """Compute elastoplastic tangent modulus"""
        # Simplified - returns elastic modulus for now
        E = self.youngs_modulus
        nu = self.poissons_ratio

        return E / (1 - nu**2) * np.array([
            [1, nu, 0],
            [nu, 1, 0],
            [0, 0, (1 - nu) / 2]
        ])

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = super().to_dict()
        data.update({
            "youngs_modulus": self.youngs_modulus,
            "poissons_ratio": self.poissons_ratio,
            "yield_stress": self.yield_stress,
            "hardening_modulus": self.hardening_modulus,
            "yield_criterion": self.yield_criterion.value,
            "hardening_rule": self.hardening_rule.value
        })
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ElastoplasticMaterial':
        """Create from dictionary"""
        material = cls(
            name=data.get("name", ""),
            youngs_modulus=data.get("youngs_modulus", 200e9),
            poissons_ratio=data.get("poissons_ratio", 0.3),
            yield_stress=data.get("yield_stress", 200e6),
            hardening_modulus=data.get("hardening_modulus", 0.0),
            yield_criterion=YieldCriterion(data.get("yield_criterion", "von_mises")),
            hardening_rule=HardeningRule(data.get("hardening_rule", "isotropic"))
        )
        material.id = data.get("id", material.id)
        return material


class ViscoelasticMaterial(MaterialModel):
    """Linear viscoelastic material model"""

    def __init__(self, name: str = "", youngs_modulus: float = 200e9,
                 poissons_ratio: float = 0.3, relaxation_time: float = 1.0):
        super().__init__(name, MaterialType.VISCOELASTIC)
        self.youngs_modulus = youngs_modulus
        self.poissons_ratio = poissons_ratio
        self.relaxation_time = relaxation_time

    def compute_stress(self, strain: np.ndarray) -> np.ndarray:
        """Compute viscoelastic stress"""
        # Simplified implementation
        return self._compute_elastic_stress(strain)

    def _compute_elastic_stress(self, strain: np.ndarray) -> np.ndarray:
        """Compute elastic stress (placeholder)"""
        E = self.youngs_modulus
        nu = self.poissons_ratio

        if strain.ndim == 2:
            C = E / (1 - nu**2) * np.array([
                [1, nu, 0],
                [nu, 1, 0],
                [0, 0, (1 - nu) / 2]
            ])

            strain_vec = np.array([strain[0, 0], strain[1, 1], 2 * strain[0, 1]])
            stress_vec = C @ strain_vec

            stress = np.array([
                [stress_vec[0], stress_vec[2]],
                [stress_vec[2], stress_vec[1]]
            ])

            return stress
        else:
            raise ValueError("Unsupported strain tensor dimensions")

    def compute_tangent_modulus(self, strain: np.ndarray) -> np.ndarray:
        """Compute viscoelastic tangent modulus"""
        E = self.youngs_modulus
        nu = self.poissons_ratio

        return E / (1 - nu**2) * np.array([
            [1, nu, 0],
            [nu, 1, 0],
            [0, 0, (1 - nu) / 2]
        ])

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = super().to_dict()
        data.update({
            "youngs_modulus": self.youngs_modulus,
            "poissons_ratio": self.poissons_ratio,
            "relaxation_time": self.relaxation_time
        })
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ViscoelasticMaterial':
        """Create from dictionary"""
        material = cls(
            name=data.get("name", ""),
            youngs_modulus=data.get("youngs_modulus", 200e9),
            poissons_ratio=data.get("poissons_ratio", 0.3),
            relaxation_time=data.get("relaxation_time", 1.0)
        )
        material.id = data.get("id", material.id)
        return material


class MaterialLibrary:
    """Library of predefined materials"""

    @staticmethod
    def get_predefined_materials() -> List[MaterialModel]:
        """Get list of predefined materials"""
        materials = [
            ElasticMaterial("钢", 200e9, 0.3),
            ElasticMaterial("铝", 70e9, 0.33),
            ElasticMaterial("铜", 110e9, 0.34),
            ElasticMaterial("橡胶", 1e6, 0.49),
            ElasticMaterial("玻璃", 70e9, 0.23),
            ElastoplasticMaterial("结构钢", 200e9, 0.3, 250e6, 2e9),
            ElastoplasticMaterial("铝合金", 70e9, 0.33, 100e6, 1e9),
            ViscoelasticMaterial("聚合物", 2e9, 0.4, 10.0)
        ]

        return materials

    @staticmethod
    def get_material_by_name(name: str) -> Optional[MaterialModel]:
        """Get predefined material by name"""
        materials = MaterialLibrary.get_predefined_materials()
        for material in materials:
            if material.name == name:
                return material
        return None