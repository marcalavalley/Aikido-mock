"""Authentication helpers shared by the server and the login CLI.

Credential resolution order:
1. MONARCH_TOKEN env var (a Monarch session token)
2. A saved session file (created by `monarch-mcp-login`)
3. MONARCH_EMAIL + MONARCH_PASSWORD env vars (plus optional MONARCH_MFA_SECRET
   for TOTP-based accounts)
"""

import os

from monarchmoney import MonarchMoney

DEFAULT_SESSION_FILE = os.path.expanduser("~/.monarch-mcp/session.pickle")


def session_file_path() -> str:
    return os.environ.get("MONARCH_SESSION_FILE", DEFAULT_SESSION_FILE)


class NotAuthenticatedError(RuntimeError):
    pass


async def build_client() -> MonarchMoney:
    """Return an authenticated MonarchMoney client or raise NotAuthenticatedError."""
    session_file = session_file_path()
    mm = MonarchMoney(session_file=session_file)

    token = os.environ.get("MONARCH_TOKEN")
    if token:
        mm.set_token(token)
        return mm

    if os.path.exists(session_file):
        mm.load_session(session_file)
        return mm

    email = os.environ.get("MONARCH_EMAIL")
    password = os.environ.get("MONARCH_PASSWORD")
    if email and password:
        os.makedirs(os.path.dirname(session_file), exist_ok=True)
        await mm.login(
            email=email,
            password=password,
            mfa_secret_key=os.environ.get("MONARCH_MFA_SECRET"),
            use_saved_session=False,
            save_session=True,
        )
        return mm

    raise NotAuthenticatedError(
        "No Monarch Money credentials found. Run `monarch-mcp-login` once to "
        "create a session, or set MONARCH_TOKEN (or MONARCH_EMAIL + "
        "MONARCH_PASSWORD) in the environment."
    )
