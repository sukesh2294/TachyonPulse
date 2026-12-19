
import os

import pytest

from profiler.collectors.process_inspector import get_process_info

def test_current_process():
    result = get_process_info(os.getpid())

    assert result["pid"] == os.getpid()
    assert result["name"]
    assert result["thread_count"] >= 1
    assert result["is_current_process"] is True

def test_process_memory():
    result = get_process_info(os.getpid())

    assert result["memory"]["rss_bytes"] > 0
    assert result["memory"]["vms_bytes"] > 0

def test_process_cpu():
    result = get_process_info(os.getpid())

    assert result["cpu"]["user_seconds"] >= 0
    assert result["cpu"]["system_seconds"] >= 0

def test_process_creation_time():
    result = get_process_info(os.getpid())

    assert result["created_at"]
    assert "T" in result["created_at"]

@pytest.mark.parametrize("pid", [0, -1, True, False, "123"])
def test_invalid_pid(pid):
    with pytest.raises(ValueError):
        get_process_info(pid)

def test_missing_process():
    with pytest.raises(ProcessLookupError):
        get_process_info(99999999)