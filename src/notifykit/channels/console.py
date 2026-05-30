"""A channel that writes notifications to a stream (stdout by default)."""

from __future__ import annotations

import sys
from typing import TextIO

from ..models import Level, Notification

_PREFIX = {
    Level.INFO: "[i]",
    Level.SUCCESS: "[ok]",
    Level.WARNING: "[warn]",
    Level.ERROR: "[err]",
}


class ConsoleChannel:
    def __init__(self, *, stream: TextIO | None = None, name: str = "console") -> None:
        self.name = name
        self._stream = stream or sys.stdout

    def send(self, notification: Notification) -> None:
        prefix = _PREFIX.get(notification.level, "[i]")
        line = f"{prefix} {notification.title}"
        if notification.body:
            line += f" — {notification.body}"
        if notification.fields:
            extras = " ".join(f"{k}={v}" for k, v in notification.fields.items())
            line += f"  ({extras})"
        print(line, file=self._stream)
