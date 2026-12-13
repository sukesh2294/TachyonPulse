
import subprocess
import sys
from pathlib import Path

from profiler.collectors.process_inspector import get_process_info

def attach_to_process(
    pid: int,
    duration: int = 30,
    output: str = "profile.html",
) -> dict:
    """Attach Tachyon to a running Python process."""

    if sys.platform != "linux":
        raise OSError("This prototype currently targets Linux.")

    if sys.version_info < (3, 15):
        raise RuntimeError(
            "Tachyon requires Python 3.15 or newer."
        )

    if duration <= 0:
        raise ValueError("Duration must be positive.")

    process = get_process_info(pid)

    output_path = Path(output).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    command = [
        sys.executable,
        "-m",
        "profiling.sampling",
        "attach",
        "--flamegraph",
        "-d",
        str(duration),
        "-o",
        str(output_path),
        str(pid),
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=duration + 120,
        check=False,
    )

    if result.returncode != 0:
        raise RuntimeError(
            "Tachyon attachment failed:\n" + result.stderr
        )

    return {
        "status": "completed",
        "process": process,
        "profile_file": str(output_path),
        "stdout": result.stdout,
    }
