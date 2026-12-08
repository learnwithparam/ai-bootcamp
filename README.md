# AI Bootcamp

AI products you can run, use and read. Each one is a complete product, built the way a team would ship it.
There are real model calls, a real database, real sign-in and tests that run against the real thing.

The ideas behind each product are taught in depth in the [live labs](https://www.learnwithparam.com/live).
This repo is where you see those ideas working together in a product.

## Start here

1. [Set up once](docs/learner/00-setup.md). It takes about ten minutes.
2. Work through the products in order. Each one adds a few ideas to the one before.

<!-- products:start -->
| # | Product | The job it does | Ideas it shows |
|---|---|---|---|
| 1 | [Invoice inbox](docs/learner/01-invoice-inbox.md) | Read supplier invoices and match each one to its purchase order. | structured output, verification, human in the loop |
| 2 | [Site assistant](docs/learner/02-site-assistant.md) | Answer visitors from the site's own pages, show members their plan, and hand off to a person. | loop, context, decision model, boundary, verification, human in the loop |
| 3 | [Voice assistant](docs/learner/03-voice-assistant.md) | Answer a physio clinic's phone, book callers into the real diary, and leave the front desk a transcript. | voice, loop, boundary, verification, human in the loop |
| 4 | [MCP server and CLI](docs/learner/04-mcp-server-and-cli.md) | Offer the school's catalog as one set of tools, used from chat, from Claude or Cursor, and from a terminal. | mcp, cli, boundary |
| 5 | [Admin assistant](docs/learner/05-admin-assistant.md) | Answer the owner's questions about signups, make Stripe coupons after approval, and draft the newsletter. | skills, ui the agent draws, human in the loop, boundary |
| 6 | [Research agent](docs/learner/06-research-agent.md) | Research a company on the live web, check every claim against its page, and score it as a lead. | graph, verification, structured output |
| 7 | [Legal intake](docs/learner/07-legal-intake.md) | Take a client's request, check it for conflicts, and wait for a lawyer to decide, even across a restart. | graph, human in the loop, boundary, verification |
| 8 | [Browser agent](docs/learner/08-browser-agent.md) | Turn client emails into requests on the firm's intake portal, and let a decision model say when to send. | browser automation, decision model, boundary, verification, human in the loop |
| 9 | [Team workspace](docs/learner/09-team-workspace.md) | Give a team one chat with saved history, memory across chats, and the tools of the MCP servers it connects. | mcp, memory, context, boundary, human in the loop |
| 10 | [Coding agent](docs/learner/10-coding-agent.md) | Fix a bug in a real repo from the terminal, with a check that must pass before it stops, then let a teammate review the run. | harness, loop, verification, boundary, skills, cli, human in the loop |
| 11 | [Personal storefront](docs/learner/11-personal-storefront.md) | Lay out a grocery shop for each shopper from what they say, and never show a product their allergies or diet rule out. | adaptive ui, shared state, ui the agent draws, human in the loop, boundary |
| 12 | [Coding agent terminal](docs/learner/12-coding-agent-terminal.md) | Work with the coding agent in a terminal app: watch it think, read each change before it lands, say yes or no, and stop it with Esc. | terminal ui, human in the loop, harness, loop |
| 13 | [Marketplace analyst](docs/learner/13-marketplace-analyst.md) | Answer a marketplace team's questions with SQL over its own orders, without sending a row to the model. | rag, multi-agent, graph, boundary, evals |
<!-- products:end -->

One more example is in Python: the [ambient expense agent](ambient-expense-agent/README.md), a Google ADK graph that deploys to a local Google Cloud.

## How each product folder is laid out

Every product folder has the same shape. Once you have read one, you know where everything is in the others.

| Folder | What is in it |
|---|---|
| `README.md` | The run commands, and a link to the lesson page in `docs/learner/`. |
| `agent/` | The AI part. `agent.ts` is the entry point. |
| `rules/` | The business logic. It has no AI in it, so you can test it on its own. |
| `db/` | The tables, the queries and the sample data. |
| `app/` | The web pages and API routes. They stay thin and call the agent and the rules. |
| `components/` | The product's screens. |
| `tests/` | Tests for the rules, and tests that run the agent against the real model. |

Shared code lives in `packages/`. Each piece is one short file: the model setting, the database, sign-in, tracing and the theme.

## Earlier version

The Python demos this repo used to hold are kept at the [`v1-python`](https://github.com/learnwithparam/ai-bootcamp/tree/v1-python) tag.
