"""
Contact Pair Management for Tamaas GUI
Manages contact pairs between different materials
"""

from typing import Dict, Any, List, Optional
from enum import Enum


class ContactType(Enum):
    """Types of contact interactions"""
    FRICTIONLESS = "frictionless"
    FRICTIONAL = "frictional"
    ADHESIVE = "adhesive"
    ROLLING = "rolling"


class ContactPair:
    """Represents a contact pair between two materials"""

    def __init__(self, name: str = "", material1_id: str = "", material2_id: str = "",
                 contact_type: ContactType = ContactType.FRICTIONLESS,
                 friction_coefficient: float = 0.0, adhesion_energy: float = 0.0):
        self.name = name
        self.material1_id = material1_id
        self.material2_id = material2_id
        self.contact_type = contact_type
        self.friction_coefficient = friction_coefficient
        self.adhesion_energy = adhesion_energy
        self.id = f"contact_pair_{int(hash(name) % 100000)}"

    def get_equivalent_properties(self, material1, material2) -> Dict[str, float]:
        """Calculate equivalent contact properties"""
        if material1 is None or material2 is None:
            return {}

        # Equivalent Young's modulus
        E1 = material1.youngs_modulus
        E2 = material2.youngs_modulus
        nu1 = material1.poissons_ratio
        nu2 = material2.poissons_ratio

        E_star = 1 / ((1 - nu1**2) / E1 + (1 - nu2**2) / E2)

        # Equivalent Poisson's ratio
        nu_star = (nu1 + nu2) / 2

        # Equivalent shear modulus
        G1 = E1 / (2 * (1 + nu1))
        G2 = E2 / (2 * (1 + nu2))
        G_star = 1 / ((1 - nu1) / (2 * G1) + (1 - nu2) / (2 * G2))

        return {
            "equivalent_youngs_modulus": E_star,
            "equivalent_poissons_ratio": nu_star,
            "equivalent_shear_modulus": G_star,
            "friction_coefficient": self.friction_coefficient,
            "adhesion_energy": self.adhesion_energy
        }

    def validate_pair(self, material1, material2) -> bool:
        """Validate if materials can form a valid contact pair"""
        if material1 is None or material2 is None:
            return False

        # Check if materials are the same (self-contact)
        if material1.id == material2.id:
            return True

        # Additional validation rules can be added here
        return True

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            "name": self.name,
            "id": self.id,
            "material1_id": self.material1_id,
            "material2_id": self.material2_id,
            "contact_type": self.contact_type.value,
            "friction_coefficient": self.friction_coefficient,
            "adhesion_energy": self.adhesion_energy
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ContactPair':
        """Create from dictionary"""
        pair = cls(
            name=data.get("name", ""),
            material1_id=data.get("material1_id", ""),
            material2_id=data.get("material2_id", ""),
            contact_type=ContactType(data.get("contact_type", "frictionless")),
            friction_coefficient=data.get("friction_coefficient", 0.0),
            adhesion_energy=data.get("adhesion_energy", 0.0)
        )
        pair.id = data.get("id", pair.id)
        return pair


class ContactPairManager:
    """Manages contact pairs in the project"""

    def __init__(self):
        self.contact_pairs: List[ContactPair] = []
        self.predefined_pairs = self._create_predefined_pairs()

    def _create_predefined_pairs(self) -> List[ContactPair]:
        """Create predefined contact pairs"""
        return [
            ContactPair("钢-钢接触", "steel", "steel", ContactType.FRICTIONAL, 0.15),
            ContactPair("钢-铝接触", "steel", "aluminum", ContactType.FRICTIONAL, 0.25),
            ContactPair("橡胶-钢接触", "rubber", "steel", ContactType.FRICTIONAL, 0.8),
            ContactPair("玻璃-钢接触", "glass", "steel", ContactType.FRICTIONLESS),
            ContactPair("铜-铝接触", "copper", "aluminum", ContactType.FRICTIONAL, 0.35)
        ]

    def add_contact_pair(self, pair: ContactPair) -> bool:
        """Add a contact pair to the manager"""
        # Check for duplicates
        for existing_pair in self.contact_pairs:
            if (existing_pair.material1_id == pair.material1_id and
                existing_pair.material2_id == pair.material2_id):
                return False

        self.contact_pairs.append(pair)
        return True

    def remove_contact_pair(self, pair_id: str) -> bool:
        """Remove a contact pair"""
        for i, pair in enumerate(self.contact_pairs):
            if pair.id == pair_id:
                self.contact_pairs.pop(i)
                return True
        return False

    def get_contact_pair(self, pair_id: str) -> Optional[ContactPair]:
        """Get contact pair by ID"""
        for pair in self.contact_pairs:
            if pair.id == pair_id:
                return pair
        return None

    def get_contact_pairs_for_material(self, material_id: str) -> List[ContactPair]:
        """Get all contact pairs involving a specific material"""
        pairs = []
        for pair in self.contact_pairs:
            if pair.material1_id == material_id or pair.material2_id == material_id:
                pairs.append(pair)
        return pairs

    def find_contact_pair(self, material1_id: str, material2_id: str) -> Optional[ContactPair]:
        """Find contact pair between two materials"""
        for pair in self.contact_pairs:
            if ((pair.material1_id == material1_id and pair.material2_id == material2_id) or
                (pair.material1_id == material2_id and pair.material2_id == material1_id)):
                return pair
        return None

    def get_predefined_pairs(self) -> List[ContactPair]:
        """Get predefined contact pairs"""
        return self.predefined_pairs.copy()

    def create_contact_pair_from_predefined(self, predefined_name: str,
                                          material1_id: str, material2_id: str) -> Optional[ContactPair]:
        """Create a contact pair based on predefined properties"""
        predefined_pair = None
        for pair in self.predefined_pairs:
            if pair.name == predefined_name:
                predefined_pair = pair
                break

        if predefined_pair is None:
            return None

        # Create new pair with custom material IDs
        new_pair = ContactPair(
            name=f"{material1_id}-{material2_id}接触",
            material1_id=material1_id,
            material2_id=material2_id,
            contact_type=predefined_pair.contact_type,
            friction_coefficient=predefined_pair.friction_coefficient,
            adhesion_energy=predefined_pair.adhesion_energy
        )

        return new_pair

    def validate_all_pairs(self, material_manager) -> List[Dict[str, Any]]:
        """Validate all contact pairs with available materials"""
        validation_results = []

        for pair in self.contact_pairs:
            material1 = material_manager.get_material(pair.material1_id)
            material2 = material_manager.get_material(pair.material2_id)

            is_valid = pair.validate_pair(material1, material2)
            equivalent_props = pair.get_equivalent_properties(material1, material2)

            validation_results.append({
                "pair": pair,
                "is_valid": is_valid,
                "material1_found": material1 is not None,
                "material2_found": material2 is not None,
                "equivalent_properties": equivalent_props
            })

        return validation_results

    def to_dict(self) -> Dict[str, Any]:
        """Convert manager to dictionary"""
        return {
            "contact_pairs": [pair.to_dict() for pair in self.contact_pairs]
        }

    def from_dict(self, data: Dict[str, Any]):
        """Load manager from dictionary"""
        pairs_data = data.get("contact_pairs", [])
        self.contact_pairs = [ContactPair.from_dict(pair_data) for pair_data in pairs_data]