"use client";

import { useRef } from "react";

import BuildPicture, { type BuildData } from "./BuildPicture";
import { type Arrival, useArrival } from "./useArrival";

/** It follows the scroll, but never builds faster than this. */
const BUILDS: Arrival = { ms: 1700, goal: ({ reached }) => reached };

/**
 * A machine in the flow of the page that puts itself together as it comes into view, and
 * comes apart again on the way back up. It takes no extra height, unlike BuildUp. When and how
 * fast: useArrival.ts.
 */
export default function BuildInline(props: {
  art: string;
  data: BuildData;
  steps: ReadonlyArray<{ parts: readonly string[] }>;
  /** Leave empty where the words beside it say the same. */
  alt?: string;
  /** Load the half-size parts, for a machine shown less than about 480 pixels wide. */
  half?: boolean;
}) {
  const box = useRef<HTMLDivElement>(null);
  useArrival(box, BUILDS);

  return (
    <div ref={box} className="build-inline">
      <BuildPicture {...props} rest={0.12} />
    </div>
  );
}
