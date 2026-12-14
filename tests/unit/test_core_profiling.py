import json
import os
import subprocess
import threading
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from profiler.collectors import process_inspector, thread_collector
from profiler.collectors.stack_collector import capture_current_stacks
from profiler.engine import process_attacher
from profiler.engine.sampler import Sampler
from profiler.exporters.json_exporter import export_profile


def test_process_inspector_returns_current_process_metadata() -> None:
    info = process_inspector.get_process_info(os.getpid())

    assert info["pid"] == os.getpid()
    assert info["name"]
    assert info["status"]
    assert info["thread_count"] >= 1
    assert info["executable"]
    assert isinstance(info["command_line"], list)
    assert info["is_current_process"] is True


@pytest.mark.parametrize("pid", [0, -1, True, 1.5])
def test_process_inspector_rejects_invalid_pid(pid: object) -> None:
    with pytest.raises(ValueError, match="positive integer"):
        process_inspector.get_process_info(pid)  # type: ignore[arg-type]


def test_process_inspector_maps_missing_process(monkeypatch) -> None:
    def missing_process(pid: int):
        raise psutil.NoSuchProcess(pid)

    monkeypatch.setattr(process_inspector.psutil, "Process", missing_process)
    with pytest.raises(ProcessLookupError, match="does not exist"):
        process_inspector.get_process_info(987654321)


def test_process_inspector_maps_access_denied(monkeypatch) -> None:
    def denied_process(pid: int):
        raise psutil.AccessDenied(pid)

    monkeypatch.setattr(process_inspector.psutil, "Process", denied_process)
    with pytest.raises(PermissionError, match="Access denied"):
        process_inspector.get_process_info(os.getpid())


def test_thread_inspector_distinguishes_python_and_native_ids() -> None:
    threads = thread_collector.get_process_threads(os.getpid())
    current = threading.current_thread()
    info = next(
        item
        for item in threads
        if item["native_thread_id"] == current.native_id
    )

    assert info["python_thread_id"] == current.ident
    assert info["native_thread_id"] == current.native_id
    assert info["thread_name"] == current.name
    assert info["cpu_time"] == info["user_time"] + info["system_time"]


def test_frame_and_stack_collection_include_python_frame_details() -> None:
    def capture_here():
        return capture_current_stacks()

    stacks = capture_here()
    current = threading.current_thread()
    item = next(
        stack for stack in stacks if stack["python_thread_id"] == current.ident
    )
    functions = [frame["function"] for frame in item["stack"]]
    captured_frame = next(
        frame for frame in item["stack"] if frame["function"] == "capture_here"
    )

    assert "capture_here" in functions
    assert functions[-1] == "capture_current_stacks"
    assert item["native_thread_id"] == current.native_id
    assert captured_frame["filename"] == __file__
    assert captured_frame["line_number"] > 0


def test_sampler_stops_and_keeps_only_bounded_samples(monkeypatch) -> None:
    sampled = threading.Event()

    def fake_capture():
        sampled.set()
        return []

    monkeypatch.setattr("profiler.engine.sampler.capture_current_stacks", fake_capture)
    sampler = Sampler(interval_ms=1, max_samples=2)
    result = []
    worker = threading.Thread(
        target=lambda: result.append(sampler.start(duration_seconds=10))
    )
    worker.start()

    assert sampled.wait(timeout=2)
    sampler.stop()
    worker.join(timeout=2)

    assert not worker.is_alive()
    assert sampler.running is False
    assert 1 <= len(result[0]) <= 2


def test_sampler_rejects_invalid_configuration() -> None:
    with pytest.raises(ValueError):
        Sampler(interval_ms=0)
    with pytest.raises(ValueError):
        Sampler(max_samples=0)


def test_json_exporter_writes_versioned_session_and_process_metadata(
    tmp_path: Path,
) -> None:
    samples = [
        {"timestamp": 100.0, "stacks": []},
        {"timestamp": 101.5, "stacks": []},
    ]
    output = Path(export_profile(samples, tmp_path / "nested" / "session.json"))
    profile = json.loads(output.read_text(encoding="utf-8"))

    assert profile["schema_version"] == "1.0"
    assert profile["session"]["started_at"]
    assert profile["session"]["finished_at"]
    assert profile["session"]["duration_seconds"] == 1.5
    assert profile["process"]["pid"] == os.getpid()
    assert profile["sampling"]["total_samples"] == 2
    assert profile["samples"] == samples


def test_attach_to_process_runs_py_spy_and_validates_generated_file(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setattr(
        process_attacher,
        "get_process_info",
        lambda pid: {
            "pid": pid,
            "name": "python",
            "parent_pid": 1,
            "status": "running",
            "state": "running",
            "thread_count": 1,
            "executable": "python.exe",
            "command_line": [],
            "command": "",
            "is_current_process": False,
        },
    )
    monkeypatch.setattr(process_attacher.shutil, "which", lambda _: "py-spy.exe")

    def successful_run(command, **kwargs):
        output_path = Path(command[command.index("--output") + 1])
        output_path.write_text("<svg/>", encoding="utf-8")
        return SimpleNamespace(returncode=0, stdout="recorded", stderr="")

    monkeypatch.setattr(process_attacher.subprocess, "run", successful_run)
    output = tmp_path / "profile.svg"
    result = process_attacher.attach_to_process(
        os.getpid(), duration=1, output=output
    )

    assert output.read_text(encoding="utf-8") == "<svg/>"
    assert result["backend"] == "py-spy"
    assert result["profile_file"] == str(output.resolve())
    assert result["stdout"] == "recorded"


@pytest.mark.parametrize("pid", [0, -1, True])
def test_attach_to_process_rejects_invalid_pid(pid: object) -> None:
    with pytest.raises(ValueError, match="PID"):
        process_attacher.attach_to_process(pid)  # type: ignore[arg-type]


def test_attach_to_process_reports_nonzero_exit(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(
        process_attacher, "get_process_info", lambda pid: {"pid": pid}
    )
    monkeypatch.setattr(process_attacher.shutil, "which", lambda _: "py-spy")
    monkeypatch.setattr(
        process_attacher.subprocess,
        "run",
        lambda *args, **kwargs: SimpleNamespace(
            returncode=1, stdout="", stderr="permission denied"
        ),
    )

    with pytest.raises(RuntimeError, match="permission denied"):
        process_attacher.attach_to_process(
            os.getpid(), duration=1, output=tmp_path / "profile.svg"
        )


def test_attach_to_process_rejects_missing_output(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setattr(
        process_attacher, "get_process_info", lambda pid: {"pid": pid}
    )
    monkeypatch.setattr(process_attacher.shutil, "which", lambda _: "py-spy")
    monkeypatch.setattr(
        process_attacher.subprocess,
        "run",
        lambda *args, **kwargs: SimpleNamespace(
            returncode=0, stdout="", stderr=""
        ),
    )

    with pytest.raises(RuntimeError, match="did not generate"):
        process_attacher.attach_to_process(
            os.getpid(), duration=1, output=tmp_path / "profile.svg"
        )


def test_attach_to_process_reports_timeout(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(
        process_attacher, "get_process_info", lambda pid: {"pid": pid}
    )
    monkeypatch.setattr(process_attacher.shutil, "which", lambda _: "py-spy")
    monkeypatch.setattr(
        process_attacher.subprocess,
        "run",
        lambda *args, **kwargs: (_ for _ in ()).throw(
            subprocess.TimeoutExpired("py-spy", 61)
        ),
    )

    with pytest.raises(TimeoutError, match="timed out"):
        process_attacher.attach_to_process(
            os.getpid(), duration=1, output=tmp_path / "profile.svg"
        )
