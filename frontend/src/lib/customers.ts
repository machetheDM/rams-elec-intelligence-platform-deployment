/**
 * Who the company works for, and what each of them asks about.
 *
 * The kinds of customer are the ones the site already names (HeroSection, AboutSection,
 * EquipmentSection): shops, kitchens, warehouses, offices, homes and industrial sites. Each
 * need is an entry in lib/services.ts or lib/work.ts, put in that customer's words, and
 * points to the service that covers it. None of them is a past job.
 */
export interface Customer {
  id: string;
  title: string;
  needs: ReadonlyArray<{ what: string; service: string }>;
}

export const CUSTOMERS: readonly Customer[] = [
  {
    id: "shops",
    title: "A shop",
    needs: [
      { what: "Display fridges, island freezers and cold rooms", service: "refrigeration" },
      { what: "Wiring and the distribution board", service: "electrical" },
      { what: "Trading through load-shedding", service: "backup-power" },
      { what: "A cold room that has stopped, with stock inside", service: "emergency" },
    ],
  },
  {
    id: "kitchens",
    title: "A kitchen",
    needs: [
      { what: "Ovens, ice machines and other kitchen equipment", service: "kitchen-equipment" },
      { what: "Cold rooms and fridges", service: "refrigeration" },
      { what: "Air conditioning", service: "hvac" },
      { what: "Keeping the kitchen on when the power goes", service: "backup-power" },
    ],
  },
  {
    id: "warehouses",
    title: "A warehouse",
    needs: [
      { what: "Cold rooms sized to what you store", service: "refrigeration" },
      { what: "Planned maintenance visits", service: "refrigeration" },
      { what: "New wiring, including three-phase", service: "electrical" },
      { what: "Generators with automatic changeover", service: "backup-power" },
    ],
  },
  {
    id: "offices",
    title: "An office",
    needs: [
      { what: "Split and ducted air conditioning", service: "hvac" },
      { what: "Surge protection for the whole building", service: "backup-power" },
      { what: "Inspections and certificates of compliance", service: "electrical" },
      { what: "A board that keeps tripping", service: "emergency" },
    ],
  },
  {
    id: "homes",
    title: "A home",
    needs: [
      { what: "A new distribution board with earth leakage protection", service: "electrical" },
      { what: "A certificate of compliance when you sell or rent out", service: "electrical" },
      { what: "Air conditioners installed, serviced and repaired", service: "hvac" },
      { what: "A power failure, or a socket that sparks", service: "emergency" },
    ],
  },
  {
    id: "industrial",
    title: "An industrial site",
    needs: [
      { what: "Three-phase wiring and control panels", service: "electrical" },
      { what: "Chillers, compressors and condensers", service: "refrigeration" },
      { what: "Generator servicing and load testing", service: "backup-power" },
      { what: "Fault finding before anything is replaced", service: "electrical" },
    ],
  },
];
