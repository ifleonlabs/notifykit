"""The Notification data type and its severity levels."""

from __future__ import annotations

import enum
from dataclasses import dataclass, field
from typing import Any


class Level(str, enum.Enum):
    INFO = "info"
    SUCCESS = "success"
    WARNING = "warning"
    ERROR = "error"

    def __str__(self) -> str:
        return self.value


@dataclass
class Notification:
    """A message to deliver, independent of any particular channel."""

    title: str
    body: str = ""
    level: Level = Level.INFO
    fields: dict[str, Any] = field(default_factory=dict)  # extra structured context
    source: str | None = None                             # who/what emitted it

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "body": self.body,
            "level": self.level.value,
            "fields": self.fields,
            "source": self.source,
        }


def as_notification(value: Notification | str, **kwargs: Any) -> Notification:
    """Coerce a string (or pass through a Notification) into a Notification."""
    if isinstance(value, Notification):
        return value
    return Notification(title=value, **kwargs)
