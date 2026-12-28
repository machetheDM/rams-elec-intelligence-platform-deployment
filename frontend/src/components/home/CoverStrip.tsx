import TownFinder from "@/components/areas/TownFinder";

/** The band under the opening: the first thing to settle is whether we come to you. */
export default function CoverStrip() {
  return (
    <section aria-label="Do we come to your town?" className="field-dark field-band">
      <div className="wrap py-7">
        <TownFinder />
      </div>
    </section>
  );
}
