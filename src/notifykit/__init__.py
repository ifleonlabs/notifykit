"""notifykit — a small, channel-agnostic notifications toolkit.

Send a Notification to one or more channels through a Notifier; webhook
delivery rides on apikit (retries/timeout included).
"""

from .channels import (
    Channel,
    ConsoleChannel,
    FunctionChannel,
    MemoryChannel,
    WebhookChannel,
    generic_payload,
    slack_payload,
)
from .models import Level, Notification
from .notifier import DeliveryResult, Notifier

__version__ = "0.1.0"

__all__ = [
    "Notifier",
    "DeliveryResult",
    "Notification",
    "Level",
    "Channel",
    "MemoryChannel",
    "ConsoleChannel",
    "FunctionChannel",
    "WebhookChannel",
    "generic_payload",
    "slack_payload",
]
