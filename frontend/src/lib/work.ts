import { PHOTOS, type Photo } from "@/lib/photos";

/**
 * Kinds of work the company does, each with a photograph. Used by the
 * home-page carousel and the /gallery page.
 *
 * KINDS of work only: no town, client, size, figure or outcome. A specific
 * past job needs a record that it happened before it can be listed (see
 * CLAUDE.md, "No prices, no invented jobs"). Photos are representative stock
 * until lib/photos.ts points at the company's own.
 */
export interface WorkItem {
  title: string;
  kind: string;
  description: string;
  photo: Photo;
}

export const WORK: WorkItem[] = [
  {
    title: "Refrigeration servicing",
    kind: "Refrigeration",
    description: "Units checked, gassed and repaired so they hold temperature.",
    photo: PHOTOS.unitServicing,
  },
  {
    title: "Cold storage",
    kind: "Refrigeration",
    description: "Cold rooms and freezers for stock that spoils when the temperature drifts.",
    photo: PHOTOS.coldStock,
  },
  {
    title: "Distribution boards",
    kind: "Electrical",
    description: "Old fuse boxes replaced with modern boards, breakers and earth leakage protection.",
    photo: PHOTOS.distributionBoard,
  },
  {
    title: "Inspection and testing",
    kind: "Electrical",
    description: "Installations tested to SANS 10142, with a certificate of compliance where it applies.",
    photo: PHOTOS.panelTesting,
  },
  {
    title: "Industrial panels",
    kind: "Electrical",
    description: "Control panels and wiring for commercial and industrial sites.",
    photo: PHOTOS.controlPanel,
  },
  {
    title: "Fault finding",
    kind: "Electrical",
    description: "Measuring and tracing faults before anything is replaced.",
    photo: PHOTOS.clampMeter,
  },
  {
    title: "Air conditioning",
    kind: "Air conditioning",
    description: "Split, multi-split and ducted units installed, serviced and repaired.",
    photo: PHOTOS.acUnits,
  },
  {
    title: "Multi-unit installations",
    kind: "Air conditioning",
    description: "Several units across one building, positioned and run neatly.",
    photo: PHOTOS.acFacade,
  },
  {
    title: "Generators and inverters",
    kind: "Backup power",
    description: "Backup power installed with changeover, so the lights stay on in load-shedding.",
    photo: PHOTOS.generatorInverters,
  },
  {
    title: "Industrial generators",
    kind: "Backup power",
    description: "Larger sets installed, serviced and load-tested.",
    photo: PHOTOS.industrialGenerator,
  },
  {
    title: "Emergency repairs",
    kind: "Emergency",
    description: "Power failures and dangerous faults made safe and repaired — phone us.",
    photo: PHOTOS.wireWork,
  },
];
