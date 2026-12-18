
import re


class StackProcessor:
    """
    Processes raw Python thread stack traces into structured data.
    """

    FRAME_PATTERN = re.compile(
        r'File "(.+)", line (\d+), in (.+)'
    )

    def process(self, thread_data):
        """
        Process stack traces collected by ThreadCollector.

        Args:
            thread_data: Dictionary returned by ThreadCollector.collect()

        Returns:
            Structured thread and stack information.
        """

        processed_threads = []

        for thread in thread_data.get("threads", []):
            frames = []

            for line in thread.get("stack_trace", []):
                match = self.FRAME_PATTERN.search(line)

                if match:
                    frames.append({
                        "file": match.group(1),
                        "line": int(match.group(2)),
                        "function": match.group(3).strip(),
                    })

            processed_threads.append({
                "name": thread.get("name"),
                "ident": thread.get("ident"),
                "is_alive": thread.get("is_alive"),
                "frame_count": len(frames),
                "frames": frames,
            })

        return {
            "total_threads": len(processed_threads),
            "threads": processed_threads,
        }
