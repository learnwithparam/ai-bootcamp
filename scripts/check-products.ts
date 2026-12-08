import { existsSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { PRODUCTS, type Product } from "@bootcamp/products";

// Each product is a complete lesson page plus the code it describes.
// This check fails when the lesson, a screenshot, a test or a file in the code pointer is missing,
// and when the root README's product table drifts from packages/products/products.ts.

// The five parts of a lesson page are checked by learner-clarity.mjs (the "Learner pages" step of the gate).
// This file checks what that one cannot: the page exists, its pictures and files exist, and the README links to it.
export const lessonPath = (product: Product) => `docs/learner/${product.folder}.md`;

const REQUIRED_FILES = [
  "README.md",
  "package.json",
  "tests/rules.test.ts",
  "tests/agent.test.ts",
  "tests/e2e.test.ts",
];

// The text of one "## Heading" part of a lesson page, without the heading.
function part(page: string, heading: string): string {
  const start = page.indexOf(`\n## ${heading}\n`);
  if (start < 0) return "";
  const next = page.indexOf("\n## ", start + 4);
  return page.slice(start, next < 0 ? undefined : next);
}

function checkLesson(product: Product): string[] {
  const path = lessonPath(product);
  if (!existsSync(path)) return [`${path}: the lesson page is missing.`];
  const page = readFileSync(path, "utf8");
  const problems: string[] = [];
  if (!readFileSync(join(product.folder, "README.md"), "utf8").includes(`(../${path})`)) {
    problems.push(`${product.folder}/README.md: link to ${path}.`);
  }
  if (!part(page, "3. Hands-On Steps").includes("Expect:")) {
    problems.push(`${path}: each step in part 3 needs an Expect: line.`);
  }
  for (const [, image] of page.matchAll(/!\[[^\]]*\]\(([^)]+)\)/g)) {
    if (image && !existsSync(join("docs/learner", image)))
      problems.push(`${path}: image ${image} does not exist.`);
  }
  if (!/!\[[^\]]*\]\([^)]*screenshots\//.test(part(page, "2. Picture & Mental Model"))) {
    problems.push(`${path}: part 2 needs a real screenshot from screenshots/.`);
  }
  // The code pointer names files as `agent/agent.ts` or `agent/agent.ts:12`.
  for (const [, file] of part(page, "4. Code Pointer").matchAll(
    /`([\w./-]+\.(?:ts|tsx|md|css))(?::\d+)?`/g,
  )) {
    if (file && !existsSync(join(product.folder, file)))
      problems.push(`${path}: code pointer names ${file}, which does not exist.`);
  }
  return problems;
}

// The browser test runs checkPage on the screens it reaches, so raw markdown, a raw tool id
// or an accessibility problem on a page fails proof. A terminal product has no page: its test runs
// checkScreen on each screen of the real app in a pseudo-terminal instead.
function checkE2e(product: Product): string[] {
  const path = join(product.folder, "tests/e2e.test.ts");
  const call = product.command ? "checkScreen(" : "await checkPage(";
  if (!existsSync(path) || readFileSync(path, "utf8").includes(call)) return [];
  if (product.command) return [`${path}: call checkScreen(screen) on each screen the terminal reaches.`];
  return [`${path}: call checkPage(page) from @bootcamp/ui/check-page on each screen it reaches.`];
}

function checkProduct(product: Product): string[] {
  if (!existsSync(product.folder))
    return [`${product.folder}: listed in products.ts but the folder is missing.`];
  const required = [...REQUIRED_FILES, product.agent ?? "agent/agent.ts"];
  const missing = required.filter((file) => !existsSync(join(product.folder, file)));
  return [
    ...missing.map((file) => `${product.folder}: missing ${file}.`),
    ...checkLesson(product),
    ...checkE2e(product),
  ];
}

function unlistedFolders(): string[] {
  const listed = new Set(PRODUCTS.map((product) => product.folder));
  return readdirSync(".")
    .filter((name) => /^\d\d-/.test(name) && name !== "00-setup" && !listed.has(name))
    .map((name) => `${name}: a product folder that is not in packages/products/products.ts.`);
}

const TABLE_START = "<!-- products:start -->";
const TABLE_END = "<!-- products:end -->";

export function productTable(): string {
  const rows = PRODUCTS.map(
    (product) =>
      `| ${Number(product.folder.slice(0, 2))} | [${product.title}](docs/learner/${product.folder}.md) | ${product.job} | ${product.ideas.join(", ")} |`,
  );
  return [
    TABLE_START,
    "| # | Product | The job it does | Ideas it shows |",
    "|---|---|---|---|",
    ...rows,
    TABLE_END,
  ].join("\n");
}

function checkRootTable(write: boolean): string[] {
  const readme = readFileSync("README.md", "utf8");
  const pattern = new RegExp(`${TABLE_START}[\\s\\S]*?${TABLE_END}`);
  if (!pattern.test(readme)) return [`README.md: add the ${TABLE_START} ... ${TABLE_END} block.`];
  const current = readme.replace(pattern, productTable());
  if (current === readme) return [];
  if (write) {
    writeFileSync("README.md", current);
    return [];
  }
  return ["README.md: the product table is out of date. Run `bun scripts/check-products.ts --write`."];
}

export function checkProducts(write = false): string[] {
  return [...PRODUCTS.flatMap(checkProduct), ...unlistedFolders(), ...checkRootTable(write)];
}

if (import.meta.main) {
  const problems = checkProducts(process.argv.includes("--write"));
  for (const problem of problems) console.error(problem);
  console.log(problems.length ? `\n${problems.length} product problems.` : "Products: ok");
  process.exit(problems.length ? 1 : 0);
}
