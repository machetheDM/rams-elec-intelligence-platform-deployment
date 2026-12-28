/**
 * Where the helper looks. One set of listeners and one animation frame for every
 * helper on the page, however many there are.
 *
 * It writes two CSS variables on each helper, --x and --y, from -1 to 1: how far
 * the eyes are turned. chat.css does the rest, so nothing here renders React.
 * A frame is asked for only when something moved, and the loop ends when the eyes
 * have arrived. With reduced motion nothing runs and both variables stay unset.
 */

export interface Point {
  x: number;
  y: number;
}

/** Something to look at instead of the pointer, or null for the pointer. */
export type Aim = () => Point | null;

interface Head {
  el: HTMLElement;
  aim?: { current: Aim | null };
  x: number;
  y: number;
}

/** Past this many pixels the eyes are turned as far as they go. */
const REACH = 150;
const EASE_MS = 95;
/** How long a touch, or the direction of a scroll, keeps its attention. */
const TOUCH_MS = 4000;
const SCROLL_MS = 600;

const heads = new Set<Head>();
let pointer: Point | null = null;
let mouse = false;
let scrolling = 0;
let lastY = 0;
let frame = 0;
let then = 0;
let still: MediaQueryList | null = null;
let blinkTimer = 0;
let touchTimer = 0;
let scrollTimer = 0;

function goal(head: Head): Point {
  const aimed = head.aim?.current?.();
  if (!aimed && scrolling) return { x: 0, y: scrolling * 0.85 };
  const at = aimed ?? pointer;
  if (!at) return { x: 0, y: 0 };
  const box = head.el.getBoundingClientRect();
  const dx = at.x - (box.left + box.width / 2);
  const dy = at.y - (box.top + box.height / 2);
  const far = Math.max(Math.hypot(dx, dy), REACH);
  return { x: dx / far, y: dy / far };
}

function tick(now: number) {
  const part = 1 - Math.exp(-Math.min(now - then, 64) / EASE_MS);
  then = now;
  let moving = false;
  // Every position is read before anything is written.
  for (const [head, to] of [...heads].map((h) => [h, goal(h)] as const)) {
    const far = Math.hypot(to.x - head.x, to.y - head.y) > 0.004;
    head.x = far ? head.x + (to.x - head.x) * part : to.x;
    head.y = far ? head.y + (to.y - head.y) * part : to.y;
    head.el.style.setProperty("--x", head.x.toFixed(3));
    head.el.style.setProperty("--y", head.y.toFixed(3));
    moving ||= far;
  }
  frame = moving ? requestAnimationFrame(tick) : 0;
}

/** Call after changing what a helper should look at. */
export function wake() {
  if (frame || !heads.size || document.hidden || still?.matches) return;
  then = performance.now();
  frame = requestAnimationFrame(tick);
}

function blink() {
  for (const { el } of heads) el.dataset.blink = "";
  window.setTimeout(() => {
    for (const { el } of heads) delete el.dataset.blink;
  }, 130);
  nextBlink();
}
function nextBlink() {
  blinkTimer = window.setTimeout(blink, 2600 + Math.random() * 4200);
}

function onPointer(e: PointerEvent) {
  pointer = { x: e.clientX, y: e.clientY };
  mouse = e.pointerType !== "touch";
  window.clearTimeout(touchTimer);
  if (!mouse) touchTimer = window.setTimeout(onLeave, TOUCH_MS);
  wake();
}
function onLeave() {
  pointer = null;
  wake();
}
/** Without a mouse to follow, it looks the way the page is going. */
function onScroll() {
  const moved = window.scrollY - lastY;
  lastY = window.scrollY;
  if (mouse || Math.abs(moved) < 2) return;
  scrolling = Math.sign(moved);
  window.clearTimeout(scrollTimer);
  scrollTimer = window.setTimeout(() => {
    scrolling = 0;
    wake();
  }, SCROLL_MS);
  wake();
}

/** Runs when the tab is shown or hidden, and when the reduced-motion setting changes. */
function restart() {
  window.clearTimeout(blinkTimer);
  cancelAnimationFrame(frame);
  frame = 0;
  if (still?.matches) {
    for (const head of heads) {
      head.x = head.y = 0;
      head.el.style.removeProperty("--x");
      head.el.style.removeProperty("--y");
    }
  } else if (!document.hidden) {
    nextBlink();
    wake();
  }
}

function start() {
  still = window.matchMedia("(prefers-reduced-motion: reduce)");
  lastY = window.scrollY;
  window.addEventListener("pointermove", onPointer, { passive: true });
  window.addEventListener("pointerdown", onPointer, { passive: true });
  window.addEventListener("scroll", onScroll, { passive: true });
  document.documentElement.addEventListener("mouseleave", onLeave);
  document.addEventListener("visibilitychange", restart);
  still.addEventListener("change", restart);
  restart();
}
function stop() {
  window.removeEventListener("pointermove", onPointer);
  window.removeEventListener("pointerdown", onPointer);
  window.removeEventListener("scroll", onScroll);
  document.documentElement.removeEventListener("mouseleave", onLeave);
  document.removeEventListener("visibilitychange", restart);
  still?.removeEventListener("change", restart);
  window.clearTimeout(blinkTimer);
  window.clearTimeout(touchTimer);
  window.clearTimeout(scrollTimer);
  cancelAnimationFrame(frame);
  frame = scrolling = 0;
}

/** Bring one helper to life. Returns how to let it go again. */
export function watch(el: HTMLElement, aim?: Head["aim"]): () => void {
  const head: Head = { el, aim, x: 0, y: 0 };
  heads.add(head);
  if (heads.size === 1) start();
  else wake();
  return () => {
    heads.delete(head);
    if (!heads.size) stop();
  };
}
