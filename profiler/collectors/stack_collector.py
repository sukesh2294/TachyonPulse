"""Current-process Python thread stack sampling."""

import sys
import threading
from typing import TypedDict

from profiler.collectors.frame_collector import FrameInfo, extract_stack


class ThreadStack(TypedDict):
    """A single thread's identifiers, name, and Python call stack."""

    thread_id: int
    python_thread_id: int
    native_thread_id: int | None
    thread_name: str
    stack: list[FrameInfo]


def capture_current_stacks() -> list[ThreadStack]:
    """Capture stacks for threads in the current Python process only."""
    frames = sys._current_frames()
    threads = {
        thread.ident: thread
        for thread in threading.enumerate()
        if thread.ident is not None
    }

    results: list[ThreadStack] = []
    for python_thread_id, frame in frames.items():
        thread = threads.get(python_thread_id)
        results.append(
            {
                "thread_id": python_thread_id,
                "python_thread_id": python_thread_id,
                "native_thread_id": thread.native_id if thread else None,
                "thread_name": thread.name if thread else "Unknown",
                "stack": extract_stack(frame),
            }
        )
    return results


if __name__ == "__main__":
    import json

    print(json.dumps(capture_current_stacks(), indent=2))
