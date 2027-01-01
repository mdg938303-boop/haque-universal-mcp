# MCP Client Security Model

## Client identity

Each AI client should receive its own credential. Do not reuse one bearer token across unrelated clients. Credentials must be revocable and rotated independently.

## Scopes

Use least-privilege scopes. Initial read-only examples:

- `cpanel.read`
- `business.read`
- `mart.read`
- `router.read`
- `payments.read`

Write scopes are not enabled in Phase 01. Future write scopes must be separate and granted only after review.

## Sensitive data

Never return provider credentials, raw access tokens, passwords, private keys, full payment credentials or unnecessary customer personal data from MCP tools. Audit logs should record the client ID, tool name, timestamp, result and redacted error details only.

## Compatibility

A client must support remote MCP over Streamable HTTP and the server's authentication method. Product support can vary by app, plan, workspace policy and version. The same endpoint does not guarantee that every AI product can connect to it.
