"""
Memory management utilities
Handles memory cleanup and garbage collection
"""

import gc
import logging
import psutil
import os
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

def cleanup_memory(force: bool = False) -> None:
    """
    Perform garbage collection to free memory
    
    Args:
        force: If True, force full garbage collection
    """
    try:
        if force:
            # Force full collection of all generations
            collected = gc.collect()
            logger.debug(f"Forced garbage collection: {collected} objects collected")
        else:
            # Standard collection
            collected = gc.collect()
            if collected > 0:
                logger.debug(f"Garbage collection: {collected} objects collected")
    except Exception as e:
        logger.warning(f"Error during garbage collection: {e}")

def get_memory_usage() -> Dict[str, float]:
    """
    Get current memory usage statistics
    
    Returns:
        Dictionary with memory statistics in MB
    """
    try:
        process = psutil.Process(os.getpid())
        memory_info = process.memory_info()
        
        return {
            'rss': memory_info.rss / 1024 / 1024,  # Resident Set Size in MB
            'vms': memory_info.vms / 1024 / 1024,  # Virtual Memory Size in MB
            'percent': process.memory_percent()  # Percentage of system memory
        }
    except Exception as e:
        logger.error(f"Error getting memory usage: {e}")
        return {'rss': 0.0, 'vms': 0.0, 'percent': 0.0}

def log_memory_usage(threshold_mb: Optional[float] = None) -> None:
    """
    Log current memory usage
    
    Args:
        threshold_mb: Optional threshold in MB. If exceeded, log warning
    """
    try:
        memory_stats = get_memory_usage()
        rss_mb = memory_stats['rss']
        
        logger.info(f"Memory usage: {rss_mb:.1f}MB RSS, {memory_stats['percent']:.1f}% of system")
        
        if threshold_mb and rss_mb > threshold_mb:
            logger.warning(f"High memory usage detected: {rss_mb:.1f}MB (threshold: {threshold_mb}MB)")
            cleanup_memory(force=True)
    except Exception as e:
        logger.error(f"Error logging memory usage: {e}")

def optimize_memory(threshold_mb: float = 800.0) -> bool:
    """
    Optimize memory if usage exceeds threshold
    
    Args:
        threshold_mb: Memory threshold in MB
        
    Returns:
        True if memory was optimized, False otherwise
    """
    try:
        memory_stats = get_memory_usage()
        rss_mb = memory_stats['rss']
        
        if rss_mb > threshold_mb:
            logger.info(f"Memory usage ({rss_mb:.1f}MB) exceeds threshold ({threshold_mb}MB). Optimizing...")
            cleanup_memory(force=True)
            
            # Check again after cleanup
            new_stats = get_memory_usage()
            new_rss_mb = new_stats['rss']
            logger.info(f"Memory after cleanup: {new_rss_mb:.1f}MB (freed {rss_mb - new_rss_mb:.1f}MB)")
            return True
        
        return False
    except Exception as e:
        logger.error(f"Error optimizing memory: {e}")
        return False

def clear_caches() -> None:
    """
    Clear various caches to free memory
    Note: This is a placeholder for cache clearing logic
    """
    try:
        # Force garbage collection
        cleanup_memory(force=True)
        logger.debug("Caches cleared")
    except Exception as e:
        logger.warning(f"Error clearing caches: {e}")

class MemoryMonitor:
    """Context manager for monitoring memory usage"""
    
    def __init__(self, threshold_mb: Optional[float] = None, auto_cleanup: bool = False):
        """
        Initialize memory monitor
        
        Args:
            threshold_mb: Optional threshold in MB for warnings
            auto_cleanup: If True, automatically cleanup when threshold exceeded
        """
        self.threshold_mb = threshold_mb
        self.auto_cleanup = auto_cleanup
        self.initial_memory: Optional[float] = None
    
    def __enter__(self):
        self.initial_memory = get_memory_usage()['rss']
        logger.debug(f"Memory monitor started: {self.initial_memory:.1f}MB")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        final_memory = get_memory_usage()['rss']
        delta = final_memory - (self.initial_memory or 0)
        
        logger.debug(
            f"Memory monitor ended: {final_memory:.1f}MB "
            f"(delta: {delta:+.1f}MB)"
        )
        
        if self.threshold_mb and final_memory > self.threshold_mb:
            if self.auto_cleanup:
                optimize_memory(self.threshold_mb)
            else:
                log_memory_usage(self.threshold_mb)
        
        return False
