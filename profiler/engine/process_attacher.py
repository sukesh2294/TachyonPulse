"""External process profiling through the independent py-spy CLI backend."""

import os
import shutil
import subprocess
import sysconfig
import tempfile
import time
from pathlib import Path
from typing import TypedDict

from profiler.collectors.process_inspector import ProcessInfo, get_process_info


class ProfilingResult(TypedDict):
    """Structured result of one successful external profiling operation."""

    status: str
    backend: str
    process: ProcessInfo
    profile_file: str
    duration: int
    started_at: float
    completed_at: float
    stdout: str


def _build_py_spy_command(
    executable: str, pid: int, duration: int, output_path: Path
) -> list[str]:
    """Build the documented py-spy record command in one backend-specific place."""
    return [
        executable,
        "record",
        "--pid",
        str(pid),
        "--duration",
        str(duration),
        "--output",
        str(output_path),
    ]


def _find_py_spy() -> str | None:
    """Find py-spy on PATH or in the active interpreter's scripts directory."""
    executable = shutil.which("py-spy")
    if executable is not None:
        return executable

    executable_name = "py-spy.exe" if os.name == "nt" else "py-spy"
    interpreter_executable = Path(sysconfig.get_path("scripts")) / executable_name
    return str(interpreter_executable) if interpreter_executable.is_file() else None


def attach_to_process(
    pid: int,
    duration: int = 30,
    output: str | Path = "profiles/profile.svg",
) -> ProfilingResult:
    """Record a running process with py-spy and return its profile metadata.

    py-spy attaches externally; it is not the in-process stack sampler and is
    not an interface to the separate, currently pending Tachyon integration.
    """
    if isinstance(pid, bool) or not isinstance(pid, int) or pid <= 0:
        raise ValueError("PID must be a positive integer.")
    if (
        isinstance(duration, bool)
        or not isinstance(duration, int)
        or duration <= 0
    ):
        raise ValueError("Duration must be a positive integer in seconds.")

    process_info = get_process_info(pid)
    py_spy_path = _find_py_spy()
    if py_spy_path is None:
        raise RuntimeError(
            "py-spy was not found on PATH. Install it with "
            "'python -m pip install py-spy' and retry."
        )

    output_path = Path(output).expanduser().resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f"{output_path.stem}.",
        suffix=output_path.suffix,
        dir=output_path.parent,
    )
    os.close(descriptor)
    temporary_path = Path(temporary_name)
    temporary_path.unlink()

    started_at = time.time()
    command = _build_py_spy_command(
        py_spy_path, pid, duration, temporary_path
    )
    try:
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=duration + 60,
                check=False,
            )
        except subprocess.TimeoutExpired as error:
            raise TimeoutError(
                f"py-spy profiling timed out after {duration + 60} seconds."
            ) from error
        except OSError as error:
            raise RuntimeError(f"Unable to start py-spy: {error}") from error

        if result.returncode != 0:
            details = result.stderr.strip() or result.stdout.strip()
            raise RuntimeError(
                "py-spy profiling failed"
                + (f": {details}" if details else ".")
            )
        if not temporary_path.is_file() or temporary_path.stat().st_size == 0:
            raise RuntimeError(
                "py-spy exited successfully but did not generate a "
                "non-empty profile file."
            )

        os.replace(temporary_path, output_path)
        return {
            "status": "completed",
            "backend": "py-spy",
            "process": process_info,
            "profile_file": str(output_path),
            "duration": duration,
            "started_at": started_at,
            "completed_at": time.time(),
            "stdout": result.stdout,
        }
    finally:
        temporary_path.unlink(missing_ok=True)
