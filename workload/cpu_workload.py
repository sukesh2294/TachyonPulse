"""Small sustained CPU workload for demonstrating external sampling."""

import argparse
import math
import os
import time


def cpu_work(duration: float) -> None:
    """Spend CPU time in a repeatable Python loop for the requested duration."""
    deadline = time.monotonic() + duration
    while time.monotonic() < deadline:
        sum(value * value for value in range(10_000))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--duration",
        type=float,
        default=60.0,
        help="workload duration in seconds (default: 60)",
    )
    arguments = parser.parse_args()
    if not math.isfinite(arguments.duration) or arguments.duration <= 0:
        parser.error("--duration must be a positive, finite number")

    print(f"Workload PID: {os.getpid()}", flush=True)
    cpu_work(arguments.duration)


if __name__ == "__main__":
    main()