
import asyncio
from collections import deque
from statistics import mean

from profiler.monitors.blocking_detector import BlockingDetector


class EventLoopMonitor:
    """
    Monitors event loop scheduling delays and detects
    possible blocking behavior.
    """

    def __init__(
        self,
        interval=0.1,
        threshold_ms=50,
        history_size=100
    ):
        if interval <= 0:
            raise ValueError("interval must be greater than zero")

        if threshold_ms < 0:
            raise ValueError("threshold_ms cannot be negative")

        if history_size <= 0:
            raise ValueError("history_size must be greater than zero")

        self.interval = interval
        self.threshold_ms = threshold_ms

        self.lag_history = deque(maxlen=history_size)
        self.warning_count = 0

        self.blocking_detector = BlockingDetector(
            threshold_ms=threshold_ms,
            history_size=history_size
        )

        self._monitor_task = None
        self._running = False

    async def start(self):
        """Start monitoring the event loop."""

        if self._running:
            return

        self._running = True

        self._monitor_task = asyncio.create_task(
            self._monitor_loop(),
            name="tachyonpulse-event-loop-monitor"
        )

    async def _monitor_loop(self):
        """Measure event loop lag repeatedly."""

        loop = asyncio.get_running_loop()
        next_tick = loop.time() + self.interval

        try:
            while self._running:
                await asyncio.sleep(
                    max(0, next_tick - loop.time())
                )

                actual_time = loop.time()

                lag_seconds = max(0, actual_time - next_tick)
                lag_ms = lag_seconds * 1000

                self.lag_history.append(lag_ms)

                detection = self.blocking_detector.record_lag(
                    lag_ms
                )

                if detection["possible_blocking"]:
                    self.warning_count += 1

                next_tick += self.interval

                if next_tick <= actual_time:
                    next_tick = actual_time + self.interval

        except asyncio.CancelledError:
            raise

    async def stop(self):
        """Stop monitoring safely."""

        self._running = False

        if self._monitor_task is not None:
            self._monitor_task.cancel()

            try:
                await self._monitor_task
            except asyncio.CancelledError:
                pass

            self._monitor_task = None

    def get_stats(self):
        """Return event loop and blocking detection statistics."""

        values = list(self.lag_history)

        if not values:
            return {
                "samples": 0,
                "average_lag_ms": 0,
                "maximum_lag_ms": 0,
                "warning_count": self.warning_count,
                "threshold_ms": self.threshold_ms,
                "blocking_report": self.blocking_detector.get_report(),
            }

        return {
            "samples": len(values),
            "average_lag_ms": round(mean(values), 2),
            "maximum_lag_ms": round(max(values), 2),
            "warning_count": self.warning_count,
            "threshold_ms": self.threshold_ms,
            "blocking_report": self.blocking_detector.get_report(),
        }
