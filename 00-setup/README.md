# Set up once

You set up once. Every product in this repo then runs with one command.

The lesson is [Set up once](../docs/learner/00-setup.md). It has what you need, every step with what to expect, and what to do when something goes wrong.

## Run it

```bash
git clone https://github.com/learnwithparam/ai-bootcamp.git
cd ai-bootcamp
bun install
cp .env.example .env
```

Open `.env` and paste your key after `OPENROUTER_API_KEY=`. Then run:

```bash
bun run setup
bun run dev
```

Open http://localhost:3100 to see the list of products.
