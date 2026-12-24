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
 * No dependencies: Node's own http module. Not a production server — it binds to
 * localhost only.
 */

import { createServer } from "node:http";
import { readFile, stat } from "node:fs/promises";
import { dirname, extname, join, normalize, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";

// Relative to this file, not the working directory: `npm run` starts it from
// frontend/, the preview launcher from the repo root.
const OUT = resolve(dirname(fileURLToPath(import.meta.url)), "..", "out");
const PORT = Number(process.env.PORT || 4173);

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
};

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

async function send(res, status, path) {
  // eslint-disable-next-line security/detect-non-literal-fs-filename -- path is confined to OUT by inside()
  const body = await readFile(path);
  res.writeHead(status, {
    "Content-Type": TYPES[extname(path)] ?? "application/octet-stream",
    "Cache-Control": "no-store",
  });
  res.end(body);
}

const server = createServer(async (req, res) => {
  let urlPath;
  try {
    urlPath = decodeURIComponent(new URL(req.url ?? "/", "http://localhost").pathname);
  } catch {
    res.writeHead(400).end("Bad request");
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
      await send(res, 200, path);
      return;
    }
  }

  await send(res, 404, join(OUT, "404.html"));
});

server.listen(PORT, "127.0.0.1", () => {
  console.log(`Public site export: http://localhost:${PORT}`);
});
