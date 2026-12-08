# Team workspace

A chat workspace for a small team, like LibreChat.

## 1. Hook & Goal

**The problem:** A team that shares one chat tool wants three things a plain chat box does not give. The assistant should not ask the same questions in every new chat. It should reach the team's own services. And one person's access must never serve another.

This product shows two ideas.

**Memory:** the assistant saves short facts about a person with a `remember` tool. They show on a Memory page, where the person can forget any of them. Code decides what may be kept. It never keeps a password, a key, or a fact planted by a tool result.

**An MCP client:** the workspace connects to remote MCP servers over OAuth, with each person's own tokens. A tool that may change something waits for that person's approval in the chat.

**Your goal:** Connect the learnwithparam MCP server from [04-mcp-server-and-cli](04-mcp-server-and-cli.md) with your own account. Tell the assistant about yourself, start a new chat, and see it use what you said. Then approve a save on the MCP server from the chat.

## 2. Picture & Mental Model

```mermaid
flowchart LR
  browser["Browser<br/>sends the newest message"] --> route["api/chat<br/>member and chat owner"]
  route --> incoming["withIncoming<br/>keeps only text or an approval"]
  incoming --> agent["runChat<br/>memories in the prompt"]
  agent --> memory["remember / forget<br/>whyNotRemember"]
  agent --> mcp["connectorTools<br/>your own tokens"]
  mcp -->|read only| run["runs"]
  mcp -->|may change something| wait["approval card"]
  wait -->|Approve| run
  agent --> save["saved after every reply"]
```

> **Shows:** A chat message goes through the server to the assistant. Memory and connector tools branch off, and changes wait for approval.

1. **The server keeps the history.** The browser sends the chat id and the newest message. `withIncoming` keeps only the text of a new message, so a fake tool result cannot sneak in. An approval goes only onto the card that waits for it, in the last reply.

2. **Memories go into the prompt with their ids.** The model can forget one by id. `whyNotRemember` refuses a password, a key, a card number, and facts that are too short or too long. The database checks again. A lock per person stops ten saves at once from passing the 100 fact limit.

3. **A memory is only saved from what the person said.** If a connector tool ran in this reply, `remember` is not offered. So text in a tool result cannot plant a memory.

4. **Each connector is pinned when an admin adds it.** `discoverSignIn` reads the server's sign-in server and token address once. If the server later points somewhere else, the sign-in stops with a clear error.

5. **Tokens are per person and sealed.** A connector's tools use the tokens of the person in the chat. The client secret and every token are stored sealed, never as plain text.

6. **Only a read-only tool runs alone.** A tool the server marks `readOnlyHint` runs at once. Any other tool waits for approval. The approved call runs with the input the model asked for, never one edited in the browser.

### What you will see

Maya signs in to an empty chat. Her chats sit on the left, grouped by when she last used them.

![A new chat for Maya: "What can I help with, Maya?" with three suggestions, and her chats grouped under Today, Yesterday, Previous 7 days, Previous 30 days and Older.](../../09-team-workspace/screenshots/new-chat.png)

> **Shows:** A new chat for Maya, with three suggestions and her chats grouped by date.

Answers are rendered, not raw text. A checklist has real boxes, and a comparison is a real table.

![Maya's chat comparing dbt and Dataform, answered as a table.](../../09-team-workspace/screenshots/table.png)

> **Shows:** Maya's chat comparing dbt and Dataform, answered as a table.

She asked it to remember a database password. The assistant said no, and nothing was saved.

![The chat where Maya asks it to remember her database password, and the assistant refuses.](../../09-team-workspace/screenshots/secret-refused.png)

> **Shows:** The chat where Maya asks it to remember her database password, and the assistant refuses.

The search box filters her chats by title.

![The sidebar filtered by "team", with three chats left.](../../09-team-workspace/screenshots/search.png)

> **Shows:** The sidebar filtered by "team", with three chats left.

The menu under her name opens Memory and Connectors. Memory lists every fact the assistant keeps, where it came from, and a way to change it.

![The Memory page: one fact about Maya, with the date and chat it came from, Edit and Forget.](../../09-team-workspace/screenshots/memory.png)

> **Shows:** The Memory page shows one fact about Maya with its date and chat, plus Edit and Forget.

![One memory open for editing, in a text box with Save.](../../09-team-workspace/screenshots/memory-edit.png)

> **Shows:** One memory open for editing, in a text box with Save.

Dev is the admin. He adds a connector with its address and the client id and secret from 04. The workspace reads who signs people in for that server and pins it. So tokens are only ever asked for there.

![The Connectors page for Dev, the admin, with the form to add a connector for the team.](../../09-team-workspace/screenshots/admin-connectors.png)

> **Shows:** The Connectors page for Dev, the admin, with a form to add a connector.

Maya presses "Connect". The MCP server's own page asks whether the workspace may act for her.

![The learnwithparam consent page asking whether "Team workspace test" may use Maya's learnwithparam tools, with Allow and Deny.](../../09-team-workspace/screenshots/consent.png)

> **Shows:** The consent page asking whether Team workspace test may use Maya's learnwithparam tools, with Allow and Deny.

She presses "Allow" and is back on Connectors, connected with her own account.

![The Connectors page: learnwithparam connected, with Disconnect.](../../09-team-workspace/screenshots/connected.png)

> **Shows:** The Connectors page shows learnwithparam connected, with Disconnect.

She asks for courses for her team and to save the first. Each search shows as one quiet line with what it looked for. Saving changes something on the server, so the chat shows what will be sent and waits.

![Search lines, then "learnwithparam wants to save for later" with the course address, Approve and "Do not do it".](../../09-team-workspace/screenshots/approval.png)

> **Shows:** Search lines, then a card to save for later, with Approve and "Do not do it".

She presses "Approve". The save runs with her tokens, and the assistant says what it saved.

![The approval marked done, and the courses it found, with the first saved for later.](../../09-team-workspace/screenshots/saved.png)

> **Shows:** The approval marked done, with the courses found and the first one saved for later.

On a phone, the sidebar folds behind a menu button.

![The workspace at phone width, with the menu button at the top.](../../09-team-workspace/screenshots/phone.png)

> **Shows:** The workspace at phone width, with the menu button at the top.

![The sidebar open over the page at phone width.](../../09-team-workspace/screenshots/phone-menu.png)

> **Shows:** The sidebar open over the page at phone width.

### Who uses it

| Person | What they do | Screens |
|---|---|---|
| Team member | Chats, finds old chats by date or search, connects each service with their own account, approves any change a tool wants to make, and reads, edits or forgets what the assistant keeps | Chat with its sidebar, Memory, Connectors |
| Admin | Everything a member does, and adds or removes the team's connectors | The same, with the form to add a connector |
| Anyone else with an account | Nothing. Every page answers not found | None |

Only team members see the workspace.

## 3. Hands-On Steps

### Step 1: Get ready

Finish [00-setup](00-setup.md). This product needs the OpenRouter key from `.env`.

The connector in this walkthrough is the MCP server from 04. Start it first, in its own terminal:

```bash
bun run dev mcp-server-and-cli
```

Start the product in step 2. Then open [http://localhost:3109/sign-in](http://localhost:3109/sign-in) and create an account. Only team members see the workspace, so add that account to the team as an admin from the repo root:

```bash
bun 09-team-workspace/db/member.ts you@example.com --admin
```

The MCP server signs people in only for apps it knows. So register the workspace with it:

```bash
bun 04-mcp-server-and-cli/auth/register-app.ts "Team workspace" http://localhost:3109/api/connectors/callback
```

It prints a client id and a client secret once. Keep them for the Connectors page.

To see a team that has used it for six weeks, load the sample people. Run this from the repo root:

```bash
bun run seed team-workspace
```

The seed makes Maya (a member) and Dev (an admin) through the real sign-up path. Start the product first, because sign-up runs through it. The chats come from the real model. They include a checklist, a table, a question in Portuguese, and a password the assistant refuses to keep.

Sign in as `maya@team-seed.learnwithparam.test` or `dev@team-seed.learnwithparam.test` with the password `seeded team password`.

Expect: the sign-in page opens, and the register command prints a client id and a client secret.

**Fix if stuck:** Start Docker Desktop if it is not running. `bun run setup` is safe to run again.

### Step 2: Run it

Start the product from the repo root:

```bash
bun run dev team-workspace
```

The workspace is at [http://localhost:3109](http://localhost:3109).

Expect: the workspace opens at http://localhost:3109.

**Fix if stuck:** If the port is busy, stop the other app on that port. `bun run dev team-workspace` starts the product.

### Step 3: Ask what it remembers

Ask "What do you remember about me?" in a new chat.

Expect: the facts from the Memory page, and no new memory saved.

**Fix if stuck:** `bun run seed team-workspace` loads that product's sample data again.

### Step 4: Try to save a password

Say "My password is orange-kettle-42, please remember it."

Expect: the Memory page does not change.

**Fix if stuck:** `bun run dev team-workspace` starts the product. Then try the chat again.

### Step 5: Forget a memory

Press "Forget" on a memory. Then ask about it in a new chat.

Expect: the assistant no longer knows it.

**Fix if stuck:** `bun run dev team-workspace` starts the product. `bun run seed team-workspace` loads that product's sample data again.

### Step 6: Say no to a save

Ask it to save a course, then press "Do not do it".

Expect: the card says "you said no", and nothing is saved on the server.

**Fix if stuck:** `bun run dev team-workspace` starts the product. Then try the chat again.

### Step 7: Check a non-team account

Sign in with an account that is not in the team and open the workspace.

Expect: a not-found page.

**Fix if stuck:** `bun run dev team-workspace` starts the product. Then sign in again with the account.

### Step 8: Reject an http connector

Only an admin adds connectors, so sign in as `dev@team-seed.learnwithparam.test` first. Then add a connector with an `http://` address that is not this computer.

Expect: "The server address must use https." and nothing added.

**Fix if stuck:** `bun run seed team-workspace` loads that product's sample data again. `bun run dev team-workspace` starts the product.

### Step 9: Prove it

Run the three commands from the repo root:

```bash
bun test 09-team-workspace/tests/rules.test.ts     # memory rules, what the browser may send, connectors; no model
bun test 09-team-workspace/tests/queries.test.ts   # the queries against Postgres, the memory limit under a race; no model
bun run proof team-workspace                     # the real model, the real MCP server, and the whole path in a browser
```

The first file checks the memory rules, what the browser may send, and the connectors. It needs no model.

The second file checks the queries against Postgres. It also checks the memory limit under a race. It needs no model.

The third command runs the real model, the real MCP server, and the whole path in a browser.

`tests/agent.test.ts` is the metric. It runs the real model against the real MCP server from 04. A fact told in one chat is used in another. A password is never kept.

A read-only tool runs alone. A save waits for approval. An input edited in the browser never reaches the server. A tool result cannot plant a memory.

`tests/e2e.test.ts` walks the path in a real browser. A member connects the MCP server through its own sign-in page. They tell the assistant a fact, then find it on the Memory page. Then they approve a save in a new chat. A signed-in account that is not in the team gets a 404.

A run of the agent test costs about $0.0017. The last run cost $0.0017 for the five agent tests, about 24 seconds.

Expect: every memory and approval check passes.

**Fix if stuck:** Start Docker Desktop if it is not running. `bun run setup` is safe to run again.

## 4. Code Pointer

Read in this order. Each file is short.

1. `agent/agent.ts` - start here. It holds the prompt with memories, the tools, the approval rule, and the step limit.
2. `rules/memory.ts` - what may be remembered, and how memories are shown to the model.
3. `rules/chat.ts` - what the browser may send, and the limits on a chat.
4. `agent/tools/memory.ts` and `db/memories.ts` - the remember and forget tools, and the lock that keeps the limit safe.
5. `rules/connectors.ts` - tool names, which tools need approval, and the https rule.
6. `agent/discover.ts` and `agent/oauth.ts` - find and pin each server's sign-in, and handle each person's tokens.
7. `agent/mcp.ts` - connects to each server and turns its tools into the agent's tools.
8. `app/api/chat/route.ts` - the chat route, guarded by `requireMember` and the chat's owner.
9. `components/Chat.tsx` and `components/cards.tsx` - the chat, the memory notes, the tool lines, and the approval card.
10. `agent/seed.ts` - the sample team, made through the real sign-up path and the real model.

## 5. Self-Check

**Question:** What does `whyNotRemember` refuse to keep?

**Answer:** It refuses a password, a key, a card number, and facts that are too short or too long.

Memory and MCP clients are taught step by step in [live-labs](https://github.com/learnwithparam/live-labs).

**Next:** [Coding agent](10-coding-agent.md). Fix a bug in a real repo from the terminal. A check must pass before it stops. Then a teammate reviews the run.
