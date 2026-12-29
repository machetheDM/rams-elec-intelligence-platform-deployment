#!/usr/bin/env node
/**
 * Preview the PUBLIC static export locally -> http://localhost:4173
 *
 * Run it with:  npm run build:site && npm run preview:site   (from frontend/)
 *
 * Serves frontend/out/ the way the production server is configured to (Manager
 * app contract, section 3): /services, /services.html and /services/index.html
 * all answer, and an unknown path gets 404.html with status 404. That makes this
 * the way to look at — or show someone — exactly what will be deployed, rather
 * than the dev server, which runs the private app and behaves differently.
 *
 * It also sends the headers in out/_headers, as Cloudflare Pages does on the live site, so
 * something the security policy blocks is blocked here first.
 *
 * No dependencies: Node's own http module. Not a production server — it binds to
 * localhost only.
 *
 * THE CHAT WITH A SERVER, FOR THIS PREVIEW ONLY
 * ---------------------------------------------
 * The chat normally answers in the browser and needs nothing from here. To try it with the
 * language model, build with NEXT_PUBLIC_CHAT_URL=/api/website/chat and start the service
 * with `npm run chatbot`. This script then stands in for the endpoint a real server would
 * need (docs/integration/website-chat.md, section 2), which does not exist:
 *
 *   POST /api/website/chat  ->  the chat service, http://127.0.0.1:8003/chatbot/site
 *
 * It is a route in this script, not a file in out/, so it cannot be deployed by accident.
 */

import { createServer } from "node:http";
import { readFile, stat } from "node:fs/promises";
import { dirname, extname, join, normalize, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";

// Relative to this file, not the working directory: `npm run` starts it from
// frontend/, the preview launcher from the repo root.
const OUT = resolve(dirname(fileURLToPath(import.meta.url)), "..", "out");
const PORT = Number(process.env.PORT || 4173);

const CHAT_PATH = "/api/website/chat";
const CHAT_SERVICE = `${process.env.CHATBOT_SERVICE_URL || "http://127.0.0.1:8003"}/chatbot/site`;
// The committed development key, public on purpose (CLAUDE.md, "API keys and APP_ENV").
// It stays in this process: the browser never sees it.
const CHAT_KEY = process.env.INTERNAL_API_KEY || "rams-elec-frontend-2026";
const CHAT_MAX_BYTES = 16 * 1024;
const CHAT_TIMEOUT_MS = 15_000;
// The contract proposes 10 a minute and 60 a day for the live endpoint. Somebody trying
// the chat out asks faster than a customer, so the preview allows more and has no daily
// limit. A limit that is reached looks exactly like "the chat is down" in the widget.
const CHAT_PER_MINUTE = Number(process.env.CHAT_PER_MINUTE || 30);

const TYPES = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".txt": "text/plain; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".webp": "image/webp",
  ".ico": "image/x-icon",
  ".woff2": "font/woff2",
  ".xml": "application/xml; charset=utf-8",
  ".vcf": "text/vcard",
  ".webmanifest": "application/manifest+json; charset=utf-8",
};

/**
 * out/_headers: a path, then its headers indented under it. "*" at the end of a path
 * matches the rest. Read again for every page, so a rebuild needs no restart.
 */
async function headersFor(urlPath) {
  const text = await readFile(join(OUT, "_headers"), "utf8").catch(() => "");
  const headers = {};
  let applies = false;
  for (const line of text.split(/\r?\n/)) {
    if (/^\s*(#|$)/.test(line)) continue;
    if (!/^\s/.test(line)) {
      const path = line.trim();
      applies = path.endsWith("*") ? urlPath.startsWith(path.slice(0, -1)) : urlPath === path;
    } else if (applies) {
      const [name, ...value] = line.trim().split(":");
      Object.assign(headers, { [name]: value.join(":").trim() });
    }
  }
  return headers;
}

/**
 * Resolve a URL path to a file inside OUT, or null.
 *
 * The containment check is the point: a request for /../../secret must never
 * read outside the export folder. `resolve` collapses the ..s, and anything that
 * lands outside OUT is refused rather than served.
 */
function inside(urlPath) {
  const candidate = resolve(OUT, "." + normalize(urlPath));
  return candidate === OUT || candidate.startsWith(OUT + sep) ? candidate : null;
}

async function isFile(path) {
  try {
    // eslint-disable-next-line security/detect-non-literal-fs-filename -- path is confined to OUT by inside()
    return (await stat(path)).isFile();
  } catch {
    return false;
  }
}

async function send(res, status, path, urlPath) {
  // eslint-disable-next-line security/detect-non-literal-fs-filename -- path is confined to OUT by inside()
  const body = await readFile(path);
  res.writeHead(status, {
    ...(await headersFor(urlPath)),
    "Content-Type": TYPES[extname(path)] ?? "application/octet-stream",
    "Cache-Control": "no-store",
  });
  res.end(body);
}

/** Recent request times by address. Pruned on every use, so it stays small. */
const recentAsks = new Map();

function overLimit(address) {
  const now = Date.now();
  for (const [key, times] of recentAsks) {
    const fresh = times.filter((t) => now - t < 60_000);
    if (fresh.length > 0) recentAsks.set(key, fresh);
    else recentAsks.delete(key);
  }
  const mine = recentAsks.get(address) ?? [];
  if (mine.length >= CHAT_PER_MINUTE) return true;
  recentAsks.set(address, [...mine, now]);
  return false;
}

function sendJson(res, status, body, headers = {}) {
  res.writeHead(status, {
    "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": "no-store",
    ...headers,
  });
  res.end(typeof body === "string" ? body : JSON.stringify(body));
}

const unavailable = (reason) => ({ kind: "unavailable", reason, reply: "", sources: [] });

/** The request body, or null once it passes the limit. */
async function readBody(req) {
  const chunks = [];
  let size = 0;
  // destroyOnReturn: false, or stopping early would close the connection before the
  // 413 could be sent.
  for await (const chunk of req.iterator({ destroyOnReturn: false })) {
    size += chunk.length;
    if (size > CHAT_MAX_BYTES) return null;
    chunks.push(chunk);
  }
  return Buffer.concat(chunks);
}

/**
 * What the Manager app's endpoint has to do, in the contract's order: limit by address,
 * limit the size, add the key, forward the body unchanged, give up after 15 seconds, and
 * return the service's status and JSON as they are.
 */
async function chat(req, res) {
  if (req.method !== "POST") {
    sendJson(res, 405, { error: "POST only" }, { Allow: "POST" });
    return;
  }
  if (overLimit(req.socket.remoteAddress ?? "")) {
    sendJson(res, 429, unavailable("rate_limited"), { "Retry-After": "60" });
    return;
  }
  // A page on another site can make a browser send text/plain here without asking
  // first, but not JSON.
  if (!/^application\/json\b/i.test(req.headers["content-type"] ?? "")) {
    sendJson(res, 415, { error: "Content-Type must be application/json" });
    return;
  }
  const body = await readBody(req);
  if (body === null) {
    sendJson(res, 413, { error: "Body too large" }, { Connection: "close" });
    return;
  }
  try {
    const answer = await fetch(CHAT_SERVICE, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-API-Key": CHAT_KEY },
      body,
      signal: AbortSignal.timeout(CHAT_TIMEOUT_MS),
    });
    const text = await answer.text();
    JSON.parse(text); // anything that is not JSON did not come from the chat service
    sendJson(res, answer.status, text);
  } catch {
    // Not started, too slow, or not the chat service.
    sendJson(res, 503, unavailable("proxy"));
  }
}

const server = createServer(async (req, res) => {
  let urlPath;
  try {
    // Written out, not new URL(req.url, base): that takes "//services" for another server's name.
    // Cloudflare Pages reads it as "/services".
    const { pathname } = new URL(`http://localhost${req.url ?? "/"}`);
    urlPath = decodeURIComponent(pathname).replace(/^\/{2,}/, "/");
  } catch {
    res.writeHead(400).end("Bad request");
    return;
  }

  if (urlPath === CHAT_PATH) {
    try {
      await chat(req, res);
    } catch {
      res.destroy(); // the browser went away in the middle of its question
    }
    return;
  }

  // Cloudflare Pages sends "/services/" and "/services.html" on to "/services".
  const clean = urlPath.replace(/(?:\/+|\.html)$/, "");
  if (clean && clean !== urlPath && (await isFile(`${inside(clean)}.html`))) {
    res.writeHead(308, { Location: encodeURI(clean) }).end();
    return;
  }

  const base = inside(urlPath);
  if (!base) {
    res.writeHead(403).end("Forbidden");
    return;
  }

  // Same lookup order as the production server: exact file, then .html, then
  // a folder's index.html.
  const tries = urlPath.endsWith("/")
    ? [join(base, "index.html")]
    : [base, `${base}.html`, join(base, "index.html")];

  for (const path of tries) {
    if (await isFile(path)) {
      await send(res, 200, path, urlPath);
      return;
    }
  }

  await send(res, 404, join(OUT, "404.html"), urlPath);
});

server.listen(PORT, "127.0.0.1", () => {
  console.log(`Public site export: http://localhost:${PORT}`);
  console.log(`Chat (preview only): POST ${CHAT_PATH} -> ${CHAT_SERVICE}`);
});
