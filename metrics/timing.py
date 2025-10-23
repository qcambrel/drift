import time

def track(func):
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        elapsed_time = end_time - start_time
        performance = {
            "name": func.__name__,
            "elapsed_time": elapsed_time,
            "result": result
        }
        return performance
    return wrapper