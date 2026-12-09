# Set up once

You set up once. Every product in this repo then runs with one command.

## 1. Hook & Goal

**The app:** AI Bootcamp is a gallery of AI products. Each product is a complete app, with a real model, a real database and real sign-in.

**The problem:** A product answers a customer with a model. Later the customer disputes the answer, and nobody can tell which prompt, model or cost produced it. Setup starts the services that record every run.

**Your goal:** run `bun run setup` once, then open the gallery at http://localhost:3100 and see the list of products.

## 2. Picture & Mental Model

```mermaid
flowchart LR
  key[Your OpenRouter key in .env] --> setup["bun run setup"]
  setup --> env[Other secrets written into .env]
  setup --> docker[Postgres and Langfuse in Docker]
  docker --> tables[Tables and sample data]
  tables --> gallery["bun run dev: the gallery on 3100"]
```

> **Shows:** you add one key, setup does the rest, and the gallery lists every product.

For example, the gallery on port 3100 links to one product on each of the ports 3101 to 3110.

| Address | What it is |
|---|---|
| http://localhost:3100 | The gallery: every product, in order |
| http://localhost:3101 to 3110 | One product each, started with `bun run dev <product>` |
| http://localhost:3000 | Langfuse. Sign in with the email and password in `.env` to read each run. |
| localhost:5433 | Postgres for the products |

## 3. Hands-On Steps

### Step 1: Check what you need

You need three things:

- [Bun](https://bun.sh) 1.4 or newer. Check with `bun --version`.
- [Docker Desktop](https://www.docker.com/products/docker-desktop/), running. Check with `docker info`.
- An [OpenRouter key](https://openrouter.ai/keys). Each product's page shows what one run costs.

Expect: `bun --version` prints 1.4 or newer, and `docker info` prints details instead of an error.

**Fix if stuck:** if `docker info` says "Cannot connect to the Docker daemon", start Docker Desktop and run it again.

### Step 2: Clone the repo and add your key

```bash
git clone https://github.com/learnwithparam/ai-bootcamp.git
cd ai-bootcamp
bun install
cp .env.example .env
```

Open `.env` and paste your key after `OPENROUTER_API_KEY=`.

Expect: the repo is on your machine, and `.env` holds your key.

**Fix if stuck:** if setup later says "OPENROUTER_API_KEY is not set", add your key to `.env`, then run setup again.

### Step 3: Run setup

```bash
bun run setup
```

Expect: setup writes the other secrets into `.env`, starts Postgres and Langfuse, creates the tables and loads sample data.
The first run downloads the Docker images, so it takes a few minutes.

**Fix if stuck:** `bun run setup` is safe to run again. Start Docker Desktop first if it is not running.

### Step 4: Start the gallery

```bash
bun run dev
```

Open http://localhost:3100. You see the list of products. Start with the first one.

Expect: the gallery lists every product, in order.

**Fix if stuck:** if a port is in use, stop the other app on that port. Run `lsof -i :3100` to find it.

## 4. Code Pointer

You run these commands from the repo root.

| Command | What it does |
|---|---|
| `bun run setup` | Everything above. Safe to run again. |
| `bun run dev <product>` | Starts one product, for example `bun run dev invoice-inbox` |
| `bun run seed <product>` | Loads that product's sample data again |
| `bun run proof <product>` | Runs that product's tests against the real model |
| `bun run check` | The checks every change must pass |

The code behind them is in `scripts/setup.ts`, `scripts/dev.ts`, `scripts/seed.ts`, `scripts/proof.ts` and `scripts/check.ts`.

## 5. Self-Check

**Question:** what do you have to type by hand before you run setup?

**Answer:** your OpenRouter key, after `OPENROUTER_API_KEY=` in `.env`. Setup writes the other secrets for you.

**Next:** [Invoice inbox](01-invoice-inbox.md) reads supplier bills and checks each one against its purchase order.
