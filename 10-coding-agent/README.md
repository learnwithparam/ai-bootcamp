# Coding agent

Our own coding agent, shaped like Pi. It runs in your terminal, inside a git repo on your machine, and changes code until the repo's tests pass.
Every run is saved as a session file. A teammate replays that file on a review site, reads the change and the tests before and after, and approves it or asks for changes.

The lesson is [Coding agent](../docs/learner/10-coding-agent.md). It has the problem, the pictures, every step with what to expect, and the code to read.

## Run it

```bash
bun run dev coding-agent
```

Open [http://localhost:3110](http://localhost:3110) and sign in as `theo@coding-seed.learnwithparam.test`
with the password `seeded review password`. The developers are `maya@` and `ravi@` on the same domain.

Run the agent from another terminal, at the repo root:

```bash
bun run code practice months     # a fresh copy of vercel/ms with failing tests
bun run code login               # the same email and password as the site
bun run code upload              # send the newest session file for review
```

`bun run code run "<task>" --repo ../my-app --check "bun test"` runs it on your own git repo, which must have nothing uncommitted.
