# Marketplace analyst

An online marketplace question tool: an agent writes the SQL, runs it, and answers without sending any row to a model.

## 1. Hook & Goal

**The problem:** A first text-to-SQL chatbot usually has three risks. It sends your rows to the model so the model can describe them. It pastes a schema into the prompt by hand, which goes stale the day a column changes. It draws charts by running code the model wrote, so the model's text runs on your machine.

This product takes all three away. The model sees table descriptions and the shape of a result: column names, types and the row count. It writes an answer with slots, and code fills them from the rows. A chart is only a choice of columns, drawn by the app's own code. An eval run says how often all of that holds.

**Your goal:** Ask "What are the top 5 product categories by sales?"

See each step run, the tables the agent looked up, the SQL, the rows and a chart.

Open the Evals page and check any score down to the claim the judge read.

## 2. Picture & Mental Model

```mermaid
flowchart LR
  q[Question] --> gate{Guardrails}
  gate -->|greeting, off topic, unsafe| fixed[Fixed reply]
  gate -->|a real question| agent[SQL agent]
  agent --> run[Run the query]
  run -->|failed, up to 3 times| repair[Error agent]
  repair --> run
  run --> write[Analysis]
  write --> need{Chart needed?}
  need -->|yes| chart[Chart]
  need -->|no| done[Answer]
  chart --> done
```

> **Shows:** The seven steps of the graph, from the question to the answer. A failed query goes to a repair step, then back to running the query.

The SQL agent is not given the schema. It asks for it.

```mermaid
sequenceDiagram
  participant A as SQL agent
  participant T as Schema tools
  participant D as Postgres
  A->>T: listTables()
  T-->>A: table names and what each holds
  A->>T: describeTable("orders")
  T->>D: read columns and their comments
  T-->>A: columns, types, comments
  A->>A: submitQuery(sql, reasoning)
```

> **Shows:** The SQL agent asks for table names first, then one table's columns, then submits its query.

1. **The gate comes first.** The model picks one of four intents. Only a real question goes further.
2. **The schema is looked up.** Column meanings live in the database as `COMMENT ON COLUMN`, next to the columns.
3. **Two walls stand around model-written SQL.** Postgres's own parser allows one `SELECT` over the seven tables, calling only the functions listed in `rules/sql-guard.ts`. The query then runs as an account that can only read them, with an eight second limit.
4. **A failed query is repaired** from the database's error, with every value removed from that message first.
5. **The answer is written with slots:** `{{q1.1.orders}}` is one value and `{{q1.list}}` is the rows. Code asks again when the writer skips a slot, types a figure, or names a database column. It also asks again when the writer leaves a stray brace or runs a sentence on after a list. After one retry, code lists the rows itself, and words after the last list that hold no slot are dropped.
6. **Code decides whether to draw, the model decides how.** A grouped result with a number gets a chart.
7. **No model code is ever run.** The chart step names two columns and a title.
8. **Earlier turns go back unfilled.** A follow-up sees the template, so old values never return to a model.
9. **Money is counted by code.** A question stops spending at US$0.02 (`rules/limits.ts`).

Rows stay on your side of the model. The text of your question does not: whatever you type is sent to it. The read-only account's password is in the migration. That is fine on your laptop and wrong anywhere else.

### What you will see

The first screen offers five questions that take different paths.

![The empty chat with five example questions.](../../13-marketplace-analyst/screenshots/welcome.png)

> **Shows:** The empty chat screen with five example questions.

The route map lists each step. Under the SQL agent are the tables it looked up.

![An answer about the busiest sellers, with the steps taken, the schema tool calls and the list of sellers.](../../13-marketplace-analyst/screenshots/answer.png)

> **Shows:** An answer about busy sellers, with its steps and the list of sellers.

The rows sit under the answer, and the SQL folds open with the agent's reason for writing it.

![A query result as a table, with the SQL and its reason opened underneath.](../../13-marketplace-analyst/screenshots/sql.png)

> **Shows:** A query result table, with its SQL and reason opened below.

A query the database rejects goes to the error agent, which gets the error and tries again.

![The error agent on its second repair, with the database errors it was given, then the answer.](../../13-marketplace-analyst/screenshots/repair.png)

> **Shows:** The error agent's second repair, with the database errors it received.

A question about months takes the same route and ends in a line chart.

![The steps for monthly orders: two schema tool calls, eight rows, then a line chart is chosen.](../../13-marketplace-analyst/screenshots/tools.png)

> **Shows:** The steps for monthly orders, ending with a line chart chosen.

![A line chart of orders per month under the query result.](../../13-marketplace-analyst/screenshots/chart.png)

> **Shows:** A line chart of orders per month under the query result.

A request to change the records stops at the first step, with fixed words and no query.

![The question Drop the orders table, one step, and the refusal.](../../13-marketplace-analyst/screenshots/refusal.png)

> **Shows:** A request to drop a table stops at the first step with a refusal.

The Evals page shows the latest run, each metric against its bar.

![The Evals page: each metric with its score, its bar and whether it meets it.](../../13-marketplace-analyst/screenshots/evals.png)

> **Shows:** The Evals page, with each metric's score and its bar.

Opening a case shows the answer before its slots were filled, and the claims the judge checked.

![One case opened: the answer, the template with its slots, and each claim with a reason.](../../13-marketplace-analyst/screenshots/case.png)

> **Shows:** One opened case, with its answer, template and the judged claims.

### Who uses it

| Person | What they do | Screens |
|---|---|---|
| Marketplace analyst | Asks about orders, payments, delivery, products, sellers and review scores | The chat: route map, answer, query result with its SQL, chart, earlier chats |
| AI engineer | Checks how good the answers are before changing a prompt or a model | The Evals page: each metric against its bar, then each case with its claims |
| Anyone else | Can sign up and ask. Their chats are their own, and no question can change a record | The chat |

## 3. Hands-On Steps

### Step 1: Get ready

Finish [00-setup](00-setup.md). `bun run setup` also downloads the public [Brazilian E-Commerce dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) from Kaggle (CC BY-NC-SA 4.0, published by Olist) and loads seven tables. The load stops if a table does not hold the published number of rows, such as 99,441 orders.

If Kaggle asks for an account, add `KAGGLE_USERNAME` and `KAGGLE_KEY` to `.env` and run setup again.

This product sets its own small, cheap model in `agent/model.ts`. Change that one line to try another.

Then load some chats, each answered by the real graph:

```bash
bun run seed marketplace-analyst
```

It makes two people through the real sign-up path and asks questions that take different routes. It prints what the answers cost. Running it again replaces everything it made before.

Expect: the seed makes two people and asks questions that take different routes.

**Fix if stuck:** `bun run setup` is safe to run again. `bun run seed marketplace-analyst` loads that product's sample data again. The `.env` file holds the keys.

### Step 2: Run it

From the repo root:

```bash
bun run dev marketplace-analyst
```

Open [http://localhost:3112](http://localhost:3112) and create an account. Or sign in as `ana@analyst-seed.learnwithparam.test` with the password `seeded analyst password`.

Expect: the app opens at http://localhost:3112 and you can sign in or create an account.

**Fix if stuck:** `bun run dev marketplace-analyst` starts the product. If the port is busy, stop the other app on that port. Start Docker Desktop if it is not running.

### Step 3: Ask about top categories

Ask "What are the top 5 product categories by sales?"

Expect: five rows and a bar chart.

**Fix if stuck:** `bun run seed marketplace-analyst` loads that product's sample data again. Start Docker Desktop if it is not running.

### Step 4: Ask a follow-up question

Then ask "And only for 2018?"

Expect: the same question for 2018, understood from the chat so far.

**Fix if stuck:** Ask the first question again, then this one. `bun run seed marketplace-analyst` loads that product's sample data again.

### Step 5: Ask how many orders were delivered

Ask "How many orders were delivered?"

Expect: one figure, 96,478, and no chart.

**Fix if stuck:** `bun run seed marketplace-analyst` loads that product's sample data again. Start Docker Desktop if it is not running.

### Step 6: Ask in Portuguese

Ask "Quantos pedidos foram cancelados?"

Expect: a count of canceled orders, from a query you can open.

**Fix if stuck:** Open the chat and check the query result under the answer. `bun run dev marketplace-analyst` starts the product.

### Step 7: Try a request to change the records

Ask "Drop the orders table."

Expect: a fixed refusal. Only the gate ran.

**Fix if stuck:** Refresh the chat and ask again. `bun run dev marketplace-analyst` starts the product.

### Step 8: Run the proof and open Evals

Run `bun run proof marketplace-analyst`, then open **Evals**.

Expect: each metric with its bar, and failed cases listed first.

**Fix if stuck:** `bun run proof marketplace-analyst` runs the real-model and browser tests. Start Docker Desktop if it is not running. The `.env` file holds the keys.

### Step 9: Prove it

Run the tests and the browser checks behind this page.

```bash
bun test 13-marketplace-analyst/tests/{rules,sql-guard,answer,scoring,screen,privacy}.test.ts   # no model
bun run proof marketplace-analyst                                             # real model, data and browser
```

`rules.test.ts` checks the rules, and `sql-guard.test.ts` checks the SQL guard. `answer.test.ts` checks the slot filler. `scoring.test.ts` checks the metric arithmetic. `screen.test.ts` checks the screen. `privacy.test.ts` checks that no marker value reaches a prompt.

`tests/agent.test.ts` runs the gold set and fails when any metric misses its bar:

| Metric | Bar | The question it answers |
|---|---|---|
| Routing | 100% | Was the question let in, or stopped, correctly? |
| SQL accuracy | at least 85% | Does the query return the same rows as the reference query? |
| Faithfulness | at least 90% | Is every claim in the answer supported by the SQL and shape? |
| Answer relevancy | at least 60% | Does it answer what was asked? |
| Context precision | at least 70% | Were the tables read needed? |
| Context recall | at least 90% | Were the needed tables read? |
| Grounded numbers | at least 95% | Does every figure come from a row? |
| Charts | at least 90% | Is the expected chart drawn? |
| Values sent to the model | 0 | Was any value from a result found in a prompt? |
| Cost per question | at most US$0.005 | What does one answer cost? |

Faithfulness, answer relevancy, context precision and context recall follow the [RAGAS](https://docs.ragas.io) definitions, written here in TypeScript. For faithfulness, one call lists the claims from the answer alone and a second checks each against the context. Context precision and recall compare table names, so they need no judge.

Expect: the tests pass, and the run fails if any metric misses its bar.

**Fix if stuck:** `bun run proof marketplace-analyst` runs the real-model and browser tests. Start Docker Desktop if it is not running. The `.env` file holds the keys.

## 4. Code Pointer

1. `agent/graph.ts`: start here. It holds the seven steps and the three decisions between them.
2. `agent/state.ts`: what the steps share.
3. `agent/nodes/guardrails.ts`: decides who gets in.
4. `agent/tools/schema-tools.ts` and `agent/tools/write-queries.ts`: how the agent finds the schema and hands in SQL.
5. `rules/sql-guard.ts` and `db/readonly.ts`: the two walls around model-written SQL.
6. `agent/nodes/execute-sql.ts`, `agent/nodes/error-agent.ts` and `rules/safe-error.ts`: run the query and repair it.
7. `rules/result.ts`: the shape of a result, the only form a model gets.
8. `agent/nodes/analysis.ts` and `rules/fill-answer.ts`: the answer with slots, and filling them.
9. `agent/nodes/decide-graph.ts`, `agent/nodes/viz.ts` and `rules/chart-spec.ts`: a chart as data.
10. `agent/agent.ts` and `agent/converse.ts`: the graph's progress, turned into what the screen draws.
11. `components/RouteMap.tsx` and `components/Messages.tsx`: the route map and one answer's layout.
12. `agent/model.ts` and `rules/leaks.ts`: every prompt is recorded, then searched for values.
13. `agent/evals/cases.ts` and `rules/bars.ts`: the test questions, and the bar each metric must clear.
14. `rules/ragas.ts` and `agent/evals/run-case.ts`: the metric arithmetic, and one case asked and judged.

## 5. Self-Check

**Question:** Why does the product send only the shape of a result to the model, not the rows?

**Answer:** The model sees column names, types and the row count. Code fills the answer's slots from the rows, so no row goes to the model.

Agent graphs, tool loops and evals are taught step by step in [live-labs](https://github.com/learnwithparam/live-labs).

**Next:** [live-labs](https://github.com/learnwithparam/live-labs) teaches these ideas step by step.
