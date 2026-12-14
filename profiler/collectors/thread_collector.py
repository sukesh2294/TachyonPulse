"""Operating-system and Python thread metadata collection."""

import os
import threading
from typing import TypedDict

import psutil


class ThreadInfo(TypedDict):
    """Thread identifiers and CPU time from one process snapshot."""

    native_thread_id: int
    python_thread_id: int | None
    thread_name: str | None
    user_time: float
    system_time: float
    cpu_time: float


def get_process_threads(pid: int | None = None) -> list[ThreadInfo]:
    """Inspect OS threads and, for this process, their Python thread metadata."""
    process_id = os.getpid() if pid is None else pid
    if (
        isinstance(process_id, bool)
        or not isinstance(process_id, int)
        or process_id <= 0
    ):
        raise ValueError("PID must be a positive integer.")

    try:
        process = psutil.Process(process_id)
        process_threads = process.threads()
    except (psutil.NoSuchProcess, psutil.ZombieProcess) as error:
        raise ProcessLookupError(
            f"Process {process_id} does not exist."
        ) from error
    except psutil.AccessDenied as error:
        raise PermissionError(
            f"Access denied while inspecting threads for process {process_id}."
        ) from error

    python_threads = {}
    if process_id == os.getpid():
        python_threads = {
            thread.native_id: thread
            for thread in threading.enumerate()
            if thread.native_id is not None
        }

    results: list[ThreadInfo] = []
    for process_thread in process_threads:
        python_thread = python_threads.get(process_thread.id)
        user_time = process_thread.user_time
        system_time = process_thread.system_time
        results.append(
            {
                "native_thread_id": process_thread.id,
                "python_thread_id": (
                    python_thread.ident if python_thread is not None else None
                ),
                "thread_name": (
                    python_thread.name if python_thread is not None else None
                ),
                "user_time": user_time,
                "system_time": system_time,
                "cpu_time": user_time + system_time,
            }
        )
    return results