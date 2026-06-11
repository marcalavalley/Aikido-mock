# Monarch Money MCP Server

An [MCP](https://modelcontextprotocol.io/) server that gives Claude **read-only**
access to your [Monarch Money](https://www.monarchmoney.com/) account so it can
answer questions about your finances:

- *"How much did I spend on restaurants last month?"*
- *"What's my net worth trend over the past year?"*
- *"Which subscriptions am I paying for?"*
- *"How is my budget tracking this month?"*

It is built on the community [`monarchmoney`](https://github.com/hammem/monarchmoney)
Python library (Monarch has no official public API). **No tool in this server
can modify your financial data** — everything is read-only by design.

## Tools

| Tool | What it answers |
|---|---|
| `get_accounts` | All accounts, balances, types, institutions |
| `get_transactions` | Transactions with date/search/account/category filters |
| `get_transaction_categories` | Your category list (for filtering) |
| `get_budgets` | Budgeted vs. actual per category |
| `get_cashflow` | Spending by category / merchant for a period |
| `get_cashflow_summary` | Income, expenses, savings rate for a period |
| `get_recurring_transactions` | Detected bills and subscriptions |
| `get_account_holdings` | Investment positions in an account |
| `get_account_history` | Daily balance history for one account |
| `get_net_worth_history` | Balance snapshots by account type over time |
| `get_institutions` | Linked institutions and sync status |

## Setup

Requires Python 3.10+. From this directory:

```bash
pip install -e .          # or: uv pip install -e .
```

### 1. Log in once

```bash
monarch-mcp-login
```

You'll be prompted for your Monarch email, password, and MFA code (if you have
2FA enabled). A session file is saved to `~/.monarch-mcp/session.pickle`
(permissions `600`) and reused on every server start — your password is never
stored, and no credentials go in your MCP config.

Monarch sessions are long-lived but do eventually expire; if the server starts
returning auth errors, just run `monarch-mcp-login` again.

Alternatives to the session file (checked in this order):

- `MONARCH_TOKEN` — an existing Monarch session token
- `MONARCH_EMAIL` / `MONARCH_PASSWORD` (+ optional `MONARCH_MFA_SECRET` TOTP
  secret) — the server logs in at startup
- `MONARCH_SESSION_FILE` — override the session file location

### 2. Connect it to Claude

**Claude Code** (CLI):

```bash
claude mcp add monarch-money -- monarch-mcp
```

**Claude Desktop** — add to `claude_desktop_config.json`
(Settings → Developer → Edit Config):

```json
{
  "mcpServers": {
    "monarch-money": {
      "command": "monarch-mcp"
    }
  }
}
```

If `monarch-mcp` isn't on the PATH Claude Desktop uses, point at the absolute
path (find it with `which monarch-mcp`), or use
`"command": "uv", "args": ["run", "--directory", "/path/to/monarch-mcp", "monarch-mcp"]`.

Restart Claude Desktop, then just ask it financial questions — it will call
the tools as needed.

> **Note on claude.ai (web):** the web app only supports *remote* MCP
> connectors (HTTP), not local stdio servers. Use Claude Desktop or Claude
> Code for this server, or follow the remote setup below.

## Remote setup (iPad / phone / claude.ai — no computer required)

The server also runs as a remote connector over HTTP, which the Claude iOS
app and claude.ai can use (Settings → Connectors; requires a Pro/Max/Team
plan). Everything below works from a browser on an iPad.

### 1. Deploy from GitHub

Use any host that deploys a Dockerfile straight from a GitHub repo through a
web dashboard — [Render](https://render.com) and [Railway](https://railway.app)
both work:

1. Sign in with GitHub and create a new **Web Service** from this repository.
2. Set the root directory to `monarch-mcp` (the Dockerfile is auto-detected).
3. Add these environment variables in the dashboard:

   | Variable | Value |
   |---|---|
   | `MCP_PATH_SECRET` | A long random string (32+ chars) — this is effectively the connector's password, since the URL is unguessable only if this is. Use a password manager's generator. |
   | `MONARCH_EMAIL` | Your Monarch Money login email |
   | `MONARCH_PASSWORD` | Your Monarch Money password |
   | `MONARCH_MFA_SECRET` | *(only if you use 2FA)* Your TOTP setup secret — see below |

4. Deploy. The host gives you a URL like `https://your-app.onrender.com`.

**About 2FA:** the server logs in non-interactively, so email-code 2FA won't
work. If your Monarch account uses an authenticator app, supply the TOTP
*setup secret* (the string behind the QR code) as `MONARCH_MFA_SECRET`. If
you didn't save it, re-enable 2FA in Monarch's web app on your iPad and copy
the secret during setup.

### 2. Add the connector in Claude

In the Claude app (or claude.ai) → Settings → Connectors → **Add custom
connector**, with the URL:

```
https://your-app.onrender.com/<your MCP_PATH_SECRET>/mcp
```

Done — ask Claude financial questions from any device.

### Remote security checklist

- The secret path is the only access control — treat the full URL like a
  password and make `MCP_PATH_SECRET` genuinely random.
- Your Monarch credentials live in the hosting provider's env-var store;
  use a dedicated strong password for Monarch and a host account with 2FA.
- The connector remains read-only regardless — worst case for a leaked URL
  is someone reading your financial data, not moving money.
- Prefer the local setup if you ever do get a Mac/PC; it keeps credentials
  off third-party infrastructure entirely.

## Security notes

- **Read-only:** the server intentionally exposes no create/update/delete
  operations.
- **Local credentials:** your session token stays in a `600`-permission file
  in your home directory and is never written to the repo or MCP config.
- **Your data goes to the model:** answers require sending the fetched
  financial data to Claude as tool results — same trust model as pasting a
  statement into the chat.
- **Unofficial API:** this uses Monarch's private GraphQL API via the
  `monarchmoney` library; Monarch could change or restrict it at any time.
