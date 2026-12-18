
import asyncio
import traceback


class AsyncCollector:
    """
    Collects information about asyncio tasks
    running on the current event loop.
    """

    def collect(self):
        """Collect details of unfinished asyncio tasks."""

        loop = asyncio.get_running_loop()
        current_task = asyncio.current_task()

        tasks = asyncio.all_tasks(loop)
        task_details = []

        for task in tasks:
            coroutine = task.get_coro()

            stack_trace = []

            for frame in task.get_stack(limit=10):
                stack_trace.extend(
                    traceback.format_list(
                        traceback.extract_stack(frame)
                    )
                )

            task_details.append({
                "name": task.get_name(),
                "coroutine": getattr(
                    coroutine,
                    "__qualname__",
                    type(coroutine).__name__
                ),
                "done": task.done(),
                "cancelled": task.cancelled(),
                "cancellation_requested": task.cancelling() > 0,
                "is_current_task": task is current_task,
                "stack_trace": stack_trace,
            })

        return {
            "total_tasks": len(task_details),
            "tasks": task_details,
        }
