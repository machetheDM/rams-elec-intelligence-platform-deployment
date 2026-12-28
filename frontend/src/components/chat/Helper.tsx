"use client";

import { useEffect, useRef } from "react";

import helper from "@/content/helper.json";

import { watch, type Aim } from "./gaze";

/**
 * The house from the company's logo, with two round windows for eyes.
 *
 * The picture (tools/site-renders/objects/helper.py) has empty windows. The pupils are
 * drawn here, at the places helper.json gives, so they can follow the pointer: gaze.ts
 * says where to look, chat.css moves them. Decoration only, so hidden from screen readers.
 *
 * @param lit undefined where the windows never light up, so that picture is not downloaded.
 */
export default function Helper({ lit, aim }: { lit?: boolean; aim?: { current: Aim | null } }) {
  const root = useRef<HTMLSpanElement>(null);

  useEffect(() => (root.current ? watch(root.current, aim) : undefined), [aim]);

  const size = { width: helper.width, height: helper.height };
  return (
    <span
      ref={root}
      aria-hidden="true"
      className="helper"
      data-lit={lit || undefined}
      style={{ aspectRatio: `${helper.width} / ${helper.height}` }}
    >
      <span className="helper-head">
        {/* Plain img: already the right size and format for a static export. */}
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src="/art/helper.webp" alt="" {...size} />
        {lit !== undefined && (
          // eslint-disable-next-line @next/next/no-img-element
          <img src="/art/helper_lit.webp" alt="" {...size} className="helper-lit" />
        )}
        {helper.eyes.map((eye) => (
          <span
            key={eye.x}
            className="helper-eye"
            style={{ left: `${eye.x}%`, top: `${eye.y}%`, width: `${eye.r * 2}%` }}
          >
            <span className="helper-pupil">
              <span className="helper-glint" />
            </span>
            <span className="helper-lid" />
          </span>
        ))}
      </span>
    </span>
  );
}
