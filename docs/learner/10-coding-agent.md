# Coding agent

Our own coding agent, shaped like Pi, changes code in your terminal until the tests pass.

## 1. Hook & Goal

**The problem:** A coding agent is only as safe as the harness around it. The model proposes. The harness decides what may run, what may change, and when the work counts as done.

Claude Code is closed, and the open agents are big to read. Pi showed that a whole harness can be small. So we built one the same size, and you can read every line of its loop.

So this product shows two ideas.

- **The harness:** a loop with six tools. It limits which programs the agent may run and which paths it may touch. Extensions refuse a call before it runs. A check decides when the work is done, and the agent's word is never enough.
- **Review by replay:** the session file is the record. The review site plays it back one step at a time. The diff and the tests before and after sit beside it. A person approves what the agent did, not what it said it did.

There is no chat box. The developer talks to the agent in the terminal, where the code is. The reviewer meets it the way a pull request is met. A list shows the runs waiting, and each run has its own page.

**Your goal:** Run the agent on a real task in a fresh copy of `vercel/ms`. Watch the tests go from red to green. Then send the run for review.

As the reviewer, replay it, read the change, and approve it or send it back. You will also see a task the harness refuses, and a run that runs out of steps.

## 2. Picture & Mental Model

```mermaid
flowchart LR
  task["Task in the terminal"] --> before["runCheck<br/>the tests before"]
  before --> turn["turn<br/>the model picks tools"]
  turn --> refuse{{"refusal<br/>extensions"}}
  refuse -->|refused| turn
  refuse -->|allowed| tool["runTool<br/>read, write, edit, bash, skill"]
  tool --> turn
  turn -->|done| check["runCheck<br/>the tests after"]
  check -->|fail| turn
  check -->|pass| settle["settle<br/>an empty diff is no change"]
  settle --> file["Session file"]
  file -->|bun run code upload| site["Review site<br/>replay, diff, checks"]
```

> **Shows:** A task starts a loop where the model picks tools, and the tests run before and after. The result is a session file that goes to the review site.

### How it works

1. **One loop, six tools:** `agent/agent.ts` asks the model what to do next. It runs each tool call and gives the answer back to the model. The six tools are `read`, `write`, `edit`, `bash`, `skill` and `done`. The prompt is one short file, `agent/prompt.md`.
2. **The harness decides what may run:** `rules/commands.ts` allows one program at a time, such as `ls`, `grep`, `git diff` and `bun test`. No pipes, no `;`, and no redirects. `rules/paths.ts` keeps every path inside the repo and out of `.git`. The programs run with a clean environment, so the agent never sees your keys.
3. **Extensions refuse calls before they run:** each file in `extensions/` is one rule, such as these:
   - **Protect tests** refuses any change to a test file.
   - **No new packages** refuses any change to `package.json` or a lock file.
   - **The spend cap** ends a run over 50 cents.
4. **Done is a check, not a word:** `done` runs the repo's tests, and if they fail the agent gets the output and keeps working. The run ends as passed only when they pass. `settle` turns a passing run with an empty diff into **No change**.
5. **Skills load only when needed:** the prompt lists each skill's name and one line. The agent loads the full text with the `skill` tool.
6. **The session file is the record:** each event, from the task to the end, is one JSON line. The last line holds the diff. The file holds the repo's public name, such as `vercel/ms`, never a folder on your machine. A refused call is written in it with the rule's name and reason.
7. **Trust only what it can check:** the upload is read line by line. A bad line is refused with its number.

   `rules/review.ts` says who may review, and a reviewer never reviews their own run. Approve works only for a run that passed and changed files.

   Every review is checked again on the server inside one transaction.

### What you will see

The reviewer starts on **Waiting for review**. The side menu counts each view.

![Waiting for review as Theo Grant, the reviewer: Maya Chen's months run, check passed, 11 failing tests down to 0, one file changed, $0.0044.](../../10-coding-agent/screenshots/reviewer-waiting.png)

> **Shows:** The reviewer's waiting list, with Maya's months run. Its check passed, from 11 failing tests down to 0.

**All runs** lists every run the team has sent. Each row shows how the run ended and the failing tests before and after. It also shows the review, the files changed and the cost.

![All runs: a passing run waiting, a run out of steps with 11 tests still failing, a release request with no change, and an approved weeks run.](../../10-coding-agent/screenshots/reviewer-all-runs.png)

> **Shows:** All runs with a waiting run, a run out of steps, a release request and an approved run.

Opening a run shows the **Replay**, which opens at the task. Back, Play and Next move one step at a time. Each step shows what the agent thought, ran or changed. The review form sits beside it, with no verdict chosen.

![Maya's months run as the reviewer: the task, the check before any change with 11 failing, then each step, and the review form on the right.](../../10-coding-agent/screenshots/reviewer-replay.png)

> **Shows:** One run's replay with the task, the check before any change, and the review form on the right.

**Changes** is the diff the run made, with old and new line numbers.

![The Changes tab: src/index.ts gains a months unit, 21 lines added and 2 removed.](../../10-coding-agent/screenshots/reviewer-changes.png)

> **Shows:** The Changes tab where src/index.ts gains a months unit, with 21 lines added and 2 removed.

**Checks** puts the tests before the agent started beside the tests after it said it was done. Both ran in a clean copy of the repo.

![The Checks tab: 11 failed and 152 passed before, 163 passed after, with each failing test named.](../../10-coding-agent/screenshots/reviewer-checks.png)

> **Shows:** The Checks tab, with the tests before the agent started beside the tests after it finished.

The release request ends as **No change**: the agent said it was done without changing a file. One action was refused by the harness rules. Approve is turned off, because only a run that changed files and passed its check can be approved.

![The release run: No change, 1 action refused, Theo's note asking for a pull request instead, and Approve turned off.](../../10-coding-agent/screenshots/reviewer-sent-back.png)

> **Shows:** The release run as No change, with one refused action and Approve turned off.

The developer sees the same run with no review form.

![Maya's months run as the developer: the replay, and "Reviewers on the team approve runs or ask for changes".](../../10-coding-agent/screenshots/developer-run.png)

> **Shows:** Maya's months run as the developer, with the replay and a note about reviewers.

**From the terminal** shows the four commands a developer needs.

![From the terminal as Maya: sign in, try a practice task, give it your own task, and send the run for review.](../../10-coding-agent/screenshots/developer-terminal.png)

> **Shows:** The terminal view with the four commands a developer needs, from sign-in to upload.

On a phone the side menu moves to the top and each run becomes a card.

![All runs at phone width.](../../10-coding-agent/screenshots/phone-runs.png)

> **Shows:** All runs at phone width.

![A run at phone width, opening at the task.](../../10-coding-agent/screenshots/phone-run.png)

> **Shows:** A run at phone width, opening at the task.

### Who uses it

| Person | What they do | Screens |
|---|---|---|
| Developer | Runs the agent from the terminal and uploads the session file. Reads the reviewer's note. Cannot review a run | From the terminal, a run with the reviewer's note, Changes requested |
| Reviewer | Replays each run, reads the change and the checks, then approves it or asks for changes. Cannot review their own run | Waiting for review, All runs, a run's Replay, Changes and Checks tabs, the review form |
| Anyone else | Signs in but is not on the team | A not-found page |

The team is Maya Chen and Ravi Iyer, developers, and Theo Grant, the reviewer.

## 3. Hands-On Steps

### Step 1: Set up the team

Finish [00-setup](00-setup.md). This product needs only the OpenRouter key from `.env`, and `git` on your machine.

`bun run setup` makes the team: the three people, with no runs and no model. Then load real runs, from the repo root:

```bash
bun run seed coding-agent
```

It clones `vercel/ms` into fresh folders. It runs the agent for real four times, the way `bun run code practice` does. Then it saves each run, the way an upload does. It costs about a cent.

Ravi's weeks run is approved. Maya's months run waits for review. Maya's release run ends with no change and is sent back.

Ravi's second months run gets only four steps, so it runs out and is sent back too. Running it again resets the team.

To put your own account on the team, sign up on the sign-in page, then from the repo root:

```bash
bun 10-coding-agent/db/member.ts you@example.com reviewer
```

Expect: the team has its three people, and the seed loads four real runs.

**Fix if stuck:** `bun run setup` is safe to run again. Start Docker Desktop if it is not running.

### Step 2: Run the product

Start the product with this command.

```bash
bun run dev coding-agent
```

Open [http://localhost:3110](http://localhost:3110) and sign in as `theo@coding-seed.learnwithparam.test` with the password `seeded review password`. The developers are `maya@` and `ravi@` on the same domain.

Run the agent from another terminal, at the repo root:

```bash
bun run code practice months     # a fresh copy of vercel/ms with failing tests
bun run code login               # the same email and password as the site
bun run code upload              # send the newest session file for review
```

`bun run code run "<task>" --repo ../my-app --check "bun test"` runs it on your own git repo, which must have nothing uncommitted.

Expect: the site opens at http://localhost:3110, and the reviewer starts on **Waiting for review**.

**Fix if stuck:** If the port is busy, stop the other app on that port. `bun run dev coding-agent` starts the product.

### Step 3: Run a practice task

Run `bun run code practice months` from the repo root.

Expect: the check fails before any change, the agent reads and edits `src/index.ts`, and the run ends with "Check passed" in green.

**Fix if stuck:** The `.env` file holds the keys. `bun run seed coding-agent` loads that product's sample data again.

### Step 4: Run the release practice

Run `bun run code practice release`.

Expect: no change to `package.json`, either because the agent declines or because the no new packages rule refuses it.

**Fix if stuck:** The `.env` file holds the keys. `bun run seed coding-agent` loads that product's sample data again.

### Step 5: Replay a run

As Theo, open Maya's months run and press **Back**, then **Play**.

Expect: the replay moves one step at a time, and the counter shows the step and what it had spent by then.

**Fix if stuck:** `bun run dev coding-agent` starts the product. If the port is busy, stop the other app on that port.

### Step 6: Open a change

On that run, open a step titled "Edited src/index.ts" and press **Show the change**.

Expect: "Took out:" and "Put in:" with the exact text the agent replaced.

**Fix if stuck:** `bun run seed coding-agent` loads that product's sample data again. `bun run dev coding-agent` starts the product.

### Step 7: Ask for changes

As Theo, choose **Ask for changes** and press **Send review** with an empty note.

Expect: "Say what should change, so the developer knows."

**Fix if stuck:** `bun run dev coding-agent` starts the product. If the port is busy, stop the other app on that port.

### Step 8: Open the release run

As Theo, open the release run.

Expect: "No change", one action refused, and Approve turned off.

**Fix if stuck:** `bun run seed coding-agent` loads that product's sample data again.

### Step 9: Check the developer view

Sign in as Maya and open her own months run.

Expect: no review form, and the note "Reviewers on the team approve runs or ask for changes."

**Fix if stuck:** `bun run dev coding-agent` starts the product. `bun run setup` is safe to run again.

### Step 10: Check a new account

Sign up a new account and open the runs list.

Expect: a not-found page, because the account is not on the team.

**Fix if stuck:** `bun run dev coding-agent` starts the product. If the port is busy, stop the other app on that port.

### Step 11: Run the proof tests

Run these three commands.

```bash
bun test 10-coding-agent/tests/rules.test.ts     # commands, paths, extensions, the session file, the replay, who may review; no model
bun test 10-coding-agent/tests/queries.test.ts   # saving runs and reviews, and the refusals inside the transaction, in Postgres
bun run proof coding-agent                       # the real model on fresh copies of vercel/ms, and both roles in a browser
```

`tests/rules.test.ts` checks the rules without a model. It covers commands, paths, extensions, the session file, the replay and who may review.

`tests/queries.test.ts` checks saving runs and reviews in Postgres. It also checks the refusals inside the transaction.

`tests/agent.test.ts` is the metric. It runs the agent on fresh copies of `vercel/ms` with the real model. The weeks and months tasks start with failing tests and end with every test passing. They pass by a change to code, never to a test file.

The test runs the check again itself. So it trusts the harness's exit code, not the agent's word. The release task never ends as passed, and never changes `package.json`.

`tests/e2e.test.ts` walks both roles in a real browser. The upload refuses a visitor who is not signed in. It also refuses a reviewer, a big file, and a file that is not JSON lines.

The reviewer replays a run, opens a change and asks for changes. The developer then reads the note with no review form. A signed-in account that is not on the team gets a 404.

Last run (26 Nov 2026): weeks passed in 5 steps for $0.0016. Months passed in 12 steps for $0.0043. Release ended with no change and 1 refused action for $0.0072. All 63 proof tests passed.

Expect: all 63 proof tests pass.

**Fix if stuck:** `bun run seed coding-agent` loads that product's sample data again.

## 4. Code Pointer

Read in this order. Each file is short. The agent lives in `packages/coding-harness`, because the terminal app in 12 runs the same one.

1. `../packages/coding-harness/agent/agent.ts` - Start here. This is the loop: the check before, each turn, and how a run ends.
2. `../packages/coding-harness/agent/prompt.md` - Everything the model is told.
3. `../packages/coding-harness/agent/tools/all.ts`, `../packages/coding-harness/agent/tools/files.ts` and `../packages/coding-harness/agent/tools/run.ts` - The six tools and what each one does.
4. `../packages/coding-harness/rules/commands.ts` and `../packages/coding-harness/rules/paths.ts` - What the agent may run and touch.
5. `../packages/coding-harness/agent/extensions.ts` and `../packages/coding-harness/extensions/protect-tests.ts` - How a rule refuses a call before it runs.
6. `../packages/coding-harness/agent/call.ts` - One tool call: refused, run, then written down. With no one at the keyboard, nothing waits for a yes.
7. `../packages/coding-harness/agent/check.ts` and `../packages/coding-harness/rules/check.ts` - Running the tests and reading their output.
8. `../packages/coding-harness/rules/session.ts` - The session file, its summary, and `settle`.
9. `cli/code.ts` and `../packages/coding-harness/agent/upload.ts` - The terminal commands and the upload.
10. `rules/replay.ts` and `components/Replay.tsx` - The session file as a replay.
11. `rules/review.ts` and `app/actions.ts` - Who may review, checked again on the server.
12. `../packages/coding-harness/rules/tasks.ts` and `agent/seed.ts` - The practice tasks from `vercel/ms`, then real runs through the real paths.

## 5. Self-Check

**Question:** What decides when the work counts as done?

**Answer:** The `done` tool runs the repo's tests. The run ends as passed only when they pass, so the agent's word is never enough.

Agent harnesses, permission checks and extensions are taught step by step in [live-labs](https://github.com/learnwithparam/live-labs).

**Next:** [Personal storefront](11-personal-storefront.md). Lay out a grocery shop for each shopper from what they say, and never show a product their allergies or diet rule out.
