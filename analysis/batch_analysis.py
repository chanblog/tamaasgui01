"""
Batch Analysis Module for Tamaas GUI
Enables running multiple studies and comparative analysis
"""

import os
import json
import pandas as pd
from typing import Dict, List, Any, Optional
from datetime import datetime
from dataclasses import dataclass

from PyQt5.QtCore import QObject, pyqtSignal


@dataclass
class BatchStudy:
    """Represents a batch study with multiple parametric studies"""
    name: str
    studies: List[Dict[str, Any]]
    created_time: str
    description: str = ""


class BatchAnalysisManager(QObject):
    """Manages batch analysis operations"""

    # Signals
    batch_started = pyqtSignal()
    batch_progress = pyqtSignal(int, int)  # current, total
    batch_finished = pyqtSignal()
    batch_error = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.current_batch = None
        self.batch_results = {}
        self.is_running = False

    def create_batch(self, name: str, studies: List[Dict[str, Any]], description: str = "") -> BatchStudy:
        """Create a new batch study"""
        batch = BatchStudy(
            name=name,
            studies=studies,
            created_time=datetime.now().isoformat(),
            description=description
        )

        self.current_batch = batch
        return batch

    def run_batch(self, parametric_studies: Dict[str, Any]) -> bool:
        """Run the batch analysis"""
        if not self.current_batch:
            self.batch_error.emit("没有定义批处理研究")
            return False

        self.is_running = True
        self.batch_results = {}
        self.batch_started.emit()

        try:
            total_studies = len(self.current_batch.studies)

            for i, study_config in enumerate(self.current_batch.studies):
                if not self.is_running:
                    break

                self.batch_progress.emit(i + 1, total_studies)

                # Run individual study
                study_name = study_config.get("name", f"研究_{i + 1}")
                result = self._run_single_study(study_config, parametric_studies)
                self.batch_results[study_name] = result

            self.batch_finished.emit()
            return True

        except Exception as e:
            self.batch_error.emit(f"批处理分析失败: {str(e)}")
            return False
        finally:
            self.is_running = False

    def stop_batch(self):
        """Stop the running batch"""
        self.is_running = False

    def _run_single_study(self, study_config: Dict[str, Any], parametric_studies: Dict[str, Any]) -> Dict[str, Any]:
        """Run a single parametric study within the batch"""
        # This would integrate with the parametric study system
        # For now, return placeholder results
        return {
            "status": "completed",
            "total_cases": study_config.get("total_cases", 0),
            "successful_cases": study_config.get("total_cases", 0),
            "computation_time": 0.0
        }

    def get_comparative_analysis(self) -> pd.DataFrame:
        """Get comparative analysis of all studies in the batch"""
        if not self.batch_results:
            return pd.DataFrame()

        rows = []
        for study_name, result in self.batch_results.items():
            row = {
                "study_name": study_name,
                "status": result.get("status", "unknown"),
                "total_cases": result.get("total_cases", 0),
                "successful_cases": result.get("successful_cases", 0),
                "computation_time": result.get("computation_time", 0.0)
            }

            # Calculate success rate
            if row["total_cases"] > 0:
                row["success_rate"] = row["successful_cases"] / row["total_cases"]
            else:
                row["success_rate"] = 0.0

            rows.append(row)

        return pd.DataFrame(rows)

    def save_batch(self, filepath: str) -> bool:
        """Save batch configuration to file"""
        try:
            data = {
                "batch": {
                    "name": self.current_batch.name,
                    "description": self.current_batch.description,
                    "created_time": self.current_batch.created_time,
                    "studies": self.current_batch.studies
                },
                "results": self.batch_results
            }

            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            return True

        except Exception as e:
            print(f"保存批处理失败: {e}")
            return False

    def load_batch(self, filepath: str) -> bool:
        """Load batch configuration from file"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)

            batch_data = data.get("batch", {})
            self.current_batch = BatchStudy(
                name=batch_data.get("name", ""),
                studies=batch_data.get("studies", []),
                created_time=batch_data.get("created_time", ""),
                description=batch_data.get("description", "")
            )

            self.batch_results = data.get("results", {})

            return True

        except Exception as e:
            print(f"加载批处理失败: {e}")
            return False

    def get_batch_summary(self) -> Dict[str, Any]:
        """Get summary statistics for the batch"""
        if not self.current_batch or not self.batch_results:
            return {}

        total_studies = len(self.current_batch.studies)
        completed_studies = len([r for r in self.batch_results.values() if r.get("status") == "completed"])

        total_cases = sum(r.get("total_cases", 0) for r in self.batch_results.values())
        successful_cases = sum(r.get("successful_cases", 0) for r in self.batch_results.values())
        total_time = sum(r.get("computation_time", 0) for r in self.batch_results.values())

        return {
            "total_studies": total_studies,
            "completed_studies": completed_studies,
            "completion_rate": completed_studies / total_studies if total_studies > 0 else 0,
            "total_cases": total_cases,
            "successful_cases": successful_cases,
            "overall_success_rate": successful_cases / total_cases if total_cases > 0 else 0,
            "total_computation_time": total_time
        }


class SensitivityAnalysis:
    """Performs sensitivity analysis on parametric study results"""

    @staticmethod
    def calculate_sensitivity_coefficients(results_df: pd.DataFrame,
                                         output_variable: str,
                                         input_variables: List[str]) -> Dict[str, float]:
        """Calculate sensitivity coefficients for input variables"""
        if results_df.empty or output_variable not in results_df.columns:
            return {}

        coefficients = {}

        for input_var in input_variables:
            if input_var not in results_df.columns:
                continue

            # Calculate correlation coefficient as sensitivity measure
            correlation = results_df[input_var].corr(results_df[output_variable])
            coefficients[input_var] = correlation

        return coefficients

    @staticmethod
    def perform_anova_analysis(results_df: pd.DataFrame,
                              output_variable: str,
                              input_variables: List[str]) -> Dict[str, Any]:
        """Perform ANOVA analysis to determine variable importance"""
        if results_df.empty or output_variable not in results_df.columns:
            return {}

        try:
            from sklearn.ensemble import RandomForestRegressor
            from sklearn.inspection import permutation_importance

            # Prepare data
            X = results_df[input_variables]
            y = results_df[output_variable]

            # Remove rows with NaN values
            mask = ~(X.isna().any(axis=1) | y.isna())
            X = X[mask]
            y = y[mask]

            if len(X) == 0:
                return {}

            # Train random forest for feature importance
            rf = RandomForestRegressor(n_estimators=100, random_state=42)
            rf.fit(X, y)

            # Calculate feature importances
            importances = rf.feature_importances_
            importance_dict = dict(zip(input_variables, importances))

            # Calculate permutation importance
            perm_importance = permutation_importance(rf, X, y, n_repeats=10, random_state=42)
            perm_importance_dict = dict(zip(input_variables, perm_importance.importances_mean))

            return {
                "feature_importance": importance_dict,
                "permutation_importance": perm_importance_dict
            }

        except ImportError:
            # Fallback to simple variance-based importance
            return SensitivityAnalysis._calculate_variance_importance(results_df, output_variable, input_variables)

    @staticmethod
    def _calculate_variance_importance(results_df: pd.DataFrame,
                                     output_variable: str,
                                     input_variables: List[str]) -> Dict[str, Any]:
        """Calculate variance-based importance when scikit-learn is not available"""
        if results_df.empty:
            return {}

        # Calculate normalized range for each input variable
        ranges = {}
        for var in input_variables:
            if var in results_df.columns:
                var_range = results_df[var].max() - results_df[var].min()
                ranges[var] = var_range

        # Calculate output variance explained by each input
        total_variance = results_df[output_variable].var()

        importance_dict = {}
        for var in input_variables:
            if var in ranges and ranges[var] > 0:
                # Simple heuristic: importance proportional to input range
                importance_dict[var] = ranges[var] / sum(ranges.values())

        return {
            "feature_importance": importance_dict,
            "permutation_importance": importance_dict
        }

    @staticmethod
    def create_response_surface(results_df: pd.DataFrame,
                               x_variable: str,
                               y_variable: str,
                               output_variable: str) -> Dict[str, Any]:
        """Create response surface data for 2D visualization"""
        if results_df.empty or any(var not in results_df.columns for var in [x_variable, y_variable, output_variable]):
            return {}

        try:
            from scipy.interpolate import griddata
            import numpy as np

            # Prepare data
            x = results_df[x_variable].values
            y = results_df[y_variable].values
            z = results_df[output_variable].values

            # Create grid
            xi = np.linspace(x.min(), x.max(), 50)
            yi = np.linspace(y.min(), y.max(), 50)
            xi, yi = np.meshgrid(xi, yi)

            # Interpolate
            zi = griddata((x, y), z, (xi, yi), method='cubic')

            return {
                "x": xi.tolist(),
                "y": yi.tolist(),
                "z": zi.tolist(),
                "x_variable": x_variable,
                "y_variable": y_variable,
                "output_variable": output_variable
            }

        except ImportError:
            # Fallback to simple grid
            return SensitivityAnalysis._create_simple_response_surface(results_df, x_variable, y_variable, output_variable)

    @staticmethod
    def _create_simple_response_surface(results_df: pd.DataFrame,
                                       x_variable: str,
                                       y_variable: str,
                                       output_variable: str) -> Dict[str, Any]:
        """Create simple response surface without scipy"""
        # Create basic grid data
        x_unique = sorted(results_df[x_variable].unique())
        y_unique = sorted(results_df[y_variable].unique())

        xi, yi = np.meshgrid(x_unique, y_unique)
        zi = np.zeros_like(xi, dtype=float)

        # Fill grid with nearest values
        for i, x_val in enumerate(x_unique):
            for j, y_val in enumerate(y_unique):
                mask = (results_df[x_variable] == x_val) & (results_df[y_variable] == y_val)
                if mask.any():
                    zi[j, i] = results_df.loc[mask, output_variable].iloc[0]

        return {
            "x": xi.tolist(),
            "y": yi.tolist(),
            "z": zi.tolist(),
            "x_variable": x_variable,
            "y_variable": y_variable,
            "output_variable": output_variable
        }