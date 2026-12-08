# MCP server and CLI

Offer the school's catalog as one set of tools, used from a web page, from Claude or Cursor, and from a terminal.

The lesson is [MCP server and CLI](../docs/learner/04-mcp-server-and-cli.md). It has the problem, the pictures, every step with what to expect, and the code to read.

## Run it

From the repo root:

```bash
bun run seed mcp-server-and-cli   # optional: Ana and Ben, their apps and ten days of calls
bun run dev mcp-server-and-cli
```

Open [http://localhost:3104](http://localhost:3104). The public tools work without an account.
To see the seeded pages, sign in as `ana@tools-seed.learnwithparam.test` or `ben@tools-seed.learnwithparam.test`,
password `seeded developer password`.

Then sign the CLI in, in a second terminal:

```bash
bun run cli login
```

It prints a code and waits. Open [http://localhost:3104/device](http://localhost:3104/device), sign in or create an account,
check the code matches, and click **Approve**. The CLI prints "Signed in." and keeps its tokens in
`~/.config/learnwithparam/tokens.json`, readable only by you.
