# HAQUE UNIVERSAL MCP

Secure, read-only first MCP bridge for a cPanel account, with a small web status page.

## Current phase
- Streamable HTTP MCP endpoint at `/mcp`
- Bearer-token protection for MCP requests
- Dashboard status endpoint protected by `x-dashboard-key`
- Initial read-only tools: account summary, domains, databases, file listing (allowlisted directories), SSL host information
- cPanel API token is read only from server environment variables; never commit it

## Deploy to Render
1. Create a Render Web Service from this repository.
2. Set `CPANEL_HOST` to the cPanel hostname only (without https:// or port).
3. Set `CPANEL_USERNAME` and `CPANEL_API_TOKEN` in Render Environment.
4. Set strong private values for `MCP_ACCESS_TOKEN` and `DASHBOARD_ACCESS_KEY`.
5. Deploy and check `/health`.

## Universal MCP client connection

This server uses the MCP Streamable HTTP transport. Use the same server endpoint with any client that supports **remote MCP over Streamable HTTP** and custom HTTP authorization headers.

- Server endpoint: `https://YOUR-SERVICE.onrender.com/mcp`
- Transport: `Streamable HTTP`
- Authentication header: `Authorization: Bearer YOUR_MCP_ACCESS_TOKEN`

Generic remote-MCP configuration shape (adapt the field names to the AI client; clients do not all use the same settings format):

```json
{
  "url": "https://YOUR-SERVICE.onrender.com/mcp",
  "headers": {
    "Authorization": "Bearer YOUR_MCP_ACCESS_TOKEN"
  }
}
```

Replace the example URL with the actual Render service URL. Keep the token private. Do not put it in a public repository, prompt, screenshot, or shared configuration file.

Potential clients include ChatGPT, Claude, Gemini-based tools, Cursor, and other MCP-compatible apps, **only where the particular product/version/plan supports remote Streamable HTTP MCP and the required authentication method**. Some products require an admin to enable connectors or use a different setup flow. A generic JSON snippet is not guaranteed to be directly pasteable into every client.

## Security
- Never paste cPanel tokens into chat, source code, GitHub, or screenshots.
- Use a dedicated cPanel API token with the minimum required privileges.
- This initial release is read-only. No file edits, deletion, database changes, backups, or restore actions are exposed.
- Keep the Render service private to trusted MCP clients and rotate credentials if exposed.

## Important
cPanel UAPI module/function availability can vary by hosting provider and cPanel version. Validate each read-only tool against the BDUSP account before relying on its output. This is an initial integration build, not a verified production deployment.
