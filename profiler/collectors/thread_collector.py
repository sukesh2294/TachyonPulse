
import os
import threading
import psutil

def collect_process_threads(pid: int) -> list:
    """
    Collect native thread information for a process.

    Python thread identifiers and names are included only
    when inspecting the current Python process.
    """

    if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0:
        raise ValueError("PID must be a positive integer.")

    try:
        process = psutil.Process(pid)

        python_threads = {}

        if pid == os.getpid():
            for thread in threading.enumerate():
                if thread.ident is not None:
                    python_threads[thread.native_id] = {
                        "python_thread_id": thread.ident,
                        "thread_name": thread.name,
                        "is_alive": thread.is_alive(),
                    }

        results = []

        for thread in process.threads():
            python_info = python_threads.get(thread.id, {})

            results.append({
                "native_thread_id": thread.id,
                "python_thread_id": python_info.get(
                    "python_thread_id"
                ),
                "thread_name": python_info.get(
                    "thread_name",
                    "Unknown",
                ),
                "is_alive": python_info.get("is_alive"),
                "user_time_seconds": thread.user_time,
                "system_time_seconds": thread.system_time,
                "total_cpu_seconds": (
                    thread.user_time + thread.system_time
                ),
            })

        return results

    except psutil.NoSuchProcess:
        raise ProcessLookupError(f"Process {pid} does not exist.")

    except psutil.AccessDenied:
        raise PermissionError(f"Access denied for PID {pid}.")