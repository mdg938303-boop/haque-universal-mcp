"""Separate Universal MCP Gateway entrypoint.

This service is intentionally independent from app.main and the existing cPanel
MCP deployment. Phase 01 exposes safe discovery and read-only cPanel tools only.
"""
import os
import secrets
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastmcp import FastMCP

from app.cpanel import CPanelClient

mcp = FastMCP("HAQUE UNIVERSAL MCP GATEWAY")


def _cpanel_configured() -> bool:
    return all(os.getenv(k) for k in ("CPANEL_HOST", "CPANEL_USERNAME", "CPANEL_API_TOKEN"))


@mcp.tool
def gateway_status() -> dict[str, Any]:
    """Show enabled project adapters and safe connection status. Never returns secrets."""
    return {
        "gateway": "HAQUE UNIVERSAL MCP",
        "phase": "phase-01",
        "transport": "streamable-http",
        "adapters": [
            {
                "name": "cpanel",
                "configured": _cpanel_configured(),
                "mode": "read-only",
                "available_tools": [
                    "cpanel_account_summary",
                    "cpanel_list_domains",
                    "cpanel_list_databases",
                    "cpanel_ssl_installed_hosts",
                ] if _cpanel_configured() else [],
            },
            {"name": "haque_ai_business_os", "configured": False, "mode": "disabled_until_api_verified", "available_tools": []},
            {"name": "haque_mart", "configured": False, "mode": "disabled_until_api_verified", "available_tools": []},
            {"name": "haque_router_os", "configured": False, "mode": "disabled_until_secure_local_bridge", "available_tools": []},
            {"name": "haque_pay", "configured": False, "mode": "disabled_read_only_adapter_planned", "available_tools": []},
        ],
        "writes_enabled": False,
    }


@mcp.tool
def cpanel_account_summary() -> dict[str, Any]:
    """Read basic cPanel account/server information. Read-only; requires cPanel adapter configuration."""
    if not _cpanel_configured():
        return {"available": False, "reason": "cPanel adapter is not configured."}
    return {"available": True, "account": CPanelClient().call("ServerInformation", "get_information")}


@mcp.tool
def cpanel_list_domains() -> dict[str, Any]:
    """List domains attached to the configured cPanel account. Read-only."""
    if not _cpanel_configured():
        return {"available": False, "reason": "cPanel adapter is not configured."}
    return {"domains": CPanelClient().call("DomainInfo", "list_domains")}


@mcp.tool
def cpanel_list_databases() -> dict[str, Any]:
    """List MySQL databases attached to the configured cPanel account. Read-only."""
    if not _cpanel_configured():
        return {"available": False, "reason": "cPanel adapter is not configured."}
    return {"databases": CPanelClient().call("Mysql", "list_databases")}


@mcp.tool
def cpanel_ssl_installed_hosts() -> dict[str, Any]:
    """Read SSL host information from the configured cPanel account. Read-only."""
    if not _cpanel_configured():
        return {"available": False, "reason": "cPanel adapter is not configured."}
    return {"ssl": CPanelClient().call("SSL", "installed_hosts")}


mcp_app = mcp.http_app(path="/", transport="streamable-http")
app = FastAPI(title="HAQUE UNIVERSAL MCP GATEWAY", version="0.1.0", lifespan=mcp_app.lifespan)


@app.middleware("http")
async def require_mcp_bearer(request: Request, call_next):
    if request.url.path.startswith("/mcp"):
        expected = os.getenv("MCP_ACCESS_TOKEN", "")
        supplied = request.headers.get("authorization", "")
        if not expected or not secrets.compare_digest(supplied, f"Bearer {expected}"):
            return JSONResponse({"error": "Unauthorized MCP client"}, status_code=401)
    return await call_next(request)


app.mount("/mcp", mcp_app)


@app.get("/")
def root():
    return {
        "service": "HAQUE UNIVERSAL MCP GATEWAY",
        "status": "online",
        "mcp_endpoint": "/mcp",
        "note": "MCP-compatible clients require a bearer token. Phase 01 is read-only.",
    }


@app.get("/health")
def health():
    return {"status": "ok", "service": "haque-universal-mcp-gateway", "version": "0.1.0"}
