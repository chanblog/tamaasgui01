#!/usr/bin/env python3
"""
WSL Tamaas Integration
Provides integration with Tamaas running in WSL (Windows Subsystem for Linux)
"""

import os
import sys
import subprocess
import json
import numpy as np
from pathlib import Path
from typing import Dict, Any, Optional, List
from PyQt5.QtCore import QObject, pyqtSignal


class WSLTamaasManager(QObject):
    """Manages Tamaas integration through WSL"""

    # Signals
    wsl_status_changed = pyqtSignal(dict)
    computation_progress = pyqtSignal(float)
    computation_complete = pyqtSignal(dict)
    computation_error = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.wsl_available = False
        self.tamaas_available = False
        self.current_process = None

        # Check WSL availability
        self._check_wsl_status()

    def _check_wsl_status(self):
        """Check WSL and Tamaas status"""
        status = {
            'wsl_available': False,
            'wsl_distributions': [],
            'tamaas_available': False,
            'tamaas_version': None,
            'recommended_distro': None
        }

        try:
            # Check if WSL is available
            result = subprocess.run(['wsl', '--list', '--verbose'],
                                  capture_output=True, text=True, timeout=10)

            if result.returncode == 0:
                status['wsl_available'] = True

                # Parse WSL distributions
                lines = result.stdout.strip().split('\n')
                for line in lines[1:]:  # Skip header
                    if line.strip():
                        parts = line.split()
                        if len(parts) >= 2:
                            distro_name = parts[0]
                            status['wsl_distributions'].append(distro_name)

                            # Recommend Ubuntu if available
                            if 'ubuntu' in distro_name.lower():
                                status['recommended_distro'] = distro_name

                # Check if Tamaas is available in WSL
                self._check_tamaas_in_wsl(status)

        except (subprocess.TimeoutExpired, subprocess.CalledProcessError, FileNotFoundError):
            status['wsl_available'] = False

        self.wsl_available = status['wsl_available']
        self.tamaas_available = status['tamaas_available']

        self.wsl_status_changed.emit(status)

    def _check_tamaas_in_wsl(self, status):
        """Check if Tamaas is available in WSL"""
        if not status['wsl_distributions']:
            return

        # Try to check Tamaas in each distribution
        for distro in status['wsl_distributions']:
            try:
                # Check if Python is available
                python_check = subprocess.run([
                    'wsl', '-d', distro, 'python3', '--version'
                ], capture_output=True, text=True, timeout=10)

                if python_check.returncode == 0:
                    # Check if Tamaas is installed
                    tamaas_check = subprocess.run([
                        'wsl', '-d', distro, 'python3', '-c',
                        'import tamaas; print(tamaas.__version__)'
                    ], capture_output=True, text=True, timeout=10)

                    if tamaas_check.returncode == 0:
                        status['tamaas_available'] = True
                        status['tamaas_version'] = tamaas_check.stdout.strip()
                        status['recommended_distro'] = distro
                        break

            except subprocess.TimeoutExpired:
                continue
            except subprocess.CalledProcessError:
                continue

    def setup_wsl_tamaas(self, distro_name: str = None) -> bool:
        """Setup Tamaas in WSL"""
        if not self.wsl_available:
            return False

        if distro_name is None:
            # Try to install Ubuntu if not available
            try:
                subprocess.run(['wsl', '--install', '-d', 'Ubuntu'],
                              capture_output=True, text=True, timeout=600)
                distro_name = 'Ubuntu'
            except Exception as e:
                self.computation_error.emit(f"WSL installation failed: {e}")
                return False

        try:
            # Install Tamaas in WSL
            install_script = f"""
            # Update package lists
            sudo apt update

            # Install Python and development tools
            sudo apt install -y python3 python3-pip python3-dev build-essential

            # Install required dependencies
            sudo apt install -y libnumpy-dev libscipy-dev

            # Install Tamaas
            pip3 install tamaas

            # Verify installation
            python3 -c "import tamaas; print(f'Tamaas {{tamaas.__version__}} installed successfully')"
            """

            result = subprocess.run([
                'wsl', '-d', distro, 'bash', '-c', install_script
            ], capture_output=True, text=True, timeout=1200)

            if result.returncode == 0:
                self._check_wsl_status()  # Recheck status
                return True
            else:
                self.computation_error.emit(f"Tamaas installation failed: {result.stderr}")
                return False

        except subprocess.TimeoutExpired:
            self.computation_error.emit("Tamaas installation timed out")
            return False

    def run_tamaas_computation(self, computation_data: Dict[str, Any]) -> bool:
        """Run Tamaas computation in WSL"""
        if not self.tamaas_available:
            self.computation_error.emit("Tamaas not available in WSL")
            return False

        try:
            # Prepare data files for WSL
            self.computation_progress.emit(10)

            # Save input data to temporary files
            input_dir = Path.cwd() / "temp_wsl_data"
            input_dir.mkdir(exist_ok=True)

            # Save surface data
            if 'surface_topography' in computation_data:
                surface_file = input_dir / "surface.npy"
                np.save(surface_file, computation_data['surface_topography'])

            # Save parameters
            params_file = input_dir / "parameters.json"
            with open(params_file, 'w') as f:
                json.dump(computation_data, f, indent=2, default=str)

            self.computation_progress.emit(30)

            # Create WSL computation script
            wsl_script = self._create_wsl_script(input_dir)
            script_file = input_dir / "compute.py"
            with open(script_file, 'w') as f:
                f.write(wsl_script)

            self.computation_progress.emit(40)

            # Run computation in WSL
            self.current_process = subprocess.Popen([
                'wsl', 'python3', str(script_file)
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

            # Monitor progress
            self._monitor_wsl_computation()

            return True

        except Exception as e:
            self.computation_error.emit(f"WSL computation failed: {e}")
            return False

    def _create_wsl_script(self, input_dir: Path) -> str:
        """Create Python script for WSL computation"""
        script = f'''
import sys
import json
import numpy as np
import time
from pathlib import Path

# Add input directory to path
sys.path.insert(0, r"{input_dir}")

try:
    import tamaas
    from tamaas import IsopowerlawSpectrum, ModelFactory, PolonskyKeerSolver
    print(f"Using Tamaas v{{tamaas.__version__}}", flush=True)
except ImportError as e:
    print(f"Tamaas import failed: {{e}}", flush=True)
    sys.exit(1)

def progress_callback(progress):
    print(f"PROGRESS:{{progress}}", flush=True)

# Load data
input_dir = Path(r"{input_dir}")
params_file = input_dir / "parameters.json"
surface_file = input_dir / "surface.npy"

with open(params_file, 'r') as f:
    params = json.load(f)

surface = np.load(surface_file)
print(f"Loaded surface: {{surface.shape}}", flush=True)

# Create model
material_params = params.get('material', {{'elastic_modulus': 200e9, 'poisson_ratio': 0.3}})
model_params = params.get('model', {{'type': 'elastic'}})

progress_callback(50)

# Create Tamaas model
grid_size = surface.shape
domain_size = params.get('domain_size', (1e-3, 1e-3))

# Initialize Tamaas model
model = ModelFactory.create_model(model_params['type'], grid_size, domain_size, None)
model.set_surface(surface)

progress_callback(70)

# Apply boundary conditions
if 'displacement' in params:
    model.apply_displacement(params['displacement'])
elif 'pressure' in params:
    model.apply_pressure(params['pressure'])

# Solve
solver = PolonskyKeerSolver()
progress_callback(80)

results = solver.solve_contact_problem({{
    'surface_topography': surface,
    'domain_size': domain_size,
    'material': material_params,
    'model': model_params
}})

progress_callback(90)

# Save results
results_file = input_dir / "results.json"
with open(results_file, 'w') as f:
    # Convert numpy arrays to lists for JSON serialization
    json_results = {{}}
    for key, value in results.items():
        if isinstance(value, np.ndarray):
            json_results[key] = value.tolist()
        else:
            json_results[key] = value
    json.dump(json_results, f, indent=2)

print("COMPUTATION_COMPLETE", flush=True)
progress_callback(100)
'''

        return script

    def _monitor_wsl_computation(self):
        """Monitor WSL computation progress"""
        if not self.current_process:
            return

        try:
            while True:
                output = self.current_process.stdout.readline()
                if output == '' and self.current_process.poll() is not None:
                    break
                if output:
                    output = output.strip()
                    if output.startswith("PROGRESS:"):
                        try:
                            progress = float(output.split(":")[1])
                            self.computation_progress.emit(progress)
                        except ValueError:
                            pass
                    elif output.startswith("COMPUTATION_COMPLETE"):
                        # Load results
                        self._load_wsl_results()
                        self.computation_complete.emit({"status": "completed"})
                        break
                    else:
                        print(f"WSL: {output}")

            # Check for errors
            if self.current_process.returncode != 0:
                error_output = self.current_process.stderr.read()
                self.computation_error.emit(f"WSL computation error: {error_output}")

        except Exception as e:
            self.computation_error.emit(f"WSL monitoring error: {e}")

    def _load_wsl_results(self):
        """Load results from WSL computation"""
        try:
            input_dir = Path.cwd() / "temp_wsl_data"
            results_file = input_dir / "results.json"

            if results_file.exists():
                with open(results_file, 'r') as f:
                    results = json.load(f)

                # Convert lists back to numpy arrays
                for key, value in results.items():
                    if isinstance(value, list):
                        results[key] = np.array(value)

                return results

        except Exception as e:
            self.computation_error.emit(f"Failed to load WSL results: {e}")

        return None

    def stop_computation(self):
        """Stop current WSL computation"""
        if self.current_process and self.current_process.poll() is None:
            self.current_process.terminate()
            self.current_process.wait()
            self.current_process = None

    def get_wsl_status(self) -> Dict[str, Any]:
        """Get current WSL and Tamaas status"""
        return {
            'wsl_available': self.wsl_available,
            'tamaas_available': self.tamaas_available
        }

    def get_installation_guide(self) -> str:
        """Get installation guide for WSL Tamaas"""
        return """
WSL Tamaas Installation Guide
=============================

1. Enable WSL:
   - Open PowerShell as Administrator
   - Run: wsl --install
   - Restart computer

2. Install Ubuntu (recommended):
   - In WSL: wsl --install -d Ubuntu
   - Or from Microsoft Store

3. Install Tamaas in Ubuntu:
   - Open Ubuntu
   - Run the following commands:

     sudo apt update
     sudo apt install python3 python3-pip python3-dev build-essential
     pip3 install tamaas

4. Verify installation:
   python3 -c "import tamaas; print(tamaas.__version__)"

5. Use in Tamaas GUI:
   - The GUI will automatically detect WSL Tamaas
   - Select "WSL Tamaas" as computation backend
   - Enjoy full Tamaas performance!

Note: WSL provides near-native performance for Tamaas computations
while maintaining integration with the Windows GUI.
        """


def main():
    """Test WSL Tamaas integration"""
    from PyQt5.QtWidgets import QApplication
    from PyQt5.QtCore import QTimer

    app = QApplication(sys.argv)

    # Create WSL manager
    wsl_manager = WSLTamaasManager()

    def print_status(status):
        print("WSL Status:")
        for key, value in status.items():
            print(f"  {key}: {value}")

    def print_progress(progress):
        print(f"Progress: {progress}%")

    def print_complete(results):
        print("Computation complete!")
        print(f"Results: {results}")

    def print_error(error):
        print(f"Error: {error}")

    # Connect signals
    wsl_manager.wsl_status_changed.connect(print_status)
    wsl_manager.computation_progress.connect(print_progress)
    wsl_manager.computation_complete.connect(print_complete)
    wsl_manager.computation_error.connect(print_error)

    # Show status
    print("Checking WSL Tamaas status...")
    QTimer.singleShot(1000, lambda: None)  # Allow signals to process

    # Print installation guide
    print("\n" + "="*50)
    print(wsl_manager.get_installation_guide())

    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())