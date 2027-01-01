# Create the separate Render service

This guide deploys the new gateway as a separate Render Web Service. It does not modify the existing cPanel MCP service.

## Repository and branch

- Repository: `mdg938303-boop/haque-universal-mcp`
- Branch: `phase-01-universal-gateway`
- New service name: `haque-universal-mcp-gateway`
- ASGI entrypoint: `app.gateway_main:app`
- Health check: `/health`
- MCP endpoint: `/mcp`

## Create the service in Render

1. Open the Render Dashboard and choose **New +** → **Web Service**.
2. Select the GitHub repository `mdg938303-boop/haque-universal-mcp`.
3. Set the branch to `phase-01-universal-gateway`.
4. Set the service name to `haque-universal-mcp-gateway`.
5. Choose **Python** runtime and the Free plan if available.
6. Set Build Command to `pip install -r requirements.txt`.
7. Set Start Command to `uvicorn app.gateway_main:app --host 0.0.0.0 --port $PORT`.
8. Set Health Check Path to `/health`.
9. Add environment variable `MCP_ACCESS_TOKEN` using Render's Generate Value option. Do not reuse the old service's token.
10. Leave the optional cPanel variables blank unless you intentionally want this new gateway to expose the existing read-only cPanel tools. If enabled, set `CPANEL_HOST`, `CPANEL_USERNAME`, and `CPANEL_API_TOKEN` as Render secrets.
11. Deploy the new service.

## Alternative: Blueprint

The repository includes `render-gateway.yaml` as a separate Blueprint specification. If using Render Blueprint creation, explicitly select this file as the Blueprint file path if the dashboard offers that option. Do not sync or replace the existing `render.yaml` service definition.

## Verify

After deployment, open the new service URL plus `/health`. It should return JSON with status `ok`. The MCP URL is the same service URL plus `/mcp`; connect only an MCP client that supports remote Streamable HTTP and bearer-token authentication.

## Important

- Do not edit, redeploy, or delete the existing cPanel MCP service.
- Keep the generated bearer token private. Do not paste it into chat or GitHub.
- Phase 01 is read-only. HAQUE AI BUSINESS OS, HAQUE MART, HAQUE ROUTER OS and HAQUE PAY adapters are shown as not configured until their own authenticated APIs and safe permissions are implemented.
- Render Free services may sleep. This is a development deployment, not a guaranteed always-on production endpoint.
- Do not enable public router management through this cloud gateway. Router access needs a separately secured local bridge.
