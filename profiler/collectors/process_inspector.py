"""Cross-platform process metadata collection."""

import os
from typing import TypedDict

import psutil


class ProcessInfo(TypedDict):
    """Portable process metadata returned by :func:`get_process_info`."""

    pid: int
    name: str
    parent_pid: int
    status: str
    state: str
    thread_count: int
    executable: str
    command_line: list[str]
    command: str
    is_current_process: bool


def get_process_info(pid: int) -> ProcessInfo:
    """Return process metadata, raising standard errors for invalid targets."""
    if isinstance(pid, bool) or not isinstance(pid, int) or pid <= 0:
        raise ValueError("PID must be a positive integer.")

    try:
        process = psutil.Process(pid)
        name = process.name()
        parent_pid = process.ppid()
        status = process.status()
        thread_count = process.num_threads()
        executable = process.exe()
        command_line = process.cmdline()
    except (psutil.NoSuchProcess, psutil.ZombieProcess) as error:
        raise ProcessLookupError(f"Process {pid} does not exist.") from error
    except psutil.AccessDenied as error:
        raise PermissionError(
            f"Access denied while inspecting process {pid}."
        ) from error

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
        "is_current_process": process.pid == os.getpid(),
    }


if __name__ == "__main__":
    for key, value in get_process_info(os.getpid()).items():
        print(f"{key}: {value}")
