# Site assistant

Answer visitors from the site's own pages, show members their plan, and hand off to a person.

The lesson is [Site assistant](../docs/learner/02-site-assistant.md). It has the problem, the pictures, every step with what to expect, and the code to read.

## Run it

From the repo root:

```bash
bun run dev site-assistant
```

Open [http://localhost:3102](http://localhost:3102) and click the round button in the corner. You can ask without an account.

- **As a member:** sign in as `priya@support-seed.learnwithparam.test` with the password `seeded support password`.
- **As a teammate:** sign in as `param@support-seed.learnwithparam.test` with the same password, then click **Support inbox**.

To add your own account to the team, sign up, then run `bun 02-site-assistant/db/support.ts you@example.com`.
The team is a list of accounts, not emails. Anyone can sign up with any email, so check the name and sign-up time it prints.
To give your own account a Pro plan in Stripe's test mode, run `bun 02-site-assistant/db/member.ts you@example.com`.
