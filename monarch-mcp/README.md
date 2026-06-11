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
> Code for this server, or host it behind an HTTP transport if you need web
> access.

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
