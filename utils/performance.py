"""
Performance Optimization Tools for Tamaas GUI
Provides performance monitoring, optimization, and large data handling
"""

import time
import psutil
import numpy as np
from typing import Dict, List, Optional, Callable
from PyQt5.QtCore import QThread, pyqtSignal, QObject
import threading
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor


class PerformanceMonitor(QObject):
    """Real-time performance monitoring"""

    performance_updated = pyqtSignal(dict)

    def __init__(self):
        super().__init__()
        self.monitoring = False
        self.monitor_thread = None
        self.metrics_history = {
            'cpu_percent': [],
            'memory_percent': [],
            'memory_used': [],
            'disk_io': [],
            'timestamp': []
        }

    def start_monitoring(self, interval: float = 1.0):
        """Start performance monitoring"""
        if self.monitoring:
            return

        self.monitoring = True
        self.monitor_thread = threading.Thread(
            target=self._monitoring_loop,
            args=(interval,),
            daemon=True
        )
        self.monitor_thread.start()

    def stop_monitoring(self):
        """Stop performance monitoring"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=2.0)

    def _monitoring_loop(self, interval: float):
        """Performance monitoring loop"""
        while self.monitoring:
            try:
                metrics = self._collect_metrics()
                self.performance_updated.emit(metrics)

                # Store in history
                for key, value in metrics.items():
                    if key in self.metrics_history:
                        self.metrics_history[key].append(value)
                        # Keep only last 1000 samples
                        if len(self.metrics_history[key]) > 1000:
                            self.metrics_history[key].pop(0)

                time.sleep(interval)
            except Exception as e:
                print(f"Performance monitoring error: {e}")
                time.sleep(interval)

    def _collect_metrics(self) -> Dict:
        """Collect current performance metrics"""
        # CPU usage
        cpu_percent = psutil.cpu_percent(interval=None)

        # Memory usage
        memory = psutil.virtual_memory()
        memory_percent = memory.percent
        memory_used = memory.used / (1024**3)  # GB

        # Disk I/O
        disk_io = psutil.disk_io_counters()
        disk_read = disk_io.read_bytes if disk_io else 0
        disk_write = disk_io.write_bytes if disk_io else 0

        return {
            'timestamp': time.time(),
            'cpu_percent': cpu_percent,
            'memory_percent': memory_percent,
            'memory_used_gb': memory_used,
            'disk_read_bytes': disk_read,
            'disk_write_bytes': disk_write,
            'process_memory_mb': self._get_process_memory()
        }

    def _get_process_memory(self) -> float:
        """Get current process memory usage in MB"""
        process = psutil.Process()
        memory_info = process.memory_info()
        return memory_info.rss / (1024**2)  # MB

    def get_performance_summary(self) -> Dict:
        """Get performance summary statistics"""
        if not self.metrics_history['cpu_percent']:
            return {}

        summary = {}
        for metric, values in self.metrics_history.items():
            if values:
                summary[f'{metric}_mean'] = np.mean(values)
                summary[f'{metric}_max'] = np.max(values)
                summary[f'{metric}_min'] = np.min(values)

        return summary

    def check_memory_threshold(self, threshold_percent: float = 90.0) -> bool:
        """Check if memory usage exceeds threshold"""
        memory = psutil.virtual_memory()
        return memory.percent >= threshold_percent


class DataChunker:
    """Handles large data by chunking and streaming"""

    def __init__(self, chunk_size: int = 1024):
        self.chunk_size = chunk_size

    def process_large_array(self, data: np.ndarray,
                          process_func: Callable,
                          **kwargs) -> np.ndarray:
        """
        Process large array in chunks

        Args:
            data: Input data array
            process_func: Function to process each chunk
            **kwargs: Additional arguments for process_func

        Returns:
            Processed data array
        """
        if data.size <= self.chunk_size**2:
            # Small enough to process at once
            return process_func(data, **kwargs)

        # Process in chunks
        result = np.zeros_like(data)

        for i in range(0, data.shape[0], self.chunk_size):
            for j in range(0, data.shape[1], self.chunk_size):
                chunk = data[i:i+self.chunk_size, j:j+self.chunk_size]
                processed_chunk = process_func(chunk, **kwargs)
                result[i:i+self.chunk_size, j:j+self.chunk_size] = processed_chunk

        return result

    def stream_large_file(self, filepath: str,
                         process_func: Callable,
                         **kwargs):
        """
        Stream and process large file

        Args:
            filepath: Path to input file
            process_func: Function to process each chunk
            **kwargs: Additional arguments for process_func

        Yields:
            Processed chunks
        """
        # This would be implemented for specific file formats
        # For now, it's a placeholder
        pass


class ParallelProcessor:
    """Handles parallel computation"""

    def __init__(self, max_workers: Optional[int] = None):
        self.max_workers = max_workers or min(32, (psutil.cpu_count() or 1) + 4)

    def parallel_map(self, func: Callable,
                    data_list: List,
                    use_processes: bool = False,
                    **kwargs) -> List:
        """
        Execute function in parallel on list of data

        Args:
            func: Function to execute
            data_list: List of data items
            use_processes: Use processes instead of threads
            **kwargs: Additional arguments for func

        Returns:
            List of results
        """
        if len(data_list) <= 1:
            # No need for parallel processing
            return [func(data, **kwargs) for data in data_list]

        executor_class = ProcessPoolExecutor if use_processes else ThreadPoolExecutor

        with executor_class(max_workers=self.max_workers) as executor:
            futures = [
                executor.submit(func, data, **kwargs)
                for data in data_list
            ]

            results = [future.result() for future in futures]

        return results

    def parallel_chunk_processing(self, data: np.ndarray,
                                process_func: Callable,
                                chunk_size: int = 1024,
                                **kwargs) -> np.ndarray:
        """
        Process large array in parallel chunks

        Args:
            data: Input data array
            process_func: Function to process each chunk
            chunk_size: Size of each chunk
            **kwargs: Additional arguments for process_func

        Returns:
            Processed data array
        """
        # Split data into chunks
        chunks = []
        chunk_coords = []

        for i in range(0, data.shape[0], chunk_size):
            for j in range(0, data.shape[1], chunk_size):
                chunk = data[i:i+chunk_size, j:j+chunk_size]
                chunks.append(chunk)
                chunk_coords.append((i, j))

        # Process chunks in parallel
        processed_chunks = self.parallel_map(process_func, chunks, **kwargs)

        # Reconstruct result
        result = np.zeros_like(data)
        for (i, j), processed_chunk in zip(chunk_coords, processed_chunks):
            result[i:i+chunk_size, j:j+chunk_size] = processed_chunk

        return result


class MemoryManager:
    """Manages memory usage and optimization"""

    def __init__(self, memory_limit_gb: float = 8.0):
        self.memory_limit_bytes = memory_limit_gb * 1024**3
        self.large_arrays = {}

    def can_load_array(self, shape: tuple, dtype: np.dtype = np.float64) -> bool:
        """
        Check if array can be loaded without exceeding memory limit

        Args:
            shape: Array shape
            dtype: Array data type

        Returns:
            True if array can be loaded
        """
        array_size = np.prod(shape) * np.dtype(dtype).itemsize
        available_memory = psutil.virtual_memory().available

        return array_size < available_memory * 0.8  # 80% safety margin

    def register_large_array(self, key: str, array: np.ndarray):
        """
        Register large array for memory management

        Args:
            key: Array identifier
            array: Array to register
        """
        self.large_arrays[key] = {
            'array': array,
            'size_bytes': array.nbytes,
            'last_accessed': time.time()
        }

    def cleanup_unused_arrays(self, max_age_seconds: float = 3600):
        """
        Clean up arrays that haven't been used recently

        Args:
            max_age_seconds: Maximum age in seconds before cleanup
        """
        current_time = time.time()
        keys_to_remove = []

        for key, info in self.large_arrays.items():
            if current_time - info['last_accessed'] > max_age_seconds:
                keys_to_remove.append(key)

        for key in keys_to_remove:
            del self.large_arrays[key]

    def get_memory_usage_report(self) -> Dict:
        """Get memory usage report"""
        total_managed = sum(info['size_bytes'] for info in self.large_arrays.values())

        return {
            'total_managed_memory_gb': total_managed / 1024**3,
            'num_managed_arrays': len(self.large_arrays),
            'system_memory_percent': psutil.virtual_memory().percent,
            'system_available_gb': psutil.virtual_memory().available / 1024**3
        }

    def optimize_array_memory(self, array: np.ndarray) -> np.ndarray:
        """
        Optimize array memory usage

        Args:
            array: Input array

        Returns:
            Memory-optimized array
        """
        # Convert to appropriate data type
        if array.dtype == np.float64:
            # Check if float32 is sufficient
            if np.all(np.isfinite(array)) and np.max(np.abs(array)) < 1e38:
                return array.astype(np.float32)

        return array


class CacheManager:
    """Manages result caching for performance"""

    def __init__(self, max_cache_size_mb: float = 1000):
        self.max_cache_size_bytes = max_cache_size_mb * 1024**2
        self.cache = {}
        self.access_times = {}

    def get(self, key: str) -> Optional[object]:
        """
        Get item from cache

        Args:
            key: Cache key

        Returns:
            Cached item or None
        """
        if key in self.cache:
            self.access_times[key] = time.time()
            return self.cache[key]
        return None

    def set(self, key: str, value: object):
        """
        Set item in cache

        Args:
            key: Cache key
            value: Value to cache
        """
        # Estimate size (this is simplified)
        estimated_size = self._estimate_size(value)

        # Check if we need to evict items
        while self._get_total_size() + estimated_size > self.max_cache_size_bytes:
            self._evict_oldest()

        self.cache[key] = value
        self.access_times[key] = time.time()

    def _estimate_size(self, value: object) -> int:
        """Estimate memory size of object"""
        if isinstance(value, np.ndarray):
            return value.nbytes
        elif isinstance(value, (list, tuple)):
            return sum(self._estimate_size(item) for item in value)
        elif isinstance(value, dict):
            return sum(self._estimate_size(v) for v in value.values())
        else:
            return 100  # Default estimate for small objects

    def _get_total_size(self) -> int:
        """Get total cache size in bytes"""
        return sum(self._estimate_size(value) for value in self.cache.values())

    def _evict_oldest(self):
        """Evict oldest cache item"""
        if not self.access_times:
            return

        oldest_key = min(self.access_times.keys(), key=lambda k: self.access_times[k])
        del self.cache[oldest_key]
        del self.access_times[oldest_key]

    def clear(self):
        """Clear all cache"""
        self.cache.clear()
        self.access_times.clear()

    def get_cache_stats(self) -> Dict:
        """Get cache statistics"""
        return {
            'num_items': len(self.cache),
            'total_size_mb': self._get_total_size() / 1024**2,
            'max_size_mb': self.max_cache_size_bytes / 1024**2,
            'hit_ratio': 0.0  # Would track hits/misses in real implementation
        }