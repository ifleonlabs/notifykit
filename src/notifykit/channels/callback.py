"""A channel backed by any callable — the simplest way to add custom delivery."""

from __future__ import annotations

from typing import Callable

from ..models import Notification


class FunctionChannel:
    def __init__(self, func: Callable[[Notification], None], *, name: str = "function") -> None:
        self.name = name
        self._func = func

    def send(self, notification: Notification) -> None:
        self._func(notification)
