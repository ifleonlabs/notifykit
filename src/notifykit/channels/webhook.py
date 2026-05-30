"""A webhook channel that POSTs notifications as JSON — delivered via apikit,
so it inherits apikit's timeout and retry/backoff behavior.

Two payload formats are built in:

- ``"generic"`` — the notification's own dict (``title``/``body``/``level``/…)
- ``"slack"``   — a Slack-compatible ``{"text": ...}`` body
"""

from __future__ import annotations

from typing import Any, Callable

from apikit import ApiClient

from ..models import Level, Notification

_SLACK_EMOJI = {
    Level.INFO: ":information_source:",
    Level.SUCCESS: ":white_check_mark:",
    Level.WARNING: ":warning:",
    Level.ERROR: ":rotating_light:",
}


def generic_payload(n: Notification) -> dict[str, Any]:
    return n.to_dict()


def slack_payload(n: Notification) -> dict[str, Any]:
    emoji = _SLACK_EMOJI.get(n.level, "")
    text = f"{emoji} *{n.title}*"
    if n.body:
        text += f"\n{n.body}"
    if n.fields:
        text += "\n" + "\n".join(f"• {k}: {v}" for k, v in n.fields.items())
    return {"text": text.strip()}


_FORMATS: dict[str, Callable[[Notification], dict]] = {
    "generic": generic_payload,
    "slack": slack_payload,
}


class WebhookChannel:
    def __init__(self, url: str, *, format: str = "generic", name: str = "webhook",
                 client: ApiClient | None = None, headers: dict[str, str] | None = None) -> None:
        if format not in _FORMATS and not callable(format):
            raise ValueError(f"unknown format {format!r}; use one of {sorted(_FORMATS)}")
        self.url = url
        self.name = name
        self._format = format if callable(format) else _FORMATS[format]
        self._headers = headers
        # Inject a client in tests; otherwise apikit builds a real one.
        self._client = client or ApiClient()

    def send(self, notification: Notification) -> None:
        payload = self._format(notification)
        # raise_for_status (apikit's default) turns a 4xx/5xx into an ApiError,
        # which the Notifier records as that channel failing.
        self._client.post(self.url, json=payload, headers=self._headers)

    def close(self) -> None:
        self._client.close()
