#!/usr/bin/env node
/**
 * Build the PUBLIC static export -> frontend/out/
 *
 * Run it with:  npm run build:site  (from frontend/)
 *
 * This exists only to set BUILD_TARGET cross-platform. `BUILD_TARGET=site next
 * build` is fine in bash, but npm runs scripts through cmd.exe on Windows,
 * where that syntax is a parse error and the dev machine here is Windows. The
 * usual answer is a cross-env dependency; this is a few lines and no dependency.
 *
 * next.config.ts reads BUILD_TARGET and switches to `output: "export"` with
 * pageExtensions limited to the `site.*` files. See the comment there.
 *
 * The verifier below mirrors `deploy/server/ship-site.sh` in the Manager app
 * repository, which refuses a build containing any of these paths. Failing
 * here means a laptop build fails the same way the deploy would, three minutes
 * earlier and with a clearer message.
 */

import { spawnSync } from "node:child_process";
import { readdirSync, readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { join } from "node:path";

const OUT = join(process.cwd(), "out");

/** Must not exist in the export: these pages run on invented data. */
const FORBIDDEN = [
  "admin",
  "dashboard",
  "equipment",
  "service-history",
  "compliance",
  "chatbot",
  "login",
  "api",
];

/** The server needs both: 404.html is served for every unknown path. */
const REQUIRED = ["index.html", "404.html"];

// ---------------------------------------------------------------------------
// The chat widget: in every build unless it is turned off, and never pointed
// somewhere the production CSP would block.
// ---------------------------------------------------------------------------
// Normally there is no address: the chat answers in the visitor's browser. If a
// build does name a server, the site's headers only allow these origins
// (public/_headers, connect-src). A widget built against any other one would
// ship, open, and fail every question -- a silent no-op this check turns into a
// failed build. Keep this list equal to that directive.
const CSP_CONNECT_ORIGINS = ["https://api.ramsatelec.co.za"];

const chatOn = process.env.NEXT_PUBLIC_CHAT_ENABLED !== "false";
const chatUrl = process.env.NEXT_PUBLIC_CHAT_URL ?? "";

if (chatOn && chatUrl) {
  let allowed = false;
  if (chatUrl.startsWith("/") && !chatUrl.startsWith("//")) {
    allowed = true; // same origin: 'self'
  } else {
    try {
      allowed = CSP_CONNECT_ORIGINS.includes(new URL(chatUrl).origin);
    } catch {
      allowed = false;
    }
  }
  if (!allowed) {
    console.error(
      `  FAIL  NEXT_PUBLIC_CHAT_URL is ${JSON.stringify(chatUrl)}.\n` +
        `        The served CSP only lets the browser connect to 'self' and ${CSP_CONNECT_ORIGINS.join(", ")}.`,
    );
    process.exit(1);
  }
}
const chatIs = !chatOn
  ? "OFF, because NEXT_PUBLIC_CHAT_ENABLED=false"
  : chatUrl
    ? `on, asking ${chatUrl}`
    : "on, answering in the visitor's browser";
console.log(`  chat widget: ${chatIs}`);

// Resolve Next's CLI and run it on this Node. Passing an args array with
// shell:true raises Node's DEP0190 (the args are concatenated, not escaped).
const nextBin = createRequire(import.meta.url).resolve("next/dist/bin/next");

const build = spawnSync(process.execPath, [nextBin, "build"], {
  stdio: "inherit",
  env: { ...process.env, BUILD_TARGET: "site" },
});

if (build.status !== 0) process.exit(build.status ?? 1);

// One directory read, then pure string comparison. Cheaper and more correct
// than probing each path twice (folder form and .html form) -- and it keeps
// eslint-plugin-security quiet without a disable comment, because the rule
// fires on per-path existsSync() calls built from a variable, not on a single
// listing of a constant directory.
const published = new Set(readdirSync(OUT));

let failed = false;

for (const path of FORBIDDEN) {
  // Both forms: a folder (trailingSlash on) and a flat .html file (off).
  const asDir = published.has(path);
  const asFile = published.has(`${path}.html`);
  if (asDir || asFile) {
    console.error(
      `  FAIL  out/${path}${asFile ? ".html" : "/"} exists — the deploy will refuse this build`,
    );
    failed = true;
  }
}

for (const file of REQUIRED) {
  if (!published.has(file)) {
    console.error(`  FAIL  out/${file} is missing — the server needs it`);
    failed = true;
  }
}

// The chat was once left out of the live site and the build said so in one line nobody
// read. So this looks for it in the files themselves. "Send question" is a
// label in the widget; the other is part of a sentence only the engine has (without the
// apostrophe before it, which the bundler rewrites).
const scripts = readdirSync(join(OUT, "_next", "static"), { recursive: true, withFileTypes: true })
  .filter((file) => file.isFile() && file.name.endsWith(".js"))
  // eslint-disable-next-line security/detect-non-literal-fs-filename -- files this build just wrote
  .map((file) => readFileSync(join(file.parentPath ?? file.path, file.name), "utf8"));
const ships = (text) => scripts.some((script) => script.includes(text));
const chatParts = [
  ["the chat widget", chatOn, "Send question"],
  ["the chat's answers", chatOn && !chatUrl, "have that on this site"],
];
for (const [what, expected, text] of chatParts) {
  if (ships(text) !== expected) {
    console.error(`  FAIL  ${what} ${expected ? "should be in this build and is not" : "should not be in this build and is"}`);
    failed = true;
  }
}

if (failed) {
  console.error(
    "\nA public route is probably named page.tsx instead of page.site.tsx,\n" +
      "or a private route was renamed into the site build. See next.config.ts.",
  );
  process.exit(1);
}

console.log(
  `\n  out/ verified: none of ${FORBIDDEN.length} private paths present, ${REQUIRED.join(" and ")} present, chat widget ${chatIs}.`,
);
