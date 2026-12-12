
import time
import threading

from profiler.collectors.stack_collector import (
    capture_current_stacks
)

class Sampler:

    def __init__(self, interval_ms=100):

        if interval_ms <= 0:
            raise ValueError("Interval must be positive")

        self.interval = interval_ms / 1000

        self.samples = []

        self.running = False

        self._stop_event = threading.Event()

    def start(self, duration_seconds=5):

        self.running = True
        self._stop_event.clear()

        start_time = time.perf_counter()

        try:

            while not self._stop_event.is_set():

                timestamp = time.time()

                stacks = capture_current_stacks()

                self.samples.append({
                    "timestamp": timestamp,
                    "stacks": stacks
                })

                elapsed = time.perf_counter() - start_time

                if elapsed >= duration_seconds:
                    break

                self._stop_event.wait(self.interval)

        finally:
            self.running = False

        return self.samples

    def stop(self):

        self._stop_event.set()