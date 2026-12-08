# Browser agent

The shared inbox of a law firm's intake desk. For each client email, an agent opens the firm's intake portal in a real Chrome and fills in the request.
The team watches it work, step by step. Before anything is sent, code checks the form and a decision model says send, stop or ask a person.

The lesson is [Browser agent](../docs/learner/08-browser-agent.md). It has the problem, the pictures, every step with what to expect, and the code to read.

## Run it

```bash
bun run dev browser-agent
```

Open [http://localhost:3108](http://localhost:3108) and sign in as `nadia@intake-seed.learnwithparam.test`
with the password `seeded intake password`. The assistant is `owen@` on the same domain.
