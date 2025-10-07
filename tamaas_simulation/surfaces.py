"""
Tamaas Surfaces Module - Simulation Implementation
Provides surface generation and analysis functionality
"""

import numpy as np
from typing import Tuple, Optional, Dict, Any
from scipy import signal
from scipy.fft import fft2, ifft2, fftfreq


class SurfaceSpectrum:
    """Base class for surface spectra"""

    def __init__(self):
        pass

    def compute_spectrum(self, kx: np.ndarray, ky: np.ndarray) -> np.ndarray:
        """Compute power spectral density"""
        raise NotImplementedError


class IsopowerlawSpectrum(SurfaceSpectrum):
    """Isopowerlaw surface spectrum"""

    def __init__(self,
                 hurst_exponent: float = 0.8,
                 rms_height: float = 1e-6,
                 rolloff_wavelength: float = 1e-6):
        """
        Initialize isopowerlaw spectrum

        Args:
            hurst_exponent: Hurst exponent (0 < H < 1)
            rms_height: RMS height of surface
            rolloff_wavelength: Rolloff wavelength for high frequencies
        """
        super().__init__()
        self.hurst_exponent = hurst_exponent
        self.rms_height = rms_height
        self.rolloff_wavelength = rolloff_wavelength

    def compute_spectrum(self, kx: np.ndarray, ky: np.ndarray) -> np.ndarray:
        """Compute isopowerlaw spectrum"""
        k = np.sqrt(kx**2 + ky**2)

        # Avoid division by zero
        k[k == 0] = 1e-10

        # Power law: C(q) = C0 * q^(-2*(H+1))
        H = self.hurst_exponent
        spectrum = np.power(k, -2*(H+1))

        # Apply rolloff filter
        k0 = 2 * np.pi / self.rolloff_wavelength
        rolloff = np.exp(-(k/k0)**2)
        spectrum *= rolloff

        # Normalize to achieve desired RMS height
        current_rms = np.sqrt(np.sum(spectrum))
        if current_rms > 0:
            spectrum *= (self.rms_height**2 / current_rms**2)

        return spectrum


class GaussianSpectrum(SurfaceSpectrum):
    """Gaussian surface spectrum"""

    def __init__(self,
                 correlation_length: float = 1e-6,
                 rms_height: float = 1e-6):
        """
        Initialize Gaussian spectrum

        Args:
            correlation_length: Correlation length
            rms_height: RMS height of surface
        """
        super().__init__()
        self.correlation_length = correlation_length
        self.rms_height = rms_height

    def compute_spectrum(self, kx: np.ndarray, ky: np.ndarray) -> np.ndarray:
        """Compute Gaussian spectrum"""
        k_sq = kx**2 + ky**2
        lc = self.correlation_length

        # Gaussian spectrum: C(q) = (2π lc^2) * exp(-lc^2 * q^2/4)
        spectrum = (2 * np.pi * lc**2) * np.exp(-lc**2 * k_sq / 4)

        # Normalize to achieve desired RMS height
        current_rms = np.sqrt(np.sum(spectrum))
        if current_rms > 0:
            spectrum *= (self.rms_height**2 / current_rms**2)

        return spectrum


class SurfaceGenerator:
    """Surface generator using spectral methods"""

    def __init__(self,
                 grid_size: Tuple[int, int],
                 domain_size: Tuple[float, float],
                 seed: Optional[int] = None):
        """
        Initialize surface generator

        Args:
            grid_size: Grid dimensions (nx, ny)
            domain_size: Physical domain size (Lx, Ly)
            seed: Random seed for reproducibility
        """
        self.grid_size = grid_size
        self.domain_size = domain_size
        self.dx = domain_size[0] / grid_size[0]
        self.dy = domain_size[1] / grid_size[1]

        if seed is not None:
            np.random.seed(seed)

        # Frequency grid
        self.kx = fftfreq(grid_size[0], self.dx) * 2 * np.pi
        self.ky = fftfreq(grid_size[1], self.dy) * 2 * np.pi
        self.KX, self.KY = np.meshgrid(self.kx, self.ky, indexing='ij')

    def generate_surface(self, spectrum: SurfaceSpectrum) -> np.ndarray:
        """
        Generate surface from spectrum

        Args:
            spectrum: Surface spectrum object

        Returns:
            Generated surface profile
        """
        # Compute PSD
        psd = spectrum.compute_spectrum(self.KX, self.KY)

        # Generate random phases
        phases = np.random.uniform(0, 2*np.pi, self.grid_size)

        # Create complex spectrum
        complex_spectrum = np.sqrt(psd) * np.exp(1j * phases)

        # Ensure real-valued surface (Hermitian symmetry)
        complex_spectrum[0, 0] = np.real(complex_spectrum[0, 0])

        # Inverse FFT to get surface
        surface = np.real(ifft2(complex_spectrum))

        # Remove mean
        surface -= np.mean(surface)

        return surface


class SurfaceAnalyzer:
    """Surface analysis tools"""

    @staticmethod
    def compute_statistics(surface: np.ndarray,
                          dx: float = 1.0, dy: float = 1.0) -> Dict[str, float]:
        """
        Compute surface statistics

        Args:
            surface: Surface profile
            dx, dy: Grid spacing

        Returns:
            Dictionary of surface statistics
        """
        stats = {}

        # Basic statistics
        stats['mean'] = np.mean(surface)
        stats['rms_height'] = np.sqrt(np.mean(surface**2))
        stats['peak_to_valley'] = np.max(surface) - np.min(surface)
        stats['skewness'] = np.mean((surface - stats['mean'])**3) / stats['rms_height']**3
        stats['kurtosis'] = np.mean((surface - stats['mean'])**4) / stats['rms_height']**4

        # Slope statistics
        grad_x, grad_y = np.gradient(surface, dx, dy)
        slope_magnitude = np.sqrt(grad_x**2 + grad_y**2)
        stats['mean_slope'] = np.mean(slope_magnitude)
        stats['max_slope'] = np.max(slope_magnitude)

        # Curvature statistics
        grad_xx = np.gradient(grad_x, dx, axis=0)
        grad_yy = np.gradient(grad_y, dy, axis=1)
        curvature = grad_xx + grad_yy
        stats['mean_curvature'] = np.mean(np.abs(curvature))
        stats['max_curvature'] = np.max(np.abs(curvature))

        return stats

    @staticmethod
    def compute_autocorrelation(surface: np.ndarray) -> np.ndarray:
        """Compute spatial autocorrelation function"""
        # Remove mean
        surface_centered = surface - np.mean(surface)

        # Compute autocorrelation using FFT
        fft_surface = fft2(surface_centered)
        autocorr = np.real(ifft2(fft_surface * np.conj(fft_surface)))

        # Normalize
        autocorr /= autocorr[0, 0]

        return np.fft.fftshift(autocorr)

    @staticmethod
    def compute_power_spectral_density(surface: np.ndarray,
                                     dx: float = 1.0, dy: float = 1.0) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Compute power spectral density

        Returns:
            psd: Power spectral density
            kx, ky: Frequency coordinates
        """
        nx, ny = surface.shape

        # Compute PSD
        fft_surface = fft2(surface)
        psd = np.abs(fft_surface)**2 / (nx * ny * dx * dy)

        # Frequency coordinates
        kx = fftfreq(nx, dx) * 2 * np.pi
        ky = fftfreq(ny, dy) * 2 * np.pi

        return psd, kx, ky

    @staticmethod
    def filter_surface(surface: np.ndarray,
                      filter_type: str = 'gaussian',
                      cutoff_wavelength: float = 1e-6,
                      dx: float = 1.0, dy: float = 1.0) -> np.ndarray:
        """
        Apply filter to surface

        Args:
            surface: Input surface
            filter_type: Type of filter ('gaussian', 'butterworth', 'ideal')
            cutoff_wavelength: Cutoff wavelength
            dx, dy: Grid spacing

        Returns:
            Filtered surface
        """
        nx, ny = surface.shape

        # Frequency grid
        kx = fftfreq(nx, dx) * 2 * np.pi
        ky = fftfreq(ny, dy) * 2 * np.pi
        KX, KY = np.meshgrid(kx, ky, indexing='ij')

        k = np.sqrt(KX**2 + KY**2)
        k0 = 2 * np.pi / cutoff_wavelength

        # Filter function
        if filter_type == 'gaussian':
            H = np.exp(-(k/k0)**2)
        elif filter_type == 'butterworth':
            order = 4
            H = 1 / (1 + (k/k0)**(2*order))
        elif filter_type == 'ideal':
            H = np.zeros_like(k)
            H[k <= k0] = 1.0
        else:
            raise ValueError(f"Unknown filter type: {filter_type}")

        # Apply filter
        fft_surface = fft2(surface)
        fft_filtered = fft_surface * H
        filtered_surface = np.real(ifft2(fft_filtered))

        return filtered_surface


# Predefined surface types
def generate_random_surface(nx: int, ny: int,
                          Lx: float, Ly: float,
                          rms_height: float = 1e-6,
                          correlation_length: float = 1e-6,
                          seed: Optional[int] = None) -> np.ndarray:
    """Generate random surface with Gaussian statistics"""
    generator = SurfaceGenerator((nx, ny), (Lx, Ly), seed)
    spectrum = GaussianSpectrum(correlation_length, rms_height)
    return generator.generate_surface(spectrum)


def generate_fractal_surface(nx: int, ny: int,
                           Lx: float, Ly: float,
                           rms_height: float = 1e-6,
                           hurst_exponent: float = 0.8,
                           rolloff_wavelength: float = 1e-6,
                           seed: Optional[int] = None) -> np.ndarray:
    """Generate fractal surface with power law spectrum"""
    generator = SurfaceGenerator((nx, ny), (Lx, Ly), seed)
    spectrum = IsopowerlawSpectrum(hurst_exponent, rms_height, rolloff_wavelength)
    return generator.generate_surface(spectrum)


def generate_sine_surface(nx: int, ny: int,
                         Lx: float, Ly: float,
                         amplitude: float = 1e-6,
                         wavelength_x: float = 10e-6,
                         wavelength_y: float = 10e-6,
                         phase_x: float = 0.0,
                         phase_y: float = 0.0) -> np.ndarray:
    """Generate sinusoidal surface"""
    x = np.linspace(0, Lx, nx, endpoint=False)
    y = np.linspace(0, Ly, ny, endpoint=False)
    X, Y = np.meshgrid(x, y, indexing='ij')

    surface = amplitude * (np.sin(2*np.pi*X/wavelength_x + phase_x) +
                          np.sin(2*np.pi*Y/wavelength_y + phase_y))

    return surface