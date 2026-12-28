import type { BuildData } from "@/components/motion/BuildPicture";
import aircon from "@/content/builds/aircon.json";
import board from "@/content/builds/board.json";
import chiller from "@/content/builds/chiller.json";
import generator from "@/content/builds/generator.json";
import oven from "@/content/builds/oven.json";

/**
 * The picture for each service, made from our own 3D models (tools/site-renders).
 *
 * They show the KIND of equipment, never a customer's site or a make. A picture with
 * `build` puts itself together as it scrolls into view; the names in it are the parts of
 * the model, in the order they arrive.
 */
export interface ServicePicture {
  art: string;
  alt: string;
  /** Higher than it is wide, so it is given less width. */
  tall?: true;
  build?: { data: BuildData; steps: ReadonlyArray<{ parts: readonly string[] }> };
}

/** Keyed by the ids in lib/services.ts. A Map, not an object: see lib/photos.ts. */
export const SERVICE_PICTURES = new Map<string, ServicePicture>([
  [
    "refrigeration",
    {
      art: "chiller",
      alt: "An industrial chiller with three fans on top, finned coils, compressors and copper pipes.",
      build: {
        data: chiller,
        steps: [
          { parts: ["base_frame", "evaporator", "electrical_panel"] },
          { parts: ["compressors", "pipework", "water_pipes"] },
          { parts: ["frame", "coil_back", "coil_front"] },
          { parts: ["fan_deck", "fans"] },
        ],
      },
    },
  ],
  [
    "electrical",
    {
      art: "board",
      alt: "A distribution board on a plastered wall with its door open, fed by a yellow cable.",
      build: {
        data: board,
        steps: [
          { parts: ["wall", "back_box", "rails"] },
          { parts: ["main_switch", "breakers_upper", "breakers_lower"] },
          { parts: ["supply_cable", "wiring"] },
          { parts: ["surround", "cover_plate", "door"] },
        ],
      },
    },
  ],
  [
    "hvac",
    {
      art: "aircon",
      tall: true,
      alt: "A split air conditioner on a wall: the indoor unit above, the outdoor unit below, and the pipes between them.",
      build: {
        data: aircon,
        steps: [
          { parts: ["wall", "indoor_body", "indoor_front"] },
          { parts: ["trunking", "coil", "base"] },
          { parts: ["fan", "casing"] },
          { parts: ["top", "valves"] },
        ],
      },
    },
  ],
  [
    "backup-power",
    {
      art: "generator",
      alt: "A yellow standby generator on a concrete slab, with its control panel and radiator fan.",
      build: {
        data: generator,
        steps: [
          { parts: ["slab", "base", "canopy_back"] },
          { parts: ["alternator", "engine", "radiator"] },
          { parts: ["canopy_end", "canopy_front", "controls"] },
          { parts: ["cable", "roof"] },
        ],
      },
    },
  ],
  [
    "kitchen-equipment",
    {
      art: "oven",
      tall: true,
      alt: "A stainless-steel commercial oven on a stand, with bread rolls on its racks.",
      build: {
        data: oven,
        steps: [
          { parts: ["stand", "chassis"] },
          { parts: ["fan", "cavity"] },
          { parts: ["insulation", "controls"] },
          { parts: ["casing", "door"] },
        ],
      },
    },
  ],
  ["emergency", { art: "bakkie", alt: "A white bakkie carrying a ladder, tools and a gas cylinder." }],
]);
