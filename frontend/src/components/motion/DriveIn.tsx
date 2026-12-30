"use client";

import { useMemo, useRef } from "react";

import { vars } from "./BuildPicture";
import { ARRIVES, COMES_FROM, moment } from "./drive";
import { type Arrival, useArrival } from "./useArrival";

/** Written by tools/site-renders/publish.py from the 3D model. All places are fractions of the picture. */
export interface DriveData {
  width: number;
  height: number;
  /** What lies on what, from the ground up. The wheels go between "under" and "over". */
  layers: Array<{ name: string; box: number[] }>;
  /** What one metre along its way is on the picture, in fractions of its width. */
  metre: number[];
  /** How much smaller it looks for every metre it is further away. */
  shrink: number;
  /** One picture with a row for each wheel: the wheel at `turns` angles `step` metres apart, and last a blurred one. */
  wheels: { turns: number; step: number; boxes: number[][] };
}

/** How much of its place must be on the screen before it sets off. */
const IN_VIEW = 0.6;
/** Metres a second at which a wheel begins to blur, and at which nothing but the blur is left. */
const SHARP = 1.2;
const BLURRED = 3.2;

const place = ([x, y, w, h]: number[]) => ({
  left: `${x * 100}%`,
  top: `${y * 100}%`,
  width: `${w * 100}%`,
  height: `${h * 100}%`,
});

/**
 * A vehicle that drives in, brakes and stands. It is not put together like the machines
 * (BuildInline.tsx): nobody wants to see a car fall into place.
 *
 * It sets off when its place is in view and drives in its own time: a car that stops halfway
 * because somebody stops scrolling looks broken. Once the visitor has scrolled back up past it,
 * it is away again and can come a second time. Without motion or JavaScript it simply stands there.
 */
export default function DriveIn({
  art,
  data,
  alt,
  half,
}: {
  /** Picture name in public/art. */
  art: string;
  data: DriveData;
  /** Leave empty where the words beside it say the same. */
  alt?: string;
  /** Load the half-size layers, for a picture shown less than about 480 pixels wide. */
  half?: boolean;
}) {
  const box = useRef<HTMLDivElement>(null);
  const { metre, shrink, wheels } = data;
  const ratio = data.width / data.height;

  const drives = useMemo<Arrival>(
    () => ({
      ms: ARRIVES,
      goal: ({ seen, shown }) => (seen >= IN_VIEW || (seen > 0 && shown > 0) ? 1 : 0),
      draw: (scene, p) => {
        const { left, speed, nod } = moment(p);
        const size = 1 / (1 + left * shrink);
        const back = (fraction: number) => `${(-left * size * fraction * 100).toFixed(3)}%`;
        const share = (part: number) => Math.min(1, Math.max(0, part)).toFixed(3);
        for (const [name, value] of [
          ["--x", back(metre[0])],
          ["--y", back(metre[1] * ratio)],
          ["--size", size.toFixed(4)],
          ["--nod", `${nod.toFixed(3)}deg`],
          ["--turn", String(Math.floor(left / wheels.step) % wheels.turns)],
          ["--blur", share((speed - SHARP) / (BLURRED - SHARP))],
          ["--shade", share((COMES_FROM - 0.5 - left) / 1.5)],
        ])
          scene.style.setProperty(name, value);
      },
    }),
    [metre, shrink, wheels, ratio],
  );
  useArrival(box, drives);

  const folder = `/art/${half ? "half/" : ""}${art}`;
  const layer = (name: string) => {
    const found = data.layers.find((one) => one.name === name);
    if (!found) throw new Error(`content/builds/${art}.json has no layer "${name}"`);
    return (
      // eslint-disable-next-line @next/next/no-img-element
      <img src={`${folder}.${name}.webp`} alt="" loading="lazy" decoding="async" style={place(found.box)} />
    );
  };
  const spoken = alt ? { role: "img", "aria-label": alt } : { "aria-hidden": true };

  return (
    <div ref={box} className="build-inline drive-in">
      <div className="build-picture" {...spoken} style={vars({ "--ratio": ratio })}>
        <div className="drive-layers">
          {layer("ground")}
          <div className="drive-way">
            <div className="drive-car">
              {layer("shadow")}
              <div className="drive-body">{layer("under")}</div>
              {wheels.boxes.map((at, row) => (
                <div
                  key={at.join()}
                  className="drive-wheel"
                  style={vars({ ...place(at), "--all": wheels.turns + 1, "--row": row, "--last": wheels.turns })}
                >
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img src={`${folder}.wheels.webp`} alt="" loading="lazy" decoding="async" />
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img src={`${folder}.wheels.webp`} alt="" loading="lazy" decoding="async" className="drive-blur" />
                </div>
              ))}
              <div className="drive-body">{layer("over")}</div>
            </div>
          </div>
        </div>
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
    </div>
  );
}
