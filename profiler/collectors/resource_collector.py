
import psutil
import time

def collect_resource_metrics(pid: int) -> dict:
    """
    Collect CPU and memory metrics for a process.

    The first CPU percentage reading may be 0.0 because
    psutil needs an interval between measurements.
    """

    if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0:
        raise ValueError("PID must be a positive integer.")

    try:
        process = psutil.Process(pid)

        # Establish a CPU measurement baseline.
        process.cpu_percent(interval=None)

        time.sleep(0.5)

        cpu_percent = process.cpu_percent(interval=None)

        with process.oneshot():
            memory = process.memory_info()
            cpu_times = process.cpu_times()

            return {
                "pid": process.pid,
                "name": process.name(),

                "cpu": {
                    "percent": cpu_percent,
                    "user_seconds": cpu_times.user,
                    "system_seconds": cpu_times.system,
                    "total_seconds": (
                        cpu_times.user + cpu_times.system
                    ),
                },

                "memory": {
                    "rss_bytes": memory.rss,
                    "vms_bytes": memory.vms,
                    "rss_mb": round(
                        memory.rss / (1024 * 1024), 2
                    ),
                    "vms_mb": round(
                        memory.vms / (1024 * 1024), 2
                    ),
                },

                "thread_count": process.num_threads(),
            }

    except psutil.NoSuchProcess:
        raise ProcessLookupError(f"Process {pid} does not exist.")

    except psutil.AccessDenied:
        raise PermissionError(f"Access denied for PID {pid}.")

    