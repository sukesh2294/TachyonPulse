
import threading


class ThreadMonitor:
    """
    Collects information about active Python threads.
    """

    def get_threads(self):
        """Return information about currently active threads."""

        thread_details = []

        for thread in threading.enumerate():
            thread_details.append({
                "name": thread.name,
                "ident": thread.ident,
                "native_id": thread.native_id,
                "is_alive": thread.is_alive(),
                "is_daemon": thread.daemon,
            })

        return thread_details

    def get_stats(self):
        """Return a summary of active thread information."""

        threads = self.get_threads()

        return {
            "total_threads": len(threads),
            "active_threads": sum(
                1 for thread in threads if thread["is_alive"]
            ),
            "daemon_threads": sum(
                1 for thread in threads if thread["is_daemon"]
            ),
            "threads": threads,
        }
