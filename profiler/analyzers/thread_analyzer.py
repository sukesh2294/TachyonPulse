
class ThreadAnalyzer:
    """
    Analyses processed thread stack information
    and generates diagnostic findings.
    """

    def __init__(self, deep_stack_threshold=10):
        self.deep_stack_threshold = deep_stack_threshold

    def analyze(self, processed_data):
        """Analyse processed thread information."""

        threads = processed_data.get("threads", [])
        findings = []
        analyzed_threads = []

        for thread in threads:
            frames = thread.get("frames", [])
            frame_count = len(frames)

            current_function = (
                frames[-1]["function"] if frames else "Unknown"
            )

            thread_info = {
                "name": thread.get("name"),
                "ident": thread.get("ident"),
                "is_alive": thread.get("is_alive"),
                "frame_count": frame_count,
                "current_function": current_function,
            }

            analyzed_threads.append(thread_info)

            if not thread.get("is_alive", False):
                findings.append({
                    "thread": thread.get("name"),
                    "severity": "info",
                    "message": "Thread is no longer active."
                })

            if frame_count >= self.deep_stack_threshold:
                findings.append({
                    "thread": thread.get("name"),
                    "severity": "warning",
                    "message": (
                        "Thread has a deep stack. "
                        "Further investigation may be useful."
                    )
                })

        return {
            "total_threads": len(threads),
            "active_threads": sum(
                1 for thread in threads
                if thread.get("is_alive", False)
            ),
            "analyzed_threads": analyzed_threads,
            "findings": findings,
        }
