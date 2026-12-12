
import sys
import threading

from profiler.collectors.frame_extractor import extract_stack

def capture_current_stacks():
    """Capture stack information of current process threads."""

    frames = sys._current_frames()

    thread_map = {
        thread.ident: thread
        for thread in threading.enumerate()
    }

    results = []

    for thread_id, frame in frames.items():

        thread = thread_map.get(thread_id)

        results.append({
            "thread_id": thread_id,
            "native_thread_id": (
                thread.native_id if thread else None
            ),
            "thread_name": (
                thread.name if thread else "Unknown"
            ),
            "stack": extract_stack(frame)
        })

    return results

if __name__ == "__main__":

    import json

    data = capture_current_stacks()

    print(json.dumps(data, indent=4))