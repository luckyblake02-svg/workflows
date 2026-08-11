# Workflows

Python automation scripts that bridge security and IT tooling — turning manual processes into automatic ticket creation and change tracking. Both scripts run as lightweight Flask webhooks or pollers and integrate with Freshservice as the ticketing backend.

---

## Scripts

### `keepAware_Requester.py` — KeepAware × Freshservice URL Unblock Requests

When KeepAware blocks a URL for a user, this script automatically polls the KeepAware API for `request`-type events and converts them into Freshservice service catalog items — creating a structured unblock request ticket without any manual analyst intervention.

**How it works:**

1. Authenticates to [Thycotic Secret Server](https://docs.delinea.com/online-help/secret-server/) via OAuth2 to retrieve the KeepAware API credentials securely (never hardcoded).
2. Exchanges the client ID and secret for a KeepAware bearer token via `cloud.awarefilter.com`.
3. Polls the KeepAware `/v1/api/events` endpoint and finds the first `request`-type event.
4. Derives the user's display name from their email address and submits a Freshservice service catalog item with the blocked URL and an "Unblock" action in the custom fields.
5. Updates the created ticket with the correct group and category via a follow-up `PUT`.

> **Note:** A webhook-based version is partially implemented but not yet complete. The commented-out section at the top of the script handles HMAC-SHA256 signature verification of incoming KeepAware webhooks and rate limiting via `flask-limiter`. This would replace the polling model with push-based event delivery.

**Requirements:**

- Python 3.x
- `requests`
- `delinea-secret-server` (for Secret Server integration)
- Thycotic/Delinea Secret Server instance with a secret containing KeepAware client ID and secret
- Freshservice instance with a service catalog item configured for URL unblock requests

**Configuration:**

| Placeholder | Description |
|---|---|
| `https://secretserver.domain.com/SecretServer` | Your Secret Server base URL |
| `<variable>` | Secret Server API account username |
| `<password>` | Environment variable name storing the API account password |
| `id` (in `get_secret`) | ID of the secret containing KeepAware credentials |
| `secret['items'][3]['itemValue']` / `[4]` | Indices of the client ID and secret within the secret's items array |
| `https://domain.freshservice.com` | Your Freshservice subdomain |
| Service catalog item `id` in the URL | ID of the Freshservice catalog item for URL unblock requests |
| `group_id` in `upd_body` | Freshservice group ID to assign tickets to |

**Origin:**

This integration was written to fill a gap in KeepAware's native Freshservice support. After building and deploying it internally, the code was shared with the KeepAware team, who used it as the foundation for their official Freshservice connector.

---

### `codeChg.py` — Forgejo Pull Request → Freshservice Change Request

A Flask webhook listener that receives Forgejo pull request events and automatically creates a corresponding Freshservice ticket, routed to the right requester and agent based on the PR author's identity.

**How it works:**

1. Listens on `/webhook` (POST) for Forgejo pull request payloads.
2. On `opened` or `reopened` actions, extracts the PR owner, repo name, PR URL, submitting user, and title from the payload.
3. Derives email addresses for both the repo owner and PR author from their Forgejo display names.
4. Looks up both users in Freshservice by email — one as the requester, one as the assigned agent.
5. Creates a Freshservice ticket with the PR URL as the description, a composed subject line (`<PR title> - <repo> from <author>`), and a 5-day window from the current time as an implied SLA reference.
6. Returns `200 created` for handled events and `200 ignored` for all others.

**Requirements:**

- Python 3.x
- `flask`
- `requests`
- Forgejo instance with webhook support enabled on the target repo(s)
- Freshservice instance with agents and requesters matching the email convention used in your Forgejo display names

**Configuration:**

| Placeholder | Description |
|---|---|
| `@domain.com` | Email domain appended to Forgejo display names to form addresses |
| `https://domain.freshservice.com` | Your Freshservice subdomain |
| `<api_key>` | Freshservice API key (appears in `req_id`, `age_id`, and `create_cr`) |
| `<group id>` | Freshservice group ID to assign change request tickets to |
| `workspace_id` | Freshservice workspace ID (currently hardcoded to `2`) |

**Deployment:**

The script runs as a Flask app on port `5000`. Point your Forgejo repository webhook at `http://<host>:5000/webhook` with the `pull_request` event trigger enabled. For production use, run behind a reverse proxy (nginx, Caddy) with TLS.

---

## License

GPL-3.0 — see [LICENSE](LICENSE) for details.
