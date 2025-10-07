"""
Tamaas Utils Module - Simulation Implementation
Provides utility functions and tools
"""

import numpy as np
import matplotlib.pyplot as plt
from typing import Dict, Any, Optional, Tuple, List
import h5py
import json


def export_surface(surface: np.ndarray,
                  filename: str,
                  format: str = 'txt',
                  metadata: Optional[Dict[str, Any]] = None) -> None:
    """
    Export surface data to file

    Args:
        surface: Surface profile
        filename: Output filename
        format: File format ('txt', 'csv', 'npy', 'h5', 'json')
        metadata: Additional metadata to save
    """
    if format == 'txt':
        np.savetxt(filename, surface)
    elif format == 'csv':
        np.savetxt(filename, surface, delimiter=',')
    elif format == 'npy':
        np.save(filename, surface)
    elif format == 'h5':
        with h5py.File(filename, 'w') as f:
            f.create_dataset('surface', data=surface)
            if metadata:
                for key, value in metadata.items():
                    f.attrs[key] = str(value)
    elif format == 'json':
        data = {
            'surface': surface.tolist(),
            'shape': surface.shape,
            'metadata': metadata or {}
        }
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
    else:
        raise ValueError(f"Unsupported format: {format}")


def import_surface(filename: str,
                  format: Optional[str] = None) -> Tuple[np.ndarray, Dict[str, Any]]:
    """
    Import surface data from file

    Args:
        filename: Input filename
        format: File format (auto-detected if None)

    Returns:
        Tuple of (surface_data, metadata)
    """
    if format is None:
        # Auto-detect from extension
        ext = filename.split('.')[-1].lower()
        format_map = {
            'txt': 'txt',
            'csv': 'csv',
            'npy': 'npy',
            'h5': 'h5',
            'hdf5': 'h5',
            'json': 'json'
        }
        format = format_map.get(ext, 'txt')

    metadata = {}

    if format == 'txt':
        surface = np.loadtxt(filename)
        metadata['source'] = filename
    elif format == 'csv':
        surface = np.loadtxt(filename, delimiter=',')
        metadata['source'] = filename
    elif format == 'npy':
        surface = np.load(filename)
        metadata['source'] = filename
    elif format == 'h5':
        with h5py.File(filename, 'r') as f:
            surface = f['surface'][:]
            metadata = dict(f.attrs)
    elif format == 'json':
        with open(filename, 'r') as f:
            data = json.load(f)
        surface = np.array(data['surface'])
        metadata = data.get('metadata', {})
    else:
        raise ValueError(f"Unsupported format: {format}")

    return surface, metadata


def plot_surface(surface: np.ndarray,
                 dx: float = 1.0, dy: float = 1.0,
                 title: str = "Surface Profile",
                 colormap: str = 'viridis',
                 save_path: Optional[str] = None) -> None:
    """
    Plot surface profile

    Args:
        surface: Surface data
        dx, dy: Grid spacing
        title: Plot title
        colormap: Matplotlib colormap
        save_path: Path to save figure
    """
    nx, ny = surface.shape
    x = np.arange(nx) * dx
    y = np.arange(ny) * dy

    fig, ax = plt.subplots(figsize=(10, 8))

    im = ax.imshow(surface.T, extent=[0, x[-1], 0, y[-1]],
                   origin='lower', cmap=colormap)
    ax.set_xlabel('X (m)')
    ax.set_ylabel('Y (m)')
    ax.set_title(title)

    plt.colorbar(im, ax=ax, label='Height (m)')

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    else:
        plt.show()


def plot_pressure(pressure: np.ndarray,
                  surface: Optional[np.ndarray] = None,
                  dx: float = 1.0, dy: float = 1.0,
                  title: str = "Pressure Distribution",
                  save_path: Optional[str] = None) -> None:
    """
    Plot pressure distribution

    Args:
        pressure: Pressure data
        surface: Optional surface data for overlay
        dx, dy: Grid spacing
        title: Plot title
        save_path: Path to save figure
    """
    nx, ny = pressure.shape
    x = np.arange(nx) * dx
    y = np.arange(ny) * dy

    fig, ax = plt.subplots(figsize=(10, 8))

    # Plot pressure
    im = ax.imshow(pressure.T, extent=[0, x[-1], 0, y[-1]],
                   origin='lower', cmap='hot')

    # Overlay surface contours if provided
    if surface is not None:
        contours = ax.contour(x, y, surface.T, levels=10, colors='black', alpha=0.3, linewidths=0.5)
        ax.clabel(contours, inline=True, fontsize=8)

    ax.set_xlabel('X (m)')
    ax.set_ylabel('Y (m)')
    ax.set_title(title)

    plt.colorbar(im, ax=ax, label='Pressure (Pa)')

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    else:
        plt.show()


def compute_line_profile(surface: np.ndarray,
                        direction: str = 'x',
                        position: float = 0.5) -> Tuple[np.ndarray, np.ndarray]:
    """
    Extract line profile from surface

    Args:
        surface: Surface data
        direction: Profile direction ('x' or 'y')
        position: Relative position (0-1)

    Returns:
        Tuple of (coordinates, heights)
    """
    nx, ny = surface.shape

    if direction == 'x':
        idx = int(position * ny)
        profile = surface[:, idx]
        coords = np.arange(nx)
    elif direction == 'y':
        idx = int(position * nx)
        profile = surface[idx, :]
        coords = np.arange(ny)
    else:
        raise ValueError("Direction must be 'x' or 'y'")

    return coords, profile


def compare_surfaces(surface1: np.ndarray,
                    surface2: np.ndarray,
                    dx: float = 1.0, dy: float = 1.0,
                    labels: Optional[List[str]] = None) -> Dict[str, float]:
    """
    Compare two surfaces and compute statistics

    Args:
        surface1, surface2: Surfaces to compare
        dx, dy: Grid spacing
        labels: Optional labels for the surfaces

    Returns:
        Dictionary of comparison statistics
    """
    if surface1.shape != surface2.shape:
        raise ValueError("Surfaces must have the same shape")

    # Compute difference
    diff = surface1 - surface2

    # Statistics
    stats = {
        'rms_difference': np.sqrt(np.mean(diff**2)),
        'mean_difference': np.mean(diff),
        'max_difference': np.max(np.abs(diff)),
        'correlation': np.corrcoef(surface1.flatten(), surface2.flatten())[0, 1],
    }

    return stats


def filter_surface_data(surface: np.ndarray,
                       filter_type: str = 'median',
                       kernel_size: int = 3) -> np.ndarray:
    """
    Apply filter to surface data

    Args:
        surface: Input surface
        filter_type: Type of filter ('median', 'gaussian', 'uniform')
        kernel_size: Size of filter kernel

    Returns:
        Filtered surface
    """
    from scipy import ndimage

    if filter_type == 'median':
        return ndimage.median_filter(surface, size=kernel_size)
    elif filter_type == 'gaussian':
        return ndimage.gaussian_filter(surface, sigma=kernel_size/3)
    elif filter_type == 'uniform':
        return ndimage.uniform_filter(surface, size=kernel_size)
    else:
        raise ValueError(f"Unknown filter type: {filter_type}")


def interpolate_surface(surface: np.ndarray,
                       new_shape: Tuple[int, int],
                       method: str = 'linear') -> np.ndarray:
    """
    Interpolate surface to new grid

    Args:
        surface: Input surface
        new_shape: New grid shape
        method: Interpolation method

    Returns:
        Interpolated surface
    """
    from scipy import interpolate

    old_shape = surface.shape
    x_old = np.arange(old_shape[0])
    y_old = np.arange(old_shape[1])

    x_new = np.linspace(0, old_shape[0]-1, new_shape[0])
    y_new = np.linspace(0, old_shape[1]-1, new_shape[1])

    f = interpolate.interp2d(x_old, y_old, surface, kind=method)
    return f(x_new, y_new)


def compute_statistics(data: np.ndarray, name: str = "data") -> Dict[str, float]:
    """
    Compute comprehensive statistics for data array

    Args:
        data: Input data
        name: Name for the data

    Returns:
        Dictionary of statistics
    """
    stats = {
        f'{name}_mean': np.mean(data),
        f'{name}_std': np.std(data),
        f'{name}_min': np.min(data),
        f'{name}_max': np.max(data),
        f'{name}_median': np.median(data),
        f'{name}_rms': np.sqrt(np.mean(data**2)),
    }

    # Compute percentiles
    percentiles = [5, 25, 75, 95]
    for p in percentiles:
        stats[f'{name}_p{p}'] = np.percentile(data, p)

    # Compute moments
    centered = data - stats[f'{name}_mean']
    stats[f'{name}_skewness'] = np.mean(centered**3) / stats[f'{name}_std']**3
    stats[f'{name}_kurtosis'] = np.mean(centered**4) / stats[f'{name}_std']**4

    return stats


class Timer:
    """Simple timing context manager"""

    def __init__(self, name: str = "Operation"):
        self.name = name
        self.start_time = None
        self.end_time = None

    def __enter__(self):
        import time
        self.start_time = time.time()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        import time
        self.end_time = time.time()
        elapsed = self.end_time - self.start_time
        print(f"{self.name} completed in {elapsed:.3f} seconds")

    @property
    def elapsed_time(self) -> Optional[float]:
        """Get elapsed time"""
        if self.start_time is None:
            return None
        end = self.end_time if self.end_time is not None else self._current_time()
        return end - self.start_time

    def _current_time(self) -> float:
        """Get current time"""
        import time
        return time.time()


def create_report(results: Dict[str, Any],
                 filename: str,
                 format: str = 'html') -> None:
    """
    Create analysis report

    Args:
        results: Analysis results
        filename: Output filename
        format: Report format ('html', 'txt', 'json')
    """
    if format == 'html':
        html_content = _generate_html_report(results)
        with open(filename, 'w') as f:
            f.write(html_content)
    elif format == 'txt':
        txt_content = _generate_text_report(results)
        with open(filename, 'w') as f:
            f.write(txt_content)
    elif format == 'json':
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2, default=str)
    else:
        raise ValueError(f"Unsupported format: {format}")


def _generate_html_report(results: Dict[str, Any]) -> str:
    """Generate HTML report"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Tamaas Analysis Report</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            .header { background-color: #f0f0f0; padding: 20px; }
            .section { margin: 20px 0; }
            table { border-collapse: collapse; width: 100%; }
            th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
            th { background-color: #f2f2f2; }
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Tamaas Analysis Report</h1>
            <p>Generated on: {timestamp}</p>
        </div>
    """.format(timestamp=results.get('timestamp', 'Unknown'))

    # Add sections
    for section_name, section_data in results.items():
        if section_name == 'timestamp':
            continue

        html += f'<div class="section"><h2>{section_name}</h2>'

        if isinstance(section_data, dict):
            html += '<table>'
            for key, value in section_data.items():
                html += f'<tr><td>{key}</td><td>{value}</td></tr>'
            html += '</table>'
        else:
            html += f'<p>{section_data}</p>'

        html += '</div>'

    html += '</body></html>'
    return html


def _generate_text_report(results: Dict[str, Any]) -> str:
    """Generate text report"""
    text = "Tamaas Analysis Report\n"
    text += "=" * 50 + "\n"
    text += f"Generated on: {results.get('timestamp', 'Unknown')}\n\n"

    for section_name, section_data in results.items():
        if section_name == 'timestamp':
            continue

        text += f"{section_name}\n"
        text += "-" * len(section_name) + "\n"

        if isinstance(section_data, dict):
            for key, value in section_data.items():
                text += f"  {key}: {value}\n"
        else:
            text += f"  {section_data}\n"

        text += "\n"

    return text