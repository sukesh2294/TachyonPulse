
from pathlib import Path
import os

PROC_ROOT = Path("/proc")

def get_process_info(pid: int) -> dict:
    """Return basic Linux metadata for a process."""

    if pid <= 0:
        raise ValueError("PID must be a positive integer")

    process_dir = PROC_ROOT / str(pid)

    if not process_dir.exists():
        raise ProcessLookupError(f"Process {pid} does not exist")

    status = process_dir / "status"
    cmdline = process_dir / "cmdline"

    status_data = {}

    for line in status.read_text().splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            status_data[key] = value.strip()

    command = cmdline.read_bytes().replace(b"\0", b" ").decode(
        errors="replace"
    ).strip()

    return {
        "pid": pid,
        "name": status_data.get("Name", "Unknown"),
        "state": status_data.get("State", "Unknown"),
        "parent_pid": int(status_data.get("PPid", 0)),
        "thread_count": int(status_data.get("Threads", 0)),
        "uid": status_data.get("Uid", "Unknown"),
        "command": command,
        "is_current_process": pid == os.getpid(),
    }

if __name__ == "__main__":
    info = get_process_info(os.getpid())

    for key, value in info.items():
        print(f"{key}: {value}")

