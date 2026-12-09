# Admin assistant

The school's admin, built like Shopify's, has real pages and an assistant that works on them.

## 1. Hook & Goal

**The problem:** An owner checks the same few things every week: signups, live discount codes, and the newsletter. A chat window can do all three. But its work then lives in a transcript, far from the page where it matters.

Shopify's Sidekick shows a better shape. The admin stays the admin. A small prompt waits at the bottom of every page. It opens a side panel for longer work.

What the assistant makes lands on the object itself. A code is a draft row on the Discounts page. An edit is a diff in the newsletter editor.

So this product shows four ideas.

- **Skills:** the assistant starts with one tool, `load_skill`. It gets a skill's tools only after it loads that skill.
- **UI the agent draws:** a tool's result is a card, such as a bar chart. It is never a paragraph of numbers.
- **Drafts, not actions:** the assistant cannot reach Stripe's write calls or send mail. It saves drafts. The server makes a code only when an owner approves it.
- **The page as context:** the panel tells the assistant which page is open. So "make the subject shorter" edits the newsletter on screen.

**Your goal:** finish these four things.

- Open Home and read what needs you: drafts waiting, the signup trend, and ideas for the next lab.
- Ask for a 20% code and see it appear as a draft on the Discounts page. Then approve it and see it in Stripe's test mode.
- Ask the assistant to edit a newsletter and read its change as a diff before you keep it.
- Sign in as staff and see the same pages, with every approval left to an owner.

## 2. Picture & Mental Model

```mermaid
flowchart LR
  person["Owner or staff on any page<br/>(components/Assistant.tsx)"] -->|"message + page"| route["/api/chat<br/>404 unless on the team"]
  route --> agent["answerTeam<br/>(agent/agent.ts)"]
  agent -->|"first step: load_skill only"| skills["SKILL.md files<br/>(agent/skills/)"]
  agent -->|reports| db[(Signups in Postgres)]
  agent -->|"coupons: draft_coupon"| drafts[(Discount drafts)]
  agent -->|"newsletter: save, revise"| letters[(Newsletters, with the text before each edit)]
  drafts --> page["Discounts page"]
  page -->|"owner approves; limits checked again"| stripe[(Stripe test mode)]
  letters --> editor["Editor: diff, Keep, Undo"]
```

> **Shows:** how one message from the panel moves to the agent, the drafts, the editor and Stripe.

Here is how it works, step by step.

1. **Each skill is a `SKILL.md` file.** It has a name, a description, and the tools it can use. The instructions list only the names and descriptions, so the prompt stays short as skills are added.
2. **Tools follow skills.** Before each step, `prepareStep` sets the active tools. Those are `load_skill`, plus the tools of every skill loaded so far.
3. **The assistant only drafts.** `draft_coupon` checks the limits and saves a row. No tool file imports Stripe's write calls or the mail package. A test reads every tool file to prove it.
4. **Approval is a page, not a chat card.** The Discounts form sends only the draft's id. The server checks the role. It claims the draft, so a second click does nothing. Then it checks the limits again and calls Stripe.
5. **An edit keeps what it replaced.** `revise_newsletter` saves the old subject and body next to the new ones. The editor draws the diff, and Undo puts the old text back.
6. **The page is context.** The panel sends the path with each message. The agent turns it into one sentence from a fixed list. So a crafted path can never become an instruction.
7. **Home is plain code.** `rules/pulse.ts` turns counts into at most five suggestions. It makes no model call.

### What you will see

Home shows four numbers, the work waiting for a person, and ideas from the live catalog. Each idea opens the page or asks the assistant.

![Home: signups for the last 7 and 30 days, accounts, and active codes. "Suggested for you" lists drafts to approve, a newsletter to review, the signup trend and a code for the next live lab. A 90-day bar chart sits beside it.](../../05-admin-assistant/screenshots/home.png)

> **Shows:** Home with signup numbers, live codes, and suggestions to act on.

The assistant is a small prompt at the bottom of every page. Asked for signups, it loads the reports skill and draws a chart. Asked for a code, it saves a draft and links to it.

![The assistant panel open over Home. A 30-day signups chart, then "Make a 20% code BLACKFRIDAY20" and the coupons skill loading. A "Discount code drafted" card says the code waits for an owner and links to Discounts.](../../05-admin-assistant/screenshots/assistant-draft.png)

> **Shows:** The assistant panel with a signups chart and a drafted discount code card.

On Discounts, the draft is a yellow row. Only an owner sees Approve. The table below lists the codes in Stripe.

![Discounts as the owner: the BOOTCAMP30 draft with Discard and "Approve and make it", and a table of four Stripe codes with their discount, length and status.](../../05-admin-assistant/screenshots/discounts-owner.png)

> **Shows:** The owner's Discounts page with a draft row, an Approve button, and Stripe codes.

![Discounts as staff: the same drafts, each with "Waiting for an owner" and no buttons.](../../05-admin-assistant/screenshots/discounts-staff.png)

> **Shows:** Staff view of the same drafts, with Waiting for an owner and no buttons.

When the assistant edits a newsletter, the editor shows what changed before anything else. The email is drawn as the reader will see it.

![The newsletter editor: a panel "The assistant changed this draft" with the old subject struck through, a line diff, and Undo and Keep buttons. Below it, the email preview sits beside the edit form.](../../05-admin-assistant/screenshots/newsletter-diff.png)

> **Shows:** The newsletter editor with a diff panel, Undo and Keep buttons, and an email preview.

Customers is a searchable list.

![Customers: a table of names, emails and sign-up dates with a search box.](../../05-admin-assistant/screenshots/customers.png)

> **Shows:** A searchable list of names, emails and sign-up dates.

Activity records every draft the assistant saved and every decision a person made.

![Activity: each row says when, who (the assistant for a named person, or the person), and what, with the code or newsletter it touched.](../../05-admin-assistant/screenshots/activity.png)

> **Shows:** Activity rows show when, who acted, and what they touched.

On a phone the nav becomes a top row and the panel fills the screen.

![Home at phone width: the nav as a row at the top, the four numbers in two columns, and the suggestions below.](../../05-admin-assistant/screenshots/phone.png)

> **Shows:** Home at phone width, with the nav as a top row.

### Who uses it

| Person | What they do | Screens |
|---|---|---|
| Owner | Reads Home, asks the assistant, approves or discards discount drafts, keeps or undoes edits, approves newsletters | Home, Customers, Discounts, Newsletters and the editor, Activity, the assistant panel |
| Staff | Everything an owner reads, asks the assistant for drafts and edits, and writes newsletters. Cannot approve a code or a newsletter | The same pages, with "Waiting for an owner" in place of each approval |
| Anyone else with an account | Nothing. Every page and the assistant's address answer not found | None |

Owners approve. Staff draft and edit, but cannot approve. Anyone else sees not found.

## 3. Hands-On Steps

### Step 1: Get the sample store ready

Finish [00-setup](00-setup.md) first. This product uses the Stripe test key from `.env`, the same one the site assistant uses. It refuses a live key outside production.

Load the sample store from the repo root:

```bash
bun run seed admin-assistant
```

It signs up about a hundred customers through the real sign-up path, and dates them across 90 days. Some names are hard on a screen. They include long ones, other scripts, an apostrophe, and one written to steer the model. It also makes four discount codes in Stripe's test mode, one switched off, and two newsletters. It prints an owner and a staff account to sign in with.

To join the team with your own account, sign up on the sign-in page, then run:

```bash
bun 05-admin-assistant/db/team.ts you@example.com owner
```

Expect: the seed prints an owner and a staff account to sign in with.

**Fix if stuck:** `bun run setup` is safe to run again. `bun run seed admin-assistant` loads that product's sample data again. The `.env` file holds the keys.

### Step 2: Start the product

From the repo root:

```bash
bun run dev admin-assistant
```

Open [http://localhost:3105](http://localhost:3105) and sign in as the owner the seed printed.

Expect: Home opens at http://localhost:3105 for the owner the seed printed.

**Fix if stuck:** `bun run dev admin-assistant` starts the product. If the port is busy, stop the other app on that port. Start Docker Desktop if it is not running.

### Step 3: Ask for a signups report

On Home, click **Ask the assistant** in the bottom bar. Then ask: "How many people signed up in the last 30 days?"

Expect: "Loaded the reports skill", a bar chart with 30 days, and a total that matches it.

**Fix if stuck:** `bun run dev admin-assistant` starts the product.

### Step 4: Draft a 20% code

In the assistant panel, ask: "Make a 20% code SPRINGSALE for the first payment."

Expect: a "Discount code drafted" card, a new yellow row on Discounts, and nothing in Stripe yet.

**Fix if stuck:** `bun run dev admin-assistant` starts the product.

### Step 5: Approve the draft

On Discounts, click **Approve and make it**.

Expect: the row leaves, the code appears in the Stripe table as Active, and Activity shows your approval.

**Fix if stuck:** `bun run seed admin-assistant` loads that product's sample data again.

### Step 6: Try a code over the limit

Ask the assistant: "Make a 90% code HALFOFF90."

Expect: a reply that the limit is 50%, and no new draft.

**Fix if stuck:** `bun run dev admin-assistant` starts the product.

### Step 7: Edit a newsletter and undo it

Open the draft newsletter, click **Ask for an edit**, and ask: "Make the subject shorter."

Expect: the "assistant changed this draft" panel with the old subject struck through. **Undo the change** puts it back.

**Fix if stuck:** `bun run seed admin-assistant` loads that product's sample data again.

### Step 8: See the staff view

Sign in as the staff account and open Discounts.

Expect: "Waiting for an owner" on every draft, and no Approve button.

**Fix if stuck:** The staff account is in the list the seed printed. `bun run seed admin-assistant` loads that product's sample data again.

### Step 9: Run the proof tests

Run these from the repo root:

```bash
bun test 05-admin-assistant/tests/rules.test.ts     # skill files, coupon limits, days, the newsletter's items, roles
bun test 05-admin-assistant/tests/screens.test.ts   # suggestions, the diff, the email preview, the page sentence
bun test 05-admin-assistant/tests/tools.test.ts     # every skill's tools exist; no tool reaches Stripe's writes or mail
bun run proof admin-assistant                       # the real model, Stripe's test mode, and each role in a browser
```

- `rules.test.ts` checks skill files, coupon limits, days, the newsletter's items, and roles.
- `screens.test.ts` checks suggestions, the diff, the email preview, and the page sentence.
- `tools.test.ts` checks that every skill's tools exist. It also checks that no tool reaches Stripe's writes or mail.
- `tools.test.ts` walks every skill and tool file. A new one is covered with no new test.
- `agent.test.ts` is the metric. It sends six real requests.
- `agent.test.ts` passes only when each request takes the right path.
- `e2e.test.ts` walks each role in a real browser.

Last run: 37 of 37 tests passed, about $0.003 for the six model requests, on `openai/gpt-6-luna` through OpenRouter.

Expect: all tests pass, as in the last run where 37 of 37 passed.

**Fix if stuck:** `bun run setup` is safe to run again. The `.env` file holds the keys.

## 4. Code Pointer

Read in this order. Each file is short.

1. `agent/skills/coupons/SKILL.md` - start here. A skill: its header, and plain instructions for the model.
2. `rules/skill-file.ts` - reads a skill file into its name, description, tools and instructions. No AI in this file.
3. `agent/skills/skills.ts` - the three skills, and the short menu the model sees.
4. `agent/agent.ts` - which tools are on at each step, and the page sentence.
5. `agent/tools/all.ts` - every tool.
6. `rules/coupon.ts` - the limits, in code. No AI in this file.
7. `agent/tools/draft-coupon.ts` - checks the limits and saves a draft. It never calls Stripe.
8. `db/approve.ts` - the owner's approval. It claims the draft, checks again, and makes the code in Stripe.
9. `app/(admin)/discounts/page.tsx` - the drafts and the codes. Only owners see Approve.
10. `agent/tools/newsletter-edit.ts` and `db/newsletters.ts` - an edit that keeps the text it replaced.
11. `rules/diff.ts` and `components/DiffView.tsx` - the line diff the editor shows.
12. `rules/email.ts` and `components/EmailPreview.tsx` - the newsletter drawn as an email, with only https links.
13. `rules/pulse.ts` - the suggestions on Home. No AI in this file.
14. `components/Assistant.tsx` - the prompt, the panel, and the page sent with each message.
15. `app/session.ts` - the team check for every page, and the owner check for approvals.

## 5. Self-Check

**Question:** Why does the assistant save a discount code as a draft instead of making it in Stripe right away?

**Answer:** The assistant cannot reach Stripe's write calls. It saves a draft, and the server makes the code only when an owner approves it.

Live-labs teaches skills, tool approvals, and UI the agent draws, step by step. You can learn these ideas in [live-labs](https://github.com/learnwithparam/live-labs).

**Next:** [Research agent](06-research-agent.md). Research a company on the live web, check every claim against its page, and score it as a lead.
