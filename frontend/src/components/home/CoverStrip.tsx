/** The thin band under the opening: what the company covers, in four phrases. */
const COVERS = [
  "Cold rooms and refrigeration",
  "Wiring, boards and compliance",
  "Air conditioning",
  "Backup power",
];

export default function CoverStrip() {
  return (
    <div className="field-dark field-band">
      <ul
        aria-label="What we cover"
        className="wrap grid gap-x-10 gap-y-2 py-6 text-body font-semibold sm:grid-cols-2 lg:flex lg:justify-between"
      >
        {COVERS.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
    </div>
  );
}
