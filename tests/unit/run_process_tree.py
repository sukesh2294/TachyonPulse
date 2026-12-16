
import json

from profiler.collectors.process_tree import get_process_tree

if __name__ == "__main__":
    pid = int(input("Enter process PID: "))

    try:
        result = get_process_tree(pid)

        print(json.dumps(result, indent=4))

    except (ValueError, ProcessLookupError, PermissionError) as error:
        print("Error:", error)