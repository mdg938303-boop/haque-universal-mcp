import pytest

from app.adapters.base import AdapterStatus
from app.adapters.registry import AdapterRegistry


class FakeAdapter:
    name = "demo"

    def status(self) -> AdapterStatus:
        return AdapterStatus(name=self.name, configured=False, available=False, detail="Not configured")

    def capabilities(self) -> list[dict]:
        return [{"name": "demo.read", "read_only": True}]


def test_registry_registers_and_lists_adapter():
    registry = AdapterRegistry()
    registry.register(FakeAdapter())

    assert registry.get("demo") is not None
    assert registry.statuses()[0].detail == "Not configured"
    assert registry.capabilities()[0]["name"] == "demo.read"


def test_registry_rejects_duplicate_adapter_name():
    registry = AdapterRegistry()
    registry.register(FakeAdapter())

    with pytest.raises(ValueError):
        registry.register(FakeAdapter())


def test_registry_returns_none_for_missing_adapter():
    assert AdapterRegistry().get("missing") is None
