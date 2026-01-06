"""
Production-Ready Error Handling and Circuit Breaker System
===========================================================
Implements robust error handling, circuit breakers, retry logic,
and graceful degradation for production deployment.
"""

import logging
import time
import functools
from typing import Callable, Any, Optional, Dict
from datetime import datetime, timedelta
from enum import Enum
import traceback

logger = logging.getLogger(__name__)


class CircuitState(Enum):
    """Circuit breaker states"""
    CLOSED = "closed"  # Normal operation
    OPEN = "open"      # Failing, reject requests
    HALF_OPEN = "half_open"  # Testing recovery


class CircuitBreaker:
    """Circuit breaker pattern implementation"""
    
    def __init__(self, 
                 failure_threshold: int = 5,
                 recovery_timeout: int = 60,
                 expected_exception: type = Exception):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.expected_exception = expected_exception
        
        self.failure_count = 0
        self.last_failure_time = None
        self.state = CircuitState.CLOSED
    
    def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with circuit breaker protection"""
        
        if self.state == CircuitState.OPEN:
            if self._should_attempt_reset():
                self.state = CircuitState.HALF_OPEN
                logger.info(f"Circuit breaker {func.__name__}: HALF_OPEN (testing recovery)")
            else:
                raise Exception(f"Circuit breaker OPEN for {func.__name__}")
        
        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
            
        except self.expected_exception as e:
            self._on_failure()
            raise
    
    def _should_attempt_reset(self) -> bool:
        """Check if enough time has passed to attempt reset"""
        return (
            self.last_failure_time and
            time.time() - self.last_failure_time >= self.recovery_timeout
        )
    
    def _on_success(self):
        """Handle successful call"""
        if self.state == CircuitState.HALF_OPEN:
            logger.info(f"Circuit breaker: Recovery successful, closing circuit")
        
        self.failure_count = 0
        self.state = CircuitState.CLOSED
    
    def _on_failure(self):
        """Handle failed call"""
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.failure_count >= self.failure_threshold:
            self.state = CircuitState.OPEN
            logger.error(f"Circuit breaker: OPEN after {self.failure_count} failures")


def circuit_breaker(failure_threshold=5, recovery_timeout=60):
    """Decorator for circuit breaker pattern"""
    breaker = CircuitBreaker(failure_threshold, recovery_timeout)
    
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            return breaker.call(func, *args, **kwargs)
        return wrapper
    return decorator


def retry_with_backoff(max_retries=3, base_delay=1.0, max_delay=60.0, exponential=True):
    """Decorator for retry logic with exponential backoff"""
    
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            delay = base_delay
            last_exception = None
            
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                    
                except Exception as e:
                    last_exception = e
                    
                    if attempt < max_retries:
                        logger.warning(
                            f"Attempt {attempt + 1}/{max_retries} failed for {func.__name__}: {e}. "
                            f"Retrying in {delay:.2f}s..."
                        )
                        time.sleep(delay)
                        
                        # Calculate next delay
                        if exponential:
                            delay = min(delay * 2, max_delay)
                        else:
                            delay = min(delay + base_delay, max_delay)
                    else:
                        logger.error(
                            f"All {max_retries} retries failed for {func.__name__}: {e}"
                        )
            
            raise last_exception
        
        return wrapper
    return decorator


def safe_execute(fallback_value=None, log_errors=True):
    """Decorator for safe execution with fallback"""
    
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if log_errors:
                    logger.error(
                        f"Error in {func.__name__}: {e}\n"
                        f"Traceback: {traceback.format_exc()}"
                    )
                return fallback_value
        return wrapper
    return decorator


class ErrorHandler:
    """Centralized error handling"""
    
    def __init__(self):
        self.error_counts = {}
        self.error_history = []
        self.max_history = 1000
    
    def handle_error(self, 
                    error: Exception, 
                    context: str,
                    severity: str = "ERROR") -> Dict:
        """Handle and log error with context"""
        
        error_info = {
            'timestamp': datetime.now().isoformat(),
            'context': context,
            'severity': severity,
            'error_type': type(error).__name__,
            'error_message': str(error),
            'traceback': traceback.format_exc()
        }
        
        # Update counts
        error_key = f"{context}:{type(error).__name__}"
        self.error_counts[error_key] = self.error_counts.get(error_key, 0) + 1
        
        # Add to history
        self.error_history.append(error_info)
        if len(self.error_history) > self.max_history:
            self.error_history.pop(0)
        
        # Log based on severity
        if severity == "CRITICAL":
            logger.critical(
                f"CRITICAL ERROR in {context}: {error}\n"
                f"Traceback: {error_info['traceback']}"
            )
        elif severity == "ERROR":
            logger.error(
                f"ERROR in {context}: {error}\n"
                f"Traceback: {error_info['traceback']}"
            )
        elif severity == "WARNING":
            logger.warning(f"WARNING in {context}: {error}")
        
        return error_info
    
    def get_error_summary(self) -> Dict:
        """Get error summary statistics"""
        return {
            'total_errors': len(self.error_history),
            'error_counts': self.error_counts,
            'recent_errors': self.error_history[-10:] if self.error_history else []
        }
    
    def clear_history(self):
        """Clear error history"""
        self.error_history.clear()
        self.error_counts.clear()


class HealthChecker:
    """System health monitoring"""
    
    def __init__(self):
        self.checks = {}
        self.last_check_times = {}
    
    def register_check(self, name: str, check_func: Callable, interval: int = 60):
        """Register a health check"""
        self.checks[name] = {
            'func': check_func,
            'interval': interval,
            'status': 'unknown',
            'last_result': None,
            'last_error': None
        }
    
    def run_check(self, name: str) -> Dict:
        """Run a specific health check"""
        if name not in self.checks:
            return {'status': 'unknown', 'error': 'Check not found'}
        
        check = self.checks[name]
        now = time.time()
        
        # Check if we should run (based on interval)
        last_check = self.last_check_times.get(name, 0)
        if now - last_check < check['interval']:
            return {
                'status': check['status'],
                'cached': True,
                'result': check['last_result']
            }
        
        # Run check
        try:
            result = check['func']()
            check['status'] = 'healthy'
            check['last_result'] = result
            check['last_error'] = None
            self.last_check_times[name] = now
            
            return {
                'status': 'healthy',
                'result': result
            }
            
        except Exception as e:
            check['status'] = 'unhealthy'
            check['last_error'] = str(e)
            self.last_check_times[name] = now
            
            logger.error(f"Health check {name} failed: {e}")
            
            return {
                'status': 'unhealthy',
                'error': str(e)
            }
    
    def run_all_checks(self) -> Dict:
        """Run all health checks"""
        results = {}
        
        for name in self.checks:
            results[name] = self.run_check(name)
        
        # Overall status
        statuses = [r['status'] for r in results.values()]
        overall = 'healthy' if all(s == 'healthy' for s in statuses) else 'degraded'
        
        return {
            'overall': overall,
            'checks': results,
            'timestamp': datetime.now().isoformat()
        }


class RateLimiter:
    """Rate limiting for API calls"""
    
    def __init__(self, max_calls: int, time_window: int):
        self.max_calls = max_calls
        self.time_window = time_window  # seconds
        self.calls = []
    
    def allow_request(self) -> bool:
        """Check if request is allowed"""
        now = time.time()
        
        # Remove old calls outside window
        self.calls = [t for t in self.calls if now - t < self.time_window]
        
        # Check limit
        if len(self.calls) < self.max_calls:
            self.calls.append(now)
            return True
        
        return False
    
    def wait_time(self) -> float:
        """Get time to wait before next request"""
        if not self.calls:
            return 0.0
        
        oldest_call = min(self.calls)
        time_passed = time.time() - oldest_call
        
        if time_passed >= self.time_window:
            return 0.0
        
        return self.time_window - time_passed


def rate_limit(max_calls=100, time_window=60):
    """Decorator for rate limiting"""
    limiter = RateLimiter(max_calls, time_window)
    
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            if not limiter.allow_request():
                wait = limiter.wait_time()
                raise Exception(
                    f"Rate limit exceeded for {func.__name__}. "
                    f"Wait {wait:.2f}s"
                )
            return func(*args, **kwargs)
        return wrapper
    return decorator


# Global instances
error_handler = ErrorHandler()
health_checker = HealthChecker()


# Example health checks
def check_data_loader():
    """Check if data loader is working"""
    try:
        from src.ui.callbacks.options_lab.data_loader import fetch_options_chain
        result = fetch_options_chain('SPY', use_mock=True)
        return {'status': 'ok', 'has_data': bool(result)}
    except Exception as e:
        raise Exception(f"Data loader check failed: {e}")


def check_database_connection():
    """Check database connection"""
    # Placeholder - implement actual DB check
    return {'status': 'ok', 'connected': True}


# Register default health checks
health_checker.register_check('data_loader', check_data_loader, interval=300)
health_checker.register_check('database', check_database_connection, interval=60)


if __name__ == "__main__":
    # Example usage
    @circuit_breaker(failure_threshold=3, recovery_timeout=30)
    @retry_with_backoff(max_retries=3)
    @safe_execute(fallback_value=None)
    def example_function():
        # Your code here
        pass
    
    print("Production error handling system initialized")
