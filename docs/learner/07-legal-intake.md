# Legal intake

This product is a law firm's client intake, shaped like Clio Grow.

## 1. Hook & Goal

**The problem:** A small firm gets dozens of requests a week.

Most people do not know what a lawyer needs to hear. So a blank form gets half filled or abandoned.

Someone at the firm then reads each request. They work out the area of law and spot any deadline. They also check that the firm has not acted for the other side.

That last check matters most. A firm that takes a case against its own client breaks its professional rules.

This product shows three ideas.

**Collecting data by talking, not by form.** The agent reads each message. It fills in what it can and asks only for what is still missing.

The client sees every field and can change any of them before sending.

**A graph that pauses for a human.** The work is a series of steps, and two of them wait for a lawyer.

The place it stopped is saved in Postgres, so a restart loses nothing.

**Limits the model cannot cross.** The conflict check is plain code over the firm's records.

A lawyer can never accept a request with an exact conflict, whatever the model said.

**Your goal:** Tell the assistant about a problem as a client, check the form it filled, and send it.

Then sign in as a lawyer. Accept the request, edit the letter the model drafted, and approve it.

Open the client's private link and read the approved letter.

Last, sign in as a paralegal and see that only a lawyer can decide.

## 2. Picture & Mental Model

```mermaid
flowchart LR
  talk["Conversation<br/>(app/intake/actions.ts)"] --> collect["collect<br/>fills the form, asks what is missing"]
  collect --> talk
  talk -->|client presses Send request| assess["assess<br/>area, facts, deadline, names"]
  assess --> conflicts["checkConflicts<br/>plain code over the firm's records"]
  conflicts --> review{{"lawyerReview<br/>waits for a lawyer"}}
  review -->|accept or decline| write["writeLetter<br/>the model drafts"]
  write --> approve{{"approveLetter<br/>waits for a lawyer"}}
  approve --> done["The client reads the letter"]
  review -.->|"saved"| pg[(Postgres checkpoints)]
  approve -.->|"saved"| pg
```

> **Shows:** The client talks to an assistant that fills the form. The request waits at two points for a lawyer.

### How it works

1. Each client message goes to `collect`. It reads the chat, fills in the fields it finds, and asks one question. Code keeps a field only when the client's own words back it up. A name or email the client never typed is dropped.

2. The client's edit always wins. A field the client changes by hand is never written over by the agent. Only the client sends the form. The server checks every field again, even if the page showed something else.

3. Sending saves the request and answers at once. It gives the client a private link. Only a hash of the link is stored. The graph runs after the answer is sent, using Next.js `after`.

4. `assess` asks the model for the area of law. It also asks for a summary, the facts, a deadline and every person or company named. Code keeps a deadline only when it is a real date with a quote from the story. It keeps a name only when the story contains it.

5. `checkConflicts` has no model in it. It compares the client with the people the firm acted against. It also compares the other side with the firm's own clients. Names are compared without case, accents or words like Ltd.

6. `lawyerReview` calls LangGraph's `interrupt()`, so the graph stops. Its state is saved in Postgres under the request's id. A lawyer's decision resumes it with `Command({ resume })`, even from a new server process. If a decision breaks a rule, the step asks again with the reason.

7. `writeLetter` asks the model for a short letter that gives no advice. A decline gets no details of the request at all. So the draft has no name from the conflict check to repeat.

8. `approveLetter` pauses again. The client reads the lawyer's edited text, not the model's draft. Code refuses any letter that names a party from the conflict check, even one the lawyer typed in.

9. **Only a lawyer decides, and only once.** The server checks the role, so a paralegal's request is refused, even without the page. Each button first moves the status in one guarded update. So two lawyers pressing at once cannot both resume a request.

### What you will see

The firm's home page. It says which matters the firm takes, and what happens after you write.

![Harlow Legal's home page: "Trouble at work, at home or with a company?", the three areas the firm takes, and three steps from telling your story to a lawyer's reply.](../../07-legal-intake/screenshots/home.png)

> **Shows:** The firm's home page, with its three areas and three steps to a reply.

Lena writes one message about her gym. The form beside her fills in her name and the other side from her words. It also shows what is still needed.

![The intake page: Lena's message on the left, and on the right "2 of 4 needed" with her name and Quayside Fitness Ltd filled in. The assistant asks what she would like to happen.](../../07-legal-intake/screenshots/intake.png)

> **Shows:** Lena's message on the left, with her filled form on the right.

The same page on a phone puts the conversation first.

![The intake conversation at phone width, with Kofi Mensah's message about unpaid overtime and the assistant's question.](../../07-legal-intake/screenshots/phone.png)

> **Shows:** The intake chat on a phone, with the conversation first.

After sending, the client lands on a private page. Only someone with this link can open it.

![Lena Marsh's request page: a tracker at Received, and the details she sent.](../../07-legal-intake/screenshots/waiting.png)

> **Shows:** The private request page, with a tracker at Received.

The lawyer's intake board lists every open request. Each one shows its area, the date that matters, the conflict check and its status. The closest date comes first.

![The intake board: Kwame Asante's employment request due in 4 days at the top, and Sara Novak marked Possible match. Tabs for Needs a decision, Letters to approve, Answered and Failed sit at the top.](../../07-legal-intake/screenshots/board.png)

> **Shows:** The intake board, with the closest date at the top.

A matter opens on its summary. The steps along the top show where the graph is paused. The Next step panel holds the one action it waits for.

![Kwame Asante's matter: the steps with Lawyer decides highlighted, the assistant's reading and facts, and what the client sent with the deadline quoted from his words.](../../07-legal-intake/screenshots/summary.png)

> **Shows:** A matter page with its steps, facts, and the quoted deadline.

Tom's story names Marcus Bell, who is the firm's own client. Tom never typed that name as the other side. The model found it in his story, and code matched it.

![Tom Reyes's Conflicts tab: Marcus Bell in the request matches Marcus Bell, our client on M-2026-002.](../../07-legal-intake/screenshots/conflict.png)

> **Shows:** The Conflicts tab, where a name in the request matches a firm client.

A paralegal sees the same matter, but the decision buttons are off.

![Sara Novak's matter as Sam Okoro, a paralegal: "Only a lawyer can accept or decline a matter" with disabled Accept and Decline buttons.](../../07-legal-intake/screenshots/paralegal.png)

> **Shows:** A paralegal's view, with the decision buttons turned off.

After a lawyer decides, the model drafts a letter. The lawyer edits it, then approves it.

![Mei Lin's Letter tab: the drafted letter in an editable box and an Approve and send button.](../../07-legal-intake/screenshots/letter.png)

> **Shows:** The Letter tab, with an editable draft and an approve button.

The History tab reads the saved run back from its checkpoints.

![Tom Reyes's History tab: request sent, Read the request finished, Check conflicts finished, paused here for a lawyer.](../../07-legal-intake/screenshots/history.png)

> **Shows:** The History tab, listing each step the saved run went through.

The conflict records are the firm's past clients and opponents. Code checks each new request against them.

![The conflict records: nine names, each marked Our client or Against us, with its matter.](../../07-legal-intake/screenshots/records.png)

> **Shows:** The conflict records, each name marked as a client or an opponent.

### Who uses it

| Person | What they do | Screens |
|---|---|---|
| Prospective client | Tells their story with no account, checks the form, sends it, comes back for the reply | Firm site, intake (conversation and live form), request page |
| Paralegal | Reads the board, opens requests, reads the summary and the conflict check. Cannot accept, decline or approve | Intake board, matter page, conflict records |
| Lawyer | Everything a paralegal does, plus accepting or declining a request and approving the letter | Intake board, matter page with its Next step panel, conflict records |

Only staff see the board. Clients need no account to tell their story.

## 3. Hands-On Steps

### Step 1: Finish setup and give your account a role

Finish [00-setup](00-setup.md). This product needs only the OpenRouter key from `.env`.

`bun run setup` in 00-setup already made the tables for the paused steps. It also loaded the firm's records: nine past clients and opponents.

`bun run seed legal-intake` loads those records again and sends 12 client stories through the real graph.

The stories cover the hard cases. They include an urgent date and an exact and a possible conflict. They also include a family matter the firm does not take. One client writes in Portuguese.

Two end answered and one is declined. One waits for its letter to be approved. The rest wait for a lawyer.

Each conversation turn costs about $0.00015. Reading a request and drafting its letter costs about $0.0003.

One visitor can send `LEGAL_INTAKE_TURNS_PER_VISITOR` messages in 24 hours. The `.env.example` file sets that to 60. One email can make 3 requests a day. The firm takes 200 requests a day in all.

A visitor is counted by an address from one header. Your proxy sets that header, and `LEGAL_INTAKE_IP_HEADER` in `.env` names it. Any other header can be typed by the visitor, so it is never read.

On your own machine no proxy sets that header. So every browser counts as one visitor. If you run the browser agent's proof often, raise `LEGAL_INTAKE_TURNS_PER_VISITOR` in your `.env`.

Only staff see the board. Start the product in Step 2. Then open [http://localhost:3107/sign-in](http://localhost:3107/sign-in) and create an account. Then give it a role from the repo root:

```bash
bun 07-legal-intake/db/lawyer.ts you@example.com lawyer
bun 07-legal-intake/db/lawyer.ts someone@example.com paralegal
```

Expect: only accounts with a role can see the intake board.

**Fix if stuck:** `bun run setup` is safe to run again. The `.env` file holds the keys.

### Step 2: Start the product

The firm's site is at [http://localhost:3107](http://localhost:3107). The intake board is at [http://localhost:3107/queue](http://localhost:3107/queue). Start the product from the repo root:

```bash
bun run dev legal-intake
```

Expect: the firm's site is at http://localhost:3107.

**Fix if stuck:** If the port is busy, stop the other app on that port. Start Docker Desktop if it is not running.

### Step 3: Tell the assistant about a gym problem

On the intake page, write "I cancelled my gym in August and they keep taking money".

Expect: the assistant asks your name or what you want to happen, and the form shows what is still needed.

**Fix if stuck:** `bun run dev legal-intake` starts the product. If the port is busy, stop the other app on that port.

### Step 4: Check that your name stays

Tell the assistant your name, then change the name in the form, then send another message.

Expect: the name stays as you typed it.

**Fix if stuck:** `bun run dev legal-intake` starts the product. The `.env` file holds the keys.

### Step 5: Send a request with a conflict

Send a request whose story says "the letting agent, Marcus Bell, told me...".

Expect: a Conflict chip on the board, and "Accept the matter" refused with "must be declined".

**Fix if stuck:** `bun run seed legal-intake` loads that product's sample data again.

### Step 6: Send a request with a deadline

Send a request with "I have until 12 December 2026 to reply".

Expect: 2026-12-12 on the board, and the quote shown on the matter's summary.

**Fix if stuck:** `bun run seed legal-intake` loads that product's sample data again.

### Step 7: Restart the server before you approve

Accept a request, and before you approve the letter, stop the dev server and start it again.

Expect: the request still waits with its draft, and approving it works.

**Fix if stuck:** `bun run dev legal-intake` starts the product. If the port is busy, stop the other app on that port.

### Step 8: Try to decide as a paralegal

Sign in as a paralegal and open a request that needs a decision.

Expect: "Only a lawyer can accept or decline a matter", and the buttons are off.

**Fix if stuck:** Give the account the paralegal role with the command in Step 1.

### Step 9: Open a link with one character changed

Open a client's link and change one character.

Expect: a not-found page.

**Fix if stuck:** `bun run seed legal-intake` loads that product's sample data again.

### Step 10: Open the board with no role

Sign in with an account that has no role and open `/queue`.

Expect: a not-found page.

**Fix if stuck:** `bun run dev legal-intake` starts the product. If the port is busy, stop the other app on that port.

### Step 11: Prove it

Run these four commands from the repo root. Each one checks a different part.

`tests/pause.test.ts` runs the graph to the lawyer's pause in a separate process, which then exits. The test process finds the pause in Postgres. It tries an accept that breaks the rules and sees it refused while the request still waits. Then it resumes the request with a decline.

`tests/agent.test.ts` is the metric. It sends real requests through the real model. Ana's request is read as tenancy with her deadline of 12 December 2026. The draft mentions that date, and the client gets the lawyer's edited letter.

Tom's story names one of the firm's clients, so the conflict is found and an accept is refused. The decline letter names neither the conflict nor the person. A letter with that name typed in is refused.

`tests/e2e.test.ts` walks the path in a real browser. A client talks to the assistant and sends the form it filled. A paralegal finds the decision buttons off. A lawyer checks conflicts, accepts the request, edits and approves the letter. The client then reads it on their link.

An account with no role gets a 404 on the board and the records.

```bash
bun test 07-legal-intake/tests/rules.test.ts     # the conflict check, what a lawyer may decide, the public form; no model
bun test 07-legal-intake/tests/collect.test.ts   # filling the form, the client's edit wins, the board; no model
bun test 07-legal-intake/tests/pause.test.ts     # the pause survives the process that made it; no model
bun run proof legal-intake                       # the real model, and the whole path in a browser
```

Expect: all tests pass.

**Fix if stuck:** `bun run setup` is safe to run again. Start Docker Desktop if it is not running.

## 4. Code Pointer

Read in this order. Each file is short.

1. `agent/collect.ts` and `agent/prompts/collect.md` - start here. This is the conversation that fills the form.
2. `rules/collect.ts` - The form. `grounded` keeps only what the client said. `merge` makes the client's edit win.
3. `app/intake/actions.ts` - The two things a client can do: `talk` and `sendIntake`.
4. `agent/graph.ts` - The state, the five steps, and the saved checkpoints.
5. `rules/intake.ts` - The shapes, and what a lawyer can decide: `whyNotAccept`, `deadlineInStory`, `whyNotSend`.
6. `agent/nodes/assess.ts` and `agent/prompts/assess.md` - The model reads the request. Code drops what the story does not say.
7. `rules/conflicts.ts` and `agent/nodes/conflicts.ts` - The conflict check, with no AI in it.
8. `agent/nodes/review.ts` - The pause. It asks again when a decision breaks a rule.
9. `agent/nodes/write.ts`, `agent/prompts/letter.md` and `agent/nodes/approve.ts` - The draft, and the second pause.
10. `db/checkpoints.ts` and `agent/history.ts` - Where the paused state lives, and how the History tab reads it back.
11. `agent/agent.ts` - Starts, resumes and retries a request, and saves each step to its row.
12. `rules/board.ts` and `app/queue/actions.ts` - Who can decide, the board's tabs, and the lawyer's buttons.

## 5. Self-Check

**Question:** What does the conflict check use to find a match?

**Answer:** It uses plain code that compares names with the firm's records. No model is in it.

The live-labs course teaches graphs that pause for a person and resume later. It goes through the ideas one step at a time. Find it at [live-labs](https://github.com/learnwithparam/live-labs).

**Next:** [Browser agent](08-browser-agent.md). Turn client emails into requests on the firm's intake portal, and let a decision model say when to send.
