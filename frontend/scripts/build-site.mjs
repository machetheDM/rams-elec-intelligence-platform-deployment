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
import { readdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { join, relative } from "node:path";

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

const SITE_URL = "https://ramsatelec.co.za";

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

// ---------------------------------------------------------------------------
// The site map for search engines, and a check that no link on the site is broken.
// ---------------------------------------------------------------------------
const files = readdirSync(OUT, { recursive: true, withFileTypes: true })
  .filter((entry) => entry.isFile())
  .map((entry) => relative(OUT, join(entry.parentPath ?? entry.path, entry.name)).replaceAll("\\", "/"));
const exists = new Set(files);
/** "/services/hvac" -> what the page says, for every page. */
const pages = new Map(
  files
    .filter((name) => name.endsWith(".html"))
    // eslint-disable-next-line security/detect-non-literal-fs-filename -- files this build just wrote
    .map((name) => [`/${name.replace(/\.html$/, "").replace(/^index$/, "")}`, readFileSync(join(OUT, name), "utf8")]),
);
const visible = [...pages.keys()].filter((path) => path !== "/404").sort();
writeFileSync(
  join(OUT, "sitemap.xml"),
  `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${visible
    .map((path) => `  <url><loc>${SITE_URL}${path}</loc></url>`)
    .join("\n")}\n</urlset>\n`,
);

let links = 0;
for (const [page, html] of pages) {
  for (const [, raw] of html.matchAll(/\s(?:href|src)="([/#][^"]*)"/g)) {
    const [address, anchor] = raw.replaceAll("&amp;", "&").split("#");
    // "[service]" in a file's name is %5Bservice%5D in its address.
    const path = decodeURIComponent(address.split("?")[0]).replace(/(.)\/$/, "$1") || page;
    links += 1;
    if (!pages.has(path) && !exists.has(path.slice(1))) {
      console.error(`  FAIL  ${page} links to ${raw}, which is not in the export`);
      failed = true;
    } else if (anchor && anchor !== "top" && !pages.get(path)?.includes(`id="${decodeURIComponent(anchor)}"`)) {
      console.error(`  FAIL  ${page} links to ${raw}, and nothing there has that id`);
      failed = true;
    }
  }
  for (const [tag] of html.matchAll(/<(?:img|script|link|iframe|source|video|audio)\b[^>]*>/gi)) {
    // Every size of a picture has to be there: a missing one shows only on the screens that ask for it.
    const sizes = [...tag.matchAll(/\s(?:image)?srcset="([^"]*)"/gi)]
      .flatMap(([, set]) => set.split(","))
      .map((size) => size.trim().split(" ")[0]);
    links += sizes.length;
    for (const size of sizes.filter((one) => one.startsWith("/") && !exists.has(one.slice(1)))) {
      console.error(`  FAIL  ${page} shows ${size}, which is not in the export`);
      failed = true;
    }
    // /privacy says that opening a page contacts no other company. These two only name an address.
    if (/\srel="(?:canonical|alternate)"/i.test(tag)) continue;
    const loads = [...tag.matchAll(/\s(?:src|href)="([^"]*)"/gi)].map(([, address]) => address);
    for (const address of [...loads, ...sizes].filter((one) => one.startsWith("http") || one.startsWith("//"))) {
      console.error(`  FAIL  ${page} loads ${address} from another server, and /privacy says it does not`);
      failed = true;
    }
  }
}

// These pages are ready-made files, so a form can be sent before its script is there. The browser then
// puts every field that has a name in the address, and that goes to the host: a visitor's phone number
// could. And the form comes back empty, which is bearable for one field and not for eight.
for (const [page, html] of pages) {
  for (const [form] of html.matchAll(/<form[\s\S]*?<\/form>/g)) {
    const fields = form.match(/<(?:input|select|textarea)\b[^>]*>/g) ?? [];
    if (fields.some((field) => / name="/.test(field))) {
      console.error(`  FAIL  ${page}: a form has a field with a name, which can end up in the address`);
      failed = true;
    }
    // disabled="" and not "disabled": that word is in the names of the button's styles as well
    if (fields.length > 1 && /<button(?![^>]* type="button")(?![^>]* disabled="")[^>]*>/.test(form)) {
      console.error(`  FAIL  ${page}: a form can be sent before its script is there, and comes back empty`);
      failed = true;
    }
  }
}

// Every style file has to come with the page. One that comes later, with a part that is fetched on its
// own, makes React hold the whole page still until it is there: what somebody types into the quote form
// in that time disappears letter by letter. The chat's styles used to come like that.
for (const file of files.filter((name) => name.endsWith(".css"))) {
  if ([...pages.values()].some((html) => html.includes(`href="/${file}"`))) continue;
  console.error(`  FAIL  ${file} comes after the page. Import those styles in a part that does not come later`);
  failed = true;
}

// Cloudflare stands in front of the live site. It hides every email address and puts a script into the page
// that brings them back, and that script stands right after the bar at the top: everything below waits for it.
// With the file held back for 12 seconds, a visitor saw the bar and nothing else for 13. These comments are
// Cloudflare's own way to leave an address alone, and React passes over them. The hiding protected nothing:
// the address stands in the page's own scripts as well.
let addresses = 0;
for (const name of files.filter((one) => one.endsWith(".html"))) {
  // eslint-disable-next-line security/detect-non-literal-fs-filename -- files this build just wrote
  const built = readFileSync(join(OUT, name), "utf8");
  // A link, or an address that is a piece of text of its own ({EMAIL} in a sentence). Inside a longer piece of
  // text the comments would cut it in two, which React does not pass over, so that one fails below.
  // Scripts are matched first and left as they are: the page's own hold the same addresses.
  const found = /<script\b.*?<\/script>|<a [^>]*href="mailto:[^>]*>[^<]*<\/a>|(?<=>)[^<>\s@]+@[^<>\s@]+(?=<)/gs;
  const html = built.replace(found, (piece) => {
    if (piece.startsWith("<script")) return piece;
    addresses += 1;
    return `<!--email_off-->${piece}<!--/email_off-->`;
  });
  // eslint-disable-next-line security/detect-non-literal-fs-filename -- files this build just wrote
  writeFileSync(join(OUT, name), html);
  const rest = html.replace(/<!--email_off-->.*?<!--\/email_off-->|<script\b.*?<\/script>/gs, "");
  for (const [address] of rest.matchAll(/[\w.+-]+@[\w-]+\.\w+/g)) {
    console.error(`  FAIL  ${name}: Cloudflare will hide ${address}, and the page then waits for a script of theirs. Make it a link`);
    failed = true;
  }
}

// The machines that put themselves together. When /services was rebuilt it lost all five, the
// build said nothing, and it was the company's own people who noticed.
const machines = (path) => pages.get(path)?.match(/class="build-inline[" ]/g)?.length ?? 0;
const servicePages = visible.filter((path) => path.startsWith("/services/"));
for (const [path, least] of [["/", 8], ["/services", servicePages.length], ...servicePages.map((one) => [one, 1])]) {
  if (machines(path) < least) {
    console.error(`  FAIL  ${path} has ${machines(path)} machines that move, and should have ${least}`);
    failed = true;
  }
}

// A part whose name is misspelt in a scene raises no error: it stands there from the start and never
// arrives. Only the ground may do that.
for (const [page, html] of pages) {
  for (const [, part] of html.matchAll(/class="build-part" style="--from:-[^"]*"><img src="\/art\/([^"]+)\.webp"/g)) {
    if (part.endsWith(".ground")) continue;
    console.error(`  FAIL  ${page}: the part ${part} is in no step of its scene, so nobody sees it arrive`);
    failed = true;
  }
}

if (failed) {
  console.error(
    "\nIf a private path is in the list above: a public route is probably named page.tsx instead of page.site.tsx,\n" +
      "or a private route was renamed into the site build. See next.config.ts.",
  );
  process.exit(1);
}

console.log(
  `\n  out/ verified: none of ${FORBIDDEN.length} private paths present, ${REQUIRED.join(" and ")} present, chat widget ${chatIs},\n` +
    `  ${visible.length} pages in sitemap.xml, ${links} links and pictures checked, ${addresses} email addresses kept from Cloudflare,\n` +
    `  ${visible.reduce((sum, path) => sum + machines(path), 0)} machines that put themselves together or drive in.`,
);
