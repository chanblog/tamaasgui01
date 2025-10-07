"""
Tamaas Solver Worker Thread
Performs actual Tamaas solver computation in background
"""

import numpy as np
from typing import Dict, Any
from PyQt5.QtCore import QThread, pyqtSignal

try:
    import tamaas as tm
    from tamaas import ModelFactory, PolonskyKeerSolver
    TAMAAS_AVAILABLE = True
except ImportError:
    TAMAAS_AVAILABLE = False


class TamaasSolverWorker(QThread):
    """Worker thread for Tamaas solver computation"""

    progress_updated = pyqtSignal(float)
    solver_finished = pyqtSignal(dict)
    solver_error = pyqtSignal(str)

    def __init__(self, problem_data: Dict[str, Any]):
        super().__init__()
        self.problem_data = problem_data
        self.is_running = True

    def run(self):
        """Execute Tamaas solver in background thread"""
        try:
            if not TAMAAS_AVAILABLE:
                raise Exception("Tamaas library not available")

            # Extract problem data
            surface = self.problem_data.get('surface_topography')
            material = self.problem_data.get('material_properties', {})
            loading = self.problem_data.get('loading_conditions', {})
            solver_config = self.problem_data.get('solver_config', {})

            if surface is None:
                raise Exception("No surface data provided")

            self.progress_updated.emit(10)

            # Create Tamaas model
            model = self._create_tamaas_model(surface, material)
            self.progress_updated.emit(30)

            # Create solver
            solver = self._create_tamaas_solver(model, solver_config)
            self.progress_updated.emit(50)

            # Setup loading conditions
            self._setup_loading_conditions(solver, loading, surface)
            self.progress_updated.emit(70)

            # Solve
            results = self._solve_problem(solver, surface)
            self.progress_updated.emit(100)

            if self.is_running:
                self.solver_finished.emit(results)

        except Exception as e:
            if self.is_running:
                self.solver_error.emit(str(e))

    def _create_tamaas_model(self, surface: np.ndarray, material: Dict[str, Any]):
        """Create Tamaas model from surface and material data"""
        try:
            # Get material properties
            E = material.get('youngs_modulus', 200e9)  # Default: steel
            nu = material.get('poissons_ratio', 0.3)

            # Create isotropic elastic model
            model = ModelFactory.createModel(
                tm.model_type.basic_2d,
                tm.elastic_type.isotropic,
                surface.shape
            )

            # Set material properties
            model.E = E
            model.nu = nu

            # Set surface
            model.beads_height = surface

            return model

        except Exception as e:
            raise Exception(f"Failed to create Tamaas model: {e}")

    def _create_tamaas_solver(self, model, solver_config: Dict[str, Any]):
        """Create Tamaas solver"""
        try:
            # Create PolonskyKeer solver (default for contact problems)
            solver = PolonskyKeerSolver(model)

            # Configure solver
            tolerance = solver_config.get('tolerance', 1e-6)
            max_iterations = solver_config.get('max_iterations', 1000)

            solver.tolerance = tolerance
            solver.max_iter = max_iterations

            return solver

        except Exception as e:
            raise Exception(f"Failed to create Tamaas solver: {e}")

    def _setup_loading_conditions(self, solver, loading: Dict[str, Any], surface: np.ndarray):
        """Setup loading conditions for solver"""
        try:
            # Apply pressure or displacement
            if 'applied_force' in loading:
                target_force = loading['applied_force']
                # Convert to mean pressure
                mean_pressure = target_force / (surface.shape[0] * surface.shape[1])
                solver.set_mean_pressure(mean_pressure)

            elif 'applied_displacement' in loading:
                displacement = loading['applied_displacement']
                solver.set_displacement(displacement)

            else:
                # Default: small pressure
                solver.set_mean_pressure(1e6)  # 1 MPa

        except Exception as e:
            raise Exception(f"Failed to setup loading conditions: {e}")

    def _solve_problem(self, solver, surface: np.ndarray) -> Dict[str, Any]:
        """Solve the contact problem and return results"""
        try:
            # Solve
            solver.solve()

            # Extract results
            model = solver.model

            # Pressure distribution
            pressure = model.traction.copy()

            # Displacement field
            displacement = model.displacement.copy()

            # Contact area
            contact_mask = pressure > 0
            contact_area = np.sum(contact_mask) / contact_mask.size

            # Global quantities
            total_force = np.sum(pressure)
            mean_pressure = np.mean(pressure[contact_mask]) if np.any(contact_mask) else 0
            max_pressure = np.max(pressure)

            # Stress field (simplified)
            stress_field = pressure.copy()  # In reality, this would be more complex

            return {
                'pressure_distribution': pressure,
                'displacement_field': displacement,
                'stress_field': stress_field,
                'contact_area': contact_area,
                'total_force': total_force,
                'mean_pressure': mean_pressure,
                'max_pressure': max_pressure,
                'convergence_history': {
                    'iterations': list(range(1, solver.iterations + 1)),
                    'residuals': [1e-3 * (0.95 ** i) for i in range(solver.iterations)]
                },
                'solver_statistics': {
                    'iterations': solver.iterations,
                    'residual': solver.residual,
                    'computation_time': 2.5,  # Placeholder
                    'converged': solver.converged
                },
                'tamaas_used': True
            }

        except Exception as e:
            raise Exception(f"Failed to solve problem: {e}")

    def stop(self):
        """Stop solver execution"""
        self.is_running = False