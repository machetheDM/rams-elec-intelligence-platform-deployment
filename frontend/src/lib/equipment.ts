import type { BuildData } from "@/components/motion/BuildPicture";
import type { DriveData } from "@/components/motion/DriveIn";
import aircon from "@/content/builds/aircon.json";
import bakkie from "@/content/builds/bakkie.json";
import board from "@/content/builds/board.json";
import chestFreezer from "@/content/builds/chest_freezer.json";
import chiller from "@/content/builds/chiller.json";
import controlPanel from "@/content/builds/control_panel.json";
import displayFridge from "@/content/builds/display_fridge.json";
import generator from "@/content/builds/generator.json";
import iceMachine from "@/content/builds/ice_machine.json";
import oven from "@/content/builds/oven.json";

/**
 * Our own 3D models of the kinds of equipment the company works on (tools/site-renders).
 * Never a customer's site or a make.
 */

/** How a picture is put together: its parts, and which arrive together, in order. */
export interface Build {
  data: BuildData;
  steps: ReadonlyArray<{ parts: readonly string[] }>;
}

const inSteps = (data: BuildData, ...steps: string[][]): Build => ({
  data,
  steps: steps.map((parts) => ({ parts })),
});

/**
 * Keyed by the name of the picture. A Map, not an object: see lib/photos.ts. A part that is
 * in no step ("ground") is there from the start. tests/machines.test.ts checks the names.
 */
export const BUILDS = new Map<string, Build>([
  [
    "chiller",
    inSteps(
      chiller,
      ["base_frame", "evaporator", "electrical_panel"],
      ["compressors", "pipework", "water_pipes"],
      ["frame", "coil_back", "coil_front"],
      ["fan_deck", "fans"],
    ),
  ],
  [
    "board",
    inSteps(
      board,
      ["wall", "back_box", "rails"],
      ["main_switch", "breakers_upper", "breakers_lower"],
      ["supply_cable", "wiring"],
      ["surround", "cover_plate", "door"],
    ),
  ],
  [
    "aircon",
    inSteps(
      aircon,
      ["wall", "indoor_body", "indoor_front"],
      ["trunking", "coil", "base"],
      ["fan", "casing"],
      ["top", "valves"],
    ),
  ],
  [
    "generator",
    inSteps(
      generator,
      ["slab", "base", "canopy_back"],
      ["alternator", "engine", "radiator"],
      ["canopy_end", "canopy_front", "controls"],
      ["cable", "roof"],
    ),
  ],
  [
    "oven",
    inSteps(oven, ["stand", "chassis"], ["fan", "cavity"], ["insulation", "controls"], ["casing", "door"]),
  ],
  [
    "ice_machine",
    inSteps(
      iceMachine,
      ["bin", "bin_front"],
      ["condensing_unit", "evaporator"],
      ["casing", "front_panel"],
      ["ice", "bin_door"],
    ),
  ],
  [
    "chest_freezer",
    inSteps(
      chestFreezer,
      ["tank_back", "condensing_unit"],
      ["body_front", "grille"],
      ["rim", "stock"],
      ["lid_lower", "lid_upper"],
    ),
  ],
  [
    "display_fridge",
    inSteps(
      displayFridge,
      ["cabinet", "condensing_unit", "evaporator"],
      ["shelves_lower", "shelves_upper", "lights"],
      ["shell", "grille"],
      ["doors", "header"],
    ),
  ],
  [
    "control_panel",
    inSteps(
      controlPanel,
      ["enclosure", "mounting_plate"],
      ["drives", "contactors", "breakers", "terminals"],
      ["supply", "wiring"],
      ["shell", "control_door", "power_door"],
    ),
  ],
]);

/** A vehicle is never put together in front of people, that was asked for. It drives in. */
export const VEHICLES = new Map<string, DriveData>([["bakkie", bakkie]]);

export interface ServicePicture {
  /** A name in BUILDS or VEHICLES. */
  art: string;
  alt: string;
  /** Higher than it is wide, so it is given less width. */
  tall?: true;
}

/** The picture for each service, keyed by the ids in lib/services.ts. */
export const SERVICE_PICTURES = new Map<string, ServicePicture>([
  [
    "refrigeration",
    {
      art: "chiller",
      alt: "An industrial chiller with three fans on top, finned coils, compressors and copper pipes.",
    },
  ],
  [
    "electrical",
    { art: "board", alt: "A distribution board on a plastered wall with its door open, fed by a yellow cable." },
  ],
  [
    "hvac",
    {
      art: "aircon",
      tall: true,
      alt: "A split air conditioner on a wall: the indoor unit above, the outdoor unit below, and the pipes between them.",
    },
  ],
  [
    "backup-power",
    {
      art: "generator",
      alt: "A yellow standby generator on a concrete slab, with its control panel and radiator fan.",
    },
  ],
  [
    "kitchen-equipment",
    {
      art: "oven",
      tall: true,
      alt: "A stainless-steel commercial oven on a stand, with bread rolls on its racks.",
    },
  ],
  ["emergency", { art: "bakkie", alt: "A white bakkie carrying a ladder, tools and a gas cylinder." }],
]);
