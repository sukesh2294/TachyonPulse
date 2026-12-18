
import asyncio
import threading

from profiler.monitors.event_loop import EventLoopMonitor
from profiler.monitors.thread_monitor import ThreadMonitor
from profiler.collectors.thread_collector import ThreadCollector
from profiler.processors.stack_processor import StackProcessor
from profiler.analyzers.thread_analyzer import ThreadAnalyzer
from profiler.collectors.async_collector import AsyncCollector
from profiler.analyzers.async_analyzer import AsyncAnalyzer


def test_multiple_threads():
    print("\n========== MULTIPLE THREAD TEST ==========")

    stop_event = threading.Event()
    workers = []

    def worker():
        stop_event.wait(timeout=5)

    try:
        for number in range(3):
            thread = threading.Thread(
                target=worker,
                name=f"Edge-Worker-{number}"
            )
            workers.append(thread)
            thread.start()

        monitor = ThreadMonitor()
        collector = ThreadCollector()
        processor = StackProcessor()
        analyzer = ThreadAnalyzer()

        stats = monitor.get_stats()
        collected = collector.collect()
        processed = processor.process(collected)
        report = analyzer.analyze(processed)

        print("Active threads:", stats["active_threads"])
        print("Collected threads:", collected["total_threads"])

        worker_names = {
            thread["name"]
            for thread in report["analyzed_threads"]
        }

        for number in range(3):
            assert f"Edge-Worker-{number}" in worker_names

        print("All three worker threads detected.")
        print("MULTIPLE THREAD TEST: PASSED")

    finally:
        stop_event.set()

        for thread in workers:
            thread.join(timeout=2)

    assert not any(thread.is_alive() for thread in workers)
    print("All worker threads stopped successfully.")


async def test_multiple_async_tasks():
    print("\n========== MULTIPLE ASYNC TASK TEST ==========")

    collector = AsyncCollector()
    analyzer = AsyncAnalyzer()

    async def sample_task():
        await asyncio.sleep(0.5)

    tasks = [
        asyncio.create_task(
            sample_task(),
            name=f"Edge-Async-Task-{number}"
        )
        for number in range(3)
    ]

    try:
        await asyncio.sleep(0.05)

        collected = collector.collect()
        report = analyzer.analyze(collected)

        print("Total collected tasks:", report["total_tasks"])
        print("Pending tasks:", report["pending_tasks"])

        task_names = {
            task["name"]
            for task in report["analyzed_tasks"]
        }

        for number in range(3):
            assert f"Edge-Async-Task-{number}" in task_names

        print("All three asyncio tasks detected.")
        print("MULTIPLE ASYNC TASK TEST: PASSED")

    finally:
        await asyncio.gather(*tasks)


async def test_monitor_restart():
    print("\n========== MONITOR RESTART TEST ==========")

    monitor = EventLoopMonitor(
        interval=0.02,
        threshold_ms=1000
    )

    await monitor.start()
    await asyncio.sleep(0.12)
    await monitor.stop()

    first_samples = monitor.get_stats()["samples"]

    print("Samples after first run:", first_samples)

    await monitor.start()
    await asyncio.sleep(0.12)
    await monitor.stop()

    second_samples = monitor.get_stats()["samples"]

    print("Samples after second run:", second_samples)

    assert first_samples > 0
    assert second_samples > first_samples

    print("Monitor restarted successfully.")
    print("MONITOR RESTART TEST: PASSED")


async def main():
    test_multiple_threads()
    await test_multiple_async_tasks()
    await test_monitor_restart()

    print("\n========================================")
    print("ALL DIAGNOSTICS EDGE TESTS PASSED")
    print("========================================")


if __name__ == "__main__":
    asyncio.run(main())
