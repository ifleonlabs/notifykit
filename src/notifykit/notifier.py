"""The Notifier: fan a notification out to many channels, isolating failures.

One channel raising must not stop the others, and the caller needs to know what
got through — so :meth:`send` never raises; it returns a result per channel.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .channels.base import Channel
from .models import Level, Notification, as_notification


@dataclass
class DeliveryResult:
    channel: str
    ok: bool
    error: str | None = None


class Notifier:
    def __init__(self, *channels: Channel, min_level: Level = Level.INFO) -> None:
        self.channels: list[Channel] = list(channels)
        self.min_level = min_level

    def add(self, channel: Channel) -> "Notifier":
        self.channels.append(channel)
        return self

    def send(self, notification: Notification | str, **kwargs: Any) -> list[DeliveryResult]:
        """Deliver to every channel. Returns one result per channel; never raises.

        Channels are skipped when the notification is below ``min_level``.
        """
        note = as_notification(notification, **kwargs)
        if _rank(note.level) < _rank(self.min_level):
            return []

        results: list[DeliveryResult] = []
        for channel in self.channels:
            try:
                channel.send(note)
                results.append(DeliveryResult(channel.name, True))
            except Exception as exc:  # isolate: one channel's failure is contained
                results.append(DeliveryResult(channel.name, False, f"{type(exc).__name__}: {exc}"))
        return results

    # Convenience helpers for the common levels.
    def info(self, title: str, **kw): return self.send(title, level=Level.INFO, **kw)
    def success(self, title: str, **kw): return self.send(title, level=Level.SUCCESS, **kw)
    def warning(self, title: str, **kw): return self.send(title, level=Level.WARNING, **kw)
    def error(self, title: str, **kw): return self.send(title, level=Level.ERROR, **kw)


_ORDER = [Level.INFO, Level.SUCCESS, Level.WARNING, Level.ERROR]


def _rank(level: Level) -> int:
    # SUCCESS sits alongside INFO for thresholding (both are "not a problem").
    return {Level.INFO: 0, Level.SUCCESS: 0, Level.WARNING: 1, Level.ERROR: 2}[level]
