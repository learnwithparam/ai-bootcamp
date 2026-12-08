# Voice assistant

It answers a physio clinic's phone, books callers into the real diary, and leaves a transcript.

## 1. Hook & Goal

**The problem:** A small clinic misses calls while the receptionist is with a patient. Every missed call is a booking that goes elsewhere.

A voice bot that books from one sentence will book the wrong day. It might mishear "Tuesday" as "Thursday".

A voice bot that decides the hours itself will book a Sunday the clinic is closed.

So this phone line holds a slot and reads it back before anything is booked. It books only after the caller says yes.

The clinic's hours, the diary and the limits on cost live in code and Postgres. The agent asks them every time.

Every call leaves a transcript, a cost and any call back on the front desk. So a person sees what the phone did.

**Your goal:** Press **Call the clinic**, ask for Tuesday at ten, and hear the time read back. You also hear your name and your number read back. Say yes, and the appointment appears in the front desk's diary, booked by the phone. Ask for a Sunday and hear that the clinic is closed, with nothing booked.

## 2. Picture & Mental Model

```mermaid
flowchart LR
  press[Caller presses Call] --> route["/api/call<br/>(app/api/call/route.ts)"]
  route --> ledger{"Limits<br/>(rules/limits.ts, db/calls.ts)"}
  ledger -->|over| no[A sentence, no call]
  ledger -->|open| room[LiveKit room, one pass,<br/>the worker sent to it]
  room --> worker["Worker: speech to text, model,<br/>text to speech (agent/worker.ts)"]
  worker --> tools["Tools (agent/tools.ts)"]
  tools --> rules["Hours, slots, read back<br/>(rules/)"]
  tools --> diary[(Diary in Postgres)]
  worker --> lines[(Transcript, cost)]
  lines --> desk[Front desk]
  diary --> desk
```

> **Shows:** A caller's press goes through the limits, then to a room and the worker. The worker's tools use the diary, and the transcript and cost reach the front desk.

1. **A call takes its place before it rings.** `/api/call` counts the call under one lock. The limits are calls at once, minutes today and calls from this browser today. It counts the longest and most costly a call may be, then settles at what it really used.

2. **The browser gets a pass to one room.** The pass lets it join that room for no longer than one call. The phone is LiveKit's own Agents UI from agent-starter-react, given this pass instead of the starter's token endpoint.

3. **The worker is LiveKit's agent-starter-node.** It hears the caller with speech to text and waits for a turn to end. It uses LiveKit's turn detector, so a pause in a phone number is not taken as the end. Then it thinks and speaks.

4. **Booking is three tools in order.** `find_slots` offers the time asked for or the nearest free ones. `hold_slot` holds it and returns the words to read back. `confirm_booking` refuses until the caller has spoken again.

5. **The rules have the last word.** The hours, the slot length and how far ahead the phone may book are in `rules/clinic.ts`. A tool that says no tells the agent why, and the call goes on.

6. **One booking per slot is the database's rule.** The phone and the front desk book through the same `bookSlot`. A unique index decides who wins, not a read before the write.

7. **Every line is saved as it happens.** The caller's words, the agent's words and each tool go to Postgres. So the front desk can read a call while it is still going. The cost is added up in code from what the call used.

### What you will see

The clinic's page, with the phone ready to call.

![The Harbour Physio page: a headline about booking by phone, the opening hours with Sunday closed, and an emergency note. On the right, a green phone card says Front desk, Ready to call, with a Call the clinic button and a note that calls end after five minutes.](../../03-voice-assistant/screenshots/idle-page.png)

> **Shows:** The clinic page with a green phone card that says Ready to call.

On a call, LiveKit's aura shows who is speaking, and the transcript fills in as both sides talk.

![The live call. A small aura sits at the top. The transcript shows the clinic's greeting, the caller asking for an appointment on Sunday, and the reply that the clinic is closed on Sundays. At the bottom, the microphone, the transcript button and End call.](../../03-voice-assistant/screenshots/call.png)

> **Shows:** The live call, with the transcript of a Sunday request and the closed reply.

When the call ends, the phone says so and offers to call again.

![The phone card says Call ended, with a Call again button.](../../03-voice-assistant/screenshots/ended.png)

> **Shows:** The phone card after a call, with a Call again button.

The receptionist opens the front desk on today. It shows the appointments, who wants a call back, and the calls the phone took.

![The front desk's Today page on a fresh seed. Appointments today says Nothing booked, and Call backs says no one is waiting. Phone calls lists one call: when, how it ended, its length and its cost.](../../03-voice-assistant/screenshots/desk.png)

> **Shows:** The front desk's Today page, with no bookings and one phone call listed.

The diary shows the week, with who booked each appointment: the front desk or the phone.

![The diary for a week, one card per day. Friday has two appointments and Saturday and Monday one each, all booked at the front desk, each with a Cancel button. Sunday and the other days say Nothing booked.](../../03-voice-assistant/screenshots/diary.png)

> **Shows:** The week's diary, with each appointment booked at the front desk.

Each call opens to its transcript, line by line, with every tool the agent used.

![One call on the front desk. The greeting, the caller asking for Sunday morning, a Diary line saying the clinic is closed on Sundays, and the agent's reply. Beside it, Booked on this call says Nothing booked.](../../03-voice-assistant/screenshots/transcript.png)

> **Shows:** One call's transcript, with a Sunday request and the clinic's closed reply.

### Who uses it

| Person | What they do | Screens |
|---|---|---|
| Caller | Calls from the clinic's page with no account: books, finds or cancels an appointment, or leaves a message | The clinic page with the phone: ready to call, the live call with its transcript, call ended |
| Receptionist | Signs in to the front desk, reads the diary, calls people back, reads what each call said and cost | The front desk: today, the diary for the week, the calls and one call's transcript |
| Anyone else | Can sign up, but the front desk shows them a not-found page. Only `db/team.ts` adds an account to the team | The clinic page, like any caller |

## 3. Hands-On Steps

### Step 1: Add the keys and load the clinic's data

Finish [00-setup](00-setup.md). This product needs three more values in `.env`, from LiveKit Cloud: `LIVEKIT_URL`, `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET`.

Make a free project at [cloud.livekit.io](https://cloud.livekit.io), then copy the URL and an API key and secret from Settings.

The free Build plan is enough. Speech to text, the model and text to speech all run on LiveKit Inference. So these are the only keys the phone needs.

Then load the clinic's team and a few appointments the desk booked by hand:

```bash
bun run seed voice-assistant
```

It makes three physios, a receptionist who can open the front desk, and this week's diary. It never makes calls: every call on the desk was a real one. Running it again replaces everything it made before.

Expect: the seed makes three physios, a receptionist and this week's diary.

**Fix if stuck:** The .env file holds the keys, and bun run setup is safe to run again.

### Step 2: Run it

From the repo root:

```bash
bun run dev voice-assistant
```

This starts the site and the phone worker together. Open [http://localhost:3103](http://localhost:3103), press **Call the clinic** and allow the microphone.

- **As the receptionist:** open [http://localhost:3103/desk](http://localhost:3103/desk) and sign in as `front-desk@seed.learnwithparam.test` with the password `seeded clinic password`.

To add your own account to the team, sign up, then run `bun 03-voice-assistant/db/team.ts you@example.com`.

Expect: the clinic page opens at http://localhost:3103 with the phone ready to call.

**Fix if stuck:** If the port is busy, stop the other app on that port. Start Docker Desktop if it is not running.

### Step 3: Book a Tuesday at ten

Say "I'd like an appointment next Tuesday at ten for my knee."

Expect: the agent offers ten, asks your name and number, reads them back, and books only after you say yes.

**Fix if stuck:** The .env file holds the keys, so check that all three are there.

### Step 4: Try a taken time

Ask for Tuesday at ten again from a second call.

Expect: ten is taken, and the agent offers the nearest free times.

**Fix if stuck:** bun run seed voice-assistant loads that product's sample data again.

### Step 5: Ask for a Sunday

Ask for an appointment on Sunday.

Expect: the clinic is closed on Sundays, and nothing is booked.

**Fix if stuck:** bun run dev voice-assistant starts the product.

### Step 6: Cancel an appointment

Say "I need to cancel my appointment", then give the name and number you booked with.

Expect: the agent finds it by both and cancels it, and it leaves the front desk's diary.
Give the number with someone else's name, and the agent finds nothing.

**Fix if stuck:** bun run seed voice-assistant loads that product's sample data again.

### Step 7: Leave a message

Ask "How much is a first appointment?"

Expect: the agent takes a message, and it appears under **Call backs** on the front desk.

**Fix if stuck:** bun run dev voice-assistant starts the product.

### Step 8: Reach the call limit

Call three times from the same browser, then try a fourth.

Expect: the phone says you have called three times today, and no call starts.

**Fix if stuck:** The .env file holds the keys, and bun run dev voice-assistant starts the product.

### Step 9: Prove it

Run the two commands below. The first one runs the tests that need no model. The second one runs the real phone calls and a real browser.

`tests/rules.test.ts` checks the hours, the slots, the times offered, the read back and the limits. It needs no model. It runs on a Monday in winter and one in summer. So clinic time holds across the clock change.

`tests/calls.test.ts` runs the database code against Postgres. Two bookings for one slot leave one. Two callers pressing Call at once for the last line leave one call. Removing a call removes its transcript but keeps what it booked.

`tests/agent.test.ts` is the metric. A bot caller speaks recorded lines into a real LiveKit room. The real worker answers with the real speech models and the real model, over four calls. They cover a booking read back and confirmed, and a full ten o'clock that books eleven instead. They also cover a Sunday refused, and a cancel found by name and phone number.

It passes only when Postgres shows exactly that. The hold came before the booking. Every call cost under $0.10.

`tests/e2e.test.ts` walks each role in a real browser on a real call. A caller presses Call with a recorded line as the microphone. The caller hears that Sunday is closed.

The receptionist finds that call and reads its transcript. An account not on the team gets a not-found page. It removes every account and call it made.

Last run (26 Nov 2026): 27 of 27 passed. The four real calls took 73, 81, 37 and 58 seconds. They cost $0.0394, $0.0451, $0.0208 and $0.0288, each under the $0.10 ceiling.

```bash
bun test 03-voice-assistant/tests/rules.test.ts 03-voice-assistant/tests/calls.test.ts   # no model
bun run proof voice-assistant                    # real phone calls, and a real browser
```

Expect: the tests pass, and the last run had 27 of 27 passed.

**Fix if stuck:** bun run setup is safe to run again, and bun run seed voice-assistant loads that product's sample data again.

## 4. Code Pointer

Read in this order. Each file is short.

1. `agent/worker.ts` - start here. It is the phone line, with the models, the turn detector, the transcript and the cost.
2. `agent/instructions.md` - the system prompt. It says how to speak on a phone, and to book in the same order every time.
3. `agent/prompt.ts` - adds today's date, the hours, the team and the coming days to the instructions.
4. `agent/tools.ts` and `agent/booking.ts` - the agent's tools on one call. Each answer is a sentence the agent can say.
5. `rules/clinic.ts` - the hours, how long an appointment is, and how far ahead the phone may book.
6. `rules/hold.ts` and `rules/identity.ts` - the read back, and why a held slot may not be booked yet. Also why a phone number alone never finds or cancels an appointment.
7. `rules/slots.ts` and `rules/offer.ts` - which times exist, and which few to offer.
8. `rules/time.ts` - clinic time, so ten o'clock means ten in London whatever the server's zone.
9. `rules/limits.ts` and `rules/cost.ts` - what a call may use, and what it cost. No AI in these files.
10. `db/calls.ts` - the call ledger behind the limits, taken before the call and settled after.
11. `db/diary.ts` - the diary and `bookSlot`, used by the phone and the front desk.
12. `app/api/call/route.ts` - placing a call: the ledger, the room, the worker sent to it and the pass.
13. `components/Phone.tsx` - the caller's phone on LiveKit's Agents UI.
14. `app/desk/page.tsx` and `app/desk/actions.ts` - the front desk, and its actions checked on the server.

## 5. Self-Check

**Question:** Why does the phone read the slot back before it books?

**Answer:** It reads the slot back first, because a voice bot can mishear a day. It books only after the caller says yes.

Voice agents, turn taking and tools on a live call are taught step by step in [live-labs](https://github.com/learnwithparam/live-labs).

**Next:** [MCP server and CLI](04-mcp-server-and-cli.md). Offer the school's catalog as one set of tools, used from chat, from Claude or Cursor, and from a terminal.
