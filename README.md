# Laneful Python Client

A Python client library for the [Laneful API](https://laneful.com/docs/sending-email/), providing easy email sending capabilities with support for templates, attachments, tracking, and webhooks. 

[![Python Version](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

## Installation

The library supports flexible installation options:

```bash
# Default installation (sync client only)
pip install laneful

# Add async support to existing sync installation
pip install laneful[async] 

# Async-only (no sync dependencies)
pip install laneful[async-only]

# Explicit sync support (same as default)
pip install laneful[sync]

# Full support (both sync and async)
pip install laneful[all]
```

## Quick Start

### Synchronous Usage

```bash
pip install laneful  # Default installation
```

```python
from laneful import LanefulClient, Email, Address

# Initialize the sync client
client = LanefulClient(
    base_url="https://custom-endpoint.send.laneful.net",
    auth_token="your-auth-token"
)

# Create an email
email = Email(
    from_address=Address(email="sender@example.com", name="Your Name"),
    to=[Address(email="recipient@example.com", name="Recipient Name")],
    subject="Hello from Laneful",
    text_content="This is a test email.",
    html_content="<h1>This is a test email.</h1>",
)

# Send the email
response = client.send_email(email)
print(f"Email sent successfully: {response.status}")
```

### Asynchronous Usage

```bash
pip install laneful[async]  # Add async to sync
# OR
pip install laneful[async-only]  # Pure async, no sync deps
```

```python
import asyncio
from laneful import AsyncLanefulClient, Email, Address

async def send_email_async():
    # Initialize the async client
    async with AsyncLanefulClient(
        base_url="https://custom-endpoint.send.laneful.net",
        auth_token="your-auth-token"
    ) as client:
        # Create an email
        email = Email(
            from_address=Address(email="sender@example.com", name="Your Name"),
            to=[Address(email="recipient@example.com", name="Recipient Name")],
            subject="Hello from Laneful (Async)",
            text_content="This is an async test email.",
            html_content="<h1>This is an async test email.</h1>",
        )
        
        # Send the email
        response = await client.send_email(email)
        print(f"Email sent successfully: {response.status}")

# Run the async function
asyncio.run(send_email_async())
```

## Features

- ✅ Send single or multiple emails
- ✅ Support for plain text and HTML content  
- ✅ Email templates with dynamic data
- ✅ File attachments
- ✅ Email tracking (opens, clicks, unsubscribes)
- ✅ Visible `from_header` and request-level `mail_settings`
- ✅ Custom headers
- ✅ Scheduled sending
- ✅ Webhook handling and signature verification
- ✅ Domain management (list, create, verify, update email track, delete)
- ✅ Unsubscribe groups
- ✅ Deliverability analytics (spam-ratio radar, Google Postmaster, Microsoft SNDS)
- ✅ Reply-to addresses
- ✅ Context manager support
- ✅ Type hints and mypy support
- ✅ Comprehensive error handling

## API Reference

### Creating Clients

Laneful has two APIs on different hosts, and each takes its own kind of API key, so the SDK has two clients,
each with an async version (`AsyncLanefulClient` and `AsyncLanefulOrgClient`):

| Client | Host | API key type | Use it for |
| --- | --- | --- | --- |
| `LanefulClient` | your account's sending host, e.g. `https://your-endpoint.send.laneful.net` | `send_only` or `full_access` | sending email |
| `LanefulOrgClient` | `https://api.laneful.net` | `api_only`, `read_only` or `full_access` | workspaces, lanes, tracks, domains, unsubscribe groups, webhooks, suppressions, API keys, usage and analytics |

Only a `full_access` key works with both. An organization API key scoped to one workspace can only call that
workspace's endpoints; the organization-wide ones (workspaces, lanes, tracks, usage and analytics) need a key for
the whole organization.

A `read_only` key can call only the methods that read (GET), and can't read a webhook's signing
secret; anything else is rejected with a 403.

```python
from laneful import LanefulClient, LanefulOrgClient

client = LanefulClient(sending_base_url, send_key)
org = LanefulOrgClient(org_key)  # https://api.laneful.net
```

`LanefulOrgClient(auth_token, base_url=..., timeout=..., verify_ssl=...)` takes `base_url` to point it at
another host, such as a test server.

#### Upgrading from 1.x

2.0 moves every organization method (domains, unsubscribe groups, analytics and the rest) from `LanefulClient`
and `AsyncLanefulClient` to `LanefulOrgClient` and `AsyncLanefulOrgClient`. Sending is unchanged. Replace
`LanefulClient("https://api.laneful.net", key)` with `LanefulOrgClient(key)`.

#### Synchronous Client

```python
from laneful import LanefulClient

client = LanefulClient(
    base_url="https://custom-endpoint.send.laneful.net",
    auth_token="your-auth-token",
    timeout=30.0,  # Optional: request timeout in seconds
    verify_ssl=True  # Optional: SSL verification
)
```

#### Asynchronous Client

```python
from laneful import AsyncLanefulClient

# Method 1: Using async context manager (recommended)
async with AsyncLanefulClient(
    base_url="https://custom-endpoint.send.laneful.net",
    auth_token="your-auth-token",
    timeout=30.0,  # Optional: request timeout in seconds
    verify_ssl=True  # Optional: SSL verification
) as client:
    # Use client here
    pass

# Method 2: Manual session management
client = AsyncLanefulClient(base_url, auth_token)
try:
    # Use client here
    pass
finally:
    await client.close()
```

#### Email

```python
from laneful import Email, Address, Attachment, TrackingSettings

email = Email(
    from_address=Address(email="sender@example.com", name="Sender"),
    to=[Address(email="recipient@example.com", name="Recipient")],
    subject="Email Subject",
    text_content="Plain text content",  # Optional
    html_content="<h1>HTML content</h1>",  # Optional
    cc=[Address(email="cc@example.com")],  # Optional
    bcc=[Address(email="bcc@example.com")],  # Optional
    reply_to=Address(email="reply@example.com"),  # Optional
    attachments=[],  # Optional: List of Attachment objects
    headers={"X-Custom": "value"},  # Optional
    template_id="template-123",  # Optional: for template emails
    template_data={"name": "John"},  # Optional: template variables
    send_time=1640995200,  # Optional: Unix timestamp for scheduling
    tracking=TrackingSettings(opens=True, clicks=True),  # Optional
    webhook_data={"user_id": "123"},  # Optional: custom webhook data
    from_header=Address(email="newsletter@example.com", name="Newsletter"),  # Optional
)
```

### Sending Emails

#### Single Email (Sync)

```python
from laneful import MailSettings

response = client.send_email(
    email,
    MailSettings(sandbox_mode=True, return_message_ids=True),
)
print(f"Status: {response.status}")
print(f"Message ID: {response.message_id}")
print(f"Message IDs: {response.message_ids}")
```

Set `skip_suppressions` to send even to addresses on the workspace's bounce and unsubscribe suppression lists, for senders that keep their own suppression list. Sandbox mode skips validation of the emails and the API key, and returning message IDs needs exactly one recipient per email. A send that fails with HTTP 408 may already have been partly accepted: retry it with the same idempotency key.

#### Duplicate Send Protection

Pass an `idempotency_key` (1 to 36 bytes) and reuse it when you retry a send, for example after a timeout. The client does not retry on its own.

```python
from laneful import MailSettings

settings = MailSettings(idempotency_key=f"order-{order_id}")
response = client.send_email(email, settings)
```

Laneful remembers a key per organization for one hour. A repeated request with the same key gets status `accepted` with no message IDs and sends nothing, even if the emails differ, so use a new key for every distinct send. Detection is best effort. A request that fails with HTTP 500 doesn't keep its key, so a retry with it is processed as a new request: before resending after a 500, check your webhook events (a `request` event means Laneful accepted the email). Sandbox mode requests are not deduplicated.

#### Single Email (Async)

```python
response = await client.send_email(email)
print(f"Status: {response.status}")
print(f"Message ID: {response.message_id}")
```

#### Multiple Emails (Sync)

```python
emails = [email1, email2, email3]
responses = client.send_emails(emails)

for i, response in enumerate(responses):
    print(f"Email {i+1} status: {response.status}")
```

#### Multiple Emails (Async)

```python
emails = [email1, email2, email3]
responses = await client.send_emails(emails)

for i, response in enumerate(responses):
    print(f"Email {i+1} status: {response.status}")
```

### Bulk Email Sending

For sending multiple emails at once, use the `send_emails` method:

```python
from laneful import LanefulClient, Email, Address

client = LanefulClient("https://custom-endpoint.send.laneful.net", "your-auth-token")

emails = [
    Email(from_address=Address(email="sender@example.com"), 
          to=[Address(email="user1@example.com")], subject="Hello User 1"),
    Email(from_address=Address(email="sender@example.com"), 
          to=[Address(email="user2@example.com")], subject="Hello User 2"),
]

responses = client.send_emails(emails)
```

#### Concurrent Email Sending (Async Only)

```python
import asyncio

async with AsyncLanefulClient(base_url, auth_token) as client:
    # Send multiple emails concurrently
    tasks = [client.send_email(email) for email in emails]
    responses = await asyncio.gather(*tasks)
    
    print(f"Sent {len(responses)} emails concurrently!")
```

#### Context Managers

```python
# Sync context manager
with LanefulClient(base_url, auth_token) as client:
    response = client.send_email(email)
    print(f"Email sent: {response.status}")
# Client session automatically closed

# Async context manager  
async with AsyncLanefulClient(base_url, auth_token) as client:
    response = await client.send_email(email)
    print(f"Email sent: {response.status}")
# Client session automatically closed
```

## Examples

### Template Email

```python
from laneful import Email, Address, LanefulClient

client = LanefulClient("https://custom-endpoint.send.laneful.net", "your-auth-token")

email = Email(
    from_address=Address(email="sender@example.com"),
    to=[Address(email="user@example.com")],
    subject="Welcome!",
    template_id="11",
    template_data={
        "name": "John Doe",
        "company": "Acme Corp",
        "activation_link": "https://example.com/activate?token=abc123"
    },
)

response = client.send_email(email)
```

### Email with Attachments

```python
import base64
from laneful import Attachment, Email, Address, LanefulClient

client = LanefulClient("https://custom-endpoint.send.laneful.net", "your-auth-token")

# Prepare attachment (base64 encoded content)
with open("document.pdf", "rb") as f:
    content = base64.b64encode(f.read()).decode()

email = Email(
    from_address=Address(email="sender@example.com"),
    to=[Address(email="user@example.com")],
    subject="Document Attached",
    text_content="Please find the document attached.",
    attachments=[
        Attachment(
            file_name="document.pdf",
            content=content,
            content_type="application/pdf",
            inline_id="123",
        )
    ],
)

response = client.send_email(email)
```

### Scheduled Email

```python
import time

from laneful import Email, Address, LanefulClient

client = LanefulClient("https://custom-endpoint.send.laneful.net", "your-auth-token")

# Schedule email to be sent 1 hour from now
send_time = int(time.time()) + 3600

email = Email(
    from_address=Address(email="sender@example.com"),
    to=[Address(email="user@example.com")],
    subject="Scheduled Email",
    text_content="This email was scheduled.",
    send_time=send_time,
)

response = client.send_email(email)
```

### Email with Tracking

```python
from laneful import TrackingSettings, Address, LanefulClient, Email

client = LanefulClient("https://custom-endpoint.send.laneful.net", "your-auth-token")

email = Email(
    from_address=Address(email="sender@example.com"),
    to=[Address(email="user@example.com")],
    subject="Tracked Email",
    html_content='<h1>Tracked Email</h1><a href="https://example.com">Click me</a>',
    tracking=TrackingSettings(
        opens=True,
        clicks=True,
        unsubscribes=True,
        unsubscribe_group_id=123,
        # ignored if unsubscribe_group_id is set
        unsubscribe_group_name="Newsletters",
    ),
)

# Sync
response = client.send_email(email)
```

### AsyncIO support

```python
import asyncio
from laneful import AsyncLanefulClient
  
async def send_emails_async(emails):
    async with AsyncLanefulClient("https://custom-endpoint.send.laneful.net", "your-auth-token") as client:
        tasks = [client.send_email(email) for email in emails]
        return await asyncio.gather(*tasks)

```

## Domain, unsubscribe groups, and analytics

These endpoints are on `LanefulOrgClient` (or `AsyncLanefulOrgClient`), which calls the organization API host
with an `api_only`, `read_only` or `full_access` key:

```python
from laneful import LanefulOrgClient

org = LanefulOrgClient("your-org-api-key")
```

### Unsubscribe groups

```python
from laneful import ListUnsubscribeGroupsParams

groups = org.list_unsubscribe_groups(42, ListUnsubscribeGroupsParams(limit=50))
created = org.create_unsubscribe_group(42, "Newsletters")
updated = org.update_unsubscribe_group(42, created.unsubscribe_group_id, "Weekly Newsletters")
```

### Domains

```python
from laneful import CreateDomainRequest, ListDomainsParams, UpdateDomainRequest

listing = org.list_domains(42, ListDomainsParams(limit=50))
domain = org.create_domain(
    42,
    CreateDomainRequest(domain="mydomain.com", tracking="tracking", return_path="return-path"),
)
domain = org.get_domain(42, "mydomain.com")
domain = org.verify_domain(42, "mydomain.com")

# Set the email track; pass "" to clear it, or omit email_track_id to leave it unchanged
domain = org.update_domain(
    42,
    "mydomain.com",
    UpdateDomainRequest(email_track_id="e59f0a35-05bc-4516-b585-c06f69c3e67e"),
)

org.delete_domain(42, "mydomain.com")
```

### Deliverability analytics

```python
from laneful import (
    ListDomainSpamRatioRadarParams,
    ListGooglePostmasterSpamReportsParams,
    ListSndsReportsParams,
)

radar = org.list_domain_spam_ratio_radar(
    ListDomainSpamRatioRadarParams(
        workspace_ids=[1, 2],
        domain="example.com",
        start_date="2026-09-01",
        end_date="2026-09-08",
    )
)

postmaster = org.list_google_postmaster_spam_reports(
    ListGooglePostmasterSpamReportsParams(domain="example.com")
)

snds = org.list_snds_reports(ListSndsReportsParams(ip="203.0.113.5"))
```

### Workspaces, lanes, tracks, webhooks, suppressions and API keys

`LanefulOrgClient` covers the whole Organization API. Lanes are sending paths (a dedicated IP or your own SMTP relay), tracks group lanes, and an API key sends through a track. Webhooks are limited to 5 per workspace; creating one returns its signing secret, and updating one replaces it whole, so a batch mode or transformation type you leave out resets to `false` and `laneful`. A new API key's secret is only returned when it is created. For a relay lane, TLS on means TLS from the start of the connection (implicit TLS, usually port 465); leave it off for STARTTLS (usually port 587).

```python
from laneful import ApiKeyRequest, CreateTrackRequest, ListBouncesParams, RelayLane, TimeSeriesParams, WebhookConfigRequest

ws = org.create_workspace("Marketing")

lane_id = org.create_relay_lane(
    "Relay", RelayLane(hostname="smtp.example.com", username="user", password="secret", port=465, use_tls=True)
)
track = org.create_track(CreateTrackRequest(title="Transactional", lane_ids=[lane_id]))

hook = org.create_webhook(
    ws.workspace_id,
    WebhookConfigRequest(webhook_url="https://example.com/hooks/laneful", event_types=["bounce", "drop"]),
)
print(hook.signing_secret)  # verify payloads with it

key = org.create_api_key(ws.workspace_id, ApiKeyRequest(name="Backend", track_id=track.track_id))
print(key.key)  # only returned now

bounces = org.list_bounces(ws.workspace_id, ListBouncesParams(email="user@example.com"))
org.delete_bounces(ws.workspace_id, ["user@example.com"])
org.delete_unsubscribes(ws.workspace_id, ["user@example.com"])

stats = org.get_email_stats(TimeSeriesParams(granularity="day"))
fleet = org.list_domain_fleet_radar()
depth = org.get_queue_depth()
```

`AsyncLanefulOrgClient` has the same methods.

Email stats count events on the UTC day they happened, so a day can show more deliveries than sends. The domain fleet radar ranks every sending domain by deliverability health (worst first), and queue depth (enterprise only) shows mail waiting for delivery per track and mailbox provider. `verify_domain` now returns each required DNS record with its status (`verified`, `missing`, `invalid` or `multiple_records`); it fails with 429 when checks are rate limited and 503 when DNS lookups are unavailable, so retry those later.


## Webhook Handling

The library provides comprehensive webhook handling for email events:

```python
from laneful.webhooks import WebhookHandler, WebhookEvent

# Initialize webhook handler
handler = WebhookHandler(webhook_secret="your-webhook-secret")

# Register event handlers by event name: request, delivery, open, click,
# drop, spam_complaint, unsubscribe, bounce (or WebhookEventType members)
@handler.on("delivery")
def handle_delivered(event: WebhookEvent):
    print(f"Email {event.message_id} delivered to {event.email}")

@handler.on("open")
def handle_opened(event: WebhookEvent):
    print(f"Email {event.message_id} opened by {event.email}")

@handler.on("click")
def handle_clicked(event: WebhookEvent):
    print(f"Link clicked: {event.data['url']}")

@handler.on("bounce")
def handle_bounced(event: WebhookEvent):
    kind = "hard" if event.data.get("is_hard") else "soft"
    print(f"{kind} bounce for {event.email}: {event.data.get('code')}")

# In your web framework's request handler: verify the raw request body
# (bytes or str, not re-serialized JSON), then process a single event or a batch
signature = request_headers.get("x-webhook-signature")
if not signature or not handler.verify_signature(request_body, signature):
    raise PermissionError("Invalid webhook signature")  # answer 401
handler.process_webhook(request_body)
```

See [`examples/webhook_example.py`](examples/webhook_example.py) for a runnable receiver.

`verify_signature` returns `False` for every payload when the handler was created without a secret. Event types this SDK doesn't know yet are passed through, not rejected, so register handlers only for the ones you need.

Every event has `id`, `event_type`, `email`, `message_id`, `lane_id`, `tag`, `timestamp` and `metadata` (the `webhook_data` sent with the email). Event-specific fields such as `url`, `client_ip`, `is_hard`, `code` and `reason` are in `event.data`. `id` is unique per event and stays the same when Laneful delivers the event again on retry or in a batch, so use it to skip events you have already processed.

Temporary delivery failures (deferrals) are sent as `bounce` events with `is_hard: false` while Laneful keeps retrying for up to 72 hours.

The old `email.*` event names (`email.delivered`, `email.opened` and so on) and the `WebhookEventType.EMAIL_*` members are deprecated. They still work, mapped to the real event names, and will be removed in 2.0.

## Error Handling

The library provides specific exception types:

```python
from laneful.exceptions import LanefulError, LanefulAPIError, LanefulAuthError

try:
    response = client.send_email(email)
except LanefulAuthError:
    print("Authentication failed - check your token")
except LanefulAPIError as e:
    print(f"API error: {e.message} (status: {e.status_code})")
except LanefulError as e:
    print(f"Client error: {e.message}")
```

## Development
### Running Tests

```bash
# Run tests
pytest

# Run tests with coverage
pytest --cov=laneful

# Run type checking
mypy laneful/

# Run linting
ruff check laneful/
black --check laneful/
```

### Code Formatting

```bash
# Format code
black laneful/ tests/
isort laneful/ tests/

# Check formatting
ruff check laneful/
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Support

- 📖 [Documentation](https://github.com/lanefulhq/laneful-python#readme)
- 🐛 [Bug Reports](https://github.com/lanefulhq/laneful-python/issues)
