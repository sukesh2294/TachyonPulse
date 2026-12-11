
import time
from functools import wraps

def measure_time(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        start = time.perf_counter()

        result = func(*args, **kwargs)

        end = time.perf_counter()

        execution_time = end - start

        print(
            f"{func.__name__}: "
            f"{execution_time:.6f} seconds"
        )

        return result

    return wrapper