"""Offline tests for notifykit — webhook delivery is driven by MockTransport."""

from __future__ import annotations

import json

import httpx
from apikit import NO_RETRIES, ApiClient

from notifykit import (
    Level,
    MemoryChannel,
    Notification,
    Notifier,
    WebhookChannel,
)
from notifykit.channels import FunctionChannel


# --- helpers -------------------------------------------------------------
def mock_webhook(*, record=None, status=200, format="generic"):
    def handler(request):
        if record is not None and request.content:
            record.append(json.loads(request.content))
        return httpx.Response(status)

    client = ApiClient(client=httpx.Client(transport=httpx.MockTransport(handler)),
                       retry=NO_RETRIES)
    return WebhookChannel("https://hook.test", client=client, format=format)


# --- notifier core -------------------------------------------------------
def test_fans_out_to_all_channels():
    a, b = MemoryChannel("a"), MemoryChannel("b")
    results = Notifier(a, b).send("Hello", body="world", level=Level.SUCCESS)
    assert [r.ok for r in results] == [True, True]
    assert a.last.title == "Hello" and b.last.body == "world"


def test_string_is_coerced_to_notification():
    mem = MemoryChannel()
    Notifier(mem).error("Disk full", fields={"pct": 99})
    assert mem.last.level is Level.ERROR and mem.last.fields == {"pct": 99}


def test_one_channel_failing_does_not_stop_others():
    boom = FunctionChannel(lambda n: (_ for _ in ()).throw(RuntimeError("nope")), name="boom")
    mem = MemoryChannel("mem")
    results = Notifier(boom, mem).send("Ping")
    by_name = {r.channel: r for r in results}
    assert by_name["boom"].ok is False and "nope" in by_name["boom"].error
    assert by_name["mem"].ok is True            # still delivered
    assert mem.last.title == "Ping"


def test_min_level_filters_low_severity():
    mem = MemoryChannel()
    notifier = Notifier(mem, min_level=Level.WARNING)
    assert notifier.info("quiet") == []         # below threshold, skipped
    assert mem.sent == []
    notifier.error("loud")
    assert mem.last.title == "loud"


# --- webhook channel (over apikit) ---------------------------------------
def test_webhook_sends_generic_payload():
    record = []
    channel = mock_webhook(record=record)
    note = Notification("Down", body="HTTP 500", level=Level.ERROR, fields={"url": "x"})
    results = Notifier(channel).send(note)
    assert results[0].ok is True
    assert record[0] == note.to_dict()


def test_webhook_slack_format():
    record = []
    channel = mock_webhook(record=record, format="slack")
    Notifier(channel).send("Recovered", body="all good", level=Level.SUCCESS)
    text = record[0]["text"]
    assert "*Recovered*" in text and "all good" in text


def test_webhook_failure_is_isolated_and_reported():
    channel = mock_webhook(status=500)
    results = Notifier(channel).send("Down")
    assert results[0].ok is False
    assert "Error" in results[0].error          # apikit raised a ServerError


def test_unknown_webhook_format_rejected():
    import pytest
    with pytest.raises(ValueError):
        WebhookChannel("https://x", format="carrier-pigeon")
