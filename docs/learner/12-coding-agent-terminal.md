# Coding agent terminal

The coding agent from 10, as a terminal app you work in, shaped like Claude Code and Pi.

## 1. Hook & Goal

**The problem:** With 10, the agent runs as one command. It prints what happened, then the run is over.

That is right for a job you hand off. It is wrong for a job you do together.

When you sit with the agent, you want to read each change before it lands. You want to say no to the one that looks wrong, and stop it when it wanders.

So this product shows two ideas.

**A terminal UI is a real UI.** It has components, state and a keyboard handler, written in React with OpenTUI, the library OpenCode runs on. It is tested the way a web page is. Tests render frames, and they drive the real app in a real pseudo-terminal.

**A person in the loop, at the right moments.** Reading never waits. Changing a file or running a program waits for a yes.

The harness rules still come first. What they refuse stays refused. No answer from you can allow it. You can only say no to what they would allow.

The agent, its tools and its rules are the same code as 10's, in `packages/coding-harness`. Only the screens and the questions are new.

**Your goal:** Run `/practice months` and watch the tests go from 11 failing to all passing. Read the first edit's diff in the prompt, and allow edits until you quit.

Then run it again and say no. The agent tries another way, and nothing changes. Press Esc to stop it. Send a run to 10's review site with `/upload`.

## 2. Picture & Mental Model

```mermaid
flowchart LR
  keys["Your keys"] --> app["App<br/>one keyboard handler"]
  app -->|Enter| submit["submit<br/>a task or a / command"]
  submit --> run["Terminal.run"]
  run --> harness["runAgent<br/>packages/coding-harness"]
  harness -->|each event| items["itemFor<br/>a line on screen"]
  harness -->|edit, write, run| ask{{"ask<br/>allowed already?"}}
  ask -->|no| prompt["Permission prompt<br/>diff and 3 answers"]
  prompt -->|1, 2 or 3| harness
  items --> screen["Transcript and status line"]
  harness --> file["Session file<br/>/upload sends it to 10"]
```

> **Shows:** Your keys reach the app. The harness asks before each change, and your answer goes back to it.

### How it works

1. **The screen is React.** `tui/App.tsx` lays out the screen with OpenTUI's flexbox. It places the header, the transcript, the prompt, the input box and the status line. One `useKeyboard` handler sends each key to the prompt while one waits, else to the input box. So a key never does two things.

2. **One store, many screens.** `agent/agent.ts` holds a `Terminal`. It keeps the lines on screen, the status, and the prompt that waits. The screens read it with `useSyncExternalStore`. The tests read the same object with no screen at all.

3. **Harness events become lines.** `runAgent` from the harness reports each event. `rules/screen.ts` turns each one into a line with a tone. Green means done, red means failed, and yellow means refused. It also keeps the status: steps, tokens, money and the last check.

4. **The harness asks, the person answers.** Before an edit, a write or a program that is not read-only, the harness calls `ask`. `Terminal.ask` resolves straight away if you said "allow until I quit" for that kind of call.

   Otherwise it shows the prompt and waits. `rules/answers.ts` turns 1, 2, 3, y or n into an answer. A no goes back to the model as a refused call, so it tries another way.

5. **Diffs are worked out, not trusted.** `rules/diff.ts` compares the file before and after, line by line, and each line carries its sign. So the prompt shows what will change, not what the model says. A plus means added, a minus means taken out, and a dim dot means kept. So code is never read as the model's words, by you or by the screen check.

6. **The model's markdown is drawn, not printed.** `rules/markdown.ts` turns backticks and bold into styled pieces. The tests fail if raw markdown reaches the screen.

7. **Esc is a real stop.** It aborts the model call in flight. The run ends as stopped, and it is still saved.

### What you will see

![The app as it opens: "/pr" typed in the input box, and /practice months, weeks and release offered with (Tab).](../../12-coding-agent-terminal/screenshots/welcome.png)

> **Shows:** The app as it opens, with "/pr" typed and the commands offered for Tab.

`/practice months` makes a fresh copy of `vercel/ms`. It runs its tests before any change (11 fail), then starts the agent. Each tool call is one line. The first edit stops and asks, with the change itself in the prompt.

![The permission prompt: "Edit src/index.ts?", the diff adding a months unit on green, and three answers: yes this once, yes and allow edits until I quit, no.](../../12-coding-agent-terminal/screenshots/permission.png)

> **Shows:** The permission prompt for an edit, with its diff and three answers.

Press 2 and the agent carries on. Each later edit shows its diff in the transcript. The run ends when the check passes, and the status line turns green.

![The end of the run: edits with their diffs, "Check passed: 163 passed", "Saved this run", and the status line showing 163 passed for under half a cent.](../../12-coding-agent-terminal/screenshots/passed.png)

> **Shows:** The end of a passed run, showing its edits and the green status line.

Ctrl+O opens each tool's output, such as the tests the agent ran.

![Ctrl+O on: the output of bun test under the tool line, cut after 12 lines, and "Ctrl+O less" in the status line.](../../12-coding-agent-terminal/screenshots/detail.png)

> **Shows:** Ctrl+O open, showing the bun test output under its tool line.

Press 3 instead and the agent hears that you said no. It tries another way, and the change never lands.

![A run where the first edit got a no: "Not allowed to change src/index.ts: you said no", and the agent still working.](../../12-coding-agent-terminal/screenshots/said-no.png)

> **Shows:** A run where the first edit gets a no, and the agent keeps working.

Esc stops the run. The run is saved either way, so you can still send it for review.

![After Esc: "Stopped. You stopped the run." and "Saved this run", with the tests still 11 failed.](../../12-coding-agent-terminal/screenshots/stopped.png)

> **Shows:** The screen after Esc, showing a stopped run that is still saved.

`/help` lists every command and key.

![The help: /practice, /login, /upload, /logout, /clear, /exit, and the keys Esc, Ctrl+O, Up and Down.](../../12-coding-agent-terminal/screenshots/help.png)

> **Shows:** The help screen, listing the slash commands and the keys to use.

### Who uses it

| Person | What they do | Screens |
|---|---|---|
| Developer | Types tasks, reads each change, answers each prompt, stops a run, sends a run for review | The transcript, the permission prompt, the input box, the status line |
| Reviewer | Replays a run the developer uploaded, on 10's review site | 10's Waiting for review and Replay pages |

There is no sign-in to use the app. `/login` and `/upload` use the same account as `bun run code login` in 10. So a run made here shows up on 10's review site like any other run.

## 3. Hands-On Steps

### Step 1: Get ready

Finish [00-setup](00-setup.md). This product needs only the OpenRouter key from `.env`, and `git` on your machine.

To send a run for review, also run 10's review site: see [10-coding-agent](10-coding-agent.md).

Expect: 00-setup is finished, and the OpenRouter key is in `.env`.

**Fix if stuck:** The .env file holds the keys. Start Docker Desktop if it is not running.

### Step 2: Run the app

From the repo root:

```bash
bun run terminal                                  # then type /practice months
bun run terminal --repo ../my-app                 # give it tasks in your own git repo
bun run terminal --repo ../my-app --check "bun test"
```

Your own repo must have nothing uncommitted, the same rule as 10. The check is the command that says done. It is `bun test ./src` unless you pass one.

Expect: the app opens with an input box and a status line.

**Fix if stuck:** `bun run setup` is safe to run again. Start Docker Desktop if it is not running.

### Step 3: Start the first run

Run `bun run terminal`, type `/pr` and press Tab, then Enter.

Expect: `/practice months` runs, the check before shows 11 failed, and the first edit stops at a prompt with its diff.

**Fix if stuck:** The .env file holds the keys. Start Docker Desktop if it is not running.

### Step 4: Allow the edits

At the prompt, press 2.

Expect: no more prompts for edits, the run ends with "Check passed: 163 passed", and the status line turns green.

**Fix if stuck:** Press 1 to say yes to this one edit only.

### Step 5: Say no to an edit

Run `/practice months` again and press 3 at the first prompt.

Expect: "Not allowed to change src/index.ts: you said no", and the agent tries another way.

**Fix if stuck:** Press 2 at the first prompt to allow edits instead.

### Step 6: Stop a run

While it works, press Esc.

Expect: "Stopped. You stopped the run." and "Saved this run".

**Fix if stuck:** Run `/practice months` again, then press Esc while the agent is still working.

### Step 7: Open a tool's output

Press Ctrl+O, then Ctrl+O again.

Expect: each tool's output opens under its line, then closes.

**Fix if stuck:** Type `/help` to see every key.

### Step 8: Bring back your last input

Press Up in the empty input box.

Expect: the last thing you typed comes back.

**Fix if stuck:** Type a task and press Enter first, so there is something to bring back.

### Step 9: Try upload before login

Type `/upload` before `/login`.

Expect: a message in words asking you to sign in first, and the app keeps running.

**Fix if stuck:** Type `/login` first, then try `/upload` again.

### Step 10: Run without a repo

Type `fix the typo in the readme` without `--repo`.

Expect: "No repo to work in", with the two ways to give it one.

**Fix if stuck:** Start the app with `--repo`, as in Step 2.

### Step 11: Prove it

Run these three commands from the repo root:

```bash
bun test 12-coding-agent-terminal/tests/rules.test.ts   # commands, history, answers, diffs, lines, markdown; no model
bun test 12-coding-agent-terminal/tests/tui.test.tsx    # the screens rendered in a test: the prompt, Always, Esc, Tab, Ctrl+O
bun run proof coding-agent-terminal                     # the real model, and the real app in a pseudo-terminal
```

`rules.test.ts` checks commands, history, answers, diffs, lines and markdown. It needs no model.

`tui.test.tsx` renders the screens in a test and presses keys. It checks the prompt, Always, Esc, Tab and Ctrl+O. Pressing 3 says no. Pressing 2 lets the next edit run with no prompt. Esc while a prompt waits answers no.

`agent.test.ts` is the metric: it runs the real model on fresh copies of `vercel/ms`. It answers each prompt the way a person would. A yes to each prompt ends with the check passing, and the test runs that check again itself. A no to each prompt ends with an empty diff, and the file records only refusals you made. Esc after the first tool ends the run as stopped, and the run is still saved.

`e2e.test.ts` starts `bun run terminal` in a real pseudo-terminal. It reads the screen through xterm.js, the terminal emulator in VS Code. It types `/pr`, presses Tab and Enter, and says yes at each prompt until the real fix passes. Each screen goes through `checkScreen`, which fails on raw markdown or a raw tool id. The session file it finds on disk must say passed.

Last run (26 Nov 2026): yes passed in 11 steps after 1 prompt for $0.0037. The no run ended out of steps with 9 refusals and no change for $0.0156. Esc stopped after 1 step.

Expect: the pseudo-terminal run passes. The last run took 23 seconds.

**Fix if stuck:** Start Docker Desktop if it is not running. The .env file holds the keys.

## 4. Code Pointer

Read these in order. Each file is short.

1. `tui/main.tsx` - start here. It sets the options, starts the screen, and quits cleanly.
2. `tui/App.tsx` - the layout and the one keyboard handler. It lays out the screen, and one handler reads each key.
3. `agent/agent.ts` - the `Terminal` store: run, ask, answer and stop. It holds the run, the questions, the answers and the stop.
4. `rules/screen.ts` - a harness event as a line on screen, and the status line. It turns each event into a line.
5. `rules/answers.ts` and `../packages/coding-harness/rules/permission.ts` - which calls wait for you, and what each answer does. They show which calls wait and what each answer does.
6. `tui/Permission.tsx`, `tui/Diff.tsx` and `rules/diff.ts` - the prompt and the diff inside it. They make the prompt and the diff.
7. `tui/editor.ts`, `rules/history.ts` and `rules/commands.ts` - the input box, Up and Down, and the slash commands. They hold the input box, Up and Down, and the slash commands.
8. `tui/Transcript.tsx`, `tui/Prose.tsx` and `rules/markdown.ts` - the model's words with their markdown drawn. They show the model's words with the markdown drawn.
9. `agent/commands.ts` - what Enter does, and how a failure shows in words. It decides what Enter does.
10. `../packages/coding-harness/agent/agent.ts` - the same loop 10 runs, with `ask` and `signal` passed in. It is the loop 10 runs, with `ask` and `signal` passed in.

## 5. Self-Check

**Question:** Which calls wait for a yes from you before they run?

**Answer:** Changing a file or running a program waits for a yes. Reading never waits.

To learn terminal apps, a person in the loop, and agent harnesses step by step, read [live-labs](https://github.com/learnwithparam/live-labs).

**Next:** [Marketplace analyst](13-marketplace-analyst.md). Answer a marketplace team's questions with SQL over its own orders, without sending a row to the model.
