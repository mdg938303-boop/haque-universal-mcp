import os
import requests

class CPanelClient:
    def __init__(self):
        self.host = os.environ["CPANEL_HOST"].strip().removeprefix("https://").removesuffix("/")
        self.username = os.environ["CPANEL_USERNAME"]
        self.token = os.environ["CPANEL_API_TOKEN"]
        self.base = f"https://{self.host}:2083/execute"

    def call(self, module: str, function: str, params=None):
        response = requests.get(
            f"{self.base}/{module}/{function}",
            headers={"Authorization": f"cpanel {self.username}:{self.token}"},
            params=params or {},
            timeout=25,
        )
        response.raise_for_status()
        data = response.json()
        if data.get("status") != 1:
            raise RuntimeError(str(data.get("errors") or data.get("messages") or "cPanel UAPI request failed"))
        return data.get("data")
