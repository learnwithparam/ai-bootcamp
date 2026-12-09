# Coding agent terminal

The coding agent from 10, as a terminal app you work in, shaped like Claude Code and Pi.
You type a task. The agent's words stream in, each tool call shows as one line, and every edit shows its diff.
Before it changes a file or runs a program, it stops and asks you. Esc stops the run at any moment.

The lesson is [Coding agent terminal](../docs/learner/12-coding-agent-terminal.md). It has the problem, the pictures, every step with what to expect, and the code to read.

## Run it

From the repo root:

```bash
bun run terminal                                  # then type /practice months
bun run terminal --repo ../my-app                 # give it tasks in your own git repo
bun run terminal --repo ../my-app --check "bun test"
```

Your own repo must have nothing uncommitted, the same rule as 10. The check is the command that says done. It is `bun test ./src` unless you pass one.
