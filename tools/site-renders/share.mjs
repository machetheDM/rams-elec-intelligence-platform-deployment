// Link-preview pictures (WhatsApp, Facebook...), 1200 x 630, from the published renders.
//   node tools/site-renders/share.mjs WORKDIR    needs Chrome and Pillow
import { execFileSync } from "node:child_process";
import { mkdirSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const web = resolve(dirname(fileURLToPath(import.meta.url)), "..", "..", "frontend");
const work = resolve(process.argv[2]);
mkdirSync(work, { recursive: true });
const file = (p) => pathToFileURL(join(web, p)).href;
const CHROME = process.env.CHROME ?? "C:/Program Files/Google/Chrome/Application/chrome.exe";

// page: [words, picture, css for the picture, heading size]
const PAGES = {
  home: ["We keep your cold room cold and your power on.", "house", "right:-40px;top:58px;width:800px", 58, 440],
  services: ["What we do, and how each job runs", "chiller", "right:24px;top:122px;width:610px", 66, 520],
  gallery: ["The work we do", "cold_room", "right:30px;top:96px;width:620px", 74, 480],
  inquire: ["Ask us for a quote", "bakkie", "right:16px;top:140px;width:640px", 74, 480],
};
for (const [name, [words, art, place, size, width]] of Object.entries(PAGES)) {
  const page = join(work, `share-${name}.html`);
  writeFileSync(
    page,
    `<!doctype html><meta charset=utf-8><style>
@font-face{font-family:A;src:url(${file("src/app/fonts/Archivo-variable.woff2")});font-weight:600 800}
@font-face{font-family:I;src:url(${file("src/app/fonts/Inter-variable.woff2")});font-weight:400 700}
body{margin:0;width:1200px;height:630px;overflow:hidden;position:relative;color:#fff;font-family:I;background:radial-gradient(55% 60% at 0 0,rgb(255 197 41/.09),transparent 70%),radial-gradient(60% 65% at 100% 100%,rgb(74 82 104/.45),transparent 70%),linear-gradient(160deg,#222533,#0e0f16)}
.logo{position:absolute;left:64px;top:52px;display:flex;align-items:center;gap:18px;font:700 34px A}.logo img{height:66px}.logo b{color:#ffc529}
h1{position:absolute;left:64px;top:180px;width:${width}px;margin:0;font:680 ${size}px/1.03 A;letter-spacing:-.042em;text-wrap:balance}
p{position:absolute;left:64px;bottom:52px;margin:0;font:600 28px I;color:#c6ccd6}
.art{position:absolute;${place}}</style>
<img class=art src="${file(`public/art/${art}.webp`)}"><div class=logo><img src="${file("public/brand/re-logo.svg")}"><span>Rams <b>@Elec</b></span></div><h1>${words}</h1><p>+27 71 101 8493</p>`,
  );
  const png = join(work, `share-${name}.png`);
  execFileSync(CHROME, ["--headless=new", "--hide-scrollbars", "--allow-file-access-from-files", "--window-size=1200,630", "--virtual-time-budget=2500", `--screenshot=${png}`, pathToFileURL(page).href], { stdio: "ignore" });
  execFileSync("py", ["-3.14", "-c", "import sys;from PIL import Image;Image.open(sys.argv[1]).convert('RGB').save(sys.argv[2],quality=84,optimize=True,progressive=True)", png, join(web, "public", "brand", "share", `${name}.jpg`)]);
}
