
import psutil

def get_process_tree(pid: int) -> dict:
    """
    Return the parent and child process relationships.
    """

    if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0:
        raise ValueError("PID must be a positive integer.")

    try:
        root = psutil.Process(pid)

        def build_tree(process):
            try:
                with process.oneshot():
                    node = {
                        "pid": process.pid,
                        "name": process.name(),
                        "status": process.status(),
                        "children": [],
                    }

                children = process.children(recursive=False)

                for child in children:
                    node["children"].append(build_tree(child))

                return node

            except psutil.NoSuchProcess:
                return {
                    "pid": process.pid,
                    "name": "Exited during inspection",
                    "children": [],
                }

            except psutil.AccessDenied:
                return {
                    "pid": process.pid,
                    "name": "Access denied",
                    "children": [],
                }

        parent_pid = root.ppid()

        try:
            parent = psutil.Process(parent_pid)
            parent_info = {
                "pid": parent.pid,
                "name": parent.name(),
            }
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            parent_info = None

        return {
            "parent": parent_info,
            "process_tree": build_tree(root),
        }

    except psutil.NoSuchProcess:
        raise ProcessLookupError(f"PID {pid} does not exist.")

    except psutil.AccessDenied:
        raise PermissionError(f"Access denied for PID {pid}.")