
import asyncio
import threading
import time

from profiler.monitors.event_loop import EventLoopMonitor
from profiler.monitors.thread_monitor import ThreadMonitor
from profiler.collectors.thread_collector import ThreadCollector
from profiler.processors.stack_processor import StackProcessor
from profiler.analyzers.thread_analyzer import ThreadAnalyzer
from profiler.collectors.async_collector import AsyncCollector
from profiler.analyzers.async_analyzer import AsyncAnalyzer


def test_thread_diagnostics():
    print("\n========== THREAD DIAGNOSTICS ==========")

    monitor = ThreadMonitor()
    collector = ThreadCollector()
    processor = StackProcessor()
    analyzer = ThreadAnalyzer()

    stop_worker = threading.Event()

    def worker():
        while not stop_worker.is_set():
            time.sleep(0.1)

    worker_thread = threading.Thread(
        target=worker,
        name="Integration-Test-Worker"
    )

    worker_thread.start()

    try:
        monitored = monitor.get_stats()
        collected = collector.collect()
        processed = processor.process(collected)
        report = analyzer.analyze(processed)

        print("Active threads:", monitored["active_threads"])
        print("Collected threads:", collected["total_threads"])

        for thread in report["analyzed_threads"]:
            print(
                f"Thread: {thread['name']} | "
                f"Function: {thread['current_function']} | "
                f"Frames: {thread['frame_count']}"
            )

        assert any(
            thread["name"] == "Integration-Test-Worker"
            for thread in report["analyzed_threads"]
        )

        print("THREAD DIAGNOSTICS: PASSED")

    finally:
        stop_worker.set()
        worker_thread.join(timeout=2)


async def test_async_diagnostics():
    print("\n========== ASYNCIO DIAGNOSTICS ==========")

    collector = AsyncCollector()
    analyzer = AsyncAnalyzer()

    async def sample_task():
        await asyncio.sleep(0.5)

    task = asyncio.create_task(
        sample_task(),
        name="Integration-Async-Task"
    )

    await asyncio.sleep(0.05)

    collected = collector.collect()
    report = analyzer.analyze(collected)

    print("Total tasks:", report["total_tasks"])
    print("Pending tasks:", report["pending_tasks"])

    for task_info in report["analyzed_tasks"]:
        print(
            f"Task: {task_info['name']} | "
            f"Coroutine: {task_info['coroutine']} | "
            f"Status: {task_info['status']}"
        )

    assert any(
        task_info["name"] == "Integration-Async-Task"
        for task_info in report["analyzed_tasks"]
    )

    await task

    print("ASYNCIO DIAGNOSTICS: PASSED")


async def test_event_loop_and_blocking_detection():
    print("\n========== EVENT LOOP & BLOCKING DETECTION ==========")

    monitor = EventLoopMonitor(
        interval=0.05,
        threshold_ms=50
    )

    await monitor.start()

    try:
        # Allow normal measurements first.
        await asyncio.sleep(0.2)

        # Deliberately block the event loop.
        time.sleep(0.25)

        # Allow the monitor to record the delay.
        await asyncio.sleep(0.2)

        report = monitor.get_stats()
        blocking_report = report["blocking_report"]

        print("Total samples:", report["samples"])
        print("Average lag:", report["average_lag_ms"], "ms")
        print("Maximum lag:", report["maximum_lag_ms"], "ms")
        print("Warning count:", report["warning_count"])
        print(
            "Possible blocking events:",
            blocking_report["possible_blocking_events"]
        )

        assert report["samples"] > 0
        assert report["maximum_lag_ms"] >= 50
        assert blocking_report["possible_blocking_events"] > 0

        print("EVENT LOOP & BLOCKING DETECTION: PASSED")

    finally:
        await monitor.stop()


async def main():
    test_thread_diagnostics()
    await test_async_diagnostics()
    await test_event_loop_and_blocking_detection()

    print("\n========================================")
    print("ALL DIAGNOSTICS INTEGRATION TESTS PASSED")
    print("========================================")


if __name__ == "__main__":
    asyncio.run(main())
