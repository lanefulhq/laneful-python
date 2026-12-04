# Laneful Python examples

Copy `env.example` to `.env` and fill in your values.

Email sending uses `LanefulClient` with your sending host (`LANEFUL_BASE_URL`) and a
`send_only` key. Domain, unsubscribe-group, and analytics examples use `LanefulOrgClient`
with the organization API host (`LANEFUL_ORG_BASE_URL`, default `https://api.laneful.net`)
and an `api_only` key (`LANEFUL_ORG_AUTH_TOKEN`). A `full_access` key works for both.

## Run locally

```bash
cp env.example .env
# edit .env

python mail_settings_example.py
python domains_example.py
python unsubscribe_groups_example.py
python analytics_example.py
python webhook_example.py
```

## Examples

| Script | Description |
|--------|-------------|
| `mail_settings_example.py` | Sandbox send with `from_header`, tracking, and mail settings |
| `domains_example.py` | List, create, verify, and update sending domains |
| `unsubscribe_groups_example.py` | Create, update, and list unsubscribe groups |
| `analytics_example.py` | Spam-ratio radar, Google Postmaster, and Microsoft SNDS |
| `webhook_example.py` | Webhook receiver: verifies the signature and logs single or batch events |

## Environment variables

| Variable | Description |
|----------|-------------|
| `LANEFUL_BASE_URL` | Send host (`https://your-subdomain.z1.send.dev.laneful.net`) |
| `LANEFUL_AUTH_TOKEN` | `send_only` or `full_access` API key for the mail examples |
| `LANEFUL_FROM_EMAIL` | Verified sender address |
| `LANEFUL_TO_EMAILS` | Comma-separated recipients |
| `LANEFUL_ORG_BASE_URL` | Organization API host (`https://api.laneful.net`) |
| `LANEFUL_ORG_AUTH_TOKEN` | `api_only` or `full_access` API key for the org API examples |
| `LANEFUL_WORKSPACE_ID` | Workspace ID for org API examples |
| `LANEFUL_WEBHOOK_SECRET` | Webhook signing secret for `webhook_example.py` |
| `PORT` | Port for `webhook_example.py` (default 8000) |
