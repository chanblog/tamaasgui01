"""
Tamaas Simulation Module
Complete simulation implementation of Tamaas functionality
Provides API-compatible replacement for the real Tamaas library
"""

__version__ = "1.0.0-simulation"
__author__ = "Tamaas GUI Project"

import numpy as np
from typing import Dict, Any, Optional, Tuple, List

# Core imports
from .core import *
from .surfaces import *
from .solvers import *
from .utils import *

# Global configuration
_config = {
    'precision': 'float64',
    'backend': 'numpy',
    'device': 'cpu'
}

def set_precision(precision: str):
    """Set numerical precision"""
    global _config
    _config['precision'] = precision

def set_backend(backend: str):
    """Set computation backend"""
    global _config
    _config['backend'] = backend

def get_config() -> Dict[str, str]:
    """Get current configuration"""
    return _config.copy()

def __getattr__(name):
    """Dynamic attribute access for compatibility"""
    # Map common Tamaas classes/functions to our implementations
    mapping = {
        'IsopowerlawSpectrum': surfaces.IsopowerlawSpectrum,
        'GaussianSpectrum': surfaces.GaussianSpectrum,
        'ModelFactory': core.ModelFactory,
        'PolonskyKeerSolver': solvers.PolonskyKeerSolver,
        'ConjugateGradient': solvers.ConjugateGradient,
        'SpectralBEM': solvers.SpectralBEM,
        'utils': utils,
    }

    if name in mapping:
        return mapping[name]

    # For unknown attributes, provide helpful error
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'. "
                        f"This is a simulation version of Tamaas.")

print(f"Tamaas Simulation Module v{__version__} loaded")
print("Note: This is a simulation implementation compatible with Tamaas API")