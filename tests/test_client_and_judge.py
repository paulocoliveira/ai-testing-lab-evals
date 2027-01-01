import httpx
import pytest

from evals.client import AITestingLabClient
from evals.config import Settings, get_settings


@pytest.mark.parametrize("extra,expected", [({"temperature": 0.7}, 0.7), ({"temperature": None}, None), ({}, None)])
def test_client_accepts_missing_temperature(extra, expected):
    body = {"run_id": "A", "user_input": "hi", "assistant_response": "ok", "latency_ms": 1, "model": "m", **extra}
    client = AITestingLabClient(Settings("http://fake.test", "fake-code", "pt", 5, "gpt-6-luna", 1))
    client.client = httpx.Client(base_url="http://fake.test",
                                 transport=httpx.MockTransport(lambda request: httpx.Response(200, json=body)))
    with client:
        assert client.run("hi").temperature == expected


def test_default_judge_model(monkeypatch):
    monkeypatch.delenv("JUDGE_MODEL", raising=False)
    assert get_settings().judge_model == "gpt-6-luna"
