/**
 * The drawing kit: one angle, one light, one set of materials.
 *
 * Every picture on the public site is drawn with these few shapes, so they all
 * share the same isometric angle and the same light from the top left. That is
 * what makes them read as one hand rather than an icon set.
 *
 * Axes: x runs down to the right, y runs down to the left, z runs up.
 * A box shows three faces: its top (brightest), its left face (y = far edge)
 * and its right face (x = far edge, in shade).
 *
 * Colours are CSS variables from globals.css (--art-*), each one a blend of the
 * company's own gold, charcoal, steel grey and the red of the logo's roof.
 * Rendered to plain SVG at build time: no script reaches the browser.
 */

export type Material = "pale" | "steel" | "dark" | "gold" | "red" | "ice";

const COS = 0.866;
const SIN = 0.5;

/** Project a point to the page. One unit is 40 SVG pixels. */
export function at(x: number, y: number, z = 0): [number, number] {
  return [round((x - y) * COS * 40), round((x + y) * SIN * 40 - z * 40)];
}

function round(n: number) {
  return Math.round(n * 10) / 10;
}

export type P3 = [number, number, number];

export const points = (list: P3[]) => list.map(([x, y, z]) => at(x, y, z).join(",")).join(" ");

export const path = (list: P3[]) =>
  list.map(([x, y, z], i) => `${i === 0 ? "M" : "L"}${at(x, y, z).join(" ")}`).join(" ");

/** Any flat face, by its corners. */
export function Face({ pts, fill, opacity }: { pts: P3[]; fill: string; opacity?: number }) {
  return <polygon points={points(pts)} fill={fill} opacity={opacity} />;
}

/** A solid box standing at (x, y, z) with width w, depth d and height h. */
export function Box({
  x,
  y,
  z = 0,
  w,
  d,
  h,
  m,
}: {
  x: number;
  y: number;
  z?: number;
  w: number;
  d: number;
  h: number;
  m: Material;
}) {
  const X = x + w;
  const Y = y + d;
  const Z = z + h;
  return (
    <g>
      <Face fill={`var(--art-${m}-top)`} pts={[[x, y, Z], [X, y, Z], [X, Y, Z], [x, Y, Z]]} />
      <Face fill={`var(--art-${m}-left)`} pts={[[x, Y, z], [X, Y, z], [X, Y, Z], [x, Y, Z]]} />
      <Face fill={`var(--art-${m}-right)`} pts={[[X, y, z], [X, Y, z], [X, Y, Z], [X, y, Z]]} />
    </g>
  );
}

/** A rectangle lying on a left-hand face (constant y). */
export function OnLeft({ y, x, z, w, h, fill, opacity }: { y: number; x: number; z: number; w: number; h: number; fill: string; opacity?: number }) {
  return <Face fill={fill} opacity={opacity} pts={[[x, y, z], [x + w, y, z], [x + w, y, z + h], [x, y, z + h]]} />;
}

/** A rectangle lying on a right-hand face (constant x). */
export function OnRight({ x, y, z, d, h, fill, opacity }: { x: number; y: number; z: number; d: number; h: number; fill: string; opacity?: number }) {
  return <Face fill={fill} opacity={opacity} pts={[[x, y, z], [x, y + d, z], [x, y + d, z + h], [x, y, z + h]]} />;
}

/** A circle drawn flat on a left-hand (constant y), right-hand (constant x) or top (constant z) face. */
export function Disc({ face, x, y, z, r, fill, stroke, width }: { face: "left" | "right" | "top"; x: number; y: number; z: number; r: number; fill?: string; stroke?: string; width?: number }) {
  const ring: P3[] = Array.from({ length: 28 }, (_, i) => {
    const a = (i / 28) * Math.PI * 2;
    if (face === "left") return [x + Math.cos(a) * r, y, z + Math.sin(a) * r];
    if (face === "right") return [x, y + Math.cos(a) * r, z + Math.sin(a) * r];
    return [x + Math.cos(a) * r, y + Math.sin(a) * r, z];
  });
  return <polygon points={points(ring)} fill={fill ?? "none"} stroke={stroke} strokeWidth={width} />;
}

/** A fan: housing ring, blades and hub, on either face. */
export function Fan({ face, x, y, z, r }: { face: "left" | "right"; x: number; y: number; z: number; r: number }) {
  const spoke = (a: number, k: number): P3 =>
    face === "left"
      ? [x + Math.cos(a) * r * k, y, z + Math.sin(a) * r * k]
      : [x, y + Math.cos(a) * r * k, z + Math.sin(a) * r * k];
  return (
    <g>
      <Disc face={face} x={x} y={y} z={z} r={r} fill="var(--art-dark-right)" />
      {[0, 1, 2, 3].map((i) => {
        const a = (i / 4) * Math.PI * 2 + 0.35;
        return <Face key={i} fill="var(--art-steel-top)" pts={[spoke(a, 0.12), spoke(a - 0.1, 0.84), spoke(a + 0.75, 0.84)]} />;
      })}
      <Disc face={face} x={x} y={y} z={z} r={r * 0.2} fill="var(--art-pale-top)" />
    </g>
  );
}

/** The one gold cable that runs through every drawing. */
export function Cable({ pts, className, thin }: { pts: P3[]; className?: string; thin?: boolean }) {
  const d = path(pts);
  const w = thin ? 4 : 5.5;
  return (
    <g fill="none" strokeLinecap="round" strokeLinejoin="round" className={className}>
      <path d={d} stroke="var(--art-gold-right)" strokeWidth={w + 2.5} pathLength={1} className="cable-run" />
      <path d={d} stroke="var(--art-gold-top)" strokeWidth={w - 1} pathLength={1} className="cable-run" />
    </g>
  );
}

/** A soft shadow on the ground, falling to the right, away from the light. */
export function Shadow({ x, y, w, d, reach = 0.7 }: { x: number; y: number; w: number; d: number; reach?: number }) {
  return (
    <Face
      fill="var(--art-shadow)"
      pts={[[x, y + d, 0], [x + w, y + d, 0], [x + w + reach, y + d - reach * 0.25, 0], [x + w + reach, y - reach * 0.25, 0], [x + w, y, 0], [x, y, 0]]}
    />
  );
}
