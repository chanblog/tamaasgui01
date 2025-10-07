"""
Tamaas Integration Module
Provides enhanced integration with Tamaas library with comprehensive fallback support
"""

import numpy as np
import sys
import os
from typing import Dict, Any, Optional, List, Tuple, Union
from pathlib import Path
from PyQt5.QtCore import QObject, pyqtSignal

# Try to import real Tamaas first
TAMAAS_AVAILABLE = False
TAMAAS_VERSION = None
USE_SIMULATION = False

try:
    import tamaas
    import tamaas as tm
    import tamaas.utils
    from tamaas import IsopowerlawSpectrum, ModelFactory, PolonskyKeerSolver
    TAMAAS_AVAILABLE = True
    TAMAAS_VERSION = tamaas.__version__
    print(f"Real Tamaas library v{TAMAAS_VERSION} found and imported successfully")
except ImportError as e:
    print(f"Real Tamaas library not found: {e}")
    print("Attempting to use simulation module...")

    # Try to import our simulation module
    try:
        # Add the current directory to Python path for our simulation module
        current_dir = Path(__file__).parent.parent
        if str(current_dir) not in sys.path:
            sys.path.insert(0, str(current_dir))

        import tamaas_simulation as tamaas
        import tamaas_simulation.utils
        from tamaas_simulation.core import ModelFactory
        from tamaas_simulation.surfaces import IsopowerlawSpectrum
        from tamaas_simulation.solvers import PolonskyKeerSolver

        TAMAAS_AVAILABLE = True
        USE_SIMULATION = True
        TAMAAS_VERSION = tamaas.__version__
        print(f"Tamaas simulation module v{TAMAAS_VERSION} loaded successfully")
    except ImportError as sim_e:
        print(f"Simulation module also not found: {sim_e}")
        print("Running in fallback mode with basic functionality")
        TAMAAS_AVAILABLE = False
        TAMAAS_VERSION = None
        USE_SIMULATION = False


class TamaasSurfaceGenerator(QObject):
    """Enhanced surface generation using Tamaas library or simulation"""

    surface_generated = pyqtSignal(dict)
    generation_progress = pyqtSignal(float)
    generation_error = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.use_tamaas = TAMAAS_AVAILABLE
        self.is_simulation = USE_SIMULATION

    def generate_surface(self, surface_type: str, params: Dict[str, Any]) -> Optional[np.ndarray]:
        """
        Generate surface of specified type

        Args:
            surface_type: Type of surface ('fractal', 'gaussian', 'sine', 'custom')
            params: Surface generation parameters

        Returns:
            Generated surface array or None if failed
        """
        try:
            if surface_type == 'fractal':
                return self.generate_fractal_surface(params)
            elif surface_type == 'gaussian':
                return self.generate_gaussian_surface(params)
            elif surface_type == 'sine':
                return self.generate_sine_surface(params)
            elif surface_type == 'custom':
                return self.generate_custom_surface(params)
            else:
                raise ValueError(f"Unknown surface type: {surface_type}")

        except Exception as e:
            error_msg = f"Error generating {surface_type} surface: {e}"
            self.generation_error.emit(error_msg)
            return None

    def generate_fractal_surface(self, params: Dict[str, Any]) -> Optional[np.ndarray]:
        """Generate fractal surface using Tamaas or simulation"""
        try:
            if self.use_tamaas and not self.is_simulation:
                return self._generate_tamaas_fractal(params)
            else:
                return self._generate_simulated_fractal(params)
        except Exception as e:
            print(f"Error generating fractal surface: {e}")
            return None

    def _generate_tamaas_fractal(self, params: Dict[str, Any]) -> np.ndarray:
        """Generate fractal surface using actual Tamaas library"""
        try:
            # Extract parameters
            shape = params.get('shape', [512, 512])
            hurst = params.get('hurst', 0.8)
            rms_slope = params.get('rms_slope', 0.1)
            cutoff = params.get('cutoff', 64)
            seed = params.get('seed', None)

            # Set random seed if provided
            if seed is not None:
                np.random.seed(seed)
                tamaas.utils.seed(seed)

            # Create Tamaas surface generator
            surface_gen = IsopowerlawSpectrum()
            surface_gen.shape = shape
            surface_gen.hurst = hurst
            surface_gen.rms_slope = rms_slope
            surface_gen.cutoff = cutoff
            surface_gen.build()

            # Generate surface
            surface = surface_gen.build()

            self.generation_progress.emit(100)
            return surface

        except Exception as e:
            print(f"Tamaas fractal generation failed: {e}")
            # Fall back to simulation
            return self._generate_simulated_fractal(params)

    def _generate_simulated_fractal(self, params: Dict[str, Any]) -> np.ndarray:
        """Generate fractal surface using simulation"""
        try:
            # Import our simulation module
            from tamaas_simulation.surfaces import SurfaceGenerator, IsopowerlawSpectrum

            # Extract parameters
            nx = params.get('nx', params.get('shape', [512, 512])[0])
            ny = params.get('ny', params.get('shape', [512, 512])[1])
            Lx = params.get('Lx', params.get('domain_size', [1e-3, 1e-3])[0])
            Ly = params.get('Ly', params.get('domain_size', [1e-3, 1e-3])[1])
            hurst = params.get('hurst', 0.8)
            rms_height = params.get('rms_height', 1e-6)
            rolloff = params.get('rolloff_wavelength', 1e-6)
            seed = params.get('seed', None)

            # Create generator
            generator = SurfaceGenerator((nx, ny), (Lx, Ly), seed)

            # Create spectrum
            spectrum = IsopowerlawSpectrum(hurst, rms_height, rolloff)

            # Generate surface
            surface = generator.generate_surface(spectrum)

            self.generation_progress.emit(100)
            return surface

        except Exception as e:
            print(f"Simulation fractal generation failed: {e}")
            # Fallback to simple random surface
            return self._generate_fallback_surface(params)

    def generate_gaussian_surface(self, params: Dict[str, Any]) -> Optional[np.ndarray]:
        """Generate Gaussian random surface"""
        try:
            if self.use_tamaas and not self.is_simulation:
                return self._generate_tamaas_gaussian(params)
            else:
                return self._generate_simulated_gaussian(params)
        except Exception as e:
            print(f"Error generating Gaussian surface: {e}")
            return None

    def _generate_tamaas_gaussian(self, params: Dict[str, Any]) -> np.ndarray:
        """Generate Gaussian surface using Tamaas"""
        # Tamaas doesn't have direct Gaussian generation, use simulation
        return self._generate_simulated_gaussian(params)

    def _generate_simulated_gaussian(self, params: Dict[str, Any]) -> np.ndarray:
        """Generate Gaussian surface using simulation"""
        try:
            from tamaas_simulation.surfaces import SurfaceGenerator, GaussianSpectrum

            # Extract parameters
            nx = params.get('nx', params.get('shape', [512, 512])[0])
            ny = params.get('ny', params.get('shape', [512, 512])[1])
            Lx = params.get('Lx', params.get('domain_size', [1e-3, 1e-3])[0])
            Ly = params.get('Ly', params.get('domain_size', [1e-3, 1e-3])[1])
            rms_height = params.get('rms_height', 1e-6)
            correlation_length = params.get('correlation_length', 1e-6)
            seed = params.get('seed', None)

            # Create generator and spectrum
            generator = SurfaceGenerator((nx, ny), (Lx, Ly), seed)
            spectrum = GaussianSpectrum(correlation_length, rms_height)

            # Generate surface
            surface = generator.generate_surface(spectrum)

            self.generation_progress.emit(100)
            return surface

        except Exception as e:
            print(f"Simulation Gaussian generation failed: {e}")
            return self._generate_fallback_surface(params)

    def generate_sine_surface(self, params: Dict[str, Any]) -> Optional[np.ndarray]:
        """Generate sinusoidal surface"""
        try:
            # Extract parameters
            nx = params.get('nx', params.get('shape', [512, 512])[0])
            ny = params.get('ny', params.get('shape', [512, 512])[1])
            Lx = params.get('Lx', params.get('domain_size', [1e-3, 1e-3])[0])
            Ly = params.get('Ly', params.get('domain_size', [1e-3, 1e-3])[1])
            amplitude = params.get('amplitude', 1e-6)
            wavelength_x = params.get('wavelength_x', Lx/4)
            wavelength_y = params.get('wavelength_y', Ly/4)

            # Generate sine surface
            x = np.linspace(0, Lx, nx, endpoint=False)
            y = np.linspace(0, Ly, ny, endpoint=False)
            X, Y = np.meshgrid(x, y, indexing='ij')

            surface = amplitude * (
                np.sin(2 * np.pi * X / wavelength_x) +
                np.sin(2 * np.pi * Y / wavelength_y)
            )

            self.generation_progress.emit(100)
            return surface

        except Exception as e:
            print(f"Error generating sine surface: {e}")
            return self._generate_fallback_surface(params)

    def generate_custom_surface(self, params: Dict[str, Any]) -> Optional[np.ndarray]:
        """Generate custom surface from function or data"""
        try:
            if 'function' in params:
                return self._generate_from_function(params)
            elif 'data' in params:
                return self._generate_from_data(params)
            else:
                raise ValueError("Custom surface requires 'function' or 'data' parameter")
        except Exception as e:
            print(f"Error generating custom surface: {e}")
            return self._generate_fallback_surface(params)

    def _generate_from_function(self, params: Dict[str, Any]) -> np.ndarray:
        """Generate surface from mathematical function"""
        func = params['function']
        nx = params.get('nx', 512)
        ny = params.get('ny', 512)
        Lx = params.get('Lx', 1e-3)
        Ly = params.get('Ly', 1e-3)

        x = np.linspace(0, Lx, nx, endpoint=False)
        y = np.linspace(0, Ly, ny, endpoint=False)
        X, Y = np.meshgrid(x, y, indexing='ij')

        surface = func(X, Y)

        self.generation_progress.emit(100)
        return surface

    def _generate_from_data(self, params: Dict[str, Any]) -> np.ndarray:
        """Load surface from data"""
        data = params['data']
        if isinstance(data, str):
            # Load from file
            try:
                if data.endswith('.npy'):
                    surface = np.load(data)
                elif data.endswith('.txt') or data.endswith('.csv'):
                    surface = np.loadtxt(data)
                else:
                    raise ValueError(f"Unsupported file format: {data}")
            except Exception as e:
                raise ValueError(f"Failed to load surface data: {e}")
        else:
            # Direct array
            surface = np.array(data)

        self.generation_progress.emit(100)
        return surface

    def _generate_fallback_surface(self, params: Dict[str, Any]) -> np.ndarray:
        """Fallback surface generation"""
        nx = params.get('nx', 512)
        ny = params.get('ny', 512)
        rms_height = params.get('rms_height', 1e-6)

        # Simple random surface
        surface = np.random.randn(nx, ny) * rms_height

        self.generation_progress.emit(100)
        return surface


class TamaasSolver(QObject):
    """Enhanced contact solver using Tamaas library or simulation"""

    solver_started = pyqtSignal()
    solver_progress = pyqtSignal(float)
    solver_finished = pyqtSignal(dict)
    solver_error = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.use_tamaas = TAMAAS_AVAILABLE
        self.is_simulation = USE_SIMULATION
        self.current_worker = None

    def solve_contact_problem(self, problem_data: Dict[str, Any]) -> bool:
        """Solve contact problem using Tamaas or simulation"""
        try:
            if self.use_tamaas and not self.is_simulation:
                return self._solve_with_tamaas(problem_data)
            else:
                return self._solve_with_simulation(problem_data)
        except Exception as e:
            error_msg = f"Solver error: {e}"
            self.solver_error.emit(error_msg)
            return False

    def _solve_with_tamaas(self, problem_data: Dict[str, Any]) -> bool:
        """Solve contact problem using actual Tamaas library"""
        try:
            from .tamaas_solver_worker import TamaasSolverWorker

            # Create worker thread
            self.current_worker = TamaasSolverWorker(problem_data)
            self.current_worker.progress_updated.connect(self.solver_progress)
            self.current_worker.solver_finished.connect(self.solver_finished)
            self.current_worker.solver_error.connect(self.solver_error)

            self.solver_started.emit()
            self.current_worker.start()

            return True

        except Exception as e:
            print(f"Tamaas solver failed: {e}")
            # Fall back to simulation
            return self._solve_with_simulation(problem_data)

    def _solve_with_simulation(self, problem_data: Dict[str, Any]) -> bool:
        """Solve contact problem using simulation"""
        try:
            from tamaas_simulation.solvers import create_solver
            from tamaas_simulation.core import ModelFactory, Material

            # Extract problem parameters
            surface = problem_data.get('surface_topography')
            if surface is None:
                raise ValueError("Surface topography is required")

            material_params = problem_data.get('material', {})
            model_params = problem_data.get('model', {})
            solver_params = problem_data.get('solver', {})

            # Create material
            material = Material(
                elastic_modulus=material_params.get('elastic_modulus', 200e9),
                poisson_ratio=material_params.get('poisson_ratio', 0.3),
                yield_stress=material_params.get('yield_stress'),
                hardening_modulus=material_params.get('hardening_modulus')
            )

            # Create model
            grid_size = surface.shape
            domain_size = problem_data.get('domain_size', (1e-3, 1e-3))

            model = ModelFactory.create_model(
                model_type=model_params.get('type', 'elastic'),
                grid_size=grid_size,
                domain_size=domain_size,
                material=material
            )

            # Set surface
            model.set_surface(surface)

            # Apply boundary conditions
            if 'displacement' in problem_data:
                model.apply_displacement(problem_data['displacement'])
            elif 'pressure' in problem_data:
                model.apply_pressure(problem_data['pressure'])

            # Create solver
            solver_type = solver_params.get('type', 'polonsky_keer')
            solver = create_solver(solver_type, model)

            # Solve
            self.solver_started.emit()

            def progress_callback(iteration, residual):
                progress = min(100, iteration / solver.max_iterations * 100)
                self.solver_progress.emit(progress)

            # Connect progress (simplified)
            success = solver.solve(**solver_params)

            if success:
                # Collect results
                results = {
                    'pressure': model.pressure.copy(),
                    'displacement': model.displacement.copy(),
                    'surface': model.surface.copy(),
                    'gap': model.compute_gap(),
                    'total_force': model.get_total_force(),
                    'contact_area': model.get_contact_area(),
                    'mean_pressure': model.get_mean_pressure(),
                    'max_pressure': model.get_max_pressure(),
                    'converged': solver.converged,
                    'iterations': solver.iteration,
                    'residual': solver.residual,
                    'solver_type': solver_type,
                    'is_simulation': True
                }

                self.solver_progress.emit(100)
                self.solver_finished.emit(results)
                return True
            else:
                self.solver_error.emit("Solver did not converge")
                return False

        except Exception as e:
            error_msg = f"Simulation solver error: {e}"
            self.solver_error.emit(error_msg)
            return False

    def stop_solver(self):
        """Stop running solver"""
        if self.current_worker and hasattr(self.current_worker, 'isRunning'):
            if self.current_worker.isRunning():
                if hasattr(self.current_worker, 'stop'):
                    self.current_worker.stop()
                self.current_worker.wait()


# Utility functions
def create_tamaas_surface_generator():
    """Factory function to create surface generator"""
    return TamaasSurfaceGenerator()


def create_tamaas_solver():
    """Factory function to create solver"""
    return TamaasSolver()


def get_tamaas_info() -> Dict[str, Any]:
    """Get comprehensive information about Tamaas library"""
    info = {
        'available': TAMAAS_AVAILABLE,
        'version': TAMAAS_VERSION,
        'is_simulation': USE_SIMULATION,
        'features': [],
        'installation_status': 'unknown'
    }

    if TAMAAS_AVAILABLE:
        if USE_SIMULATION:
            info['installation_status'] = 'simulation'
            info['features'] = [
                'Fractal surface generation (simulation)',
                'Gaussian surface generation (simulation)',
                'Contact mechanics solver (simulation)',
                'Elastic and elastoplastic models (simulation)',
                'Basic analysis tools'
            ]
        else:
            info['installation_status'] = 'full'
            info['features'] = [
                'Full Tamaas library functionality',
                'High-performance surface generation',
                'Advanced contact mechanics solvers',
                'Elastic and elastoplastic models',
                'Spectral methods',
                'Parallel processing support'
            ]

            # Try to get additional Tamaas info
            try:
                info['backend'] = getattr(tamaas, 'backend', 'unknown')
                info['precision'] = getattr(tamaas, 'precision', 'unknown')
            except:
                pass
    else:
        info['installation_status'] = 'none'
        info['features'] = [
            'Basic functionality only',
            'Limited surface generation',
            'Simple contact solver',
            'Analysis tools'
        ]

    return info


def check_tamaas_installation() -> Dict[str, Any]:
    """Check detailed Tamaas installation status"""
    status = {
        'tamaas_available': False,
        'simulation_available': False,
        'version': None,
        'imports': [],
        'recommendations': []
    }

    # Check real Tamaas
    try:
        import tamaas
        status['tamaas_available'] = True
        status['version'] = tamaas.__version__
        status['imports'].append('tamaas: OK')
    except ImportError as e:
        status['imports'].append(f'tamaas: FAILED - {e}')
        status['recommendations'].append('Install Tamaas: pip install tamaas')

    # Check simulation module
    try:
        import tamaas_simulation
        status['simulation_available'] = True
        status['imports'].append('tamaas_simulation: OK')
    except ImportError as e:
        status['imports'].append(f'tamaas_simulation: FAILED - {e}')

    # Check dependencies
    dependencies = ['numpy', 'scipy', 'matplotlib']
    for dep in dependencies:
        try:
            __import__(dep)
            status['imports'].append(f'{dep}: OK')
        except ImportError:
            status['imports'].append(f'{dep}: FAILED')
            status['recommendations'].append(f'Install {dep}: pip install {dep}')

    return status


def install_tamaas_instructions() -> str:
    """Get detailed instructions for installing Tamaas on Windows"""
    return """
Tamaas Installation Instructions for Windows
==========================================

Option 1: Using the provided installer
--------------------------------------
Run the following command:
    python tamaas_installer.py

This will attempt multiple installation strategies automatically.

Option 2: Manual source compilation
----------------------------------
1. Install dependencies:
    pip install numpy scipy matplotlib cmake ninja pybind11

2. Install Microsoft Visual Studio Build Tools

3. Clone and compile Tamaas:
    git clone https://github.com/tamaas/tamaas.git
    cd tamaas
    mkdir build && cd build
    cmake .. -G Ninja -DTAMAAS_BUILD_PYTHON=ON
    cmake --build .
    pip install .

Option 3: Use conda (if available)
---------------------------------
    conda install -c conda-forge tamaas

Option 4: Use the simulation module
-----------------------------------
The application will automatically fall back to the simulation module
if Tamaas is not available. This provides basic functionality for
testing and educational purposes.

For more information, visit:
https://github.com/tamaas/tamaas
    """


def initialize_tamaas():
    """Initialize Tamaas library if available"""
    if TAMAAS_AVAILABLE and not USE_SIMULATION:
        try:
            # Initialize Tamaas (if needed)
            if hasattr(tamaas, 'initialize'):
                tamaas.initialize()
                print("Tamaas library initialized")
            return True
        except Exception as e:
            print(f"Tamaas initialization failed: {e}")
            return False
    elif USE_SIMULATION:
        print("Tamaas simulation module initialized")
        return True
    else:
        print("Tamaas not available, using fallback functionality")
        return False


# Initialize on import
initialize_tamaas()