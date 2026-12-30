// The site's icons, from the company's logo and src/app/icon.svg.
//   node tools/site-renders/icons.mjs WORKDIR    needs Chrome and Pillow
import { execFileSync } from "node:child_process";
import { mkdirSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const web = resolve(dirname(fileURLToPath(import.meta.url)), "..", "..", "frontend");
const work = resolve(process.argv[2]);
mkdirSync(work, { recursive: true });
mkdirSync(join(web, "public", "icons"), { recursive: true });
const file = (p) => pathToFileURL(join(web, p)).href;
const CHROME = process.env.CHROME ?? "C:/Program Files/Google/Chrome/Application/chrome.exe";

function draw(name, body) {
  const page = join(work, `icon-${name}.html`);
  const png = join(work, `icon-${name}.png`);
  writeFileSync(page, `<!doctype html><meta charset=utf-8><style>html,body{margin:0;background:transparent}</style>${body}`);
  execFileSync(
    CHROME,
    ["--headless=new", "--hide-scrollbars", "--allow-file-access-from-files", "--default-background-color=00000000", "--window-size=512,512", "--virtual-time-budget=1500", `--screenshot=${png}`, pathToFileURL(page).href],
    { stdio: "ignore" },
  );
  return png;
}

// A phone cuts the maskable one to a circle or a squircle, so its logo keeps to the middle.
const tile = (width) =>
  `<div style="width:512px;height:512px;display:grid;place-items:center;background:radial-gradient(60% 55% at 0 0,rgb(255 197 41/.16),transparent 70%),linear-gradient(145deg,#2e3346,#12131b)"><img src="${file("public/brand/re-logo.svg")}" style="width:${width}px"></div>`;
const app = draw("app", tile(400));
const maskable = draw("maskable", tile(316));
const tab = draw("tab", `<img src="${file("src/app/icon.svg")}" style="width:512px;height:512px;display:block">`);

execFileSync("py", [
  "-3.14",
  "-c",
  `import sys
from pathlib import Path
from PIL import Image
app, maskable, tab = (Image.open(p).convert("RGBA") for p in sys.argv[1:4])
web = Path(sys.argv[4])
def save(im, size, path):
    im.convert("RGB").resize((size, size), Image.LANCZOS).save(web / path, optimize=True)
save(app, 512, "public/icons/icon-512.png")
save(app, 192, "public/icons/icon-192.png")
save(maskable, 512, "public/icons/maskable-512.png")
save(app, 180, "src/app/apple-icon.png")
tab.save(web / "src/app/favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])`,
  app,
  maskable,
  tab,
  web,
]);
