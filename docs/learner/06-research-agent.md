# Research agent

A sales team's table where each cell is an agent researching one company question from the live web.

## 1. Hook & Goal

**The problem:** Before a sales call, someone reads a company's website, job board and funding news for a long time.

A model with web search can do that much faster. But it also writes sentences no page ever said. And a seller who repeats one loses the deal.

So this product shows two ideas.

**A graph:** the work is split into steps, and four researchers run at the same time, one per topic.

**Checking each claim:** the model must copy a quote from the page it cites. The server opens that page itself and looks for the quote.

A claim whose quote is not there never reaches the table, the report or the score.

There is no chat box. The agents meet people the way Clay does: as a table. Each row is a company and each column is a research question. Cells fill in as their agent finishes, and every answer opens its sources in place.

**Your goal:** You read a team's accounts table where every cell was researched from the live web. You open a cell's sources and find the quoted words on the page. You add a company as an account executive and watch its cells fill in. Then you assign it to someone else as the sales lead.

## 2. Picture & Mental Model

```mermaid
flowchart LR
  form["Up to 5 companies<br/>(app/actions.ts)"] --> identify["identify<br/>which company, its website"]
  identify -->|"no match"| fail["Report fails:<br/>no company found"]
  identify -->|"one Send per topic"| r1["research: product"]
  identify --> r2["research: size"]
  identify --> r3["research: hiring"]
  identify --> r4["research: AI"]
  r1 & r2 & r3 & r4 --> check["check<br/>open each page, find each quote"]
  check --> score["scoreLead<br/>facts from kept claims, score in code"]
  score --> db[(One row per company<br/>in Postgres)]
```

> **Shows:** A company goes through identify, four research steps at once, then a check and a score. The result is saved as one row in the database.

### How it works

1. **The form saves one row per company and answers at once.** A graph for each company runs after the answer is sent, using Next.js `after`. Postgres checks the limits under a lock, so two pastes at once cannot both pass. The table refreshes every two seconds while any row is still researching.

2. **identify** asks the search model which company was meant, and for its website. No match ends the graph with a clear message.

3. **research** runs once per topic, all four at the same time. LangGraph's `Send` starts them, and a reducer joins their claims. Each claim must name the exact page it came from and copy 8 to 30 words from it.

4. **check** has no model in it. It opens each cited page once, keeps only its visible words, and looks for each quote. Only public web addresses are opened, so a page or a name cannot reach a private network. The check runs inside the connection's lookup and again on every redirect.

5. **`scoreLead`** asks the model for four facts, each naming the claims it came from. A fact that leans on a failed claim is dropped. Then plain code turns the facts into points. Team size gives 30, a recent round 20, hiring engineers 25 and building with AI 25.

6. **Every step is saved.** `agent/agent.ts` listens to the graph and writes each step's result and the running cost to the row. So a column's cells fill in as soon as their researcher is done.

7. **People own accounts.** An account executive's add is theirs, and a lead's add goes to Unassigned. Taking an account works only if it is still unassigned. So two people clicking Take at once cannot both win.

### What you will see

The sales lead starts on **All accounts**. Each row shows the owner, a checked answer per question with its source count, and the lead score.

![All accounts as the sales lead: an owner menu on every row, four research columns, and scores from 25 to 80. The made-up company shows why it was not found.](../../06-research-agent/screenshots/lead-all.png)

> **Shows:** The sales lead's all-accounts view, with owner menus, scores and one company not found.

**Unassigned** holds the companies the lead added for the team. The lead gives each one an owner.

![Unassigned as the sales lead, with an owner menu on each of four accounts.](../../06-research-agent/screenshots/lead-unassigned.png)

> **Shows:** Unassigned as the sales lead, with an owner menu on each of four accounts.

An account executive sees **My accounts**. A company they add is theirs, and its cells fill in as each agent finishes.

![My accounts as Grace: Raycast added a moment ago, with each cell showing Researching and the score showing Scoring.](../../06-research-agent/screenshots/rep-filling.png)

> **Shows:** Grace's My accounts, with Raycast newly added and its cells showing Researching.

![My accounts as Grace when the research is done: four accounts with scores and source counts.](../../06-research-agent/screenshots/rep-mine.png)

> **Shows:** My accounts as Grace when the research is done: four accounts with scores and source counts.

Click a source count to read the claims behind the cell. Each claim has the quote found on its page and a link to that page.

![The sources for PostHog's use of AI: four claims, each with a quoted line and the page it came from.](../../06-research-agent/screenshots/rep-sources.png)

> **Shows:** PostHog's AI sources: four claims, each with a quoted line and its page.

On **Unassigned** an account executive takes an account with one click.

![Unassigned as an account executive, with a Take button on each row.](../../06-research-agent/screenshots/rep-take.png)

> **Shows:** Unassigned as an account executive, with a Take button on each row.

Pasting more than 5 companies is refused before any research starts.

![The add box with six companies pasted and the message "Add up to 5 accounts at a time."](../../06-research-agent/screenshots/rep-too-many.png)

> **Shows:** The add box with six companies pasted and the message "Add up to 5 accounts at a time."

Opening a row gives the full report. The score comes first, and each reason names the claims it rests on. A misspelt name is researched as the company it meant, and the page says what was typed.

![The Notion report, added as "Notoin": a score of 25 of 100, each reason with its claim ids, and the claims under What they sell.](../../06-research-agent/screenshots/rep-misspelt.png)

> **Shows:** Notion's report, added as Notoin: score 25 of 100, with each reason naming its claims.

![The Mercury report as the sales lead, with the owner menu, a score of 100 and its four reasons.](../../06-research-agent/screenshots/lead-report.png)

> **Shows:** Mercury's report as the sales lead, with a score of 100 and four reasons.

On a phone the side menu moves to the top. The table scrolls sideways, and the company name stays in view.

![The accounts table at phone width.](../../06-research-agent/screenshots/phone.png)

> **Shows:** The accounts table at phone width.

### Who uses it

| Person | What they do | Screens |
|---|---|---|
| Account executive | Adds up to 5 companies at a time, which become theirs. Takes unassigned accounts. Reads each cell's sources before a call | My accounts, Unassigned with Take, the sources card, an account's full report |
| Sales lead | Sees every account, adds companies for the team to Unassigned, and gives each account an owner | All accounts with an owner menu on every row, Unassigned, an account's report with its owner menu |
| Anyone else | Can sign up, but sees a not-found page until `db/lead.ts` puts them on the team | None |

The team is Priya Raman, the sales lead, and two account executives, Tomás Ortega and Grace Okafor.

## 3. Hands-On Steps

### Step 1: Get ready and load the sample team

Finish [00-setup](00-setup.md) first. This product needs only the OpenRouter key from `.env`. Web search runs through OpenRouter on the model in `SEARCH_MODEL`. So there is nothing else to sign up for.

Each company costs about $0.10 to $0.19. A person can have 5 companies researching at once and 15 a day.

Then load the sample team and its accounts from the repo root. That takes a while and costs about $1.60. Running it again replaces the sample team and its accounts.

```bash
bun run seed research-agent
```

Expect: the three people sign up, and all 11 companies are researched on the live web.

**Fix if stuck:** the `.env` file holds the keys. Running the seed again replaces the sample team and its accounts.

### Step 2: Start the product

From the repo root, start the product with this command.

```bash
bun run dev research-agent
```

Expect: [http://localhost:3106](http://localhost:3106) opens, and you can sign in as `priya@research-seed.learnwithparam.test` with the password `seeded research password`. The account executives are `tomas@` and `grace@` on the same domain.

**Fix if stuck:** `bun run dev research-agent` starts the product. If the port is busy, stop the other app on that port.

### Step 3: See the team's accounts

As Priya, open **All accounts**.

Expect: 11 accounts, each with an owner menu, four research columns and a score. Qzxvbnmplk Widgets says no company was found.

**Fix if stuck:** `bun run seed research-agent` loads that product's sample data again. Running it again replaces the sample team and its accounts.

### Step 4: Open a claim's sources

Click **4 sources** in the Use of AI column for Mercury.

Expect: a card titled "Mercury: Use of AI" with claims, each with its quote and a link that opens the page in a new tab.

**Fix if stuck:** `bun run dev research-agent` starts the product. If the port is busy, stop the other app on that port.

### Step 5: Check a quote on its page

Open one of those links and search the page for the quote.

Expect: the quoted words are on the page.

**Fix if stuck:** Open the card from step 4 again and use its link. Each claim has a link to its page.

### Step 6: Read a misspelt company's report

Open **Notion**.

Expect: "Added as "Notoin"." under the summary, and a weak fit with each reason naming its claims.

**Fix if stuck:** `bun run seed research-agent` loads that product's sample data again.

### Step 7: Add a company as Grace

Sign in as Grace and add `Raycast` in **My accounts**.

Expect: "Researching 1 new account.", a row with Researching in each cell, then a score within about two minutes, owned by You.

**Fix if stuck:** `bun run dev research-agent` starts the product. If the port is busy, stop the other app on that port.

### Step 8: Paste too many companies

As Grace, paste six company names and click **Research**.

Expect: "Add up to 5 accounts at a time." and no new rows.

**Fix if stuck:** Start Docker Desktop if it is not running. The `.env` file holds the keys.

### Step 9: Give Raycast to Tomás

As Priya, pick **Tomás Ortega** in Raycast's owner menu, then sign in as Tomás.

Expect: Raycast is in Tomás's **My accounts**, owned by You.

**Fix if stuck:** `bun run seed research-agent` loads that product's sample data again.

### Step 10: Take an unassigned account

As Tomás, open **Unassigned** and click **Take** on Mercury.

Expect: Mercury moves to **My accounts**.

**Fix if stuck:** `bun run dev research-agent` starts the product. Start Docker Desktop if it is not running.

### Step 11: Run the proof tests

Run these three commands from the repo root. Each line checks a different part of the product.

`tests/rules.test.ts` checks quotes, page text, the score, the address guard, limits, roles and team queries, with no model. It also sends two pastes at the same moment and checks that only one gets past the limit. It also sends two Take clicks at the same moment and checks that exactly one wins.

`tests/check.test.ts` serves pages from this machine and checks that a quote is found, missing or unreadable. It also proves that a trusted page which redirects to a private address is refused. A name that resolves to this machine is refused too. An endless page is read only up to the limit.

`tests/agent.test.ts` is the metric. It researches Vercel for real. Then it opens every kept claim's page again, separate from the agent. It passes only when every quote is there.

It also checks that the score's reasons name only kept claims. It also checks that a made-up company fails with a clear message.

`tests/e2e.test.ts` walks both people's paths in a real browser. Grace adds Raycast and waits for its score. She opens a sources card and finds a link.

Priya assigns Raycast to Tomás, and Tomás sees it as his. The test then removes Raycast, so the sample table stays as it was.

```bash
bun test 06-research-agent/tests/rules.test.ts   # quotes, page text, the score, the address guard, limits, roles, team queries; no model
bun test 06-research-agent/tests/check.test.ts   # the quote check against a real web server on this machine
bun run proof research-agent                     # the real model, the live web, and both people's paths in a browser
```

Expect: All 20 proof tests passed, both browser paths included.

**Fix if stuck:** `bun run setup` is safe to run again. Start Docker Desktop if it is not running.

## 4. Code Pointer

Read in this order. Each file is short.

1. `agent/graph.ts` - start here. It holds the state, the four steps, and how one researcher per topic starts.
2. `rules/topics.ts` - every column of the table. Add a topic here and the graph, the table and the report pick it up.
3. `agent/nodes/identify.ts` and `agent/prompts/identify.md` - finds which company was meant, even when misspelt.
4. `agent/nodes/research.ts` and `agent/prompts/research.md` - one researcher, and the quote it must copy.
5. `rules/claims.ts` - how a quote is matched to a page, with no AI in this file.
6. `agent/read-page.ts`, `agent/open-url.ts` and `rules/public-url.ts` - opens a cited page, and only a public one.
7. `agent/nodes/check.ts` - marks each claim found, missing or unreadable.
8. `agent/nodes/score.ts` and `rules/score.ts` - facts from kept claims, then the score in code.
9. `agent/agent.ts` - runs the graph and saves each step, so cells fill in as they finish.
10. `rules/team.ts` and `rules/limits.ts` - who can do what, who owns a new account, and how many can run.
11. `app/actions.ts` and `db/queries.ts` - adding, taking and assigning accounts, each checked against the signed-in person.
12. `components/AccountTable.tsx` and `components/TopicCell.tsx` - the table and the sources card.
13. `agent/seed.ts` - how the sample team and its 11 accounts are made through the real paths.

## 5. Self-Check

**Question:** What happens to a claim whose quote is not on the page?

**Answer:** It never reaches the table, the report or the score. The server opens the page itself and looks for the quote.

Graphs, steps that run together, and checking a model's claims are taught step by step in [live-labs](https://github.com/learnwithparam/live-labs).

**Next:** [Legal intake](07-legal-intake.md). Take a client's request, check it for conflicts, and wait for a lawyer to decide, even across a restart.
