"""Low-allocation helpers for converting Python frames to stack records."""

from types import FrameType
from typing import TypedDict


class FrameInfo(TypedDict):
    """Serializable details for one Python frame."""

    function: str
    filename: str
    line_number: int
    module: str


def extract_frame(frame: FrameType) -> FrameInfo:
    """Extract the useful, serialization-safe details from a frame."""
    code = frame.f_code
    return {
        "function": code.co_name,
        "filename": code.co_filename,
        "line_number": frame.f_lineno,
        "module": str(frame.f_globals.get("__name__", "unknown")),
    }


def extract_stack(
    frame: FrameType, max_depth: int | None = None
) -> list[FrameInfo]:
    """Return a readable outermost-to-innermost stack for ``frame``."""
    if max_depth is not None and (
        isinstance(max_depth, bool)
        or not isinstance(max_depth, int)
        or max_depth <= 0
    ):
        raise ValueError("max_depth must be a positive integer or None.")

    stack: list[FrameInfo] = []
    current: FrameType | None = frame
    while current is not None and (
        max_depth is None or len(stack) < max_depth
    ):
        stack.append(extract_frame(current))
        current = current.f_back

    stack.reverse()
    return stack


def format_stack(stack: list[FrameInfo]) -> str:
    """Render extracted frames in a compact, familiar traceback format."""
    return "\n".join(
        f'  File "{frame["filename"]}", line {frame["line_number"]}, '
        f'in {frame["function"]}'
        for frame in stack
    )
