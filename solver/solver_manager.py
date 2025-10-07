"""
Enhanced Solver Manager for Tamaas GUI
Manages solver configuration, execution, and results with comprehensive Tamaas integration
"""

import numpy as np
import os
import json
import time
from typing import Dict, Any, Optional, List, Tuple, Union
from pathlib import Path
from PyQt5.QtCore import QObject, pyqtSignal, QThread, pyqtSlot
from PyQt5.QtWidgets import QMessageBox

# Import Tamaas integration
from core.tamaas_integration import (
    TamaasSolver,
    create_tamaas_solver,
    get_tamaas_info,
    check_tamaas_installation
)


class SolverWorker(QThread):
    """Enhanced worker thread for solver execution"""

    progress_updated = pyqtSignal(float)
    solver_finished = pyqtSignal(dict)
    solver_error = pyqtSignal(str)
    solver_status_changed = pyqtSignal(str)

    def __init__(self, solver_manager, problem_data: Dict[str, Any]):
        super().__init__()
        self.solver_manager = solver_manager
        self.problem_data = problem_data
        self.is_running = True
        self.tamaas_solver = None

    def run(self):
        """Execute solver in background thread"""
        try:
            self.solver_status_changed.emit("Initializing solver...")
            self.progress_updated.emit(5)

            # Create Tamaas solver
            self.tamaas_solver = create_tamaas_solver()

            # Connect signals
            self.tamaas_solver.solver_started.connect(self._on_tamaas_started)
            self.tamaas_solver.solver_progress.connect(self.progress_updated)
            self.tamaas_solver.solver_finished.connect(self._on_tamaas_finished)
            self.tamaas_solver.solver_error.connect(self._on_tamaas_error)

            if not self.is_running:
                return

            # Validate problem data
            self.solver_status_changed.emit("Validating problem data...")
            self.progress_updated.emit(10)

            if not self._validate_problem_data():
                return

            # Start solver
            self.solver_status_changed.emit("Starting solver...")
            success = self.tamaas_solver.solve_contact_problem(self.problem_data)

            if not success:
                self.solver_error.emit("Failed to start solver")
                return

            # Wait for completion (signals will handle the rest)
            self.exec_()

        except Exception as e:
            if self.is_running:
                error_msg = f"Solver execution error: {e}"
                self.solver_error.emit(error_msg)
                print(error_msg)

    def stop(self):
        """Stop solver execution"""
        self.is_running = False
        if self.tamaas_solver:
            self.tamaas_solver.stop_solver()
        self.quit()
        self.wait()

    def _validate_problem_data(self) -> bool:
        """Validate problem data before solving"""
        required_fields = ['surface_topography']

        for field in required_fields:
            if field not in self.problem_data:
                self.solver_error.emit(f"Missing required field: {field}")
                return False

        surface = self.problem_data['surface_topography']
        if not isinstance(surface, np.ndarray) or surface.ndim != 2:
            self.solver_error.emit("Invalid surface topography data")
            return False

        return True

    @pyqtSlot()
    def _on_tamaas_started(self):
        """Handle Tamaas solver start"""
        self.solver_status_changed.emit("Solver running...")
        self.progress_updated.emit(20)

    @pyqtSlot(dict)
    def _on_tamaas_finished(self, results: Dict[str, Any]):
        """Handle Tamaas solver completion"""
        if self.is_running:
            self.solver_status_changed.emit("Solver completed")
            self.progress_updated.emit(100)
            self.solver_finished.emit(results)
        self.quit()

    @pyqtSlot(str)
    def _on_tamaas_error(self, error_msg: str):
        """Handle Tamaas solver error"""
        if self.is_running:
            self.solver_error.emit(error_msg)
        self.quit()


class SolverManager(QObject):
    """Enhanced solver manager with comprehensive Tamaas integration"""

    # Signals
    solver_started = pyqtSignal()
    solver_finished = pyqtSignal(dict)
    solver_error = pyqtSignal(str)
    solver_progress = pyqtSignal(float)
    solver_status_changed = pyqtSignal(str)
    tamaas_status_changed = pyqtSignal(dict)

    def __init__(self):
        super().__init__()
        self.current_worker = None
        self.solver_results = None
        self.solver_history = []

        # Initialize Tamaas solver
        self.tamaas_solver = create_tamaas_solver()
        self.tamaas_info = get_tamaas_info()

        # Connect Tamaas solver signals
        self.tamaas_solver.solver_started.connect(self._on_tamaas_started)
        self.tamaas_solver.solver_progress.connect(self.solver_progress)
        self.tamaas_solver.solver_finished.connect(self._on_tamaas_finished)
        self.tamaas_solver.solver_error.connect(self._on_tamaas_error)

        # Emit Tamaas status
        self.tamaas_status_changed.emit(self.tamaas_info)

        print(f"Solver Manager initialized - Tamaas status: {self.tamaas_info['installation_status']}")

    def get_tamaas_status(self) -> Dict[str, Any]:
        """Get current Tamaas installation status"""
        return self.tamaas_info.copy()

    def check_tamaas_installation(self) -> Dict[str, Any]:
        """Check and return detailed Tamaas installation status"""
        return check_tamaas_installation()

    def solve_contact_problem(self, problem_data: Dict[str, Any]) -> bool:
        """Solve contact problem asynchronously"""
        try:
            # Stop any existing solver
            if self.current_worker and self.current_worker.isRunning():
                self.stop_solver()

            # Validate problem data
            if not self._validate_problem_data(problem_data):
                return False

            # Create and start worker
            self.current_worker = SolverWorker(self, problem_data)
            self.current_worker.progress_updated.connect(self.solver_progress)
            self.current_worker.solver_finished.connect(self._on_solver_finished)
            self.current_worker.solver_error.connect(self._on_solver_error)
            self.current_worker.solver_status_changed.connect(self.solver_status_changed)

            self.current_worker.start()
            return True

        except Exception as e:
            error_msg = f"Failed to start solver: {e}"
            self.solver_error.emit(error_msg)
            print(error_msg)
            return False

    def solve_contact_problem_sync(self, problem_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Solve contact problem synchronously"""
        try:
            # Validate problem data
            if not self._validate_problem_data(problem_data):
                return None

            # Use Tamaas solver directly
            success = self.tamaas_solver.solve_contact_problem(problem_data)

            if success:
                # Results will be emitted through signals, return stored results
                return self.solver_results
            else:
                return None

        except Exception as e:
            error_msg = f"Synchronous solver error: {e}"
            self.solver_error.emit(error_msg)
            print(error_msg)
            return None

    def stop_solver(self):
        """Stop running solver"""
        if self.current_worker and self.current_worker.isRunning():
            self.solver_status_changed.emit("Stopping solver...")
            self.current_worker.stop()
            self.current_worker = None

    def get_solver_results(self) -> Optional[Dict[str, Any]]:
        """Get current solver results"""
        return self.solver_results

    def get_solver_history(self) -> List[Dict[str, Any]]:
        """Get solver history"""
        return self.solver_history.copy()

    def clear_results(self):
        """Clear current solver results"""
        self.solver_results = None

    def _validate_problem_data(self, problem_data: Dict[str, Any]) -> bool:
        """Validate problem data"""
        required_fields = ['surface_topography']

        for field in required_fields:
            if field not in problem_data:
                error_msg = f"Missing required field: {field}"
                self.solver_error.emit(error_msg)
                return False

        surface = problem_data['surface_topography']
        if not isinstance(surface, np.ndarray) or surface.ndim != 2:
            error_msg = "Invalid surface topography: must be 2D numpy array"
            self.solver_error.emit(error_msg)
            return False

        # Validate material properties if provided
        if 'material' in problem_data:
            material = problem_data['material']
            required_material_fields = ['elastic_modulus', 'poisson_ratio']

            for field in required_material_fields:
                if field not in material:
                    error_msg = f"Missing required material property: {field}"
                    self.solver_error.emit(error_msg)
                    return False

                if not isinstance(material[field], (int, float)) or material[field] <= 0:
                    error_msg = f"Invalid material property {field}: must be positive number"
                    self.solver_error.emit(error_msg)
                    return False

        return True

    def _prepare_problem_data(self, base_data: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare and enhance problem data for solver"""
        problem_data = base_data.copy()

        # Set default values
        defaults = {
            'domain_size': (1e-3, 1e-3),
            'material': {
                'elastic_modulus': 200e9,
                'poisson_ratio': 0.3
            },
            'model': {
                'type': 'elastic'
            },
            'solver': {
                'type': 'polonsky_keer',
                'tolerance': 1e-6,
                'max_iterations': 1000
            }
        }

        # Merge defaults
        for key, default_value in defaults.items():
            if key not in problem_data:
                problem_data[key] = default_value
            elif isinstance(default_value, dict) and isinstance(problem_data[key], dict):
                for sub_key, sub_default in default_value.items():
                    if sub_key not in problem_data[key]:
                        problem_data[key][sub_key] = sub_default

        # Add metadata
        problem_data['solver_metadata'] = {
            'tamaas_used': not self.tamaas_info.get('is_simulation', False),
            'solver_type': problem_data['solver']['type'],
            'timestamp': str(np.datetime64('now'))
        }

        return problem_data

    def export_results(self, filepath: str, format: str = 'json') -> bool:
        """Export solver results to file"""
        try:
            if self.solver_results is None:
                raise ValueError("No solver results to export")

            filepath = Path(filepath)
            filepath.parent.mkdir(parents=True, exist_ok=True)

            if format == 'json':
                # Convert numpy arrays to lists for JSON serialization
                results_copy = {}
                for key, value in self.solver_results.items():
                    if isinstance(value, np.ndarray):
                        results_copy[key] = value.tolist()
                    else:
                        results_copy[key] = value

                with open(filepath, 'w') as f:
                    json.dump(results_copy, f, indent=2)

            elif format == 'npz':
                # Save as numpy compressed archive
                np.savez_compressed(filepath, **self.solver_results)

            else:
                raise ValueError(f"Unsupported export format: {format}")

            print(f"Results exported to {filepath}")
            return True

        except Exception as e:
            error_msg = f"Error exporting results: {e}"
            self.solver_error.emit(error_msg)
            print(error_msg)
            return False

    def import_results(self, filepath: str, format: str = 'json') -> bool:
        """Import solver results from file"""
        try:
            filepath = Path(filepath)
            if not filepath.exists():
                raise FileNotFoundError(f"File not found: {filepath}")

            if format == 'json':
                with open(filepath, 'r') as f:
                    results = json.load(f)

                # Convert lists back to numpy arrays
                for key, value in results.items():
                    if isinstance(value, list):
                        results[key] = np.array(value)

            elif format == 'npz':
                data = np.load(filepath)
                results = {key: data[key] for key in data.files}

            else:
                raise ValueError(f"Unsupported import format: {format}")

            self.solver_results = results
            self.solver_finished.emit(results)
            return True

        except Exception as e:
            error_msg = f"Error importing results: {e}"
            self.solver_error.emit(error_msg)
            print(error_msg)
            return False

    def analyze_results(self, results: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Analyze solver results"""
        try:
            if results is None:
                if self.solver_results is None:
                    raise ValueError("No results to analyze")
                results = self.solver_results

            analysis = {}

            # Analyze pressure distribution
            if 'pressure' in results:
                pressure = results['pressure']
                analysis['pressure'] = {
                    'mean': np.mean(pressure),
                    'max': np.max(pressure),
                    'min': np.min(pressure),
                    'rms': np.sqrt(np.mean(pressure**2)),
                    'contact_area': np.sum(pressure > 0) / pressure.size
                }

            # Analyze displacement field
            if 'displacement' in results:
                displacement = results['displacement']
                analysis['displacement'] = {
                    'mean': np.mean(displacement),
                    'max': np.max(displacement),
                    'min': np.min(displacement),
                    'rms': np.sqrt(np.mean(displacement**2))
                }

            # Analyze gap field
            if 'gap' in results:
                gap = results['gap']
                analysis['gap'] = {
                    'mean': np.mean(gap),
                    'max': np.max(gap),
                    'min': np.min(gap),
                    'contact_points': np.sum(gap <= 0)
                }

            # Add solver performance metrics
            if 'converged' in results:
                analysis['solver_performance'] = {
                    'converged': results['converged'],
                    'iterations': results.get('iterations', 0),
                    'residual': results.get('residual', 0.0),
                    'is_simulation': results.get('is_simulation', False)
                }

            return analysis

        except Exception as e:
            error_msg = f"Error analyzing results: {e}"
            self.solver_error.emit(error_msg)
            print(error_msg)
            return {}

    # Signal handlers
    @pyqtSlot()
    def _on_tamaas_started(self):
        """Handle Tamaas solver start"""
        self.solver_started.emit()
        self.solver_status_changed.emit("Tamaas solver started")

    @pyqtSlot(dict)
    def _on_tamaas_finished(self, results: Dict[str, Any]):
        """Handle Tamaas solver completion"""
        self.solver_results = results
        self.solver_history.append({
            'timestamp': str(np.datetime64('now')),
            'results': results.copy()
        })
        self.solver_finished.emit(results)
        self.solver_status_changed.emit("Solver completed")

    @pyqtSlot(str)
    def _on_tamaas_error(self, error_msg: str):
        """Handle Tamaas solver error"""
        self.solver_error.emit(error_msg)
        self.solver_status_changed.emit("Solver error")

    @pyqtSlot(dict)
    def _on_solver_finished(self, results: Dict[str, Any]):
        """Handle worker solver completion"""
        self.solver_results = results
        self.solver_history.append({
            'timestamp': str(np.datetime64('now')),
            'results': results.copy()
        })
        self.solver_finished.emit(results)
        self.current_worker = None

    @pyqtSlot(str)
    def _on_solver_error(self, error_msg: str):
        """Handle worker solver error"""
        self.solver_error.emit(error_msg)
        self.solver_status_changed.emit("Solver error")
        self.current_worker = None