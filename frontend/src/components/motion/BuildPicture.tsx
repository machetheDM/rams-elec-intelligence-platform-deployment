import type { CSSProperties } from "react";

/**
 * The layered picture behind the scroll scenes: one layer per part of a 3D model, and
 * the finished picture on top. Where each part is follows from --p, which a parent
 * sets while the page scrolls. See BuildUp.tsx and globals.css, "Scroll scenes".
 */

export interface BuildPart {
  name: string;
  /** Distance from its place when apart, as fractions of the picture's width. */
  move: number[];
  /** Where it sits in the picture: left, top, width, height, as fractions. */
  box: number[];
}

export interface BuildData {
  width: number;
  height: number;
  parts: BuildPart[];
}

interface Props {
  /** Picture name in public/art, e.g. "cold_room" for cold_room.webp. */
  art: string;
  data: BuildData;
  /** Which parts arrive together, in order. Parts left out are there from the start. */
  steps: ReadonlyArray<{ parts: readonly string[] }>;
  /** What the finished picture shows, for people who cannot see it. Empty: the words beside it say so. */
  alt?: string;
  /** Share of the scroll kept at the end to look at the finished thing. */
  rest: number;
  /** Take the parts from public/art/half/. Only while they move: the finished picture is always the full one. */
  half?: boolean;
}

export const vars = (v: Record<string, string | number>) => v as CSSProperties;

/**
 * Asks for all the pictures of a scene that is about to be seen. Left to itself the browser
 * waits, for a part that is still outside its panel, until that part comes in: too late.
 *
 * Where nothing moves, the parts have no box and are left alone. That is so with reduced
 * motion, and in browsers that do not know @media (scripting), such as an iPhone's below iOS 17.
 */
export function fetchParts(scene: HTMLElement) {
  for (const picture of scene.querySelectorAll("img")) {
    if (picture.getClientRects().length) picture.loading = "eager";
  }
}

export default function BuildPicture({ art, data, steps, alt, rest, half }: Props) {
  const share = (1 - rest) / steps.length;
  const timing = new Map(
    steps.flatMap((step, s) =>
      step.parts.map((name, k): [string, [number, number]] => {
        const start = (s + (k / step.parts.length) * 0.45) * share;
        return [name, [start, start + share * 0.6]];
      }),
    ),
  );
  const ratio = data.width / data.height;

  const spoken = alt ? { role: "img", "aria-label": alt } : { "aria-hidden": true };

  return (
    <div className="build-picture" {...spoken} style={vars({ "--ratio": ratio })}>
      {data.parts.map((part) => {
        const when = timing.get(part.name);
        const [mx, my] = when ? part.move : [0, 0];
        const [start, end] = when ?? [-1, -0.5];
        const [x, y, w, h] = part.box;
        return (
          <div
            key={part.name}
            className="build-part"
            style={vars({
              "--from": start.toFixed(4),
              "--over": (end - start).toFixed(4),
              "--mx": `${(mx * 100).toFixed(2)}%`,
              "--my": `${(my * ratio * 100).toFixed(2)}%`,
            })}
          >
            {/* Plain img: already the right size and format, and decorative here. */}
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src={`/art/${half ? "half/" : ""}${art}.${part.name}.webp`}
              alt=""
              loading="lazy"
              decoding="async"
              style={{ left: `${x * 100}%`, top: `${y * 100}%`, width: `${w * 100}%`, height: `${h * 100}%` }}
            />
          </div>
        );
      })}
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        src={`/art/${art}.webp`}
        alt=""
        width={data.width}
        height={data.height}
        loading="lazy"
        decoding="async"
        className="build-whole"
      />
    </div>
  );
}
