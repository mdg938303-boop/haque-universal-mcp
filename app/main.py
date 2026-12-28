import os
import secrets
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastmcp import FastMCP
from app.cpanel import CPanelClient

mcp = FastMCP("HAQUE UNIVERSAL MCP")

def client():
    required = ("CPANEL_HOST", "CPANEL_USERNAME", "CPANEL_API_TOKEN")
    if not all(os.getenv(k) for k in required):
        raise RuntimeError("cPanel connection is not configured in environment variables.")
    return CPanelClient()

@mcp.tool
def cpanel_account_summary() -> dict:
    """Read basic cPanel account/server information."""
    c = client()
    return {"account": c.call("ServerInformation", "get_information")}

@mcp.tool
def list_domains() -> dict:
    """List domains attached to the cPanel account."""
    c = client()
    return {"domains": c.call("DomainInfo", "list_domains")}

@mcp.tool
def list_databases() -> dict:
    """List MySQL databases for the cPanel account."""
    c = client()
    return {"databases": c.call("Mysql", "list_databases")}

@mcp.tool
def list_files(path: str = "public_html") -> dict:
    """List files in an approved cPanel directory. Read-only."""
    allowed = ("public_html", "mail", "etc")
    clean = path.strip().strip("/")
    if not clean or not any(clean == root or clean.startswith(root + "/") for root in allowed):
        raise ValueError("Path is outside the allowed read-only directories.")
    return {"files": client().call("Fileman", "list_files", {"dir": clean})}

@mcp.tool
def ssl_installed_hosts() -> dict:
    """Read installed SSL host information."""
    return {"ssl": client().call("SSL", "installed_hosts")}

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with mcp.session_manager.run():
        yield

app = FastAPI(title="HAQUE UNIVERSAL MCP", version="0.1.0", lifespan=lifespan)

@app.middleware("http")
async def protect_routes(request: Request, call_next):
    path = request.url.path
    if path.startswith("/mcp"):
        expected = os.getenv("MCP_ACCESS_TOKEN", "")
        supplied = request.headers.get("authorization", "")
        if not expected or not secrets.compare_digest(supplied, f"Bearer {expected}"):
            return JSONResponse({"error": "Unauthorized MCP client"}, status_code=401)
    if path.startswith("/dashboard"):
        expected = os.getenv("DASHBOARD_ACCESS_KEY", "")
        supplied = request.headers.get("x-dashboard-key", "")
        if not expected or not secrets.compare_digest(supplied, expected):
            return JSONResponse({"error": "Unauthorized dashboard request"}, status_code=401)
    return await call_next(request)

app.mount("/mcp", mcp.http_app(path="/", transport="streamable-http"))

@app.get("/", response_class=HTMLResponse)
def home():
    return """<!doctype html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'><title>HAQUE UNIVERSAL MCP</title><style>body{margin:0;background:#090d18;color:#edf2ff;font:16px system-ui}.wrap{max-width:850px;margin:8vh auto;padding:24px}.card{background:#121a2b;border:1px solid #273653;border-radius:18px;padding:24px}h1{font-size:clamp(28px,6vw,44px);margin:0 0 12px}.muted{color:#aab7d0}.pill{display:inline-block;padding:7px 12px;border-radius:99px;background:#153b31;color:#8df0c2}</style></head><body><main class='wrap'><section class='card'><span class='pill'>MCP service online</span><h1>HAQUE UNIVERSAL MCP</h1><p class='muted'>A secure bridge between MCP-compatible AI clients and your cPanel account.</p><p>Health: <a href='/health' style='color:#8df0c2'>/health</a></p><p class='muted'>MCP endpoint: /mcp — requires Bearer authentication.</p></section></main></body></html>"""

@app.get("/health")
def health():
    return {"status":"ok","service":"haque-universal-mcp","version":"0.1.0"}

@app.get("/dashboard/status")
def dashboard_status():
    return {"service":"online","cpanel_configured":all(os.getenv(k) for k in ("CPANEL_HOST","CPANEL_USERNAME","CPANEL_API_TOKEN"))}
