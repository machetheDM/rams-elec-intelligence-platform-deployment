import BuildUp, { type BuildStep } from "@/components/motion/BuildUp";
import route from "@/content/builds/route.json";
import { AREAS_SERVED, inWords } from "@/lib/areas";
import { PHONE_DISPLAY, PHONE_HREF } from "@/lib/company";

/**
 * Where the company works: Limpopo's five districts and Pretoria, each arriving as one
 * piece of the map. The towns come from lib/areas.ts, which records who said so.
 */
const STEPS: readonly BuildStep[] = [
  ...AREAS_SERVED.map((area) => ({
    parts: [area.id],
    title: area.title,
    body: `${inWords(area.towns)}.`,
  })),
  {
    parts: ["pretoria"],
    title: "Pretoria",
    body: "In Gauteng, we work in Pretoria only.",
  },
];

export default function AreaSection() {
  return (
    <BuildUp
      art="route"
      data={route}
      steps={STEPS}
      field="field-dark field-turn"
      headingId="area-title"
      heading={
        <>
          <h2 id="area-title" className="max-w-[17ch] font-display text-heading">
            Where our teams go
          </h2>
          <p className="mt-3 max-w-[44ch] text-body font-medium">
            Every town and city in Limpopo, and Pretoria in Gauteng.
          </p>
        </>
      }
      alt="A model map of Limpopo in five pieces around Polokwane, with roads and town signs, and Pretoria to the south."
      after={
        <p className="mt-4 max-w-[48ch] text-small text-soft">
          Is your town in Limpopo but not named here? We still come.{" "}
          <a href={PHONE_HREF} className="link">
            Phone {PHONE_DISPLAY}
          </a>
          . The map is not to scale.
        </p>
      }
    />
  );
}
