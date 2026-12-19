"""Test-suite guard: tests run offline (LLM/Ollama calls must be stubbed)."""

import socket

import pytest


@pytest.fixture(autouse=True)
def _no_network(monkeypatch):
    def refuse(self, address, *args, **kwargs):
        raise RuntimeError(f"network access attempted in test: {address!r}; stub the LLM call")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket.socket, "connect_ex", refuse)
