from typing import Any

from app.adapters.base import AdapterStatus, ProjectAdapter


class AdapterRegistry:
    """Small in-process registry; adapters remain independently optional."""

    def __init__(self) -> None:
        self._adapters: dict[str, ProjectAdapter] = {}

    def register(self, adapter: ProjectAdapter) -> None:
        if not adapter.name or adapter.name in self._adapters:
            raise ValueError("Adapter name must be non-empty and unique.")
        self._adapters[adapter.name] = adapter

    def get(self, name: str) -> ProjectAdapter | None:
        return self._adapters.get(name)

    def statuses(self) -> list[AdapterStatus]:
        return [self._adapters[name].status() for name in sorted(self._adapters)]

    def capabilities(self) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        for name in sorted(self._adapters):
            adapter = self._adapters[name]
            for capability in adapter.capabilities():
                items.append({"adapter": name, **capability})
        return items
