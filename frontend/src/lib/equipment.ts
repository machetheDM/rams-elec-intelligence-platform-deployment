import type { BuildData } from "@/components/motion/BuildPicture";

/**
 * Pictures of the equipment, rendered from our own 3D models (tools/site-renders).
 *
 * They are drawings of the KIND of equipment, never of a customer's site or a make, and
 * the pages say so. Every kind here is covered by a service in lib/services.ts.
 */
export interface Equipment {
  /** File in public/art, without the ending. */
  art: string;
  width: number;
  height: number;
  title: string;
  body: string;
  alt: string;
}

/** For a service section: a picture that puts itself together. Keyed by service id. */
export interface ServiceBuild {
  art: string;
  data: BuildData;
  steps: ReadonlyArray<{ parts: readonly string[] }>;
  alt: string;
}
