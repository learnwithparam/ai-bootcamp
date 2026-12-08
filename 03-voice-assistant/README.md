# Voice assistant

Answer a physio clinic's phone, book callers into the real diary, and leave the front desk a transcript.

The lesson is [Voice assistant](../docs/learner/03-voice-assistant.md). It has the problem, the pictures, every step with what to expect, and the code to read.

## Run it

From the repo root:

```bash
bun run dev voice-assistant
```

This starts the site and the phone worker together. Open [http://localhost:3103](http://localhost:3103),
press **Call the clinic** and allow the microphone.

- **As the receptionist:** open [http://localhost:3103/desk](http://localhost:3103/desk) and sign in as
  `front-desk@seed.learnwithparam.test` with the password `seeded clinic password`.

To add your own account to the team, sign up, then run `bun 03-voice-assistant/db/team.ts you@example.com`.
