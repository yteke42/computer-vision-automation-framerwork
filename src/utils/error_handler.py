"""
Error handling utilities
Handles exceptions, retries, and error recovery
"""

import logging
import time
from typing import Callable, Any, Optional, Type, Tuple
from functools import wraps

logger = logging.getLogger(__name__)

def retry_on_exception(
    max_attempts: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    exceptions: Tuple[Type[Exception], ...] = (Exception,),
    on_retry: Optional[Callable[[int, Exception], None]] = None
):
    """
    Decorator to retry a function on exception
    
    Args:
        max_attempts: Maximum number of retry attempts
        delay: Initial delay between retries in seconds
        backoff: Multiplier for delay after each retry
        exceptions: Tuple of exception types to catch
        on_retry: Optional callback function called on each retry (attempt_num, exception)
        
    Returns:
        Decorated function
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            current_delay = delay
            last_exception = None
            
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt < max_attempts:
                        logger.warning(
                            f"{func.__name__} failed (attempt {attempt}/{max_attempts}): {e}. "
                            f"Retrying in {current_delay:.1f}s..."
                        )
                        if on_retry:
                            on_retry(attempt, e)
                        time.sleep(current_delay)
                        current_delay *= backoff
                    else:
                        logger.error(
                            f"{func.__name__} failed after {max_attempts} attempts: {e}"
                        )
            
            # If we get here, all attempts failed
            raise last_exception
        
        return wrapper
    return decorator

def safe_execute(
    func: Callable,
    *args,
    default_return: Any = None,
    log_error: bool = True,
    **kwargs
) -> Any:
    """
    Safely execute a function, catching all exceptions
    
    Args:
        func: Function to execute
        *args: Positional arguments for function
        default_return: Value to return if function fails
        log_error: Whether to log errors
        **kwargs: Keyword arguments for function
        
    Returns:
        Function result or default_return on error
    """
    try:
        return func(*args, **kwargs)
    except Exception as e:
        if log_error:
            logger.error(f"Error executing {func.__name__}: {e}", exc_info=True)
        return default_return

def handle_database_error(func: Callable) -> Callable:
    """
    Decorator to handle database-related errors
    
    Args:
        func: Function to decorate
        
    Returns:
        Decorated function
    """
    @wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        try:
            return func(*args, **kwargs)
        except Exception as e:
            error_msg = str(e).lower()
            if 'connection' in error_msg or 'timeout' in error_msg:
                logger.error(f"Database connection error in {func.__name__}: {e}")
            elif 'duplicate' in error_msg or 'unique' in error_msg:
                logger.warning(f"Duplicate entry error in {func.__name__}: {e}")
            else:
                logger.error(f"Database error in {func.__name__}: {e}")
            raise
    
    return wrapper

def handle_vision_error(func: Callable) -> Callable:
    """
    Decorator to handle computer vision-related errors
    
    Args:
        func: Function to decorate
        
    Returns:
        Decorated function
    """
    @wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        try:
            return func(*args, **kwargs)
        except Exception as e:
            error_msg = str(e).lower()
            if 'timeout' in error_msg:
                logger.warning(f"Vision operation timeout in {func.__name__}: {e}")
            elif 'not found' in error_msg or 'template' in error_msg:
                logger.debug(f"Template not found in {func.__name__}: {e}")
            else:
                logger.error(f"Vision error in {func.__name__}: {e}")
            raise
    
    return wrapper

class ErrorRecovery:
    """Error recovery context manager"""
    
    def __init__(
        self,
        max_retries: int = 3,
        delay: float = 1.0,
        on_error: Optional[Callable[[Exception], None]] = None
    ):
        """
        Initialize error recovery context
        
        Args:
            max_retries: Maximum number of retries
            delay: Delay between retries
            on_error: Optional callback on error
        """
        self.max_retries = max_retries
        self.delay = delay
        self.on_error = on_error
        self.attempt = 0
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            return False
        
        self.attempt += 1
        if self.attempt < self.max_retries:
            if self.on_error:
                self.on_error(exc_val)
            logger.warning(
                f"Error occurred (attempt {self.attempt}/{self.max_retries}): {exc_val}. "
                f"Retrying in {self.delay}s..."
            )
            time.sleep(self.delay)
            return True  # Suppress exception and retry
        
        logger.error(f"Error recovery failed after {self.max_retries} attempts: {exc_val}")
        return False  # Don't suppress exception
