"""
Utility modules
Helper functions and utilities
"""

from .logging_config import setup_logging, get_logger
from .error_handler import (
    retry_on_exception,
    safe_execute,
    handle_database_error,
    handle_vision_error,
    ErrorRecovery
)
from .memory_manager import (
    cleanup_memory,
    get_memory_usage,
    log_memory_usage,
    optimize_memory,
    clear_caches,
    MemoryMonitor
)
from .process_monitor import (
    is_process_running,
    get_process_info,
    wait_for_process,
    wait_for_process_stop,
    get_all_processes_by_name,
    clear_process_cache,
    kill_process_by_name
)
from .validators import (
    validate_progress,
    validate_task_id,
    validate_credentials,
    validate_node_name,
    validate_range,
    validate_not_none,
    validate_not_empty,
    validate_with_custom
)
from .pixel_finder import (
    get_pixel_color,
    get_pixel_color_bgr,
    find_pixel_by_color,
    find_first_pixel_by_color,
    find_pixel_region_by_color,
    get_average_color,
    find_pixel_by_color_range,
    compare_pixel_colors,
    find_pixel_at_relative_position,
    get_pixel_color_hex,
    find_pixel_by_hex_color,
    get_color_difference,
    find_pixels_by_similarity,
    pixel_color_inspector,
    record_pixel_colors,
    compare_pixel_colors_at_positions
)

__all__ = [
    # Logging
    'setup_logging',
    'get_logger',
    # Error handling
    'retry_on_exception',
    'safe_execute',
    'handle_database_error',
    'handle_vision_error',
    'ErrorRecovery',
    # Memory management
    'cleanup_memory',
    'get_memory_usage',
    'log_memory_usage',
    'optimize_memory',
    'clear_caches',
    'MemoryMonitor',
    # Process monitoring
    'is_process_running',
    'get_process_info',
    'wait_for_process',
    'wait_for_process_stop',
    'get_all_processes_by_name',
    'clear_process_cache',
    'kill_process_by_name',
    # Validation
    'validate_progress',
    'validate_task_id',
    'validate_credentials',
    'validate_node_name',
    'validate_range',
    'validate_not_none',
    'validate_not_empty',
    'validate_with_custom',
    # Pixel finding
    'get_pixel_color',
    'get_pixel_color_bgr',
    'find_pixel_by_color',
    'find_first_pixel_by_color',
    'find_pixel_region_by_color',
    'get_average_color',
    'find_pixel_by_color_range',
    'compare_pixel_colors',
    'find_pixel_at_relative_position',
    'get_pixel_color_hex',
    'find_pixel_by_hex_color',
    'get_color_difference',
    'find_pixels_by_similarity',
    'pixel_color_inspector',
    'record_pixel_colors',
    'compare_pixel_colors_at_positions'
]
