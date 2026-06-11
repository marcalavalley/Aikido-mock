"""Monarch Money MCP server.

Exposes read-only tools over your Monarch Money account so an MCP client
(Claude Desktop, Claude Code, etc.) can answer questions about your accounts,
transactions, budgets, cashflow, and net worth. No tool in this server can
modify your financial data.
"""

import json
import os
from typing import Any, Optional

from mcp.server.fastmcp import FastMCP
from monarchmoney import MonarchMoney

from .auth import build_client

mcp = FastMCP("monarch-money")

_client: Optional[MonarchMoney] = None


async def _mm() -> MonarchMoney:
    global _client
    if _client is None:
        _client = await build_client()
    return _client


def _dump(data: Any) -> str:
    return json.dumps(data, indent=2, default=str)


@mcp.tool()
async def get_accounts() -> str:
    """List all accounts in Monarch Money with their current balances, types
    (checking, savings, credit, investment, loan, etc.), and linked institutions.
    Use this first to get account IDs for other tools."""
    return _dump(await (await _mm()).get_accounts())


@mcp.tool()
async def get_transactions(
    limit: int = 100,
    offset: int = 0,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    search: Optional[str] = None,
    account_ids: Optional[list[str]] = None,
    category_ids: Optional[list[str]] = None,
) -> str:
    """Get transactions, newest first. Dates are YYYY-MM-DD. Use `search` for
    free-text matching on merchant/description, and `account_ids` /
    `category_ids` (from get_accounts / get_transaction_categories) to filter.
    Page with limit/offset for large result sets."""
    kwargs: dict[str, Any] = {"limit": limit, "offset": offset}
    if start_date:
        kwargs["start_date"] = start_date
    if end_date:
        kwargs["end_date"] = end_date
    if search:
        kwargs["search"] = search
    if account_ids:
        kwargs["account_ids"] = account_ids
    if category_ids:
        kwargs["category_ids"] = category_ids
    return _dump(await (await _mm()).get_transactions(**kwargs))


@mcp.tool()
async def get_transaction_categories() -> str:
    """List all transaction categories (and their groups) configured in
    Monarch Money. Returns category IDs usable as filters in get_transactions."""
    return _dump(await (await _mm()).get_transaction_categories())


@mcp.tool()
async def get_budgets(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> str:
    """Get budgets with budgeted vs. actual amounts per category. Dates are
    YYYY-MM-DD; omit them for Monarch's default budget window (current month
    plus surrounding months)."""
    kwargs: dict[str, Any] = {}
    if start_date:
        kwargs["start_date"] = start_date
    if end_date:
        kwargs["end_date"] = end_date
    return _dump(await (await _mm()).get_budgets(**kwargs))


@mcp.tool()
async def get_cashflow(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: int = 100,
) -> str:
    """Get cashflow broken down by category, category group, and merchant for
    the given date range (YYYY-MM-DD). Good for 'where did my money go' style
    questions."""
    kwargs: dict[str, Any] = {"limit": limit}
    if start_date:
        kwargs["start_date"] = start_date
    if end_date:
        kwargs["end_date"] = end_date
    return _dump(await (await _mm()).get_cashflow(**kwargs))


@mcp.tool()
async def get_cashflow_summary(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> str:
    """Get total income, expenses, and savings (with savings rate) for the
    given date range (YYYY-MM-DD). Use for high-level 'how much did I save
    last month' questions."""
    kwargs: dict[str, Any] = {}
    if start_date:
        kwargs["start_date"] = start_date
    if end_date:
        kwargs["end_date"] = end_date
    return _dump(await (await _mm()).get_cashflow_summary(**kwargs))


@mcp.tool()
async def get_recurring_transactions(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> str:
    """List recurring transactions / upcoming bills and subscriptions that
    Monarch has detected, with expected amounts and due dates."""
    kwargs: dict[str, Any] = {}
    if start_date:
        kwargs["start_date"] = start_date
    if end_date:
        kwargs["end_date"] = end_date
    return _dump(await (await _mm()).get_recurring_transactions(**kwargs))


@mcp.tool()
async def get_account_holdings(account_id: str) -> str:
    """Get investment holdings (tickers, quantities, values) for a brokerage
    or retirement account. Get the account_id from get_accounts."""
    return _dump(await (await _mm()).get_account_holdings(int(account_id)))


@mcp.tool()
async def get_account_history(account_id: str) -> str:
    """Get the daily balance history for one account. Get the account_id from
    get_accounts. Useful for charting growth of a specific account."""
    return _dump(await (await _mm()).get_account_history(int(account_id)))


@mcp.tool()
async def get_net_worth_history(
    start_date: str,
    timeframe: str = "month",
) -> str:
    """Get net worth over time: balance snapshots aggregated by account type
    since start_date (YYYY-MM-DD). timeframe is 'month' or 'year'. Sum assets
    minus liabilities per period to compute net worth."""
    return _dump(
        await (await _mm()).get_account_snapshots_by_type(
            start_date=start_date, timeframe=timeframe
        )
    )


@mcp.tool()
async def get_institutions() -> str:
    """List financial institutions linked to Monarch Money and their
    connection status. Useful for diagnosing stale or broken account syncs."""
    return _dump(await (await _mm()).get_institutions())


def main() -> None:
    transport = os.environ.get("MCP_TRANSPORT", "stdio")
    if transport == "http":
        # Remote mode for claude.ai / mobile: serve streamable HTTP on a
        # secret path so only clients that know the full URL can connect.
        secret = os.environ.get("MCP_PATH_SECRET")
        if not secret or len(secret) < 16:
            raise SystemExit(
                "MCP_TRANSPORT=http requires MCP_PATH_SECRET (a random string, "
                "16+ chars) — generate one with: python3 -c "
                "\"import secrets; print(secrets.token_urlsafe(32))\""
            )
        mcp.settings.host = "0.0.0.0"
        mcp.settings.port = int(os.environ.get("PORT", "8000"))
        mcp.settings.streamable_http_path = f"/{secret}/mcp"
        mcp.run(transport="streamable-http")
    else:
        mcp.run()


if __name__ == "__main__":
    main()
