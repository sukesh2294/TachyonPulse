
import subprocess
import shutil
from pathlib import Path

from profiler.collectors.process_inspector import get_process_info


def attach_to_process(
    pid: int,
    duration: int = 30,
    output: str = "profiles/profile.svg",
) -> dict:
    """
    Profile an already-running Python process on Windows
    using py-spy.
    """

    if duration <= 0:
        raise ValueError("Duration must be positive.")

    # Check whether py-spy is installed
    py_spy_path = shutil.which("py-spy")

    if py_spy_path is None:
        raise RuntimeError(
            "py-spy is not installed or not available in PATH. "
            "Install it using: pip install py-spy"
        )

    # Inspect target process
    process = get_process_info(pid)

    # Prepare output directory
    output_path = Path(output).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Build py-spy command
    command = [
        py_spy_path,
        "record",
        "--pid", str(pid),
        "--duration", str(duration),
        "--output", str(output_path),
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=duration + 60,
            check=False,
        )

        if result.returncode != 0:
            raise RuntimeError(
                f"py-spy profiling failed:\n{result.stderr}"
            )

    except subprocess.TimeoutExpired:
        raise TimeoutError("Profiling operation timed out.")

    return {
        "status": "completed",
        "process": process,
        "profile_file": str(output_path),
        "stdout": result.stdout,
    }
