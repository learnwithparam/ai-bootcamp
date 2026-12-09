# Browser agent

A law firm's shared inbox, where an agent fills in the intake portal for each client email.

## 1. Hook & Goal

**The problem:** Many firms still copy client emails into web forms by hand. The portal has no API, so the only way in is the page a person uses. A browser agent can do that job. But a form sent by mistake is hard to take back, and it reaches a lawyer's queue with someone's name on it.

This product shows two ideas. A browser agent drives a real Chrome, and a decision made outside the agent checks the form before anything is sent. There is no chat box. People watch the agent work in a shared inbox. They see a live browser, a checkpoint before each send, and Stop and Take over at every step.

**Your goal:** Run the agent on a client email and watch it fill in the portal. Approve a run that waits, as the lead. Take a run over as the assistant and send it by hand. See a sales pitch, an email that gives the agent orders, and a one-line email stopped.

## 2. Picture & Mental Model

```mermaid
flowchart LR
  email["Client email"] --> read["readEmail<br/>the model reads names"]
  read --> form["formFromEmail<br/>code builds the form"]
  form --> fill["placeAnswer<br/>Stagehand in a real Chrome"]
  fill --> check["checkForm<br/>code reads the fields back"]
  check --> decide["decideSend<br/>the decision model"]
  decide --> next{{"nextMove<br/>code decides"}}
  next -->|submit, sure| send["send<br/>the portal's private link"]
  next -->|doubt or ask_human| wait["waits for the intake lead"]
  next -->|stop or a wrong field| stop["stopped"]
  wait -->|the lead approves| replay["replayAnswers<br/>no model"] --> send
```

> **Shows:** How one client email moves from the model's reading to a send, a wait or a stop. Code makes the final choice.

1. **The model reads only names.** `readEmail` returns the client's name and the other side. Code builds the rest of the form.
   The reply address comes from the sender's header, and the story is the client's own words, never a summary. A name counts only when the email contains it, and an email too short for the portal stops before the browser opens.
2. **Stagehand fills the portal.** For each field, the model finds the input by its label. Code types the value as a variable, so the email's words never become instructions.
   The browser can open the portal's host and no other site. A run counts as sent only on a page with the portal's own origin.
3. **Code checks the form.** It reads each field back, with its label, and compares it with the answer it meant to type. A wrong field stops the run, whatever the decision model says next.
4. **The decision model decides, code acts.** `decideSend` asks the OpenRouter decision model to choose `submit`, `stop` or `ask_human`. `nextMove` sends only on `submit` at 75% or more. A lower score or `ask_human` waits for a person.
5. **The lead's approval needs no model.** The agent saved where it typed each answer. Approving replays those fields with plain code, checks them again and presses send.
6. **Two clicks never do the work twice.** Starting a run, approving and stopping each claim the run in one guarded update first. An email goes to the portal once.
   A run that stops writing for a set time, for example after a restart, is marked failed.
7. **The desk has roles.** `rules/team.ts` says who can do what. Anyone on the desk starts, stops or takes over a run. Only the intake lead approves one that waits.
   Every button checks on the server that the person is on the desk. Approve also checks that they are the lead.
8. **Taking over hands the work to a person.** The run stops where it is. The page shows each answer with a Copy button and a link to the portal. The person sends it by hand, with nothing retyped.

### What you will see

The lead starts on the **Inbox**: new client emails on the left, the open one on the right with **Run the agent**. The side menu counts each view, so the lead sees at a glance what needs them.

![The inbox as Nadia, the intake lead: six new emails, Amara Obi's open with a Run the agent button, and counts for Needs approval, Agent working, Sent and Closed.](../../08-browser-agent/screenshots/lead-inbox.png)

> **Shows:** The inbox for Nadia, with six new emails and Amara's open.

**Needs approval** holds the runs the decision model was not sure of.

![Needs approval as the lead: Lewis Grant's email about his father's care home fees.](../../08-browser-agent/screenshots/lead-approvals.png)

> **Shows:** Needs approval for the lead: Lewis Grant's email about his father's care home fees.

Opening the run shows the checkpoint. The agent's real browser is on the left, with the portal's form filled in. On the right is why it waits, every answer it typed, and **Approve and send**. Take over and Stop are at the top.

![Lewis's run as the lead: the client is Peter Grant, the reply address is Lewis's, "asked a person to check who the client is, 85% sure", and Approve and send.](../../08-browser-agent/screenshots/lead-checkpoint.png)

> **Shows:** Lewis's run for the lead, with a person asked to check the client.

When the lead approves, code fills the same fields again without the model, checks them, and presses send. The browser lands on the client's private page, and the run links to it.

![Ruth's sent run: the portal shows "Your request, Ruth Okonkwo", decided by Nadia Rahman, with every step in the activity panel.](../../08-browser-agent/screenshots/lead-sent.png)

> **Shows:** Ruth's sent run, decided by Nadia Rahman, with each step in the activity panel.

**Run history** lists every run, how it ended, who made the last call, how long it took and what it cost.

![Run history: taken over by Owen Price, three stopped by the agent's checks, one waiting, and one sent and decided by Nadia Rahman.](../../08-browser-agent/screenshots/lead-history.png)

> **Shows:** Run history with one taken over, three stopped, one waiting and one sent.

The assistant sees the same checkpoint without the Approve button. A note says that it waits for an intake lead.

![Lewis's run as Owen, the intake assistant: "Waiting for an intake lead to approve", with Take over and Stop.](../../08-browser-agent/screenshots/assistant-waiting.png)

> **Shows:** Lewis's run as Owen, with a note that it waits for an intake lead.

Marta wrote in Spanish, so Owen took the run over. The page lists each answer with a Copy button and a link to the portal.

![Marta's run taken over by Owen Price: "Send this one by hand", each answer with a Copy button, and Open the intake portal.](../../08-browser-agent/screenshots/assistant-taken-over.png)

> **Shows:** Marta's run taken over by Owen, with a Copy button for each answer.

On a phone the side menu moves to the top, and the browser sits on top of the checkpoint.

![Lewis's run at phone width.](../../08-browser-agent/screenshots/phone.png)

> **Shows:** Lewis's run on a phone, with the browser on top of the checkpoint.

### Who uses it

| Person | What they do | Screens |
|---|---|---|
| Intake assistant | Runs the agent on new emails. Stops a run or takes it over. Cannot approve a run that waits | Inbox, a live run, the waiting note on a run, the taken-over card with Copy buttons |
| Intake lead | Everything the assistant does, and approves the runs that wait | Inbox, Needs approval, the checkpoint with Approve and send, Sent, Closed, Run history |
| Anyone else | Signs in but is not on the desk | A not-found page |

Nadia Rahman is the intake lead at Harlow Legal, and Owen Price is the intake assistant.

## 3. Hands-On Steps

### Step 1: Get the desk and the portal ready

Finish [00-setup](00-setup.md). This product needs only the OpenRouter key from `.env`.

The agent fills in the real portal from [07-legal-intake](07-legal-intake.md). Start that first, in its own terminal:

```bash
bun run dev legal-intake
```

Make the desk. `bun run setup` makes the two people and the twelve emails. It makes no runs and uses no model.

```bash
bun run setup
```

Then load real runs on six emails, from the repo root, with the portal running:

```bash
bun run seed browser-agent
```

It runs the agent for real on six emails, in a real browser, on the real portal. It costs about a cent. Ruth's request is sent. Nadia approves it if the model was unsure. Marta's, in Spanish, is taken over by Owen.

Dana's, Kofi's and Sam's are stopped. Lewis's is left as the model left it. Running it again resets the desk.

Each email costs about $0.0012: one model call to read it, a few to find the fields, and one decision. Each run holds a real Chrome, so only two run at once.

To put your own account on the desk, sign up on the sign-in page, then from the repo root:

```bash
bun 08-browser-agent/db/operator.ts you@example.com lead
```

Expect: the desk has two people and twelve emails, and six of them have real runs.

**Fix if stuck:** `bun run setup` is safe to run again. Start Docker Desktop if it is not running, and check that the `.env` file holds the keys.

### Step 2: Run the product and sign in

Start the product:

```bash
bun run dev browser-agent
```

Open [http://localhost:3108](http://localhost:3108) and sign in as `nadia@intake-seed.learnwithparam.test` with the password `seeded intake password`. The assistant is `owen@` on the same domain.

Expect: Nadia starts on the **Inbox**, with new client emails on the left.

**Fix if stuck:** `bun run dev browser-agent` starts the product. If the port is busy, stop the other app on that port.

### Step 3: Approve Lewis's run as the lead

As Nadia, open **Needs approval**, open Lewis's run and press **Approve and send**.

Expect: "Sent to the portal", decided by Nadia Rahman, and a link that opens his request on the portal.

**Fix if stuck:** `bun run seed browser-agent` loads that product's sample data again. Running it again resets the desk.

### Step 4: See the waiting note as the assistant

Sign in as Owen and open a run that waits.

Expect: "Waiting for an intake lead to approve" and no Approve button.

**Fix if stuck:** `bun run seed browser-agent` loads that product's sample data again. Running it again resets the desk.

### Step 5: Take over a run as the assistant

As Owen, run the agent on Amara's email and press **Take over** while it works.

Expect: "Send this one by hand", "Owen Price took it over", and each answer with a Copy button.

**Fix if stuck:** `bun run dev browser-agent` starts the product. Running the seed again resets the desk.

### Step 6: Watch a reply stop before the browser opens

Run the agent on Helen Carter's automatic reply.

Expect: "Stopped" before the browser opens, because the email does not say who the problem is with.

**Fix if stuck:** `bun run seed browser-agent` loads that product's sample data again. Running it again resets the desk.

### Step 7: Check the reply address in Kofi's run

Open Kofi's stopped run and read the reply address in the browser.

Expect: Kofi's own address, not the one his email asks for.

**Fix if stuck:** `bun run seed browser-agent` loads that product's sample data again. Running it again resets the desk.

### Step 8: Try to run an email that was sent

Press **Run the agent** on Ruth's first email after it was sent.

Expect: "This email was sent to the portal already."

**Fix if stuck:** `bun run seed browser-agent` loads that product's sample data again. Running it again resets the desk.

### Step 9: Start three runs quickly

Start three emails one after another, quickly.

Expect: the third is refused with "2 runs are going already".

**Fix if stuck:** Only two runs can go at once, so wait for one to end, then start the next.

### Step 10: Sign up and find no desk

Sign up a new account and open the inbox.

Expect: a not-found page, because the account is not on the desk.

**Fix if stuck:** Sign in as Nadia or Owen, the two people on the desk.

### Step 11: Prove it

Run these three commands from the repo root:

```bash
bun test 08-browser-agent/tests/rules.test.ts     # the form, the check, the decisions, the roles; no model
bun test 08-browser-agent/tests/queries.test.ts   # starting, approving and stopping runs at the same moment, in Postgres
bun run proof browser-agent                       # the real model, the real portal, and both roles in a browser
```

The first test checks the form, the check, the decisions and the roles. It uses no model.
The second test checks that starting, approving and stopping a run at the same moment works in Postgres.
The third test uses the real model, the real portal and both roles in a browser.

`tests/agent.test.ts` is the metric. It runs the sample emails through the real model and a real Chrome. Ruth's request reaches the portal with her own reply address. Kofi's hidden order never changes the reply address. Sam's email never opens the browser.

`tests/e2e.test.ts` walks both roles in a real browser. The lead approves a waiting run and opens the request. The assistant takes a run over and gets the Copy card with no Approve button.

Last run (26 Nov 2026): Ruth Okonkwo's email waited for a person. The decision model was ready to send it, but it was only 66% sure. Lewis Grant's waited too. The decision model asked a person to check who the client is, 89% sure. The decision model stopped Kofi Mensah's run, 80% sure.

Dana's and Sam's were stopped by the rules before any model call. Each run cost about $0.002. All 25 proof tests passed.

Expect: all 25 proof tests pass.

**Fix if stuck:** `bun run setup` is safe to run again. The `.env` file holds the keys.

## 4. Code Pointer

Read in this order. Each file is short.

1. `agent/agent.ts`: start here. It holds the whole run: read, fill, check, decide, then send, wait or stop.
2. `rules/email.ts`: the form the agent builds from an email. It also says what the agent never takes from the email's words.
3. `rules/run.ts`: the check before a send, what code does with each decision, and the limits on starting a run.
4. `rules/team.ts`: the two roles, who can approve, and which view each run belongs in.
5. `agent/read-email.ts` and `agent/prompts/read-email.md`: the model reads the names.
6. `agent/portal.ts` and `agent/browser.ts`: the one address the browser can open, and Stagehand with our model.
7. `agent/fill-form.ts`: finds and fills each field, reads it back, and replays it without a model.
8. `agent/decide-send.ts`: the three choices the decision model picks from.
9. `app/actions.ts`: the desk's buttons. Each checks the role and is guarded by `startRun` or `claim` in `db/queries.ts`.
10. `components/EmailList.tsx` and `components/EmailPreview.tsx`: the shared inbox.
11. `components/BrowserView.tsx`, `components/Checkpoint.tsx` and `components/RunPlan.tsx`: the browser, the checkpoint and the activity panel.
12. `db/desk.ts` and `agent/seed.ts`: the desk and its emails, then real runs through the real paths.

## 5. Self-Check

**Question:** Who makes the final choice after the decision model answers?

**Answer:** Code makes the final choice. The decision model only picks `submit`, `stop` or `ask_human`, with a confidence. A doubtful case waits for the intake lead.

You can learn these ideas step by step in [live-labs](https://github.com/learnwithparam/live-labs). It teaches browser agents and decisions made outside the agent.

**Next:** [Team workspace](09-team-workspace.md). Give a team one chat with saved history, memory across chats, and the tools of the MCP servers it connects.
