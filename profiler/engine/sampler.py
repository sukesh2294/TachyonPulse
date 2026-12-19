"""Bounded periodic sampling of current-process Python thread stacks."""

import logging
import math
import threading
import time
from collections import deque
from typing import TypedDict

from profiler.collectors.stack_collector import (
    ThreadStack,
    capture_current_stacks,
)

logger = logging.getLogger(__name__)


class Sample(TypedDict):
    """One timestamped snapshot of all current-process Python stacks."""

    timestamp: float
    stacks: list[ThreadStack]


class Sampler:
    """Capture stack snapshots at a bounded interval until stopped or timed out.

    ``start`` runs synchronously. To stop it from another thread, run ``start``
    in a worker thread and call ``stop`` from the controlling thread.
    """

    def __init__(
        self, interval_ms: float = 100.0, max_samples: int = 10_000
    ) -> None:
        if (
            isinstance(interval_ms, bool)
            or not isinstance(interval_ms, (int, float))
            or not math.isfinite(interval_ms)
            or interval_ms <= 0
        ):
            raise ValueError("Sampling interval must be a positive number.")
        if (
            isinstance(max_samples, bool)
            or not isinstance(max_samples, int)
            or max_samples <= 0
        ):
            raise ValueError("max_samples must be a positive integer.")

        self.interval = interval_ms / 1000
        self.max_samples = max_samples
        self._samples: deque[Sample] = deque(maxlen=max_samples)
        self._samples_lock = threading.Lock()
        self._run_lock = threading.Lock()
        self._stop_event = threading.Event()
        self.running = False

    @property
    def samples(self) -> list[Sample]:
        """Return a snapshot of the bounded sample buffer."""
        with self._samples_lock:
            return list(self._samples)

    def start(self, duration_seconds: float = 5.0) -> list[Sample]:
        """Sample until ``duration_seconds`` elapses or :meth:`stop` is called."""
        if (
            isinstance(duration_seconds, bool)
            or not isinstance(duration_seconds, (int, float))
            or not math.isfinite(duration_seconds)
            or duration_seconds <= 0
        ):
            raise ValueError("Duration must be a positive number.")
        if not self._run_lock.acquire(blocking=False):
            raise RuntimeError("The sampler is already running.")

        self._stop_event.clear()
        with self._samples_lock:
            self._samples.clear()
        self.running = True
        start_time = time.perf_counter()

        try:
            while not self._stop_event.is_set():
                sample: Sample = {
                    "timestamp": time.time(),
                    "stacks": capture_current_stacks(),
                }
                with self._samples_lock:
                    self._samples.append(sample)

                remaining = duration_seconds - (
                    time.perf_counter() - start_time
                )
                if remaining <= 0:
                    break
                self._stop_event.wait(min(self.interval, remaining))
        except Exception:
            logger.exception("Sampling failed.")
            raise
        finally:
            self.running = False
            self._run_lock.release()

        return self.samples

    def stop(self) -> None:
        """Request a safe stop; the active sample finishes before returning."""
        self._stop_event.set()
