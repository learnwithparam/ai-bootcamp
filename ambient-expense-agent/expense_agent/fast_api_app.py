# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""FastAPI entry point for the ambient expense agent backend.

This file configures the ADK web server with Pub/Sub trigger endpoints
enabled, allowing the agent to process expense reports autonomously
when deployed to Cloud Run.

The frontend service queries the ADK's built-in session APIs
(``GET /apps/{app}/users/{user}/sessions``) to find pending approvals.

Includes middleware to normalize Pub/Sub subscription names from their
fully-qualified resource paths (``projects/.../subscriptions/NAME``)
to short names, keeping user IDs clean and readable in session records.
"""

import json
import os
import secrets

import uvicorn
from dotenv import load_dotenv
from google.adk.cli.fast_api import get_fast_api_app
from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.responses import Response

# The ADK needs the project root as agents_dir so it discovers
# expense_agent/ as an agent package (contains agent.py + __init__.py).
AGENTS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ADK refuses to open trigger endpoints without a check. Pub/Sub sends this
# token in the push URL, and a request without it is turned away.
load_dotenv()  # local runs read the repo root file; Cloud Run sets the variable itself
TRIGGER_TOKEN = os.environ["EXPENSE_TRIGGER_TOKEN"]


def verify_trigger(request: Request) -> None:
    given = request.query_params.get("token", "")
    if not secrets.compare_digest(given.encode(), TRIGGER_TOKEN.encode()):
        raise HTTPException(status_code=401, detail="Unknown trigger caller.")


app = get_fast_api_app(
    agents_dir=AGENTS_DIR,
    web=False,
    trigger_sources=["pubsub"],
    trigger_auth_verifier=verify_trigger,
)


# Message key -> finished. Kept in memory, like the sessions.
_messages: dict[tuple[str, str], bool] = {}


@app.middleware("http")
async def run_each_message_once(request: Request, call_next):  # type: ignore[no-untyped-def]
    """Run each Pub/Sub message once.

    Pub/Sub delivers at least once. floci also resends a message after 10
    seconds without an answer, and a model review can take longer.
    """
    if request.method != "POST" or not request.url.path.endswith("/trigger/pubsub"):
        return await call_next(request)
    try:
        body = json.loads(await request.body())
        key = (str(body["subscription"]), str(body["message"]["messageId"]))
    except (ValueError, KeyError, TypeError):
        return await call_next(request)
    if key in _messages:
        # Finished: acknowledge it. Still running: refuse, so it returns if that run fails.
        return Response(status_code=200 if _messages[key] else 429)
    _messages[key] = False
    done = False
    try:
        response = await call_next(request)
        done = response.status_code < 300
        return response
    finally:
        if done:
            _messages[key] = True
        else:
            del _messages[key]


@app.middleware("http")
async def normalize_pubsub_subscription(request: Request, call_next):  # type: ignore[no-untyped-def]
    """Normalize ``projects/.../subscriptions/NAME`` to just ``NAME``.

    Pub/Sub push deliveries include the fully-qualified subscription
    resource path. The ADK trigger handler uses this value as the
    session ``user_id``. Normalizing to the short name keeps session
    records clean and consistent with the subscription name used by
    the frontend when querying for pending approvals.
    """
    if (
        request.url.path.endswith("/trigger/pubsub")
        and request.method == "POST"
    ):
        body = await request.body()
        try:
            data = json.loads(body)
            sub = data.get("subscription", "")
            if "/" in sub:
                data["subscription"] = sub.rsplit("/", 1)[-1]
                request._body = json.dumps(data).encode()
        except (json.JSONDecodeError, KeyError):
            pass
    return await call_next(request)


if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",  # noqa: S104 -- container entrypoint
        port=int(os.environ.get("PORT", "8080")),
    )
