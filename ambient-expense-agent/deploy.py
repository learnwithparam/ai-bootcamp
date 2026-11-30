"""Deploy the expense agent on floci-gcp, a local Google Cloud, and prove both paths.

uv run deploy.py            deploy, then send test expenses through Pub/Sub
uv run deploy.py send 800 ["what for" [category]]   publish one more expense
uv run deploy.py down       remove the containers and stop floci-gcp
"""

import base64
import json
import os
import secrets
import subprocess
import sys
import time
from pathlib import Path

import httpx
from dotenv import dotenv_values
from google.cloud import pubsub_v1

HERE = Path(__file__).resolve().parent
PROJECT = "floci-local"
SERVICES = f"projects/{PROJECT}/locations/us-east1/services"
API = f"http://localhost:4588/v2/{SERVICES}"
BACKEND, FRONTEND = "ambient-expense-agent", "expense-approval-ui"
TOPIC, DEAD_LETTER = "expense-reports", "expense-reports-dead-letter"
SUBSCRIPTION = "expense-reports-push"
TRIGGER = "/apps/expense_agent/trigger/pubsub"
os.environ["PUBSUB_EMULATOR_HOST"] = "localhost:4588"


def step(title: str) -> None:
    print(f"\n== {title}", flush=True)


def inside(service: str) -> str:
    """The address one container uses to reach a Cloud Run service on floci-gcp."""
    return f"http://floci-gcp:4588/run/v2/{SERVICES}/{service}"


def outside(service: str) -> str:
    """The address your machine uses to reach the same service."""
    return f"http://localhost:4588/run/v2/{SERVICES}/{service}"


def run(*command: str) -> None:
    subprocess.run(command, cwd=HERE, check=True)


def wait_for(what: str, probe, seconds: int = 180):
    deadline = time.time() + seconds
    while time.time() < deadline:
        try:
            result = probe()
        except (httpx.HTTPError, ValueError):
            result = None
        if result:
            return result
        time.sleep(2)
    raise SystemExit(f"Timed out waiting for {what}. See: docker compose logs floci-gcp")


def settings() -> dict[str, str]:
    """Read the key from the repo root .env file or the shell. It is never printed."""
    values = {**dotenv_values(HERE.parent / ".env"), **os.environ}
    if not values.get("ANTHROPIC_API_KEY"):
        raise SystemExit("Set ANTHROPIC_API_KEY in the .env file at the repo root.")
    return {
        "ANTHROPIC_API_KEY": values["ANTHROPIC_API_KEY"],
        "EXPENSE_MODEL": values.get("EXPENSE_MODEL") or "claude-haiku-5-5",
    }


def reset() -> None:
    """Stop floci-gcp and the containers it started for Cloud Run.

    Every deploy starts clean: floci-gcp 0.13.0 can lose a service that is deleted and
    created again under the same name, and it leaves its containers behind on shutdown.
    """
    for name in (BACKEND, FRONTEND):
        found = subprocess.run(
            ["docker", "ps", "-aq", "--filter", f"name=floci-gcp-cloudrun-{name}"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.split()
        if found:
            try:
                subprocess.run(["docker", "rm", "-f", *found], check=True, timeout=90)
            except subprocess.TimeoutExpired:
                raise SystemExit("Docker did not remove a container. Restart Docker, then rerun.")
    run("docker", "compose", "down")


def create_service(name: str, env: dict[str, str]) -> None:
    """Create a Cloud Run service from the local image of the same name."""
    container = {"image": f"{name}:local", "env": [{"name": k, "value": v} for k, v in env.items()]}
    reply = httpx.post(
        API, params={"serviceId": name}, json={"template": {"containers": [container]}}, timeout=60
    )
    if not reply.is_success:
        # The reply can repeat the request, which holds the key, so only the status is shown.
        raise SystemExit(f"Cloud Run refused {name}: HTTP {reply.status_code}")

    def ready() -> bool:
        state = httpx.get(f"{API}/{name}").json().get("terminalCondition", {}).get("state")
        if state == "CONDITION_FAILED":
            raise SystemExit(f"{name} failed to start. See: docker compose logs floci-gcp")
        return state == "CONDITION_SUCCEEDED"

    wait_for(f"{name} to be ready", ready)
    print(f"{name} is ready at {outside(name)}")


def create_pubsub(token: str) -> None:
    publisher, subscriber = pubsub_v1.PublisherClient(), pubsub_v1.SubscriberClient()
    topic = publisher.topic_path(PROJECT, TOPIC)
    dead = publisher.topic_path(PROJECT, DEAD_LETTER)
    subscription = subscriber.subscription_path(PROJECT, SUBSCRIPTION)
    publisher.create_topic(name=topic)
    publisher.create_topic(name=dead)
    subscriber.create_subscription(
        request={
            "name": subscription,
            "topic": topic,
            "push_config": {"push_endpoint": f"{inside(BACKEND)}{TRIGGER}?token={token}"},
            "ack_deadline_seconds": 600,
            "dead_letter_policy": {"dead_letter_topic": dead, "max_delivery_attempts": 5},
        }
    )
    print(f"{TOPIC} pushes to the agent through {SUBSCRIPTION}")


def publish(amount: float, description: str, category: str | None = None) -> str:
    submitter = f"priya+{int(time.time() * 1000) % 1_000_000}@example.com"
    expense = {
        "amount": amount,
        "submitter": submitter,
        "category": category or ("travel" if amount >= 100 else "meals"),
        "description": description,
        "date": time.strftime("%Y-%m-%d"),
    }
    publisher = pubsub_v1.PublisherClient()
    topic = publisher.topic_path(PROJECT, TOPIC)
    publisher.publish(topic, json.dumps(expense).encode()).result(timeout=30)
    print(f"Published ${amount:.2f} from {submitter}")
    return submitter


def auto_approved(submitter: str) -> bool:
    sessions = f"{outside(BACKEND)}/apps/expense_agent/users/{SUBSCRIPTION}/sessions"
    for listed in httpx.get(sessions, timeout=15).json():
        session = httpx.get(f"{sessions}/{listed['id']}", timeout=15).json()
        for event in session.get("events", []):
            output = event.get("output")
            if not isinstance(output, dict):
                continue
            # Several nodes carry the submitter. Only the last one sets a status.
            if output.get("submitter") == submitter and output.get("status") == "approved":
                return True
    return False


def pending(submitter: str) -> dict | None:
    items = httpx.get(f"{outside(FRONTEND)}/pending-approvals", timeout=30).json()
    return next((item for item in items if item["payload"]["submitter"] == submitter), None)


def decide(item: dict, decision: str) -> str:
    """Send the same body the approval page sends, and return the agent's final status."""
    answer = {
        "id": item["interrupt_id"],
        "name": "adk_request_input",
        "response": {"result": json.dumps({"decision": decision})},
    }
    body = {
        "appName": "expense_agent",
        "userId": item["user_id"],
        "sessionId": item["session_id"],
        "newMessage": {"role": "user", "parts": [{"functionResponse": answer}]},
    }
    events = httpx.post(f"{outside(FRONTEND)}/approve", json=body, timeout=60).json()
    return events[-1]["output"]["status"]


def replay(token: str) -> None:
    """Deliver one message twice, as Pub/Sub may, and expect one session."""
    submitter = f"replay+{int(time.time())}@example.com"
    expense = {"amount": 5, "submitter": submitter, "category": "meals", "description": "Coffee", "date": ""}
    data = base64.b64encode(json.dumps(expense).encode()).decode()
    body = {"message": {"data": data, "messageId": submitter}, "subscription": SUBSCRIPTION}
    for _ in range(2):
        httpx.post(f"{outside(BACKEND)}{TRIGGER}?token={token}", json=body, timeout=60).raise_for_status()
    sessions = f"{outside(BACKEND)}/apps/expense_agent/users/{SUBSCRIPTION}/sessions"
    found = sum(
        submitter in httpx.get(f"{sessions}/{listed['id']}", timeout=15).text
        for listed in httpx.get(sessions, timeout=15).json()
    )
    if found != 1:
        raise SystemExit(f"One message delivered twice made {found} sessions.")
    print("A message delivered twice runs once.")


def prove() -> None:
    bad = publish(-5, "Not a real amount")
    small = publish(40, "Team lunch")
    wait_for("the $40 expense to be approved", lambda: auto_approved(small))
    if pending(small):
        raise SystemExit("The $40 expense should not wait for a person.")
    print("Under $100: approved by code, with no model call and no person.")
    refused = wait_for("the negative amount to reach the approval page", lambda: pending(bad))
    if auto_approved(bad) or decide(refused, "reject") != "rejected":
        raise SystemExit("A negative amount was not left to a person.")
    print("A negative amount waited for a person, and was rejected.")

    large = publish(250, "Train to the client office")
    item = wait_for("the $250 expense to reach the approval page", lambda: pending(large))
    if not item.get("review"):
        raise SystemExit("The review agent raised no alert for the $250 expense.")
    print(f"$100 or more: paused for a person. Agent review: {item['review']}")
    status = decide(item, "approve")
    if status != "approved" or pending(large):
        raise SystemExit(f"Approving did not finish the expense: {status}")
    print("Approved by a person: the graph resumed and finished.")


def deploy() -> None:
    env = {**settings(), "EXPENSE_TRIGGER_TOKEN": secrets.token_urlsafe(24)}
    step("1. Start floci-gcp, a local Google Cloud")
    reset()
    run("docker", "compose", "up", "-d", "--wait")
    step("2. Build the two images")
    run("docker", "build", "-q", "-t", f"{BACKEND}:local", ".")
    run("docker", "build", "-q", "-t", f"{FRONTEND}:local", "-f", "frontend/Dockerfile", ".")
    step("3. Create the two Cloud Run services")
    create_service(BACKEND, env)
    create_service(FRONTEND, {"BACKEND_URL": inside(BACKEND), "PUBSUB_SUBSCRIPTION": SUBSCRIPTION})
    step("4. Create the Pub/Sub topics and push subscription")
    create_pubsub(env["EXPENSE_TRIGGER_TOKEN"])
    if httpx.post(f"{outside(BACKEND)}{TRIGGER}", json={}, timeout=30).status_code != 401:
        raise SystemExit("The trigger endpoint accepted a request with no token.")
    print("A trigger call without the token is refused.")
    replay(env["EXPENSE_TRIGGER_TOKEN"])
    step("5. Prove both paths with real messages and a real model call")
    prove()
    publish(1450, "Conference flights, booked late")
    print(f"\nOne expense is waiting for you: {outside(FRONTEND)}/approval")


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "deploy"
    if command == "send":
        amount, *rest = sys.argv[2:]
        publish(float(amount), *(rest or ["Hotel for the client visit"]))
    elif command == "down":
        reset()
    else:
        deploy()
