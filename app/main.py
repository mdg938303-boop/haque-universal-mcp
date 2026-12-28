import os
import secrets
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastmcp import FastMCP
from app.cpanel import CPanelClient

mcp = FastMCP("HAQUE UNIVERSAL MCP")

@mcp.tool
def haque_mcp_capabilities() -> dict:
    """Explain available HAQUE UNIVERSAL MCP tools and their safety limits."""
    return {
        "server": "HAQUE UNIVERSAL MCP",
        "transport": "Streamable HTTP",
        "purpose": "Read-only cPanel account management",
        "available_tools": [
            "haque_mcp_capabilities",
            "cpanel_account_summary",
            "list_domains",
            "list_databases",
            "list_files",
            "ssl_installed_hosts",
        ],
        "safety": {
            "mode": "read-only",
            "writes_enabled": False,
            "deletes_enabled": False,
            "database_mutations_enabled": False,
        },
        "client_note": "Use MCP tool discovery to list tools. Never request or expose server credentials."
    }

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

mcp_app = mcp.http_app(path="/", transport="streamable-http")
app = FastAPI(title="HAQUE UNIVERSAL MCP", version="0.1.0", lifespan=mcp_app.lifespan)

@app.middleware("http")
async def protect_routes(request: Request, call_next):
    path = request.url.path
    if path.startswith("/mcp"):
        expected = os.getenv("MCP_ACCESS_TOKEN", "")
        supplied = request.headers.get("authorization", "")
        if not expected or not secrets.compare_digest(supplied, f"Bearer {expected}"):
            return JSONResponse({"error": "Unauthorized MCP client"}, status_code=401)
    # Let the dashboard login page load in a normal browser.
    # Protect dashboard API endpoints; the page sends the key in a request header.
    if path.startswith("/dashboard") and path not in ("/dashboard", "/dashboard/"):
        expected = os.getenv("DASHBOARD_ACCESS_KEY", "")
        supplied = request.headers.get("x-dashboard-key", "")
        if not expected or not secrets.compare_digest(supplied, expected):
            return JSONResponse({"error": "Unauthorized dashboard request"}, status_code=401)
    return await call_next(request)

app.mount("/mcp", mcp_app)

@app.get("/", response_class=HTMLResponse)
def home():
    return """<!doctype html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'><title>HAQUE UNIVERSAL MCP</title><style>body{margin:0;background:#090d18;color:#edf2ff;font:16px system-ui}.wrap{max-width:850px;margin:8vh auto;padding:24px}.card{background:#121a2b;border:1px solid #273653;border-radius:18px;padding:24px}h1{font-size:clamp(28px,6vw,44px);margin:0 0 12px}.muted{color:#aab7d0}.pill{display:inline-block;padding:7px 12px;border-radius:99px;background:#153b31;color:#8df0c2}</style></head><body><main class='wrap'><section class='card'><span class='pill'>MCP service online</span><h1>HAQUE UNIVERSAL MCP</h1><p class='muted'>A secure bridge between MCP-compatible AI clients and your cPanel account.</p><p>Health: <a href='/health' style='color:#8df0c2'>/health</a></p><p class='muted'>MCP endpoint: /mcp — requires Bearer authentication.</p></section></main></body></html>"""

@app.get("/health")
def health():
    return {"status":"ok","service":"haque-universal-mcp","version":"0.1.0"}

@app.get("/dashboard/status")
def dashboard_status():
    return {"service":"online","cpanel_configured":all(os.getenv(k) for k in ("CPANEL_HOST","CPANEL_USERNAME","CPANEL_API_TOKEN"))}

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard():
    return """<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>HAQUE UNIVERSAL MCP Dashboard</title><style>
    *{box-sizing:border-box}body{margin:0;background:#080d18;color:#edf2ff;font:15px system-ui}.wrap{max-width:760px;margin:28px auto;padding:16px}.card{background:#121a2b;border:1px solid #273653;border-radius:18px;padding:20px;margin-bottom:14px}h1{font-size:25px;margin:0 0 8px}.muted{color:#aab7d0}input,button{width:100%;padding:14px;margin:7px 0;border-radius:10px;border:1px solid #40516f;background:#0b1220;color:#fff;font-size:15px}button{background:#176b55;border:0;font-weight:700}.grid{display:grid;grid-template-columns:1fr 1fr;gap:8px}pre{white-space:pre-wrap;overflow-wrap:anywhere;color:#9de8c7;background:#080d18;padding:12px;border-radius:10px;max-height:360px;overflow:auto}.tag{color:#8df0c2}</style></head><body><main class="wrap">
    <section class="card"><div class="tag">● SECURE CONNECTION</div><h1>HAQUE UNIVERSAL MCP</h1><p class="muted">cPanel read-only diagnostics dashboard</p><label>Dashboard Access Key</label><input id="key" type="password" autocomplete="off" placeholder="Paste Render DASHBOARD_ACCESS_KEY"><button onclick="runCheck('connection')">Test cPanel Connection</button></section>
    <section class="card"><h2>Account checks</h2><div class="grid"><button onclick="runCheck('domains')">List Domains</button><button onclick="runCheck('databases')">List Databases</button><button onclick="runCheck('files')">List public_html</button><button onclick="runCheck('ssl')">SSL Hosts</button></div><pre id="result">Enter your Dashboard Access Key, then run a test.</pre></section>
    <section class="card"><p class="muted">All checks are read-only. No files, databases, domains, or settings are changed.</p></section></main>
    <script>async function runCheck(section){const out=document.getElementById('result');out.textContent='Checking…';const key=document.getElementById('key').value;const path=section==='connection'?'/dashboard/test-cpanel':'/dashboard/check/'+section;try{const r=await fetch(path,{headers:{'x-dashboard-key':key}});const d=await r.json();out.textContent=JSON.stringify(d,null,2)}catch(e){out.textContent='Request failed: '+e.message}}</script></body></html>"""

@app.get("/dashboard/test-cpanel")
def test_cpanel_connection():
    try:
        data = client().call("ServerInformation", "get_information")
        return {"connected": True, "message": "cPanel UAPI connection successful", "account_info": data}
    except Exception as exc:
        return JSONResponse({"connected": False, "error": str(exc)[:500]}, status_code=502)

@app.get("/dashboard/check/{section}")
def dashboard_check(section: str):
    checks = {
        "domains": ("DomainInfo", "list_domains", {}),
        "databases": ("Mysql", "list_databases", {}),
        "files": ("Fileman", "list_files", {"dir": "public_html"}),
        "ssl": ("SSL", "installed_hosts", {}),
    }
    if section not in checks:
        raise HTTPException(status_code=404, detail="Unknown check")
    module, function, params = checks[section]
    try:
        data = client().call(module, function, params)
        return {"ok": True, "section": section, "data": data}
    except Exception as exc:
        return JSONResponse(
            {"ok": False, "section": section, "error": str(exc)[:500]},
            status_code=502,
        )
