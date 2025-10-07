"""
Statistical Analysis for Tamaas GUI
Provides comprehensive statistical analysis of contact mechanics results
"""

import numpy as np
import scipy.stats
import scipy.ndimage
from typing import Dict, List, Tuple


class StatisticalAnalyzer:
    """Statistical analyzer for contact mechanics results"""

    def __init__(self):
        self.analysis_results = {}

    def analyze_pressure_distribution(self, pressure: np.ndarray, contact_mask: np.ndarray = None) -> Dict:
        """
        Analyze pressure distribution statistics

        Args:
            pressure: Pressure distribution array
            contact_mask: Binary mask of contact regions

        Returns:
            Dictionary of statistical analysis results
        """
        if pressure is None:
            raise ValueError("Pressure distribution cannot be None")

        # Flatten pressure array for statistical analysis
        pressure_flat = pressure.flatten()

        # Basic statistics
        stats = {
            'mean': float(np.mean(pressure_flat)),
            'median': float(np.median(pressure_flat)),
            'std_dev': float(np.std(pressure_flat)),
            'variance': float(np.var(pressure_flat)),
            'min': float(np.min(pressure_flat)),
            'max': float(np.max(pressure_flat)),
            'range': float(np.max(pressure_flat) - np.min(pressure_flat)),
            'skewness': float(scipy.stats.skew(pressure_flat)),
            'kurtosis': float(scipy.stats.kurtosis(pressure_flat)),
            'coefficient_of_variation': float(np.std(pressure_flat) / np.mean(pressure_flat))
        }

        # Percentiles
        percentiles = [1, 5, 10, 25, 50, 75, 90, 95, 99]
        percentile_values = np.percentile(pressure_flat, percentiles)
        stats['percentiles'] = {f"p{p}": float(v) for p, v in zip(percentiles, percentile_values)}

        # Contact-specific statistics
        if contact_mask is not None:
            contact_pressure = pressure[contact_mask]
            if len(contact_pressure) > 0:
                stats['contact_mean'] = float(np.mean(contact_pressure))
                stats['contact_std'] = float(np.std(contact_pressure))
                stats['contact_max'] = float(np.max(contact_pressure))
                stats['contact_min'] = float(np.min(contact_pressure))
                stats['contact_area_ratio'] = float(np.sum(contact_mask) / contact_mask.size)

        # Histogram analysis
        hist, bin_edges = np.histogram(pressure_flat, bins=50)
        stats['histogram'] = {
            'counts': hist.tolist(),
            'bin_edges': bin_edges.tolist(),
            'bin_centers': ((bin_edges[:-1] + bin_edges[1:]) / 2).tolist()
        }

        # Distribution fitting
        stats['distribution_fit'] = self._fit_distributions(pressure_flat)

        return stats

    def _fit_distributions(self, data: np.ndarray) -> Dict:
        """
        Fit common distributions to data

        Args:
            data: Input data array

        Returns:
            Dictionary of distribution fits
        """
        fits = {}

        # Remove zeros and negative values for log-normal fit
        positive_data = data[data > 0]

        if len(positive_data) > 0:
            try:
                # Log-normal distribution
                shape, loc, scale = scipy.stats.lognorm.fit(positive_data, floc=0)
                fits['lognormal'] = {
                    'shape': float(shape),
                    'scale': float(scale),
                    'mean': float(scipy.stats.lognorm.mean(shape, loc, scale)),
                    'std': float(scipy.stats.lognorm.std(shape, loc, scale))
                }
            except:
                fits['lognormal'] = {'error': '拟合失败'}

        try:
            # Normal distribution
            loc, scale = scipy.stats.norm.fit(data)
            fits['normal'] = {
                'mean': float(loc),
                'std': float(scale)
            }
        except:
            fits['normal'] = {'error': '拟合失败'}

        return fits

    def analyze_contact_spots(self, pressure: np.ndarray, contact_threshold: float = 0.0) -> Dict:
        """
        Analyze contact spots in pressure distribution

        Args:
            pressure: Pressure distribution array
            contact_threshold: Threshold for contact detection

        Returns:
            Dictionary of contact spot analysis
        """
        if pressure is None:
            raise ValueError("Pressure distribution cannot be None")

        # Create contact mask
        contact_mask = pressure > contact_threshold

        # Label connected contact regions
        labeled_array, num_features = scipy.ndimage.label(contact_mask)

        contact_spots = []
        total_contact_area = 0

        for i in range(1, num_features + 1):
            spot_mask = labeled_array == i
            spot_area = np.sum(spot_mask)
            spot_pressure = pressure[spot_mask]

            # Calculate spot properties
            spot_stats = {
                'id': i,
                'area': int(spot_area),
                'area_fraction': float(spot_area / contact_mask.size),
                'mean_pressure': float(np.mean(spot_pressure)) if spot_area > 0 else 0.0,
                'max_pressure': float(np.max(spot_pressure)) if spot_area > 0 else 0.0,
                'min_pressure': float(np.min(spot_pressure)) if spot_area > 0 else 0.0,
                'centroid': self._calculate_centroid(spot_mask)
            }

            contact_spots.append(spot_stats)
            total_contact_area += spot_area

        # Overall contact statistics
        contact_stats = {
            'total_spots': num_features,
            'total_contact_area': int(total_contact_area),
            'total_contact_area_fraction': float(total_contact_area / contact_mask.size),
            'spots': contact_spots
        }

        # Size distribution analysis
        if contact_spots:
            areas = [spot['area'] for spot in contact_spots]
            contact_stats['size_distribution'] = {
                'mean_area': float(np.mean(areas)),
                'std_area': float(np.std(areas)),
                'max_area': float(np.max(areas)),
                'min_area': float(np.min(areas)),
                'area_histogram': self._create_size_histogram(areas)
            }

        return contact_stats

    def _calculate_centroid(self, mask: np.ndarray) -> Tuple[float, float]:
        """
        Calculate centroid of a binary mask

        Args:
            mask: Binary mask array

        Returns:
            Tuple of (x, y) centroid coordinates
        """
        indices = np.where(mask)
        if len(indices[0]) == 0:
            return (0.0, 0.0)

        centroid_x = float(np.mean(indices[1]))
        centroid_y = float(np.mean(indices[0]))

        return (centroid_x, centroid_y)

    def _create_size_histogram(self, areas: List[float], bins: int = 10) -> Dict:
        """
        Create histogram of contact spot sizes

        Args:
            areas: List of contact spot areas
            bins: Number of histogram bins

        Returns:
            Dictionary with histogram data
        """
        if not areas:
            return {'counts': [], 'bin_edges': [], 'bin_centers': []}

        counts, bin_edges = np.histogram(areas, bins=bins)
        bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2

        return {
            'counts': counts.tolist(),
            'bin_edges': bin_edges.tolist(),
            'bin_centers': bin_centers.tolist()
        }

    def analyze_spatial_correlation(self, pressure: np.ndarray) -> Dict:
        """
        Analyze spatial correlation of pressure distribution

        Args:
            pressure: Pressure distribution array

        Returns:
            Dictionary of spatial correlation analysis
        """
        if pressure is None:
            raise ValueError("Pressure distribution cannot be None")

        correlation = {}

        # 2D autocorrelation
        autocorr = self._calculate_autocorrelation(pressure)
        correlation['autocorrelation'] = {
            'matrix': autocorr.tolist(),
            'max_correlation': float(np.max(autocorr)),
            'min_correlation': float(np.min(autocorr))
        }

        # Power spectral density
        psd = self._calculate_power_spectral_density(pressure)
        correlation['power_spectral_density'] = {
            'values': psd.tolist(),
            'dominant_frequency': float(np.argmax(psd))
        }

        return correlation

    def _calculate_autocorrelation(self, data: np.ndarray) -> np.ndarray:
        """
        Calculate 2D autocorrelation of data

        Args:
            data: 2D data array

        Returns:
            2D autocorrelation array
        """
        # Normalize data
        data_normalized = data - np.mean(data)

        # Calculate autocorrelation using FFT
        fft_data = np.fft.fft2(data_normalized)
        autocorr = np.fft.ifft2(fft_data * np.conjugate(fft_data)).real
        autocorr = np.fft.fftshift(autocorr)

        # Normalize
        autocorr /= np.max(autocorr)

        return autocorr

    def _calculate_power_spectral_density(self, data: np.ndarray) -> np.ndarray:
        """
        Calculate power spectral density of data

        Args:
            data: 2D data array

        Returns:
            1D power spectral density array
        """
        # Calculate 2D FFT
        fft_data = np.fft.fft2(data)
        psd_2d = np.abs(fft_data)**2

        # Radial average to get 1D PSD
        center = np.array(psd_2d.shape) // 2
        y, x = np.indices(psd_2d.shape)
        r = np.sqrt((x - center[1])**2 + (y - center[0])**2)
        r = r.astype(int)

        # Calculate radial average
        tbin = np.bincount(r.ravel(), psd_2d.ravel())
        nr = np.bincount(r.ravel())
        radial_psd = tbin / nr

        return radial_psd[:len(radial_psd)//2]  # Return first half (symmetric)

    def comprehensive_analysis(self, pressure: np.ndarray, contact_threshold: float = 0.0) -> Dict:
        """
        Perform comprehensive statistical analysis

        Args:
            pressure: Pressure distribution array
            contact_threshold: Threshold for contact detection

        Returns:
            Dictionary with all statistical analysis results
        """
        if pressure is None:
            raise ValueError("Pressure distribution cannot be None")

        contact_mask = pressure > contact_threshold

        analysis_results = {
            'pressure_statistics': self.analyze_pressure_distribution(pressure, contact_mask),
            'contact_spot_analysis': self.analyze_contact_spots(pressure, contact_threshold),
            'spatial_correlation': self.analyze_spatial_correlation(pressure)
        }

        # Add summary statistics
        summary = {
            'total_data_points': int(pressure.size),
            'contact_data_points': int(np.sum(contact_mask)),
            'non_contact_data_points': int(pressure.size - np.sum(contact_mask)),
            'analysis_timestamp': np.datetime64('now').astype(str)
        }
        analysis_results['summary'] = summary

        return analysis_results