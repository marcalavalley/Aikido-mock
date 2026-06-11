FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .

# Remote-connector mode. Required env vars (set in your host's dashboard):
#   MCP_PATH_SECRET  - long random string; the connector URL becomes
#                      https://<your-app>/<secret>/mcp
#   MONARCH_EMAIL / MONARCH_PASSWORD (+ MONARCH_MFA_SECRET if 2FA is TOTP)
ENV MCP_TRANSPORT=http
CMD ["monarch-mcp"]
