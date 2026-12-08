import { expect, test } from "bun:test";
import { mkdirSync, mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { PRODUCTS } from "@bootcamp/products";

// The checker (learner-clarity.mjs, a byte copy of teach's) only demands five parts once one page has them.
// So this test pins that every lesson page has them, and that the checker fails a page that loses one.

const CHECKER = resolve("scripts/learner-clarity.mjs");
const FOLDERS = ["00-setup", ...PRODUCTS.map((product) => product.folder)];

function checkPage(text: string) {
  const root = mkdtempSync(join(tmpdir(), "lesson-"));
  mkdirSync(join(root, "docs/learner"), { recursive: true });
  writeFileSync(join(root, "docs/learner/01-demo.md"), text);
  const run = Bun.spawnSync(["bun", CHECKER], { cwd: root });
  return { code: run.exitCode, out: run.stdout.toString() };
}

test("every product has a lesson page that starts with the hook heading", () => {
  for (const folder of FOLDERS) {
    const text = readFileSync(`docs/learner/${folder}.md`, "utf8");
    expect(text, folder).toContain("\n## 1. Hook & Goal\n");
  }
});

test("a lesson page that loses a Fix line or a part fails the checker, and names it", () => {
  const page = readFileSync("docs/learner/00-setup.md", "utf8");
  expect(checkPage(page).code).toBe(0);

  const noFix = checkPage(page.replace(/^\*\*Fix if stuck:\*\*.*\n/m, ""));
  expect(noFix.code).toBe(1);
  expect(noFix.out).toContain("Fix if stuck");

  const noSelfCheck = checkPage(page.slice(0, page.indexOf("## 5. Self-Check")));
  expect(noSelfCheck.code).toBe(1);
  expect(noSelfCheck.out).toContain("5. Self-Check");
});
