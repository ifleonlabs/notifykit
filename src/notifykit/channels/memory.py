"""An in-memory channel that just records what it was sent — ideal for tests."""

from __future__ import annotations

from ..models import Notification


class MemoryChannel:
    def __init__(self, name: str = "memory") -> None:
        self.name = name
        self.sent: list[Notification] = []

    def send(self, notification: Notification) -> None:
        self.sent.append(notification)

    @property
    def last(self) -> Notification | None:
        return self.sent[-1] if self.sent else None
