# HAQUE UNIVERSAL MCP — Gateway Blueprint

## Product direction

HAQUE UNIVERSAL MCP is the central, remote MCP gateway for the user's HAQUE projects. One MCP endpoint will expose explicitly enabled tools from connected project adapters to compatible AI clients.

This repository already contains a read-only cPanel MCP integration. Preserve it as the first adapter; do not replace it or silently expand its permissions.

## Goals

- One remote MCP endpoint using MCP Streamable HTTP.
- Support multiple MCP clients with separately revocable credentials.
- Connect project APIs through adapters rather than giving the MCP server direct access to every project's database.
- Start read-only; add write tools only behind per-tool scopes and confirmation/approval rules.
- Keep all provider and project credentials server-side and encrypted.
- Work with MCP-compatible AI clients where their product, plan, and authentication support allow remote Streamable HTTP MCP.

## Initial project adapters

| Adapter | Initial scope | Notes |
| --- | --- | --- |
| cPanel | Read-only account, domain, database, file-list and SSL diagnostics | Existing adapter; retain allowlists |
| HAQUE AI BUSINESS OS | Planned read-only business/page/order/product summaries | Requires its own authenticated API |
| HAQUE MART | Planned product/order summaries | Do not assume the ecommerce API exists until verified |
| HAQUE ROUTER OS | Planned status/diagnostics | LAN-only router operations must not be exposed to a public cloud gateway |
| HAQUE PAY | Planned read-only transaction/status summaries | No payment initiation or credential exposure in the first release |

Adapters are optional and independently configurable. An unconfigured adapter must report as unavailable without breaking other tools.

## Architecture

1. **MCP transport layer** — FastMCP Streamable HTTP endpoint at `/mcp`.
2. **Authentication layer** — separate client credentials, secure comparison, revocation and rotation. Start with scoped bearer tokens; add OAuth 2.1 authorization only when needed and supported by clients.
3. **Authorization layer** — scopes such as `cpanel.read`, `business.read`, `business.write`, `router.read`, `payments.read`. Deny by default.
4. **Tool registry** — namespaced tools (for example `cpanel.list_domains`, `business.get_orders`) with descriptions that state read/write effects.
5. **Adapter layer** — typed clients for each project API. No cross-project database access.
6. **Audit layer** — log client ID, tool name, timestamp, outcome and redacted metadata. Never log tokens, API keys, payment secrets or full customer data.
7. **Admin configuration** — manage connected adapters, client credentials, scopes, status and audit history.

## Safety policy

- Default all new tools to read-only.
- Any write operation requires an explicit write scope.
- High-impact operations (publishing a post, sending a message, changing stock, cancelling an order, initiating a payment, router configuration) must require an explicit confirmation workflow or be excluded.
- Never expose raw Facebook access tokens, AI keys, cPanel API tokens, payment credentials or router passwords as MCP tool output.
- Apply per-client rate limits and request size limits.
- Verify Meta webhook signatures in the Business OS adapter, not in the generic MCP gateway.
- Do not expose private LAN router controls from a public Render service. Router adapter must use a separately secured local agent/tunnel and remain disabled until designed.
- Treat tool arguments and external API responses as untrusted data.

## Phase 01 — foundation

### Deliverables
- Preserve existing cPanel read-only adapter.
- Add gateway configuration and adapter registry interfaces.
- Add client identity and scope model (persistent storage in a later migration if current deployment has no database).
- Add health/capabilities reporting that distinguishes configured from unavailable adapters.
- Add structured, redacted audit logging.
- Add automated tests for authentication, authorization, tool registration and cPanel allowlists.
- Document Render environment variables and safe MCP client setup.

### Acceptance criteria
- Existing cPanel read-only tools continue to work.
- An unauthenticated MCP request is rejected.
- A client cannot call a tool outside its granted scopes.
- Revoking a client credential prevents subsequent calls.
- Missing optional adapter credentials do not crash the service.
- Health endpoints do not disclose secrets or sensitive account data.
- No write-capable tool is exposed in Phase 01.

## Later phases

- Phase 02: admin dashboard for client credentials, scopes, adapter status and audit logs.
- Phase 03: HAQUE AI BUSINESS OS adapter (read-only first).
- Phase 04: HAQUE MART and other project adapters, subject to verified APIs.
- Phase 05: carefully scoped write tools with confirmations and approval workflows.
- Phase 06: optional OAuth 2.1 and broader MCP client compatibility testing.

## Deployment notes

- Keep secrets in Render environment variables or a managed secret store; never commit them.
- Render free services may sleep and are not suitable for guaranteed always-on business-critical automation.
- Use a persistent database for revocation, client scopes and audit history before production multi-client use.
- The example endpoint in documentation is illustrative until the deployed Render URL is verified.
