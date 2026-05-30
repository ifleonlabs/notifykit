# notifykit

A small, **channel-agnostic notifications toolkit**. Build a `Notifier`, point it at one or more channels (webhook, console, in-memory, or your own), and `send` — one call fans out to every channel, and one channel failing never stops the others.

This is **project #13** in a progressive Python series — an **engine part** that is itself built from a lower engine part: its `WebhookChannel` delivers over **[apikit](https://github.com/ifleonlabs/apikit)**, so webhook sends get timeout + retry/backoff for free.

```toml
[tool.uv.sources]
apikit = { git = "https://github.com/ifleonlabs/apikit" }   # notifykit builds on it
```

## Install

```bash
git clone https://github.com/ifleonlabs/notifykit.git
cd notifykit
uv sync
```

## Use it

```python
from notifykit import Notifier, ConsoleChannel, WebhookChannel, Level

notifier = Notifier(
    ConsoleChannel(),
    WebhookChannel("https://hooks.slack.com/services/…", format="slack"),
)

notifier.error("Service down", body="api.example.com returned 503", fields={"latency_ms": 1200})
notifier.success("Recovered", body="api.example.com is back")
```

`send` returns one `DeliveryResult` per channel and **never raises**, so a flaky webhook can't take down your app:

```python
results = notifier.send("Heads up", level=Level.WARNING)
for r in results:
    print(r.channel, "ok" if r.ok else r.error)
```

## Channels

| Channel | Delivery |
|---|---|
| `ConsoleChannel` | prints to a stream (stdout by default) |
| `WebhookChannel(url, format=…)` | POSTs JSON via apikit; `format` is `"generic"`, `"slack"`, or a callable |
| `MemoryChannel` | records sent notifications (great for tests) |
| `FunctionChannel(fn)` | calls your own function |

Any object with a `name` and a `send(notification)` method is a valid channel (it's a `Protocol`), so adding email, SMS, Discord, etc. is a few lines.

### Webhook payloads

```python
WebhookChannel(url)                       # {"title","body","level","fields","source"}
WebhookChannel(url, format="slack")       # {"text": "*Title*\n…"}
WebhookChannel(url, format=my_formatter)  # my_formatter(notification) -> dict
```

## Severity & filtering

Notifications carry a `Level` (`info` / `success` / `warning` / `error`). A notifier can drop anything below a threshold:

```python
Notifier(webhook, min_level=Level.WARNING)   # info/success are skipped
```

## Notification

```python
from notifykit import Notification, Level

Notification(
    title="Disk almost full",
    body="/dev/sda1 at 96%",
    level=Level.WARNING,
    fields={"host": "web-1", "pct": 96},   # structured context for rich channels
    source="diskwatch",
)
```

## Development

```bash
uv sync
uv run pytest        # offline — webhook delivery is mocked via httpx.MockTransport
```

## Project layout

```
notifykit/
├── pyproject.toml          # depends on apikit (from GitHub)
├── src/notifykit/
│   ├── models.py           # Notification + Level
│   ├── notifier.py         # Notifier (fan-out + error isolation)
│   └── channels/
│       ├── base.py         # the Channel protocol
│       ├── console.py
│       ├── memory.py
│       ├── callback.py
│       └── webhook.py      # POSTs via apikit
└── tests/
```

## License

MIT
