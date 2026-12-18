
import sys
import threading
import traceback


class ThreadCollector:
    """
    Collects thread information and their current stack traces.
    """

    def collect(self):
        """Collect information about active Python threads."""

        current_frames = sys._current_frames()
        thread_details = []

        for thread in threading.enumerate():
            frame = current_frames.get(thread.ident)

            stack_trace = []

            if frame is not None:
                stack_trace = traceback.format_stack(frame)

            thread_details.append({
                "name": thread.name,
                "ident": thread.ident,
                "native_id": thread.native_id,
                "is_alive": thread.is_alive(),
                "is_daemon": thread.daemon,
                "stack_trace": stack_trace,
            })

        return {
            "total_threads": len(thread_details),
            "threads": thread_details,
        }
