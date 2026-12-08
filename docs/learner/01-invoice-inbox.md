# Invoice inbox

Invoice inbox is a bills app for an accounts payable team, where an assistant checks each bill first.

## 1. Hook & Goal

**The problem:** An accounts payable clerk checks every supplier bill against the purchase order before it is paid. A model can read a PDF in a second. But it cannot be trusted to say whether the bill is right. It may "fix" a wrong total, or agree with a price nobody agreed to.

So the model does one job here: it copies what is printed on the page. Plain code then checks that reading three ways. It checks the page itself, the order in Postgres, and the bills already received. The model wrote none of them.

There is no chat box. The assistant works in the background, the way Ramp Bills does.

It shows up inline. A yellow mark sits on each field it read. A list shows what does not match.

The clerk can take a suggested fix in one click. Each bill also has a line in its activity log.

**Your goal:** Open a queue of real supplier bills that the assistant has already read. Find three problem bills: wrong prices, a bill sent twice, and one for goods not yet delivered. Clear one as the clerk, then approve and pay it as the finance approver.

## 2. Picture & Mental Model

```mermaid
flowchart LR
  pdf[Bill PDF] --> read["The model reads it<br/>(agent/agent.ts)"]
  read --> page["Each field found on the page<br/>(rules/locate.ts)"]
  read --> match["Each line against the order<br/>(rules/match.ts)"]
  order[(Purchase order<br/>in Postgres)] --> match
  read --> twice["Already received?<br/>(rules/bill.ts)"]
  page --> save[Saved with an activity line per finding]
  match --> save
  twice --> save
  save -->|nothing wrong| approval[For approval]
  save -->|a problem| review[Needs review, with a suggested fix]
  review --> clerk[The clerk accepts it or decides]
  clerk --> approval
  approval --> payment[For payment] --> paid[Paid]
```

> **Shows:** A bill goes from upload to paid. It is checked against the order, and a problem sends it to a clerk.

**How it works**

1. **A clerk uploads PDFs.** Each one is saved and shows as Reading. The page refreshes until the assistant is done.

2. **The model reads the PDF.** `generateText` with `Output.object` returns a bill in the shape of `invoiceSchema`. A reply that does not fit the shape is an error. The bill is marked unreadable, never guessed.

3. **The code finds each field on the page.** The PDF's own text layer gives each word's position. A value the model read, but that is not printed anywhere, shows in red. That way, a made-up number cannot hide.

4. **The rules check the bill.** They check the customer, each product, and the quantity. They also check the agreed price after discount, and whether the order shipped. They check the sums too, and whether this bill number arrived before.

5. **The rules suggest a fix.** The worst problem decides. A duplicate is rejected, and an undelivered order is held. A wrong price is paid at what the order supports, with a credit note for the rest.

6. **People decide.** A clerk accepts the fix in one click, or pays a different amount with a note. Only an approver approves or pays. Each move changes a bill only if it is still where the person saw it.

### What you will see

The clerk starts on **Needs review**, oldest first, because the oldest bill is due first. Each row says why it waits, and late bills are marked overdue.

![The Needs review queue: bill number, restaurant, amount, received date, due date and the reason each bill waits.](../../01-invoice-inbox/screenshots/clerk-queue.png)

> **Shows:** The Needs review queue lists each bill and the reason it waits.

A bill opens beside the PDF. What does not match and the decision come first. Under them is every field the assistant read. Each one is marked in yellow on the page.

![Bill 10251: the PDF with yellow marks, two prices the order agreed lower, and a suggested fix to pay $654.06 and ask for a credit note.](../../01-invoice-inbox/screenshots/clerk-mismatch.png)

> **Shows:** Bill 10251 with yellow marks and a suggested fix to pay $654.06 and ask for a credit note.

Pick a field and the page shows where it was printed. A field the page does not show is marked in red.

![The product Gustaf's Knäckebröd picked in the list and outlined on the PDF.](../../01-invoice-inbox/screenshots/clerk-field-picked.png)

> **Shows:** Gustaf's Knäckebröd picked in the list and outlined on the PDF.

A bill sent twice links to the copy that came first. A bill for goods not yet delivered is held.

![Bill 10250 received a second time, with the suggestion to reject it as a duplicate.](../../01-invoice-inbox/screenshots/clerk-duplicate.png)

> **Shows:** Bill 10250 received a second time, with the suggestion to reject it as a duplicate.

![A bill for an order that has not shipped, with the suggestion to hold it until the delivery arrives.](../../01-invoice-inbox/screenshots/clerk-not-received.png)

> **Shows:** A bill for an unshipped order, with the suggestion to hold it until delivery.

The approver ticks the bills to approve together, or opens one to approve it or send it back.

![For approval, with five bills ticked and the Approve button.](../../01-invoice-inbox/screenshots/approver-queue.png)

> **Shows:** The For approval list with five bills ticked and the Approve button.

![Bill 10268 as the approver sees it: Pay $1,101.20, Approve for payment, and a box to send it back.](../../01-invoice-inbox/screenshots/approver-bill.png)

> **Shows:** Bill 10268 with Pay $1,101.20 and a box to send it back.

On a phone the queue becomes a single column.

![The Needs review queue at phone width.](../../01-invoice-inbox/screenshots/phone.png)

> **Shows:** The Needs review queue shown in one column on a phone.

### Who uses it

| Person | What they do | Screens |
|---|---|---|
| AP clerk | Uploads bills, works the Needs review queue, accepts the suggested fix or decides another way with a note, reads a held bill again | Needs review, a bill with its PDF, the decision panel, All bills |
| Finance approver | Everything a clerk does, plus approving bills for payment, recording them paid, one at a time or ticked together, and sending a bill back with a note | For approval, For payment, Paid, a bill with Approve and Send back |
| Anyone else | Signs up and joins as a clerk. Only the approver script makes someone an approver | The clerk's screens |

## 3. Hands-On Steps

### Step 1: Load the sample data

Finish [00-setup](00-setup.md). Then load the sample team and bills from the repo root:

```bash
bun run seed invoice-inbox
```

It loads all 830 orders of Microsoft's Northwind sample database into Postgres, the order system. It downloads 28 invoice PDFs from the public `northwind_invocies` dataset on Hugging Face.

They bill each order at list price. They leave out any discount the order agreed. That is a real and common mistake.

Then it signs up two people through the real sign-up path. They are Ana Trujillo, a clerk, and Hanna Moos, an approver.

It uploads each PDF as if it arrived over the last 40 days. It sends one bill twice. The assistant reads every one for real. That takes time and about 30 model calls.

Bills old enough have already been approved, and the oldest are paid.

To make your own account an approver, sign up first, then run:

```bash
bun 01-invoice-inbox/db/approver.ts you@example.com approver
```

Expect: Ana Trujillo and Hanna Moos are signed up, and their sample bills are loaded.

**Fix if stuck:** `bun run seed invoice-inbox` loads that product's sample data again. It is safe to run again.

### Step 2: Run it

From the repo root, start the product:

```bash
bun run dev invoice-inbox
```

Open [http://localhost:3101](http://localhost:3101) and sign in as `ana@bills-seed.learnwithparam.test` with the password `seeded bills password`. The approver is `hanna@bills-seed.learnwithparam.test`.

Expect: the page opens at http://localhost:3101, and the clerk starts on **Needs review**.

**Fix if stuck:** `bun run dev invoice-inbox` starts the product. If the port is busy, stop the other app on that port.

### Step 3: Check the Needs review queue

As Ana, open **Needs review**.

Expect: 16 bills, oldest first, the oldest overdue, each with the reason it waits.

**Fix if stuck:** `bun run seed invoice-inbox` loads that product's sample data again.

### Step 4: Accept a suggested fix

Open bill **10251** and click **Accept** on the suggested fix.

Expect: the bill moves to For approval at $654.06, and the activity log names Ana and the fix.

**Fix if stuck:** `bun run seed invoice-inbox` loads that product's sample data again.

### Step 5: Find the bill sent twice

Open the second **10250** at the bottom of the queue.

Expect: "Bill 10250 was already received" with a link to the first copy, and the suggestion to reject it.

**Fix if stuck:** `bun run seed invoice-inbox` loads that product's sample data again.

### Step 6: Check the bills not yet delivered

Open **11008**, **11019** or **11039**.

Expect: "has not been delivered yet" and the suggestion to hold it until the delivery arrives.

**Fix if stuck:** `bun run seed invoice-inbox` loads that product's sample data again.

### Step 7: Pay a different amount

On any bill to review, choose **Pay a different amount**. Type an amount, then click **Save decision** with no note.

Expect: "Write a note that says why this amount." The choice and the amount you typed stay.

**Fix if stuck:** `bun run seed invoice-inbox` loads that product's sample data again.

### Step 8: Approve five bills

Sign in as Hanna and open **For approval**. Tick every bill and click **Approve**.

Expect: "Approved 5 bills." and the For payment count goes up by five.

**Fix if stuck:** `bun run dev invoice-inbox` starts the product. If the port is busy, stop the other app on that port.

### Step 9: See the clerk's limit

As Ana, open a bill in For approval.

Expect: "Waiting for a finance approver to sign it off.", with no approve button.

**Fix if stuck:** `bun run dev invoice-inbox` starts the product. If the port is busy, stop the other app on that port.

### Step 10: Run the proof tests

Run these two commands from the repo root. The first needs no model. The second uses the real model.

`tests/rules.test.ts` checks each order rule on real Northwind orders in Postgres.

`tests/bill.test.ts` checks due dates, duplicates, roles, typed amounts, the suggested fix and finding fields on a page.

`tests/duplicates.test.ts` saves two copies of a new bill at the same time. It checks that exactly one copy is flagged. Each bill number is saved under its own lock in Postgres. So two copies read together cannot both pass.

`tests/agent.test.ts` is the score for the model. The model reads all 28 sample bills. The test checks that every line it read equals the order line in Postgres. It checks that a bill needs review exactly when its order had a discount, or has not shipped. The answer key is Northwind itself, so nobody hand-labelled anything.

`tests/e2e.test.ts` walks both people's paths in a real browser. The clerk uploads two copies of bill 10251. The assistant flags each as a duplicate. The clerk accepts the fix on one and pays the other with a note.

The approver approves and pays it. The test then removes both copies, so the sample queues stay as they were.

```bash
bun test 01-invoice-inbox/tests/rules.test.ts 01-invoice-inbox/tests/bill.test.ts 01-invoice-inbox/tests/duplicates.test.ts   # no model
bun run proof invoice-inbox   # the real model
```

Expect: All 23 proof tests pass.

**Fix if stuck:** `bun run proof invoice-inbox` runs the real-model tests again. `bun run seed invoice-inbox` loads that product's sample data again.

## 4. Code Pointer

Read in this order. Each file is short.

1. `agent/agent.ts` - start here. `readInvoice` is the only model call. `checkBill` runs the checks. `processBill` runs the whole job.
2. `agent/instructions.md` - the system prompt. It tells the model to copy, never to correct.
3. `rules/invoice.ts` - the shape the model must fill, called `invoiceSchema`. Money is kept in whole cents.
4. `rules/locate.ts` - `checkFields` finds each value the model read among the words printed on the page.
5. `rules/match.ts` - `matchInvoiceToOrder` holds the checks a clerk would make against the order. No AI is in this file.
6. `rules/bill.ts` - due dates, duplicates, `suggestFix`, and `may`, which says who may do what.
7. `db/bills.ts` - `moveBills` only moves a bill that is still in the status the person saw.
8. `app/actions.ts` and `app/approve-actions.ts` - each action checks who is signed in and their role first.
9. `app/bills/[id]/page.tsx` and `components/BillReader.tsx` - the bill page and the yellow marks.
10. `agent/seed.ts` - how the sample team and 29 bills are made through the real paths.

## 5. Self-Check

**Question:** What job does the model do in this product?

**Answer:** The model only copies what is printed on the page. Plain code does the checks, and the model wrote none of them.

The [live-labs](https://github.com/learnwithparam/live-labs) course teaches two ideas step by step. One is structured output, a fixed shape the model must fill in. The other is checking a model against a record it did not write.

**Next:** [Site assistant](02-site-assistant.md). Answer visitors from the site's own pages, show members their plan, and hand off to a person.
