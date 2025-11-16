"""
Process monitoring utilities
Checks if processes are running and manages process lifecycle
"""

import psutil
import logging
import time
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)

# Cache for process checks to avoid repeated lookups
_last_process_check: Dict[str, Dict[str, Any]] = {}
_consecutive_failures: Dict[str, int] = {}

def is_process_running(process_name: str, use_cache: bool = True, cache_ttl: float = 10.0) -> bool:
    """
    Check if a process is running
    
    Args:
        process_name: Name of the process to check (e.g., 'TargetApplication.exe')
        use_cache: Whether to use cached results
        cache_ttl: Cache time-to-live in seconds
        
    Returns:
        True if process is running, False otherwise
    """
    try:
        # Check cache first
        if use_cache and process_name in _last_process_check:
            cache_entry = _last_process_check[process_name]
            if time.time() - cache_entry['time'] < cache_ttl:
                return cache_entry['running']
        
        # Perform actual process check
        start_time = time.time()
        found = False
        
        for proc in psutil.process_iter(['name', 'pid']):
            try:
                if proc.info['name'] and process_name.lower() in proc.info['name'].lower():
                    found = True
                    break
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        proc_time = time.time() - start_time
        
        # Update cache
        _last_process_check[process_name] = {
            'running': found,
            'time': time.time()
        }
        
        # Reset failure counter on success
        if found:
            _consecutive_failures[process_name] = 0
        else:
            _consecutive_failures[process_name] = _consecutive_failures.get(process_name, 0) + 1
        
        # Log slow checks
        if proc_time > 0.5:
            logger.debug(f"Process check for '{process_name}' took {proc_time:.2f}s")
        
        return found
        
    except Exception as e:
        failure_count = _consecutive_failures.get(process_name, 0) + 1
        _consecutive_failures[process_name] = failure_count
        
        logger.error(f"Process check failed for '{process_name}': {e} (failure #{failure_count})")
        
        # After multiple failures, assume process stopped
        if failure_count >= 3:
            logger.warning(f"Multiple consecutive failures for '{process_name}', assuming process stopped")
            return False
        
        # Use cached result if available and recent
        if use_cache and process_name in _last_process_check:
            cache_entry = _last_process_check[process_name]
            if time.time() - cache_entry['time'] < cache_ttl:
                logger.warning(f"Using cached result for '{process_name}': {cache_entry['running']}")
                return cache_entry['running']
        
        # Fallback: assume running if we can't verify
        logger.warning(f"Could not verify process '{process_name}', assuming it's running")
        return True

def get_process_info(process_name: str) -> Optional[Dict[str, Any]]:
    """
    Get detailed information about a process
    
    Args:
        process_name: Name of the process
        
    Returns:
        Dictionary with process information or None if not found
    """
    try:
        for proc in psutil.process_iter(['name', 'pid', 'status', 'memory_info', 'cpu_percent']):
            try:
                if proc.info['name'] and process_name.lower() in proc.info['name'].lower():
                    return {
                        'name': proc.info['name'],
                        'pid': proc.info['pid'],
                        'status': proc.info['status'],
                        'memory_mb': proc.info['memory_info'].rss / 1024 / 1024 if proc.info['memory_info'] else 0,
                        'cpu_percent': proc.info['cpu_percent']
                    }
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return None
    except Exception as e:
        logger.error(f"Error getting process info for '{process_name}': {e}")
        return None

def wait_for_process(process_name: str, timeout: float = 60.0, check_interval: float = 1.0) -> bool:
    """
    Wait for a process to start
    
    Args:
        process_name: Name of the process to wait for
        timeout: Maximum time to wait in seconds
        check_interval: Interval between checks in seconds
        
    Returns:
        True if process started, False if timeout
    """
    start_time = time.time()
    logger.info(f"Waiting for process '{process_name}' to start...")
    
    while time.time() - start_time < timeout:
        if is_process_running(process_name, use_cache=False):
            elapsed = time.time() - start_time
            logger.info(f"Process '{process_name}' started after {elapsed:.1f}s")
            return True
        time.sleep(check_interval)
    
    logger.warning(f"Timeout waiting for process '{process_name}' after {timeout}s")
    return False

def wait_for_process_stop(process_name: str, timeout: float = 60.0, check_interval: float = 1.0) -> bool:
    """
    Wait for a process to stop
    
    Args:
        process_name: Name of the process to wait for
        timeout: Maximum time to wait in seconds
        check_interval: Interval between checks in seconds
        
    Returns:
        True if process stopped, False if timeout
    """
    start_time = time.time()
    logger.info(f"Waiting for process '{process_name}' to stop...")
    
    while time.time() - start_time < timeout:
        if not is_process_running(process_name, use_cache=False):
            elapsed = time.time() - start_time
            logger.info(f"Process '{process_name}' stopped after {elapsed:.1f}s")
            return True
        time.sleep(check_interval)
    
    logger.warning(f"Timeout waiting for process '{process_name}' to stop after {timeout}s")
    return False

def get_all_processes_by_name(process_name: str) -> List[Dict[str, Any]]:
    """
    Get all processes matching a name pattern
    
    Args:
        process_name: Name pattern to match
        
    Returns:
        List of process information dictionaries
    """
    processes = []
    try:
        for proc in psutil.process_iter(['name', 'pid', 'status']):
            try:
                if proc.info['name'] and process_name.lower() in proc.info['name'].lower():
                    processes.append({
                        'name': proc.info['name'],
                        'pid': proc.info['pid'],
                        'status': proc.info['status']
                    })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
    except Exception as e:
        logger.error(f"Error getting processes by name '{process_name}': {e}")
    
    return processes

def clear_process_cache(process_name: Optional[str] = None) -> None:
    """
    Clear process check cache
    
    Args:
        process_name: Specific process to clear cache for, or None to clear all
    """
    if process_name:
        _last_process_check.pop(process_name, None)
        _consecutive_failures.pop(process_name, None)
        logger.debug(f"Cleared cache for process '{process_name}'")
    else:
        _last_process_check.clear()
        _consecutive_failures.clear()
        logger.debug("Cleared all process caches")

def kill_process_by_name(process_name: str) -> bool:
    """
    Kill a process by name
    
    Args:
        process_name: Name of the process to kill
        
    Returns:
        True if process killed, False otherwise
    """
    try:
        time.sleep(2)  # Small delay for stability
        killed = False
        for proc in psutil.process_iter(['name', 'pid']):
            try:
                if proc.info['name'] and process_name.lower() in proc.info['name'].lower():
                    proc.kill()
                    logger.info(f"Killed process {process_name} with PID {proc.info['pid']}")
                    killed = True
            except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
                logger.warning(f"Could not kill process {process_name}: {e}")
                continue
        
        return killed
    except Exception as e:
        logger.error(f"Error killing process {process_name}: {e}")
        return False
