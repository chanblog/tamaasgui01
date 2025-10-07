"""
Parametric Study and Batch Analysis for Tamaas GUI
Enables systematic variation of parameters and batch solving
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass
from enum import Enum
import json
from datetime import datetime

from PyQt5.QtCore import QObject, pyqtSignal, QThread


class ParameterType(Enum):
    """Types of parameters that can be varied"""
    MATERIAL_PROPERTY = "material_property"
    GEOMETRY = "geometry"
    LOADING = "loading"
    SURFACE = "surface"
    SOLVER = "solver"


class ParameterRange:
    """Defines a range for parameter variation"""

    def __init__(self, name: str, param_type: ParameterType,
                 min_value: float, max_value: float, steps: int,
                 scale_type: str = "linear"):
        self.name = name
        self.param_type = param_type
        self.min_value = min_value
        self.max_value = max_value
        self.steps = steps
        self.scale_type = scale_type  # linear, logarithmic

    def get_values(self) -> List[float]:
        """Generate parameter values based on range and scale"""
        if self.scale_type == "logarithmic":
            return np.logspace(
                np.log10(self.min_value),
                np.log10(self.max_value),
                self.steps
            ).tolist()
        else:
            return np.linspace(
                self.min_value,
                self.max_value,
                self.steps
            ).tolist()


@dataclass
class StudyResult:
    """Result from a single parameter combination"""
    parameter_values: Dict[str, float]
    results: Dict[str, Any]
    success: bool
    error_message: Optional[str] = None
    computation_time: Optional[float] = None


class ParametricStudy(QObject):
    """Manages parametric studies and batch analysis"""

    # Signals
    study_started = pyqtSignal()
    study_progress = pyqtSignal(int, int)  # current, total
    study_finished = pyqtSignal(list)  # list of StudyResult
    study_error = pyqtSignal(str)

    def __init__(self, project_manager, solver_manager):
        super().__init__()
        self.project_manager = project_manager
        self.solver_manager = solver_manager

        self.current_study = None
        self.results = []
        self.is_running = False

    def create_study(self, name: str, base_config: Dict[str, Any],
                    parameter_ranges: List[ParameterRange]) -> Dict[str, Any]:
        """Create a new parametric study"""
        study = {
            "name": name,
            "created_time": datetime.now().isoformat(),
            "base_config": base_config,
            "parameter_ranges": parameter_ranges,
            "total_cases": self._calculate_total_cases(parameter_ranges)
        }

        self.current_study = study
        return study

    def _calculate_total_cases(self, parameter_ranges: List[ParameterRange]) -> int:
        """Calculate total number of parameter combinations"""
        total = 1
        for param_range in parameter_ranges:
            total *= param_range.steps
        return total

    def run_study(self) -> bool:
        """Run the parametric study"""
        if not self.current_study:
            self.study_error.emit("没有定义参数研究")
            return False

        self.is_running = True
        self.results = []
        self.study_started.emit()

        try:
            # Generate all parameter combinations
            parameter_combinations = self._generate_parameter_combinations()
            total_cases = len(parameter_combinations)

            # Run each case
            for i, param_values in enumerate(parameter_combinations):
                if not self.is_running:
                    break

                self.study_progress.emit(i + 1, total_cases)

                # Run single case
                result = self._run_single_case(param_values)
                self.results.append(result)

            self.study_finished.emit(self.results)
            return True

        except Exception as e:
            self.study_error.emit(f"参数研究失败: {str(e)}")
            return False
        finally:
            self.is_running = False

    def stop_study(self):
        """Stop the running study"""
        self.is_running = False

    def _generate_parameter_combinations(self) -> List[Dict[str, float]]:
        """Generate all combinations of parameter values"""
        if not self.current_study:
            return []

        parameter_ranges = self.current_study["parameter_ranges"]

        # Generate value lists for each parameter
        value_lists = []
        param_names = []

        for param_range in parameter_ranges:
            value_lists.append(param_range.get_values())
            param_names.append(param_range.name)

        # Generate all combinations
        combinations = []

        def generate_recursive(current: Dict[str, float], depth: int):
            if depth == len(value_lists):
                combinations.append(current.copy())
                return

            param_name = param_names[depth]
            for value in value_lists[depth]:
                current[param_name] = value
                generate_recursive(current, depth + 1)

        generate_recursive({}, 0)
        return combinations

    def _run_single_case(self, param_values: Dict[str, float]) -> StudyResult:
        """Run a single parameter combination"""
        start_time = datetime.now()

        try:
            # Create modified configuration based on parameter values
            modified_config = self._modify_configuration(param_values)

            # Run solver
            success = self.solver_manager.solve_contact_problem(modified_config)

            if success:
                # Get results
                results = self.solver_manager.get_latest_results()
                computation_time = (datetime.now() - start_time).total_seconds()

                return StudyResult(
                    parameter_values=param_values,
                    results=results,
                    success=True,
                    computation_time=computation_time
                )
            else:
                return StudyResult(
                    parameter_values=param_values,
                    results={},
                    success=False,
                    error_message="求解器失败"
                )

        except Exception as e:
            return StudyResult(
                parameter_values=param_values,
                results={},
                success=False,
                error_message=str(e)
            )

    def _modify_configuration(self, param_values: Dict[str, float]) -> Dict[str, Any]:
        """Modify base configuration with parameter values"""
        if not self.current_study:
            return {}

        config = self.current_study["base_config"].copy()

        # Apply parameter modifications
        for param_name, value in param_values.items():
            # Find the parameter range to determine type
            param_range = None
            for pr in self.current_study["parameter_ranges"]:
                if pr.name == param_name:
                    param_range = pr
                    break

            if not param_range:
                continue

            # Apply modification based on parameter type
            if param_range.param_type == ParameterType.MATERIAL_PROPERTY:
                self._modify_material_property(config, param_name, value)
            elif param_range.param_type == ParameterType.LOADING:
                self._modify_loading(config, param_name, value)
            elif param_range.param_type == ParameterType.SURFACE:
                self._modify_surface(config, param_name, value)
            elif param_range.param_type == ParameterType.SOLVER:
                self._modify_solver(config, param_name, value)

        return config

    def _modify_material_property(self, config: Dict[str, Any], param_name: str, value: float):
        """Modify material properties in configuration"""
        if "materials" in config and config["materials"]:
            # Modify first material (could be extended to specific materials)
            material = config["materials"][0]

            if param_name == "elastic_modulus":
                material["elastic_modulus"] = value
            elif param_name == "poisson_ratio":
                material["poisson_ratio"] = value
            elif param_name == "yield_stress":
                material["yield_stress"] = value
            elif param_name == "hardening_modulus":
                material["hardening_modulus"] = value

    def _modify_loading(self, config: Dict[str, Any], param_name: str, value: float):
        """Modify loading conditions"""
        if "loading" not in config:
            config["loading"] = {}

        if param_name == "applied_force":
            config["loading"]["applied_force"] = value
        elif param_name == "pressure":
            config["loading"]["pressure"] = value
        elif param_name == "displacement":
            config["loading"]["displacement"] = value

    def _modify_surface(self, config: Dict[str, Any], param_name: str, value: float):
        """Modify surface properties"""
        if "surface" not in config:
            config["surface"] = {}

        if param_name == "rms_roughness":
            config["surface"]["rms_roughness"] = value
        elif param_name == "hurst_exponent":
            config["surface"]["hurst_exponent"] = value
        elif param_name == "rolloff_wavelength":
            config["surface"]["rolloff_wavelength"] = value

    def _modify_solver(self, config: Dict[str, Any], param_name: str, value: float):
        """Modify solver parameters"""
        if "solver" not in config:
            config["solver"] = {}

        if param_name == "tolerance":
            config["solver"]["tolerance"] = value
        elif param_name == "max_iterations":
            config["solver"]["max_iterations"] = int(value)

    def get_results_dataframe(self) -> pd.DataFrame:
        """Convert results to pandas DataFrame for analysis"""
        if not self.results:
            return pd.DataFrame()

        rows = []
        for result in self.results:
            if not result.success:
                continue

            row = result.parameter_values.copy()

            # Add result metrics
            if "total_force" in result.results:
                row["total_force"] = result.results["total_force"]
            if "contact_area" in result.results:
                row["contact_area"] = result.results["contact_area"]
            if "max_pressure" in result.results:
                row["max_pressure"] = result.results["max_pressure"]
            if "mean_pressure" in result.results:
                row["mean_pressure"] = result.results["mean_pressure"]

            if result.computation_time:
                row["computation_time"] = result.computation_time

            rows.append(row)

        return pd.DataFrame(rows)

    def save_results(self, filepath: str) -> bool:
        """Save study results to file"""
        try:
            data = {
                "study": self.current_study,
                "results": [
                    {
                        "parameter_values": result.parameter_values,
                        "results": result.results,
                        "success": result.success,
                        "error_message": result.error_message,
                        "computation_time": result.computation_time
                    }
                    for result in self.results
                ]
            }

            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            return True

        except Exception as e:
            print(f"保存结果失败: {e}")
            return False

    def load_results(self, filepath: str) -> bool:
        """Load study results from file"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)

            self.current_study = data.get("study")

            # Convert loaded data back to StudyResult objects
            self.results = []
            for result_data in data.get("results", []):
                result = StudyResult(
                    parameter_values=result_data["parameter_values"],
                    results=result_data["results"],
                    success=result_data["success"],
                    error_message=result_data.get("error_message"),
                    computation_time=result_data.get("computation_time")
                )
                self.results.append(result)

            return True

        except Exception as e:
            print(f"加载结果失败: {e}")
            return False

    def get_study_summary(self) -> Dict[str, Any]:
        """Get summary statistics for the study"""
        if not self.current_study or not self.results:
            return {}

        successful_results = [r for r in self.results if r.success]
        failed_results = [r for r in self.results if not r.success]

        return {
            "total_cases": len(self.results),
            "successful_cases": len(successful_results),
            "failed_cases": len(failed_results),
            "success_rate": len(successful_results) / len(self.results) if self.results else 0,
            "average_computation_time": np.mean([r.computation_time for r in successful_results if r.computation_time]) if successful_results else 0
        }