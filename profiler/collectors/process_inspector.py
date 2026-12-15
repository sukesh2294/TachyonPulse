
"""Cross-platform process metadata collection."""

import os
from datetime import datetime, timezone
from typing import TypedDict

import psutil


class ProcessMemory(TypedDict):
    rss_bytes: int
    vms_bytes: int


class ProcessCPU(TypedDict):
    user_seconds: float
    system_seconds: float
    total_seconds: float


class ProcessInfo(TypedDict):
    """Portable process metadata."""

    pid: int
    name: str
    parent_pid: int
    status: str
    state: str
    thread_count: int
    executable: str
    command_line: list[str]
    command: str
    created_at: str
    memory: ProcessMemory
    cpu: ProcessCPU
    is_current_process: bool


def get_process_info(pid: int) -> ProcessInfo:
    """
    Collect detailed metadata for a running process.

    Args:
        pid: Positive operating-system process ID.

    Returns:
        Process metadata including CPU, memory and thread count.

    Raises:
        ValueError: If PID is invalid.
        ProcessLookupError: If the process does not exist.
        PermissionError: If access is denied.
    """

    if isinstance(pid, bool) or not isinstance(pid, int) or pid <= 0:
        raise ValueError("PID must be a positive integer.")

    try:
        process = psutil.Process(pid)

        with process.oneshot():
            name = process.name()
            parent_pid = process.ppid()
            status = process.status()
            thread_count = process.num_threads()
            executable = process.exe()
            command_line = process.cmdline()
            create_time = process.create_time()
            memory_info = process.memory_info()
            cpu_times = process.cpu_times()

            return {
                "pid": process.pid,
                "name": name,
                "parent_pid": parent_pid,
                "status": status,
                "state": status,
                "thread_count": thread_count,
                "executable": executable,
                "command_line": command_line,
                "command": " ".join(command_line),

                "created_at": datetime.fromtimestamp(
                    create_time,
                    tz=timezone.utc,
                ).isoformat(),

                "memory": {
                    "rss_bytes": memory_info.rss,
                    "vms_bytes": memory_info.vms,
                },

                "cpu": {
                    "user_seconds": cpu_times.user,
                    "system_seconds": cpu_times.system,
                    "total_seconds": (
                        cpu_times.user + cpu_times.system
                    ),
                },

                "is_current_process": process.pid == os.getpid(),
            }

    except (psutil.NoSuchProcess, psutil.ZombieProcess) as error:
        raise ProcessLookupError(
            f"Process {pid} does not exist or has exited."
        ) from error

    except psutil.AccessDenied as error:
        raise PermissionError(
            f"Access denied while inspecting process {pid}."
        ) from error


if __name__ == "__main__":
    info = get_process_info(os.getpid())

    for key, value in info.items():
        print(f"{key}: {value}")
