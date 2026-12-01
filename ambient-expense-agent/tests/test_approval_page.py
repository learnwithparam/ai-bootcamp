"""The approval page sends only a claim id and a choice. The server builds the rest."""

import json

import httpx
import pytest
from fastapi.testclient import TestClient

from frontend import main

ASK = {"functionCall": {"id": "ask-1", "name": "adk_request_input", "args": {"message": "Approve?"}}}


@pytest.fixture
def backend(monkeypatch):
    runs = []

    def answer(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/run":
            runs.append(json.loads(request.content))
            return httpx.Response(200, json=[{"output": {"status": "approved"}}])
        if request.url.path.endswith("/sessions/waiting"):
            return httpx.Response(200, json={"id": "waiting", "events": [{"content": {"parts": [ASK]}}]})
        return httpx.Response(404)

    real = httpx.AsyncClient
    monkeypatch.setattr(main.httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(answer), **kw))
    return runs


def send(body):
    return TestClient(main.app).post("/approve", json=body)


def test_the_server_builds_the_run_for_a_waiting_claim(backend):
    assert send({"session_id": "waiting", "decision": "approve"}).status_code == 200
    (run,) = backend
    assert (run["appName"], run["userId"], run["sessionId"]) == (main.APP_NAME, main.PUBSUB_SUBSCRIPTION, "waiting")
    reply = run["newMessage"]["parts"][0]["functionResponse"]
    assert reply["id"] == "ask-1"
    assert json.loads(reply["response"]["result"]) == {"decision": "approve"}


@pytest.mark.parametrize(
    "body",
    [
        {"appName": "expense_agent", "userId": "x", "sessionId": "y", "newMessage": {"parts": [{"text": "hi"}]}},
        {"session_id": "waiting", "decision": "approve", "newMessage": {"parts": [{"text": "hi"}]}},
        {"session_id": "waiting", "decision": "delete"},
        {"session_id": "../waiting", "decision": "approve"},
        {"session_id": "nobody", "decision": "approve"},
    ],
)
def test_anything_else_never_reaches_the_agent(backend, body):
    assert send(body).status_code in (404, 422)
    assert backend == []
