
class AsyncAnalyzer:
    """
    Analyses collected asyncio task information.
    """

    def analyze(self, collected_data):
        """Generate a summary of asyncio tasks."""

        tasks = collected_data.get("tasks", [])

        analyzed_tasks = []
        findings = []

        for task in tasks:
            if task.get("cancelled"):
                status = "cancelled"
            elif task.get("done"):
                status = "completed"
            elif task.get("cancellation_requested"):
                status = "cancellation_requested"
            else:
                status = "pending"

            task_info = {
                "name": task.get("name"),
                "coroutine": task.get("coroutine"),
                "status": status,
                "is_current_task": task.get("is_current_task", False),
                "stack_trace": task.get("stack_trace", []),
            }

            analyzed_tasks.append(task_info)

            if status == "cancellation_requested":
                findings.append({
                    "task": task.get("name"),
                    "severity": "info",
                    "message": "Task has a cancellation request."
                })

        return {
            "total_tasks": len(tasks),
            "pending_tasks": sum(
                1 for task in analyzed_tasks
                if task["status"] in (
                    "pending",
                    "cancellation_requested"
                )
            ),
            "completed_tasks": sum(
                1 for task in analyzed_tasks
                if task["status"] == "completed"
            ),
            "cancelled_tasks": sum(
                1 for task in analyzed_tasks
                if task["status"] == "cancelled"
            ),
            "analyzed_tasks": analyzed_tasks,
            "findings": findings,
        }
