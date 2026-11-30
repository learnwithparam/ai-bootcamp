# Ambient expense agent

An agent that nobody chats with. An expense report arrives as a Pub/Sub message, a graph handles it,
and a person is asked only when the amount is large.

It is written in Python with Google's Agent Development Kit (ADK) and runs on Claude. It deploys to
[floci-gcp](https://github.com/floci-io/floci-gcp), a Google Cloud that runs on your machine in Docker.

It starts from Google's
[ambient-expense-agent recipe](https://github.com/google/adk-recipes/tree/main/core/python/ambient-expense-agent),
which is Apache-2.0 licensed.

![The approval page with one expense waiting](screenshots/approval.png)

## The graph

```mermaid
flowchart TD
  start([Pub/Sub message]) --> parse[parse_expense_email]
  parse --> route{route_by_amount}
  route -->|above zero and under 100 dollars| auto[auto_approve]
  route -->|100 dollars or more, or no valid amount| review[review_agent: the model]
  review --> ask[request_approval: waits for a person]
  ask --> decide[process_decision]
```

| Node | Who decides | What it does |
|---|---|---|
| `parse_expense_email` | Code | Reads the message into typed fields |
| `route_by_amount` | Code | Picks the path from the amount |
| `auto_approve` | Code | Approves a small expense. No model call, no cost |
| `review_agent` | Model | Writes a risk note and calls `emit_expense_alert` |
| `request_approval` | Person | Pauses the graph until someone answers |
| `process_decision` | Code | Records approved or rejected |

The idea to teach: use code where the rule is fixed, a model where judgement helps, and a person where money moves.

## What you need

- Docker
- [uv](https://docs.astral.sh/uv/)
- `ANTHROPIC_API_KEY` in the `.env` file at the repo root

If you have no `.env` file yet, copy `.env.example` to `.env`. The agent reads these lines:

| Setting | Meaning |
|---|---|
| `ANTHROPIC_API_KEY` | Your Claude key |
| `EXPENSE_MODEL` | The Claude model the review uses |
| `EXPENSE_TRIGGER_TOKEN` | The shared secret for local runs. The deploy makes its own random one |

Every command below runs from this folder.

## Deploy on floci-gcp

```bash
cd ambient-expense-agent
uv run deploy.py
```

The script prints each step as it runs:

1. Starts floci-gcp on port 4588, after removing what an earlier run left.
2. Builds two images, the agent and the approval page.
3. Creates two Cloud Run services from them.
4. Creates the Pub/Sub topics and a push subscription with a dead letter topic. Checks that a call without the token is refused.
5. Sends real expenses through Pub/Sub. A negative amount waits for a person and is rejected. A 40 dollar one is approved by code. A 250 dollar one waits, is approved, and finishes.

It ends with one 1450 dollar expense waiting, and the address of the approval page.

Stop everything when you are done:

```bash
uv run deploy.py down
```

If a step fails, read `docker compose logs floci-gcp`.

## Queue a new expense

With the deploy running, give an amount, then what it was for and a category if you like:

```bash
uv run deploy.py send 800
uv run deploy.py send 640 "Team offsite dinner" meals
```

Under 100 dollars it is approved by code. Otherwise it appears on the approval page after a few seconds: press Refresh.

The path it takes:

1. `publish` in `deploy.py` puts the expense as JSON on the `expense-reports` topic.
2. The `expense-reports-push` subscription posts it to the agent at `/apps/expense_agent/trigger/pubsub`.
3. ADK starts a new session and gives the message to `parse_expense_email`, the first node of the graph.

## Add to the agent

Everything is in `expense_agent/agent.py`.

**A new field**, say `project`:

1. Add it to `ExpenseData`: `project: str = Field(description="Project the expense belongs to")`.
2. Read it in `parse_expense_email`: `"project": str(data.get("project", "")),`.
3. Send it: add `"project": "Apollo",` to the expense in `publish` in `deploy.py`.
4. To see it on the page, add `p.project` to the card in `frontend/static/approval.html`, escaped with `esc()`.

**A new step**, say a log line before routing:

1. Write a function that takes the expense and passes it on:

```python
def log_expense(node_input: dict) -> Event:
    print(node_input["submitter"], node_input["amount"], flush=True)
    return Event(output=node_input)
```

2. Put it in the first edge of `root_agent`: `("START", parse_expense_email, log_expense, route_by_amount),`.

Then run `uv run deploy.py` again. It rebuilds the agent and forgets the expenses that were waiting.

## Demo in five minutes

1. Run `uv run deploy.py` before the session, then open the approval page.
2. Show the waiting expense and the agent's note on it.
3. Run `uv run deploy.py send 40`. Nothing appears on the page, because code approved it.
4. Run `uv run deploy.py send 800`. Wait a few seconds and press Refresh.
5. Press Approve or Reject. The paused graph resumes from the same node.

## See the graph in ADK's own page

```bash
uv sync
uv run adk web --port 8000
```

Open http://localhost:8000, pick `expense_agent`, and send this as a message:

```json
{"data": {"amount": 250, "submitter": "priya@example.com", "category": "travel", "description": "Train to the client office", "date": "2026-11-30"}}
```

![ADK's page showing the graph paused at the approval step](screenshots/graph.png)

Click the graph button on the left of an event to see which nodes ran.

## Run it without containers

Start the agent in one terminal and the page in another:

```bash
uv run python -m expense_agent.fast_api_app
```

```bash
uv run python frontend/main.py
```

Send one expense the way Pub/Sub does, with the data in base64:

```bash
DATA=$(echo '{"amount":250,"submitter":"priya@example.com","category":"travel","description":"Train","date":"2026-11-30"}' | base64)
curl -X POST "http://localhost:8080/apps/expense_agent/trigger/pubsub?token=local-demo-token" \
  -H "content-type: application/json" \
  -d "{\"message\":{\"data\":\"$DATA\"},\"subscription\":\"test-sub\"}"
```

Then open http://localhost:8081/approval.

## Read the code in this order

1. `expense_agent/agent.py`: the typed expense, each node, then `root_agent`, which lists the edges.
2. `expense_agent/config.py`: the model and the 100 dollar limit, each in one place.
3. `expense_agent/fast_api_app.py`: ADK's Pub/Sub trigger and the token check in front of it.
4. `frontend/main.py`: finds sessions with an unanswered question, and sends the answer back.
5. `deploy.py`: the cloud setup, one function per resource.

## What changed from Google's recipe

- Claude replaces Gemini. `agent.py` passes `AnthropicLlm(...)`, because a plain `claude-` name would mean Vertex AI.
- No Google Cloud account is needed. `deploy.py` and `compose.yaml` replace the Terraform and the Makefile.
- The trigger checks a shared token, because current ADK refuses to start a trigger with no check.
- Each message runs once. Pub/Sub may deliver one twice, and floci does after 10 seconds without an answer.
- A message with no valid amount goes to a person. Google's recipe reads a missing amount as 0 and approves it.
- The 100 dollar limit lives only in the agent. The page lists whatever is waiting.
- The page has a new theme and escapes what it shows.

## Before real use

This is a demo on your own machine. These are left out on purpose:

- The approval page has no sign-in. Anyone who can open it can approve.
- Its `/approve` route passes the request to the agent as it is. A real page checks who asks, then builds the request itself.
- Pub/Sub sends the token in the address, so the agent's request log shows it. A real deploy checks a signed identity token.
- Sessions live in memory, so a restart forgets waiting expenses.
- floci ignores the dead letter limit. If the agent fails, say the model is down, the message comes back until it succeeds.
- The key is a plain environment variable on the local container. Use a secret manager in a real cloud.
- Google's recipe adds sign-in (IAP) and email alerts. floci-gcp does not run them.
