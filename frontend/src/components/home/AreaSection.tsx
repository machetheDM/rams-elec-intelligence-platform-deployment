import BuildUp, { type BuildStep } from "@/components/motion/BuildUp";
import route from "@/content/builds/route.json";

/**
 * Where the company works, as a road that arrives one stretch at a time.
 *
 * The places are the company's own list, the same one AboutSection prints. The
 * picture is a drawing, not a survey, and says so.
 */
const STEPS: readonly BuildStep[] = [
  {
    parts: ["base"],
    title: "We start from Polokwane Mankweng",
    body: "That is our base, in Limpopo.",
  },
  {
    parts: ["north"],
    title: "Mokopane and Bela-Bela",
    body: "The towns on the way south.",
  },
  {
    parts: ["middle"],
    title: "Pretoria East and Centurion",
    body: "Into Gauteng, for shops, offices, homes and industrial sites.",
  },
  {
    parts: ["south"],
    title: "Midrand, Sandton and Soweto",
    body: "Somewhere else in Gauteng or Limpopo? Phone us and ask.",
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
        <h2 id="area-title" className="max-w-[17ch] font-display text-heading">
          Where our teams go
        </h2>
      }
      alt="A model of the road south from Polokwane, with signs for Mankweng, Mokopane, Bela-Bela, Pretoria East, Centurion, Midrand, Sandton and Soweto."
      after={<p className="mt-4 text-fine text-soft">The picture is not to scale.</p>}
    />
  );
}
