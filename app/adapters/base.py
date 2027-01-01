from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(frozen=True)
class AdapterStatus:
    """Safe, non-secret adapter health information."""

    name: str
    configured: bool
    available: bool
    detail: str


class ProjectAdapter(Protocol):
    """Contract implemented by each connected HAQUE project adapter."""

    name: str

    def status(self) -> AdapterStatus:
        """Return status without exposing credentials or private data."""

    def capabilities(self) -> list[dict[str, Any]]:
        """Return safe metadata describing this adapter's enabled capabilities."""
