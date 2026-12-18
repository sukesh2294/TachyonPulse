
import psutil

def safe_get_process_info(pid: int) -> dict:
    """
    Safely inspect a process and return a structured result.
    """

    if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0:
        return {
            "success": False,
            "error": "invalid_pid",
            "message": "PID must be a positive integer.",
        }

    try:
        process = psutil.Process(pid)

        with process.oneshot():
            info = {
                "pid": process.pid,
                "name": process.name(),
                "status": process.status(),
                "parent_pid": process.ppid(),
                "thread_count": process.num_threads(),
            }

        return {
            "success": True,
            "data": info,
            "error": None,
        }

    except psutil.NoSuchProcess:
        return {
            "success": False,
            "error": "process_not_found",
            "message": f"Process {pid} no longer exists.",
        }

    except psutil.AccessDenied:
        return {
            "success": False,
            "error": "access_denied",
            "message": f"Permission denied for PID {pid}.",
        }

    except psutil.ZombieProcess:
        return {
            "success": False,
            "error": "zombie_process",
            "message": f"Process {pid} is in a zombie state.",
        }