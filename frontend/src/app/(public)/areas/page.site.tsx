import TownFinder from "@/components/areas/TownFinder";
import Art from "@/components/art/Art";
import CallBand from "@/components/layout/CallBand";
import PageHead from "@/components/layout/PageHead";
import { AREAS_SERVED } from "@/lib/areas";
import { BASE } from "@/lib/company";
import { shareAs } from "@/lib/share";

/** Where the company works: ask about your town, or read the list. Both from lib/areas.ts. */
export const metadata = {
  title: "Where we work",
  description:
    "Rams @Elec works in every town and city in Limpopo, and in Pretoria. Type your town to check, or read the list by district.",
  alternates: { canonical: "/areas" },
  ...shareAs("home", "Where Rams @Elec works: all of Limpopo, and Pretoria"),
};

const PLACES = [
  ...AREAS_SERVED.map(({ id, title, towns }) => ({ id, title, towns })),
  { id: "pretoria", title: "Pretoria, in Gauteng", towns: ["Pretoria"] },
];

export default function AreasPage() {
  return (
    <>
      <PageHead title="Where we work" trail={[{ name: "Where we work", href: "/areas" }]}>
        <TownFinder compact />
      </PageHead>

      <section className="field-light" aria-labelledby="towns-title">
        <div className="wrap sect">
          <div className="opening">
            <h2 id="towns-title" className="max-w-[17ch] font-display text-heading">
              Every town in Limpopo, and Pretoria
            </h2>
            <p className="max-w-[35rem] text-body text-soft">
              Our base is {BASE}. These are the main towns in each district, not a limit: if yours is in
              Limpopo and not named here, we still come.
            </p>
          </div>
          <Art
            name="route"
            alt="A model map of Limpopo in five pieces around Polokwane, with roads and town signs, and Pretoria to the south."
            className="mx-auto mt-10 h-auto w-full max-w-[940px]"
          />
          <p className="mt-2 text-center text-small text-soft">The map is not to scale.</p>
          <ul className="mt-12 grid gap-x-10 gap-y-10 sm:grid-cols-2 lg:grid-cols-3">
            {PLACES.map((place) => (
              <li key={place.id} className="border-t-2 border-line pt-5">
                <h3 className="font-display text-title">{place.title}</h3>
                <ul className="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-body text-soft">
                  {place.towns.map((town) => (
                    <li key={town}>{town}</li>
                  ))}
                </ul>
                {place.id === "pretoria" && (
                  <p className="mt-2 text-body text-soft">In Gauteng, we work in Pretoria only.</p>
                )}
              </li>
            ))}
          </ul>
        </div>
      </section>

      <CallBand title="Near one of these?" words="Phone us, or tell us what needs fixing and where you are." />
    </>
  );
}
