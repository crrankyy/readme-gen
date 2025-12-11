import time
import threading
from functools import wraps

class RateLimiter:
    """
    A simple thread-safe rate limiter.
    Enforces a maximum number of calls within a specific period.
    """
    def __init__(self, max_calls: int, period: float):
        self.max_calls = max_calls
        self.period = period
        self.calls = []
        self.lock = threading.Lock()

    def wait_for_token(self):
        """
        Blocks until a token is available.
        """
        with self.lock:
            while True:
                now = time.time()
                # Remove calls older than the period
                self.calls = [t for t in self.calls if now - t < self.period]
                
                if len(self.calls) < self.max_calls:
                    self.calls.append(now)
                    return
                
                # Wait for the oldest call to expire
                sleep_time = self.calls[0] + self.period - now
                if sleep_time > 0:
                    time.sleep(sleep_time)

# Global rate limiter instance
# Limit to 5 calls per 60 seconds (conservative)
# We use 4 to be safe given latency and potential retries.
limiter = RateLimiter(max_calls=4, period=65.0)

def rate_limit(func):
    """
    Decorator to apply rate limiting to a function.
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        limiter.wait_for_token()
        return func(*args, **kwargs)
    return wrapper
