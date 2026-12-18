
import asyncio
from collections import deque


class BlockingDetector:
    """
    Detects suspicious event loop delays.

    This detector identifies possible blocking behavior
    by measuring event loop scheduling delays.
    """

    def __init__(self, threshold_ms=50, history_size=100):
        if threshold_ms < 0:
            raise ValueError("threshold_ms cannot be negative")

        if history_size <= 0:
            raise ValueError("history_size must be greater than zero")

        self.threshold_ms = threshold_ms
        self.history = deque(maxlen=history_size)
        self.detection_count = 0

    def record_lag(self, lag_ms):
        """Record an event loop lag measurement."""

        if lag_ms < 0:
            raise ValueError("lag_ms cannot be negative")

        is_suspicious = lag_ms >= self.threshold_ms

        result = {
            "lag_ms": round(lag_ms, 2),
            "threshold_ms": self.threshold_ms,
            "possible_blocking": is_suspicious,
        }

        self.history.append(result)

        if is_suspicious:
            self.detection_count += 1

        return result

    def get_report(self):
        """Return a summary of possible blocking events."""

        return {
            "threshold_ms": self.threshold_ms,
            "total_samples": len(self.history),
            "possible_blocking_events": self.detection_count,
            "recent_events": list(self.history),
        }
