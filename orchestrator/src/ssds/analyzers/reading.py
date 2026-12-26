"""Reading product content always gives a value, the same for every caller (Manual §25.4 T1; Phase H reading H7R2)."""

from __future__ import annotations

import functools
import inspect
import sys
from collections.abc import Callable
from typing import Any

#: The stack every reading gets, whatever its caller already uses: Python's default limit, so what parsed before does.
ALLOWANCE = 1000


def total(failed: Callable[..., Any]) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Decorates a function that is given a product file's bytes. Any exception it raises gives ``failed(error, ...)``
    with the call's own arguments, in the function's order whether or not the caller named them: the function's result
    for a file with a syntax error. ``MemoryError`` alone passes, since it says nothing of the content. The recursion
    limit belongs to the interpreter, not to a thread; SSDS starts no thread."""

    def decorate(read: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(read)
        def reading(*args: Any, **kwargs: Any) -> Any:
            depth, frame = 0, sys._getframe()
            while frame is not None:
                depth, frame = depth + 1, frame.f_back
            before = sys.getrecursionlimit()
            sys.setrecursionlimit(depth + ALLOWANCE)
            try:
                return read(*args, **kwargs)
            except MemoryError:
                raise
            except Exception as error:
                call = inspect.signature(read).bind(*args, **kwargs)
                return failed(error, *call.args, **call.kwargs)
            finally:
                sys.setrecursionlimit(before)
        return reading
    return decorate


__all__ = ["total"]
