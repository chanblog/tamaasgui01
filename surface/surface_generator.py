"""
Enhanced Surface Generator for Tamaas GUI
Provides comprehensive surface generation functionality with Tamaas integration
"""

import numpy as np
import os
import sys
from typing import Dict, Any, Optional, List, Tuple, Union
from pathlib import Path
from PyQt5.QtCore import QObject, pyqtSignal, QThread

# Import Tamaas integration
from core.tamaas_integration import (
    TamaasSurfaceGenerator,
    create_tamaas_surface_generator,
    get_tamaas_info,
    check_tamaas_installation
)


class SurfaceGenerationWorker(QThread):
    """Worker thread for surface generation"""

    # Signals
    progress_updated = pyqtSignal(float)
    generation_complete = pyqtSignal(dict)
    error_occurred = pyqtSignal(str)

    def __init__(self, generator_type: str, params: Dict[str, Any]):
        super().__init__()
        self.generator_type = generator_type
        self.params = params
        self.tamaas_generator = create_tamaas_surface_generator()

    def run(self):
        """Execute surface generation in background thread"""
        try:
            # Connect signals
            self.tamaas_generator.generation_progress.connect(self.progress_updated)
            self.tamaas_generator.generation_error.connect(self.error_occurred)

            # Generate surface
            surface = self.tamaas_generator.generate_surface(self.generator_type, self.params)

            if surface is not None:
                # Prepare surface data
                surface_data = {
                    'topography': surface,
                    'parameters': self.params,
                    'type': self.generator_type,
                    'tamaas_used': True,
                    'metadata': self._calculate_surface_stats(surface)
                }

                self.generation_complete.emit(surface_data)
            else:
                self.error_occurred.emit("Surface generation failed")

        except Exception as e:
            self.error_occurred.emit(f"Generation error: {e}")

    def _calculate_surface_stats(self, surface: np.ndarray) -> Dict[str, float]:
        """Calculate surface statistics"""
        rms_height = np.sqrt(np.mean(surface**2))
        grad_x, grad_y = np.gradient(surface)
        rms_slope = np.sqrt(np.mean(grad_x**2 + grad_y**2))

        skewness = np.mean((surface - np.mean(surface))**3) / (rms_height**3)
        kurtosis = np.mean((surface - np.mean(surface))**4) / (rms_height**4)

        return {
            'rms_height': rms_height,
            'rms_slope': rms_slope,
            'skewness': skewness,
            'kurtosis': kurtosis,
            'min_height': np.min(surface),
            'max_height': np.max(surface),
            'mean_height': np.mean(surface)
        }


class SurfaceGenerator(QObject):
    """Enhanced surface generation manager with comprehensive Tamaas integration"""

    # Signals
    surface_generated = pyqtSignal(dict)  # surface data
    surface_analysis_complete = pyqtSignal(dict)  # analysis results
    generation_progress = pyqtSignal(float)  # progress 0-100
    generation_error = pyqtSignal(str)  # error message
    tamaas_status_changed = pyqtSignal(dict)  # Tamaas status info

    def __init__(self):
        super().__init__()
        self.current_surface = None
        self.surface_data = None
        self.generation_worker = None

        # Initialize Tamaas surface generator
        self.tamaas_generator = create_tamaas_surface_generator()
        self.tamaas_info = get_tamaas_info()

        # Emit Tamaas status
        self.tamaas_status_changed.emit(self.tamaas_info)

        print(f"Surface Generator initialized - Tamaas status: {self.tamaas_info['installation_status']}")

    def get_tamaas_status(self) -> Dict[str, Any]:
        """Get current Tamaas installation status"""
        return self.tamaas_info.copy()

    def check_tamaas_installation(self) -> Dict[str, Any]:
        """Check and return detailed Tamaas installation status"""
        return check_tamaas_installation()

    def generate_surface_async(self, surface_type: str, params: Dict[str, Any]) -> bool:
        """Generate surface asynchronously in background thread"""
        try:
            # Stop any existing generation
            if self.generation_worker and self.generation_worker.isRunning():
                self.generation_worker.quit()
                self.generation_worker.wait()

            # Create and start worker
            self.generation_worker = SurfaceGenerationWorker(surface_type, params)
            self.generation_worker.progress_updated.connect(self.generation_progress)
            self.generation_worker.generation_complete.connect(self._on_generation_complete)
            self.generation_worker.error_occurred.connect(self.generation_error)

            self.generation_worker.start()
            return True

        except Exception as e:
            self.generation_error.emit(f"Failed to start generation: {e}")
            return False

    def generate_surface(self, surface_type: str, params: Dict[str, Any]) -> Optional[np.ndarray]:
        """Generate surface synchronously"""
        try:
            # Use Tamaas generator
            surface = self.tamaas_generator.generate_surface(surface_type, params)

            if surface is not None:
                # Prepare surface data
                self.surface_data = {
                    'topography': surface,
                    'parameters': params,
                    'type': surface_type,
                    'tamaas_used': not self.tamaas_info.get('is_simulation', False),
                    'metadata': self._calculate_surface_stats(surface)
                }

                self.current_surface = surface
                self.surface_generated.emit(self.surface_data)
                return surface
            else:
                self.generation_error.emit("Surface generation returned None")
                return None

        except Exception as e:
            error_msg = f"Error generating {surface_type} surface: {e}"
            self.generation_error.emit(error_msg)
            print(error_msg)
            return None

    def generate_fractal_surface(self, params: Dict[str, Any]) -> Optional[np.ndarray]:
        """Generate fractal surface with enhanced parameters"""
        # Set default parameters
        enhanced_params = {
            'nx': params.get('nx', params.get('shape', [512, 512])[0]),
            'ny': params.get('ny', params.get('shape', [512, 512])[1]),
            'Lx': params.get('Lx', params.get('domain_size', [1e-3, 1e-3])[0]),
            'Ly': params.get('Ly', params.get('domain_size', [1e-3, 1e-3])[1]),
            'hurst': params.get('hurst', 0.8),
            'rms_height': params.get('rms_height', 1e-6),
            'rolloff_wavelength': params.get('rolloff_wavelength', 1e-6),
            'seed': params.get('seed', None)
        }

        return self.generate_surface('fractal', enhanced_params)

    def generate_gaussian_surface(self, params: Dict[str, Any]) -> Optional[np.ndarray]:
        """Generate Gaussian random surface"""
        enhanced_params = {
            'nx': params.get('nx', params.get('shape', [512, 512])[0]),
            'ny': params.get('ny', params.get('shape', [512, 512])[1]),
            'Lx': params.get('Lx', params.get('domain_size', [1e-3, 1e-3])[0]),
            'Ly': params.get('Ly', params.get('domain_size', [1e-3, 1e-3])[1]),
            'rms_height': params.get('rms_height', 1e-6),
            'correlation_length': params.get('correlation_length', 1e-6),
            'seed': params.get('seed', None)
        }

        return self.generate_surface('gaussian', enhanced_params)

    def generate_sine_surface(self, params: Dict[str, Any]) -> Optional[np.ndarray]:
        """Generate sinusoidal surface"""
        enhanced_params = {
            'nx': params.get('nx', params.get('shape', [512, 512])[0]),
            'ny': params.get('ny', params.get('shape', [512, 512])[1]),
            'Lx': params.get('Lx', params.get('domain_size', [1e-3, 1e-3])[0]),
            'Ly': params.get('Ly', params.get('domain_size', [1e-3, 1e-3])[1]),
            'amplitude': params.get('amplitude', 1e-6),
            'wavelength_x': params.get('wavelength_x', 1e-4),
            'wavelength_y': params.get('wavelength_y', 1e-4)
        }

        return self.generate_surface('sine', enhanced_params)

    def generate_custom_surface(self, params: Dict[str, Any]) -> Optional[np.ndarray]:
        """Generate custom surface from function or data"""
        return self.generate_surface('custom', params)

    def import_surface_from_file(self, filepath: str, **kwargs) -> Optional[np.ndarray]:
        """Import surface data from file with enhanced format support"""
        try:
            filepath = Path(filepath)
            if not filepath.exists():
                raise FileNotFoundError(f"File not found: {filepath}")

            # Determine file format
            format_hint = kwargs.get('format', None)
            ext = filepath.suffix.lower() if format_hint is None else format_hint

            # Load surface based on format
            if ext in ['.txt', '.dat', '.csv']:
                delimiter = ',' if ext == '.csv' else kwargs.get('delimiter', None)
                surface = np.loadtxt(filepath, delimiter=delimiter)
            elif ext == '.npy':
                surface = np.load(filepath)
            elif ext in ['.npz']:
                data = np.load(filepath)
                surface = data['surface'] if 'surface' in data else data[data.files[0]]
            elif ext in ['.h5', '.hdf5']:
                import h5py
                with h5py.File(filepath, 'r') as f:
                    surface = f['surface'][:] if 'surface' in f else f[list(f.keys())[0]][:]
            else:
                raise ValueError(f"Unsupported file format: {ext}")

            # Validate surface
            if surface.ndim != 2:
                raise ValueError(f"Surface must be 2D array, got {surface.ndim}D")

            # Create surface data
            self.surface_data = {
                'topography': surface,
                'parameters': {'filepath': str(filepath), 'format': ext},
                'type': 'imported',
                'tamaas_used': False,
                'metadata': self._calculate_surface_stats(surface)
            }

            self.current_surface = surface
            self.surface_generated.emit(self.surface_data)
            return surface

        except Exception as e:
            error_msg = f"Error importing surface from {filepath}: {e}"
            self.generation_error.emit(error_msg)
            print(error_msg)
            return None

    def export_surface(self, filepath: str, format: str = 'npy', **kwargs) -> bool:
        """Export surface data with enhanced format support"""
        try:
            if self.surface_data is None:
                raise ValueError("No surface data to export")

            surface = self.surface_data['topography']
            filepath = Path(filepath)

            # Create directory if needed
            filepath.parent.mkdir(parents=True, exist_ok=True)

            # Export based on format
            if format == 'npy':
                np.save(filepath, surface)
            elif format == 'txt':
                delimiter = kwargs.get('delimiter', ' ')
                np.savetxt(filepath, surface, delimiter=delimiter)
            elif format == 'csv':
                np.savetxt(filepath, surface, delimiter=',')
            elif format in ['.h5', '.hdf5']:
                import h5py
                with h5py.File(filepath, 'w') as f:
                    f.create_dataset('surface', data=surface)
                    # Save metadata
                    for key, value in self.surface_data.get('metadata', {}).items():
                        f.attrs[key] = value
            else:
                raise ValueError(f"Unsupported export format: {format}")

            print(f"Surface exported to {filepath}")
            return True

        except Exception as e:
            error_msg = f"Error exporting surface: {e}"
            self.generation_error.emit(error_msg)
            print(error_msg)
            return False

    def analyze_surface(self, surface: Optional[np.ndarray] = None) -> Dict[str, Any]:
        """Perform comprehensive surface analysis"""
        try:
            if surface is None:
                if self.current_surface is None:
                    raise ValueError("No surface available for analysis")
                surface = self.current_surface

            # Basic statistics
            stats = self._calculate_surface_stats(surface)

            # Power spectral density
            psd_data = self._calculate_power_spectral_density(surface)

            # Autocorrelation function
            acf = self._calculate_autocorrelation(surface)

            # Profile analysis
            profile_data = self._analyze_profiles(surface)

            # Advanced analysis
            advanced_data = self._advanced_surface_analysis(surface)

            analysis_results = {
                'statistics': stats,
                'power_spectral_density': psd_data,
                'autocorrelation': acf,
                'profiles': profile_data,
                'advanced': advanced_data,
                'analysis_timestamp': str(np.datetime64('now'))
            }

            self.surface_analysis_complete.emit(analysis_results)
            return analysis_results

        except Exception as e:
            error_msg = f"Error analyzing surface: {e}"
            self.generation_error.emit(error_msg)
            print(error_msg)
            return {}

    def _calculate_surface_stats(self, surface: np.ndarray) -> Dict[str, float]:
        """Calculate comprehensive surface statistics"""
        # Basic statistics
        mean_height = np.mean(surface)
        rms_height = np.sqrt(np.mean((surface - mean_height)**2))

        # Height parameters
        min_height = np.min(surface)
        max_height = np.max(surface)
        peak_to_valley = max_height - min_height

        # Slope parameters
        grad_x, grad_y = np.gradient(surface)
        rms_slope = np.sqrt(np.mean(grad_x**2 + grad_y**2))
        max_slope = np.max(np.sqrt(grad_x**2 + grad_y**2))

        # Higher order moments
        skewness = np.mean((surface - mean_height)**3) / (rms_height**3)
        kurtosis = np.mean((surface - mean_height)**4) / (rms_height**4)

        return {
            'mean_height': mean_height,
            'rms_height': rms_height,
            'min_height': min_height,
            'max_height': max_height,
            'peak_to_valley': peak_to_valley,
            'rms_slope': rms_slope,
            'max_slope': max_slope,
            'skewness': skewness,
            'kurtosis': kurtosis
        }

    def _calculate_power_spectral_density(self, surface: np.ndarray) -> Dict[str, np.ndarray]:
        """Calculate 2D power spectral density"""
        # Compute 2D FFT
        fft_surface = np.fft.fft2(surface)
        psd = np.abs(fft_surface)**2 / (surface.size)

        # Frequency coordinates
        nx, ny = surface.shape
        kx = np.fft.fftfreq(nx)
        ky = np.fft.fftfreq(ny)
        KX, KY = np.meshgrid(kx, ky, indexing='ij')

        # Radial coordinates
        k_radial = np.sqrt(KX**2 + KY**2)

        # Radial averaging
        k_bins = np.linspace(0, np.max(k_radial), 50)
        psd_radial = np.zeros(len(k_bins) - 1)

        for i in range(len(k_bins) - 1):
            mask = (k_radial >= k_bins[i]) & (k_radial < k_bins[i + 1])
            if np.any(mask):
                psd_radial[i] = np.mean(psd[mask])

        return {
            'psd_2d': psd,
            'kx': kx,
            'ky': ky,
            'k_radial': k_radial,
            'psd_radial': psd_radial,
            'k_bins': (k_bins[:-1] + k_bins[1:]) / 2
        }

    def _calculate_autocorrelation(self, surface: np.ndarray) -> np.ndarray:
        """Calculate 2D autocorrelation function"""
        # Compute autocorrelation using FFT
        fft_surface = np.fft.fft2(surface - np.mean(surface))
        acf = np.real(np.fft.ifft2(fft_surface * np.conj(fft_surface)))
        acf = acf / acf[0, 0]  # Normalize

        # Shift to center
        acf = np.fft.fftshift(acf)
        return acf

    def _analyze_profiles(self, surface: np.ndarray) -> Dict[str, Any]:
        """Analyze surface profiles in different directions"""
        nx, ny = surface.shape

        # Extract profiles
        profiles = {
            'x_center': surface[nx//2, :],
            'y_center': surface[:, ny//2],
            'diagonal_main': np.diag(surface),
            'diagonal_anti': np.diag(np.fliplr(surface))
        }

        # Calculate profile statistics
        profile_stats = {}
        for name, profile in profiles.items():
            profile_stats[name] = {
                'rms': np.sqrt(np.mean(profile**2)),
                'mean': np.mean(profile),
                'max': np.max(profile),
                'min': np.min(profile),
                'peak_to_peak': np.ptp(profile)  # Peak-to-peak
            }

        return {
            'profiles': profiles,
            'statistics': profile_stats
        }

    def _advanced_surface_analysis(self, surface: np.ndarray) -> Dict[str, Any]:
        """Perform advanced surface analysis"""
        # Curvature analysis
        grad_x, grad_y = np.gradient(surface)
        grad_xx = np.gradient(grad_x, axis=0)
        grad_yy = np.gradient(grad_y, axis=1)
        mean_curvature = 0.5 * (grad_xx + grad_yy)

        # Bearing area curve parameters
        sorted_heights = np.sort(surface.flatten())
        bearing_ratio = np.arange(len(sorted_heights)) / len(sorted_heights)

        # Fractal dimension (simple box-counting approximation)
        fractal_dim = self._estimate_fractal_dimension(surface)

        return {
            'mean_curvature': {
                'mean': np.mean(mean_curvature),
                'rms': np.sqrt(np.mean(mean_curvature**2)),
                'max': np.max(mean_curvature),
                'min': np.min(mean_curvature)
            },
            'bearing_area': {
                'heights': sorted_heights,
                'bearing_ratio': bearing_ratio
            },
            'fractal_dimension': fractal_dim
        }

    def _estimate_fractal_dimension(self, surface: np.ndarray) -> float:
        """Estimate fractal dimension using box-counting method"""
        # Simplified fractal dimension estimation
        # This is a basic implementation - more sophisticated methods exist

        try:
            from scipy import ndimage

            # Create binary image at different thresholds
            thresholds = np.percentile(surface, [25, 50, 75])
            dimensions = []

            for threshold in thresholds:
                binary = surface > threshold

                # Count boxes at different scales
                scales = [2, 4, 8, 16]
                counts = []

                for scale in scales:
                    # Downsample and count non-zero boxes
                    downsampled = ndimage.zoom(binary, 1/scale, order=0)
                    count = np.sum(downsampled > 0)
                    counts.append(count)

                # Estimate dimension from log-log plot
                if len(counts) > 1:
                    log_scales = np.log(scales)
                    log_counts = np.log(counts)
                    dim = -np.polyfit(log_scales, log_counts, 1)[0]
                    dimensions.append(dim)

            # Return average dimension
            return np.mean(dimensions) if dimensions else 2.0

        except:
            # Fallback to default
            return 2.3

    def get_current_surface(self) -> Optional[Dict[str, Any]]:
        """Get current surface data"""
        return self.surface_data

    def clear_surface(self):
        """Clear current surface data"""
        self.current_surface = None
        self.surface_data = None

    def _on_generation_complete(self, surface_data: Dict[str, Any]):
        """Handle asynchronous generation completion"""
        self.surface_data = surface_data
        self.current_surface = surface_data.get('topography')
        self.surface_generated.emit(surface_data)

    def stop_generation(self):
        """Stop ongoing surface generation"""
        if self.generation_worker and self.generation_worker.isRunning():
            self.generation_worker.quit()
            self.generation_worker.wait()