
import threading
import time
from collections import deque
from datetime import datetime, timezone

import psutil


class ProcessMonitor:
    """
    Continuously monitor CPU, memory and thread count
    for a target process.

    Samples are stored in a bounded deque.
    """

    def __init__(
        self,
        pid: int,
        interval: float = 1.0,
        max_samples: int = 300,
    ):
        if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0:
            raise ValueError("PID must be a positive integer.")

        if interval <= 0:
            raise ValueError("Interval must be positive.")

        if max_samples <= 0:
            raise ValueError("max_samples must be positive.")

        self.pid = pid
        self.interval = interval
        self.samples = deque(maxlen=max_samples)

        self._stop_event = threading.Event()
        self._thread = None
        self._error = None

    def collect_sample(self):
        process = psutil.Process(self.pid)

        with process.oneshot():
            memory = process.memory_info()
            cpu_times = process.cpu_times()

            return {
                "timestamp": datetime.now(
                    timezone.utc
                ).isoformat(),

                "monotonic_time": time.monotonic(),

                "pid": process.pid,
                "name": process.name(),

                "cpu_percent": process.cpu_percent(
                    interval=None
                ),

                "cpu_total_seconds": (
                    cpu_times.user + cpu_times.system
                ),

                "memory_rss_bytes": memory.rss,
                "memory_vms_bytes": memory.vms,

                "thread_count": process.num_threads(),
            }

    def _monitor_loop(self):
        process = psutil.Process(self.pid)

        # Initialize CPU percentage calculation.
        process.cpu_percent(interval=None)

        while not self._stop_event.is_set():
            try:
                sample = self.collect_sample()
                self.samples.append(sample)

            except psutil.NoSuchProcess:
                self._error = (
                    f"Target process {self.pid} exited."
                )
                break

            except psutil.AccessDenied:
                self._error = (
                    f"Access denied for process {self.pid}."
                )
                break

            except Exception as error:
                self._error = str(error)
                break

            self._stop_event.wait(self.interval)

    def start(self):
        if self._thread and self._thread.is_alive():
            raise RuntimeError("Monitor is already running.")

        # Confirm the target exists before starting.
        try:
            psutil.Process(self.pid)
        except psutil.NoSuchProcess:
            raise ProcessLookupError(
                f"Process {self.pid} does not exist."
            )

        self._error = None
        self._stop_event.clear()

        self._thread = threading.Thread(
            target=self._monitor_loop,
            name=f"ProcessMonitor-{self.pid}",
            daemon=True,
        )

        self._thread.start()

    def stop(self):
        self._stop_event.set()

        if self._thread:
            self._thread.join(timeout=self.interval + 2)

            if self._thread.is_alive():
                raise TimeoutError(
                    "Process monitor did not stop in time."
                )

    def get_samples(self):
        return list(self.samples)

    def get_status(self):
        return {
            "pid": self.pid,
            "running": (
                self._thread is not None
                and self._thread.is_alive()
            ),
            "sample_count": len(self.samples),
            "error": self._error,
        }
