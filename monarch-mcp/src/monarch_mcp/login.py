"""One-time interactive login that saves a reusable Monarch Money session.

Run `monarch-mcp-login`, enter your email/password (and MFA code if your
account has 2FA enabled), and a session file is written to
~/.monarch-mcp/session.pickle. The MCP server picks it up automatically on
every subsequent start — no credentials need to live in your MCP config.
"""

import asyncio
import getpass
import os

from monarchmoney import MonarchMoney, RequireMFAException

from .auth import session_file_path


async def _login() -> None:
    session_file = session_file_path()
    os.makedirs(os.path.dirname(session_file), exist_ok=True)

    email = input("Monarch Money email: ").strip()
    password = getpass.getpass("Monarch Money password: ")

    mm = MonarchMoney(session_file=session_file)
    try:
        await mm.login(
            email=email,
            password=password,
            use_saved_session=False,
            save_session=False,
        )
    except RequireMFAException:
        code = input("MFA code (from your authenticator app or email): ").strip()
        await mm.multi_factor_authenticate(email, password, code)

    mm.save_session(session_file)
    os.chmod(session_file, 0o600)
    print(f"\nLogin successful. Session saved to {session_file}")
    print("The monarch-mcp server will now authenticate automatically.")


def main() -> None:
    asyncio.run(_login())


if __name__ == "__main__":
    main()
