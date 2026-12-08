# MCP server and CLI

One set of tools serves the school's catalog to a web page, Claude, Cursor and a terminal.

## 1. Hook & Goal

**The problem:** People want to ask about courses where they already work. That can be Claude or Cursor, a terminal, or the site.

Writing the same feature three times means three sets of bugs. It also means three places where a personal tool might forget to check who is asking.

So this product writes each tool once. The web page, the MCP server and the CLI all call the same four tools.

Two tools are public: anyone can search the catalog and see what is coming up. Two are personal: saving an item and reading your saved list. They only run for a signed-in account, and only on that account's list.

Signing in from Claude, Cursor or the CLI uses OAuth. So none of them ever sees your password.

The web page is built like a developer settings page, not a chat. Each tool is a form you can run. The same call is shown for the terminal and for Claude.

Connected apps lists every app you let in, with a revoke button. Activity lists every call made as you, from every way in, including the ones that failed.

**Your goal:** Run every tool from the web page, and watch a personal tool refuse until you sign in.

Sign the CLI in by typing a short code in the browser. Then save a lab from the terminal and see it in your list.

Connect the same address to an MCP client and get the same answers. See every call in Activity, and revoke an app so its next call is refused.

## 2. Picture & Mental Model

```mermaid
flowchart LR
  web["Tools page and Ask in plain words<br/>(app/page.tsx)"] --> run["/api/tools and /api/ask<br/>signed-in account from the cookie"]
  claude["Claude or Cursor"] -->|"OAuth: sign in, consent"| mcp["/mcp<br/>(app/mcp/route.ts)"]
  cli["bun run cli<br/>(cli/learnwithparam.ts)"] -->|"device code, then bearer token"| mcp
  run --> tools["One set of tools<br/>(agent/tools/)"]
  mcp -->|"account from the token"| tools
  tools -->|public| catalog[(Catalog in Postgres)]
  tools -->|"personal: account required"| saved[(Saved lists in Postgres)]
  tools -->|"every signed-in call"| log[(Activity in Postgres)]
```

> **Shows:** The web page, Claude or Cursor, and the CLI all reach one set of tools. Public tools read the catalog, and personal tools use saved lists and the activity log.

### How it works

1. **Each tool is written once** in `agent/tools/`. It has a name, a description and an input schema. `publicTool` runs for anyone. `personalTool` throws "sign in first" when there is no account. It does this before its code runs.

2. **The web page** builds each tool's form from its input schema and calls `/api/tools/<name>` with your session cookie. A bad input comes back as a plain sentence. For example: "query needs at least 2 characters." **Ask in plain words** gives the same tools to the model. It needs a signed-in account, so a stranger cannot spend on the model.

3. **The MCP server** checks the bearer token on every request. A request with no token gets a 401. The 401 names `/.well-known/oauth-protected-resource`, which tells the client where to sign in. The token says who you are, and that account is the only one the personal tools see.

4. **Claude and Cursor** sign in with OAuth and PKCE. They name themselves with a Client ID Metadata Document. That is a public JSON page about the app, so nobody registers them by hand. You see a consent page once.

5. **The CLI** has no browser of its own, so it uses the device flow. It gets a short code, and you approve it on `/device`. It checks again until it gets a token. The device page only accepts codes for the CLI's own client.

6. **Tokens expire.** The CLI uses its refresh token shortly before the access token runs out.

7. **A web app that connects for its users** runs on a server and can keep a secret. So you register it by hand, with this command: `bun 04-mcp-server-and-cli/auth/register-app.ts "Team workspace" http://localhost:3109/api/connectors/callback`. It prints a client id and a secret once. The [team workspace](09-team-workspace.md) connects this way.

8. **Each tool says whether it changes data.** MCP clients see the others marked `readOnlyHint`, so a client may run a search without asking. It may ask before a save. The approval page shows the same mark.

9. **Every signed-in call is kept**, with where it came from and how it ended (`db/activity.ts`). A signed-out call belongs to nobody, so it is not kept.

10. **Revoking an app deletes its consent and its tokens** (`db/apps.ts`). `/mcp` checks the consent on every call. So a token the app still holds is refused from the next call on.

### What you will see

Signed out, each tool is a form. A public tool runs and shows its result as a list. A personal tool asks you to sign in.

![The tools page signed out. On the left, the four tools, each tagged Public or Needs sign-in and Read-only or Changes data. On the right, Search the catalog has run for "evals" and lists the matching items with their kind and date.](../../04-mcp-server-and-cli/screenshots/tools-signed-out.png)

> **Shows:** The tools page signed out, with four tools and a search for "evals" results.

Under each result, the same call for the terminal and for Claude or Cursor, ready to copy.

![The "Call it from" panel with "Claude or Cursor" chosen: the MCP server address and the JSON tool call for search_catalog with the query "evals".](../../04-mcp-server-and-cli/screenshots/call-it-from-claude.png)

> **Shows:** The "Call it from" panel shows the MCP address and a JSON call for search_catalog.

Signed in as Ana, the personal tools run on her own list. "Ask in plain words" picks the tools for a question and shows each call it made.

![The tools page signed in as Ana, with My saved list open and her two saved labs listed.](../../04-mcp-server-and-cli/screenshots/tools-signed-in.png)

> **Shows:** The tools page signed in as Ana, with her two saved labs listed.

![Ask in plain words: the question "What live labs are coming up next?", the Upcoming live sessions call it made, and the answer with linked labs and their dates.](../../04-mcp-server-and-cli/screenshots/ask-in-plain-words.png)

> **Shows:** A plain-words question gets an Upcoming live sessions call and a linked answer.

Connected apps lists each app Ana let in, what it may do, and when it last ran a tool. Revoking asks first.

![Connected apps: the learnwithparam CLI signed in with a code, and Study planner signed in through the browser. Each row has its permissions in plain words, when it was connected, when it was last used, and a Revoke button.](../../04-mcp-server-and-cli/screenshots/connected-apps.png)

> **Shows:** Connected apps list the CLI and Study planner, each with a Revoke button.

![One app's row asking whether to revoke it, with Revoke access and Keep it buttons.](../../04-mcp-server-and-cli/screenshots/revoke-confirm.png)

> **Shows:** One app's row asks whether to revoke it, with two buttons.

Ben has no apps yet, so the page says how to connect one.

![Connected apps for Ben: "No apps are connected" and the two ways to connect, the CLI command and the MCP address.](../../04-mcp-server-and-cli/screenshots/connected-apps-empty.png)

> **Shows:** Ben's empty Connected apps page says how to connect an app.

Activity is every call made as Ana. It shows when, which tool, from where, and the input in plain words. It also shows the outcome and how long it took.

![The activity table with calls from the tools page, the CLI, Study planner and Ask in plain words.](../../04-mcp-server-and-cli/screenshots/activity.png)

> **Shows:** The activity table lists calls from the tools page, the CLI and other places.

![The Failed tab: a save of a link that is not in the catalog, and a one-letter search that needs at least 2 characters.](../../04-mcp-server-and-cli/screenshots/activity-failed.png)

> **Shows:** The Failed tab lists a save of an unknown link and a one-letter search.

The CLI's code, shown in the browser before Ben approves it. The page names every tool the CLI can run and whether it changes data.

![The device page: "Let the learnwithparam CLI use your tools?", signed in as Ben. Below are the four tools marked Read-only or Changes data, what else it can do, the code to check against the terminal, and Approve and Deny buttons.](../../04-mcp-server-and-cli/screenshots/device-approve.png)

> **Shows:** The device page asks Ben to approve the CLI, with its four tools and a code.

An app that signs in through the browser gets the same page with its own name, once.

![The consent page: "Let Study planner use your tools?", the same list of tools, and Allow and Deny buttons.](../../04-mcp-server-and-cli/screenshots/consent.png)

> **Shows:** The consent page asks an app to use the tools, with Allow and Deny buttons.

On a phone, the tool list scrolls sideways and each activity row becomes a small card.

![The tools page on a phone, with a search for "agents" and its results.](../../04-mcp-server-and-cli/screenshots/phone-tools.png)

> **Shows:** The tools page on a phone shows a search for agents and its results.

![Activity on a phone: each call is a card with the tool and its outcome, when, from where, and the input.](../../04-mcp-server-and-cli/screenshots/phone-activity.png)

> **Shows:** On a phone, each activity call is a card with its tool and outcome.

### Who uses it

| Person | What they do | Screens |
|---|---|---|
| Visitor | Runs the public tools, copies the command for the terminal or Claude, and sees a personal tool ask to sign in | The tools page signed out; the "Call it from" panel |
| Ana, a learner with apps | Uses the CLI and a study planner app, asks a question in plain words, checks what ran as her, revokes an app | The tools page signed in, "Ask in plain words", Connected apps, the revoke question, Activity and its Failed tab |
| Ben, a learner with no apps yet | Signs the CLI in with a code, and lets an app connect for the first time | Connected apps with nothing in it, the CLI's code page, an app's consent page |

Ana and Ben are sample learners. `bun run seed mcp-server-and-cli` makes them through the real sign-up path, with ten days of calls.

## 3. Hands-On Steps

### Step 1: Check the setup

Finish [00-setup](00-setup.md) first. `bun run setup` has already done two things for this product.

It read the live catalog from learnwithparam.com/llms.txt into Postgres. That is about 80 labs, courses, posts and more.

It also registered the CLI as an OAuth client.

This product needs one more line in `.env`, which `.env.example` already has:

```bash
MCP_SERVER_URL=http://localhost:3104
```

Access tokens are issued for `<this address>/mcp`. So it must match the address clients use to reach the server.

Expect: the catalog is in Postgres and the CLI is registered as an OAuth client.

**Fix if stuck:** `bun run setup` is safe to run again. Start Docker Desktop if it is not running.

### Step 2: Start the product and sign in the CLI

From the repo root:

```bash
bun run seed mcp-server-and-cli   # optional: Ana and Ben, their apps and ten days of calls
bun run dev mcp-server-and-cli
```

Open [http://localhost:3104](http://localhost:3104). The public tools work without an account.

To see the seeded pages, sign in as `ana@tools-seed.learnwithparam.test` or `ben@tools-seed.learnwithparam.test`. The password is `seeded developer password`.

Then sign the CLI in, in a second terminal:

```bash
bun run cli login
```

It prints a code and waits. Open [http://localhost:3104/device](http://localhost:3104/device) in your browser. Sign in or create an account. Check the code matches, and click **Approve**.

The CLI prints "Signed in." and keeps its tokens in `~/.config/learnwithparam/tokens.json`, readable only by you.

Expect: http://localhost:3104 opens, and the CLI prints "Signed in." after you approve the code.

**Fix if stuck:** If the port is busy, stop the other app on that port. Start Docker Desktop if it is not running.

### Step 3: Search the catalog from the page

On the page, open **Search the catalog**, type "agents", pick the kind "lab" and click **Run**.

Expect: a list of labs about agents, each with its link and date, and the same call under "Call it from".

**Fix if stuck:** `bun run seed mcp-server-and-cli` loads that product's sample data again.

### Step 4: Try a personal tool while signed out

Signed out, open **My saved list**.

Expect: a "Sign in to run it" link instead of a Run button. No list is shown.

**Fix if stuck:** `bun run dev mcp-server-and-cli` starts the product.

### Step 5: Check the input error

Search for "a".

Expect: a red box saying "query needs at least 2 characters." and no result.

**Fix if stuck:** `bun run dev mcp-server-and-cli` starts the product.

### Step 6: Ask a question in plain words

Sign in as Ana, and ask "What live labs are coming up next?" under **Ask in plain words**. The real model answers this question, for about $0.0002.

Expect: an **Upcoming live sessions** call, then an answer with linked labs dated from today on.

**Fix if stuck:** The `.env` file holds the keys.

### Step 7: Save a lab from the terminal

After `bun run cli login`, run `bun run cli upcoming-sessions`, then `bun run cli save-for-later <url>` with a url it printed.

Expect: `{"saved": "<title>", ...}`, the item in `bun run cli my-saved-list`, and both calls in **Activity**.

**Fix if stuck:** `bun run seed mcp-server-and-cli` loads that product's sample data again.

### Step 8: Watch a failed save

Run `bun run cli save-for-later https://example.com/not-ours`.

Expect: a message that the url is not in the catalog, the command exits with status 1, and the call is in Activity's **Failed** tab.

**Fix if stuck:** `bun run dev mcp-server-and-cli` starts the product.

### Step 9: Revoke the CLI

On **Connected apps**, revoke the CLI, then run `bun run cli my-saved-list`.

Expect: the CLI leaves the list, and the command is refused even though its token has not expired.

**Fix if stuck:** Sign the CLI in again with `bun run cli login` if you need it back.

### Step 10: Connect an MCP client

Add `http://localhost:3104/mcp` to an MCP client that runs on your machine and supports OAuth sign-in. Claude on the web runs in the cloud. It cannot reach `localhost`. So it needs a public https address.

Expect: a sign-in page, then the consent page with the client's name, then the same four tools.

**Fix if stuck:** If the port is busy, stop the other app on that port.

### Step 11: Run the proof tests

Run the four proof commands from the repo root.

```bash
bun test 04-mcp-server-and-cli/tests/rules.test.ts   # reading the catalog and the queries, no model
bun test 04-mcp-server-and-cli/tests/tools.test.ts   # every tool, every way in
bun test 04-mcp-server-and-cli/tests/apps.test.ts    # the activity log, connected apps and revoking
bun run proof mcp-server-and-cli                     # the real model, and the real CLI sign-in in a browser
```

- `tests/rules.test.ts` checks how the catalog is read and how the queries work. It uses no model.
- `tests/tools.test.ts` walks every tool in `agent/tools/all.ts`, so a new tool is covered with no new test.
- Each tool must appear in "Ask in plain words" and in the MCP server's list, with the same description.
- Each personal tool must refuse a caller with no account, both directly and over MCP.
- `tests/apps.test.ts` checks the activity log, connected apps and revoking.
- `tests/agent.test.ts` is the metric. It asks four real questions.
- It passes only when the model picks the right tool every time.
- Every link in its answer must come from a tool.
- Its four questions cover what is coming up, a blog post on a topic, and saving a lab by its name.
- The last question is a signed-out "show my saved list", which must end in "sign in".
- `tests/e2e.test.ts` walks the learner's path.
- It checks that `/mcp` with no token is a 401.
- It checks that `bun run cli login` is approved in a real browser.
- It checks that the token file is readable only by you.
- It checks that the CLI saves an item and lists it.
- It checks that the CLI's failed call is in Activity.
- It checks that revoking the CLI on Connected apps makes its next call fail.
- It checks that an edited consent link is a 404.

The last run, on 26 Nov 2026, got 4 of 4 right. It cost $0.0008 for all four questions on `openai/gpt-6-luna` through OpenRouter.

Expect: all 40 proof tests pass.

**Fix if stuck:** The `.env` file holds the keys. Start Docker Desktop if it is not running.

## 4. Code Pointer

Read in this order. Each file is short.

1. `agent/tools/tool.ts` - start here. It has `publicTool` and `personalTool`, and the one place that refuses a caller with no account.
2. `agent/tools/search-catalog.ts` and `agent/tools/upcoming-sessions.ts` - the two public tools.
3. `agent/tools/save-for-later.ts` and `agent/tools/my-saved-list.ts` - the two personal tools.
4. `agent/tools/all.ts` - the one list every way in reads.
5. `agent/tools/call.ts` - runs a tool and records the call in the activity log, whichever way it came in.
6. `agent/tools/describe.ts` - turns each tool's input schema into the fields of its form on the web page.
7. `agent/mcp-server.ts` - the list, offered as an MCP server for one account.
8. `agent/agent.ts` - the same list, offered to the model for "Ask in plain words".
9. `auth/auth.ts` - the OAuth server: sign-in, consent, client metadata documents and the device flow.
10. `app/mcp/route.ts` - checks the token and the consent, then answers MCP for that account.
11. `app/api/tools/[name]/route.ts` - the web page's way in, with the session cookie.
12. `cli/login.ts` - the device flow and the token refresh.
13. `cli/learnwithparam.ts` - turns `save-for-later <url>` into an MCP call.
14. `components/GrantCard.tsx`, `app/device/page.tsx` and `app/consent/page.tsx` - the pages where you approve an app.
15. `db/apps.ts` - the apps an account let in, and revoking one.
16. `db/activity.ts` - the activity log.
17. `rules/plain.ts` - scopes, inputs, times and input errors in plain words. No AI in this file.
18. `../packages/catalog/catalog.ts` - reads llms.txt into items, and which sessions are upcoming. No AI in this file. The admin assistant reads the same catalog, so it lives in `packages/`.
19. `rules/same-path.ts` - the sign-in page sends you back only to a path on this site.
20. `auth/register-app.ts` - registers a web app with a client secret and its one return address.
21. `agent/seed/seed.ts` and `agent/seed/stories.ts` - Ana's and Ben's ten days, replayed through the real tools.

## 5. Self-Check

**Question:** Why does this product write each tool once?

**Answer:** Writing the same feature three times means three sets of bugs. This product writes each tool once, so all three ways in call the same four tools.

Learn MCP servers, OAuth for agents, and shared tools step by step in [live-labs](https://github.com/learnwithparam/live-labs).

**Next:** [Admin assistant](05-admin-assistant.md). Answer the owner's questions about signups, make Stripe coupons after approval, and draft the newsletter.
