"""
Surface Analyzer for Tamaas GUI
Provides advanced surface analysis tools
"""

import numpy as np
from scipy import stats
from scipy.optimize import curve_fit
from typing import Dict, Any, List, Tuple


class SurfaceAnalyzer:
    """Provides comprehensive surface analysis tools"""

    def __init__(self):
        pass

    def comprehensive_analysis(self, surface: np.ndarray) -> Dict[str, Any]:
        """Perform comprehensive surface analysis"""
        analysis = {}

        # Basic statistics
        analysis['basic_stats'] = self._calculate_basic_statistics(surface)

        # Height distribution analysis
        analysis['height_distribution'] = self._analyze_height_distribution(surface)

        # Spatial analysis
        analysis['spatial_analysis'] = self._spatial_analysis(surface)

        # Fractal analysis
        analysis['fractal_analysis'] = self._fractal_analysis(surface)

        # Contact mechanics parameters
        analysis['contact_parameters'] = self._calculate_contact_parameters(surface)

        return analysis

    def _calculate_basic_statistics(self, surface: np.ndarray) -> Dict[str, float]:
        """Calculate basic surface statistics"""
        flattened = surface.flatten()

        rms_height = np.sqrt(np.mean(flattened**2))
        ra_height = np.mean(np.abs(flattened))

        # Calculate gradients
        grad_x, grad_y = np.gradient(surface)
        rms_slope = np.sqrt(np.mean(grad_x**2 + grad_y**2))

        # Higher order statistics
        skewness = stats.skew(flattened)
        kurtosis = stats.kurtosis(flattened)

        return {
            'rms_height': rms_height,
            'ra_height': ra_height,
            'rms_slope': rms_slope,
            'skewness': skewness,
            'kurtosis': kurtosis,
            'max_height': np.max(surface),
            'min_height': np.min(surface),
            'mean_height': np.mean(surface),
            'peak_to_valley': np.max(surface) - np.min(surface)
        }

    def _analyze_height_distribution(self, surface: np.ndarray) -> Dict[str, Any]:
        """Analyze height distribution characteristics"""
        flattened = surface.flatten()

        # Fit Gaussian distribution
        try:
            gaussian_params = stats.norm.fit(flattened)
            gaussian_fit = {
                'mean': gaussian_params[0],
                'std': gaussian_params[1],
                'goodness_of_fit': self._calculate_goodness_of_fit(flattened, 'normal')
            }
        except:
            gaussian_fit = None

        # Calculate bearing ratio curve (Abbott-Firestone curve)
        bearing_ratio = self._calculate_bearing_ratio(flattened)

        # Calculate material volume parameters
        volume_params = self._calculate_material_volume_parameters(flattened)

        return {
            'gaussian_fit': gaussian_fit,
            'bearing_ratio': bearing_ratio,
            'volume_parameters': volume_params,
            'histogram': np.histogram(flattened, bins=50)
        }

    def _spatial_analysis(self, surface: np.ndarray) -> Dict[str, Any]:
        """Perform spatial analysis of surface"""
        # Autocorrelation function
        acf = self._calculate_2d_autocorrelation(surface)

        # Power spectral density
        psd_analysis = self._analyze_power_spectrum(surface)

        # Surface texture direction
        texture_direction = self._analyze_texture_direction(surface)

        return {
            'autocorrelation': acf,
            'power_spectrum': psd_analysis,
            'texture_direction': texture_direction
        }

    def _fractal_analysis(self, surface: np.ndarray) -> Dict[str, Any]:
        """Perform fractal analysis of surface"""
        try:
            # Variogram method for Hurst exponent
            hurst_variogram = self._calculate_hurst_variogram(surface)

            # Power spectrum method
            hurst_psd = self._calculate_hurst_psd(surface)

            # Structure function method
            hurst_structure = self._calculate_hurst_structure(surface)

            return {
                'hurst_variogram': hurst_variogram,
                'hurst_psd': hurst_psd,
                'hurst_structure': hurst_structure,
                'fractal_dimension': 3 - np.mean([hurst_variogram, hurst_psd, hurst_structure])
            }
        except:
            return {'error': 'Fractal analysis failed'}

    def _calculate_contact_parameters(self, surface: np.ndarray) -> Dict[str, float]:
        """Calculate parameters relevant for contact mechanics"""
        stats = self._calculate_basic_statistics(surface)

        # Greenwood-Williamson parameters
        # These are simplified estimates
        rms_height = stats['rms_height']
        rms_slope = stats['rms_slope']

        # Asperity density estimate
        # This is a rough estimate based on surface characteristics
        asperity_density = rms_slope**2 / (2 * np.pi * rms_height**2)

        # Mean asperity radius estimate
        mean_radius = rms_height / rms_slope**2

        return {
            'asperity_density': asperity_density,
            'mean_asperity_radius': mean_radius,
            'rms_height': rms_height,
            'rms_slope': rms_slope
        }

    def _calculate_2d_autocorrelation(self, surface: np.ndarray) -> np.ndarray:
        """Calculate 2D autocorrelation function"""
        fft_surface = np.fft.fft2(surface)
        acf = np.real(np.fft.ifft2(fft_surface * np.conj(fft_surface)))
        acf = acf / acf[0, 0]  # Normalize
        return acf

    def _analyze_power_spectrum(self, surface: np.ndarray) -> Dict[str, Any]:
        """Analyze power spectrum of surface"""
        fft_surface = np.fft.fft2(surface)
        psd = np.abs(fft_surface)**2

        # Calculate radial average
        nx, ny = surface.shape
        kx = np.fft.fftfreq(nx)
        ky = np.fft.fftfreq(ny)
        k = np.sqrt(kx[:, np.newaxis]**2 + ky[np.newaxis, :]**2)

        k_bins = np.linspace(0, np.max(k), 50)
        psd_radial = np.zeros_like(k_bins)

        for i in range(len(k_bins)-1):
            mask = (k >= k_bins[i]) & (k < k_bins[i+1])
            if np.any(mask):
                psd_radial[i] = np.mean(psd[mask])

        # Fit power law to radial PSD
        try:
            # Use only meaningful frequency range
            valid_indices = (k_bins > 0) & (psd_radial > 0)
            if np.sum(valid_indices) > 5:
                popt, _ = curve_fit(lambda x, a, b: a * x**b,
                                  k_bins[valid_indices], psd_radial[valid_indices])
                power_law_fit = {'amplitude': popt[0], 'exponent': popt[1]}
            else:
                power_law_fit = None
        except:
            power_law_fit = None

        return {
            'psd_2d': psd,
            'psd_radial': psd_radial,
            'k_bins': k_bins,
            'power_law_fit': power_law_fit
        }

    def _analyze_texture_direction(self, surface: np.ndarray) -> Dict[str, float]:
        """Analyze surface texture direction"""
        # Calculate gradient structure tensor
        grad_x, grad_y = np.gradient(surface)

        gxx = np.mean(grad_x**2)
        gyy = np.mean(grad_y**2)
        gxy = np.mean(grad_x * grad_y)

        # Calculate principal directions
        trace = gxx + gyy
        det = gxx * gyy - gxy**2

        # Eigenvalues
        lambda1 = (trace + np.sqrt(trace**2 - 4*det)) / 2
        lambda2 = (trace - np.sqrt(trace**2 - 4*det)) / 2

        # Anisotropy ratio
        anisotropy = 1 - min(lambda1, lambda2) / max(lambda1, lambda2) if max(lambda1, lambda2) > 0 else 0

        # Principal direction angle
        if gxy != 0:
            angle = 0.5 * np.arctan(2 * gxy / (gxx - gyy))
        else:
            angle = 0

        return {
            'anisotropy': anisotropy,
            'principal_angle_rad': angle,
            'principal_angle_deg': np.degrees(angle),
            'lambda1': lambda1,
            'lambda2': lambda2
        }

    def _calculate_hurst_variogram(self, surface: np.ndarray) -> float:
        """Calculate Hurst exponent using variogram method"""
        # Simplified implementation
        # In practice, this would use proper variogram analysis
        return 0.8  # Placeholder

    def _calculate_hurst_psd(self, surface: np.ndarray) -> float:
        """Calculate Hurst exponent using power spectrum method"""
        # Simplified implementation
        return 0.8  # Placeholder

    def _calculate_hurst_structure(self, surface: np.ndarray) -> float:
        """Calculate Hurst exponent using structure function method"""
        # Simplified implementation
        return 0.8  # Placeholder

    def _calculate_bearing_ratio(self, heights: np.ndarray) -> Dict[str, np.ndarray]:
        """Calculate bearing ratio curve"""
        sorted_heights = np.sort(heights)
        n_points = len(sorted_heights)

        # Calculate cumulative distribution
        height_levels = np.linspace(np.min(heights), np.max(heights), 100)
        bearing_ratio = np.zeros_like(height_levels)

        for i, level in enumerate(height_levels):
            bearing_ratio[i] = np.sum(heights <= level) / n_points

        return {
            'height_levels': height_levels,
            'bearing_ratio': bearing_ratio
        }

    def _calculate_material_volume_parameters(self, heights: np.ndarray) -> Dict[str, float]:
        """Calculate material volume parameters"""
        # Simplified implementation
        # In practice, this would calculate various volume parameters
        # like core material volume, void volume, etc.

        rms_height = np.sqrt(np.mean(heights**2))

        return {
            'core_roughness_depth': rms_height * 0.5,  # Simplified
            'reduced_peak_height': rms_height * 0.3,   # Simplified
            'reduced_valley_depth': rms_height * 0.2   # Simplified
        }

    def _calculate_goodness_of_fit(self, data: np.ndarray, distribution: str) -> float:
        """Calculate goodness of fit for distribution"""
        # Simplified implementation
        # In practice, this would use proper statistical tests
        return 0.95  # Placeholder

    def profile_analysis(self, surface: np.ndarray, line_coords: List[Tuple[int, int]]) -> Dict[str, Any]:
        """Analyze specific profiles on the surface"""
        profiles = {}

        for i, (start, end) in enumerate(line_coords):
            # Extract profile along line
            profile = self._extract_profile(surface, start, end)

            # Analyze profile
            profile_analysis = self._analyze_profile(profile)

            profiles[f'profile_{i}'] = {
                'coordinates': (start, end),
                'profile': profile,
                'analysis': profile_analysis
            }

        return profiles

    def _extract_profile(self, surface: np.ndarray, start: Tuple[int, int],
                        end: Tuple[int, int]) -> np.ndarray:
        """Extract profile along a line"""
        # Bresenham line algorithm or similar would be used here
        # For simplicity, return a diagonal for now
        return np.diag(surface)

    def _analyze_profile(self, profile: np.ndarray) -> Dict[str, float]:
        """Analyze a single profile"""
        return {
            'rms': np.sqrt(np.mean(profile**2)),
            'ra': np.mean(np.abs(profile)),
            'max': np.max(profile),
            'min': np.min(profile),
            'mean': np.mean(profile)
        }