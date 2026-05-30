"""The Channel protocol: anything that can deliver a Notification."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from ..models import Notification


@runtime_checkable
class Channel(Protocol):
    """A delivery destination. ``name`` labels it in dispatch results."""

    name: str

    def send(self, notification: Notification) -> None:
        """Deliver the notification, or raise on failure."""
        ...
