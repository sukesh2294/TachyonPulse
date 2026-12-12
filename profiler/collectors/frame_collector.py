
import traceback

def extract_frame(frame):
    """Extract useful information from a Python frame."""

    code = frame.f_code

    return {
        "function": code.co_name,
        "filename": code.co_filename,
        "line_number": frame.f_lineno,
        "module": frame.f_globals.get("__name__", "unknown")
    }

def extract_stack(frame):
    """Extract complete call stack."""

    stack = []

    current = frame

    while current is not None:

        stack.append(extract_frame(current))

        current = current.f_back

    return list(reversed(stack))