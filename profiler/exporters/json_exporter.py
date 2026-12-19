"""Export in-process sample sessions as versioned JSON documents."""

import json
import os
import platform
import sys
import time
import uuid
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from profiler.collectors.process_inspector import get_process_info
from profiler.engine.sampler import Sample


def _iso_timestamp(timestamp: float | None) -> str | None:
    if timestamp is None:
        return None
    return datetime.fromtimestamp(timestamp, timezone.utc).isoformat()


def export_profile(
    samples: Sequence[Sample],
    output_file: str | Path = "profile.json",
    *,
    session_metadata: Mapping[str, Any] | None = None,
    process_metadata: Mapping[str, Any] | None = None,
) -> str:
    """Write a versioned JSON session and return the resulting file path."""
    sample_data = list(samples)
    timestamps = [
        sample["timestamp"]
        for sample in sample_data
        if isinstance(sample.get("timestamp"), (int, float))
    ]
    first_timestamp = timestamps[0] if timestamps else None
    last_timestamp = timestamps[-1] if timestamps else None

    session_id = str(uuid.uuid4())
    session = {
        "session_id": session_id,
        "started_at": _iso_timestamp(first_timestamp),
        "finished_at": _iso_timestamp(last_timestamp),
        "duration_seconds": (
            max(0.0, last_timestamp - first_timestamp)
            if first_timestamp is not None and last_timestamp is not None
            else 0.0
        ),
        "exported_at": _iso_timestamp(time.time()),
    }
    if session_metadata:
        session.update(session_metadata)
    session_id = str(session.get("session_id") or session_id)

    process = dict(get_process_info(os.getpid()))
    if process_metadata:
        process.update(process_metadata)

    profile_data = {
        "schema_version": "1.0",
        "session_id": session_id,
        "session": session,
        "process": process,
        "metadata": {
            "python_version": platform.python_version(),
            "platform": platform.system(),
        },
        "sampling": {"total_samples": len(sample_data)},
        "samples": sample_data,
    }

    destination = Path(output_file).expanduser()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8") as file:
        json.dump(profile_data, file, indent=2)
    return str(destination)
