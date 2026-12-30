import Machine from "@/components/art/Machine";

/**
 * The commercial and industrial equipment the company works on, standing on one floor
 * like a line-up rather than in a grid of equal cards. The machines put themselves together
 * one after another. On a phone it is a row to swipe, and each waits until it is swiped in.
 *
 * Every kind is covered by lib/services.ts: refrigeration, three-phase industrial wiring
 * and commercial kitchen equipment.
 */
const LINE_UP = [
  { art: "ice_machine", name: "Ice machines", width: "w-[200px] lg:w-[19%]" },
  { art: "chest_freezer", name: "Island freezers", width: "w-[290px] lg:w-[29%]" },
  { art: "display_fridge", name: "Display fridges", width: "w-[190px] lg:w-[17%]" },
  { art: "control_panel", name: "Three-phase control panels", width: "w-[210px] lg:w-[19%]" },
  { art: "oven", name: "Commercial ovens", width: "w-[170px] lg:w-[16%]" },
];

export default function EquipmentSection() {
  return (
    <section className="field-light" aria-labelledby="equipment-title">
      <div className="wrap sect">
        <div className="opening">
          <h2 id="equipment-title" className="max-w-[17ch] font-display text-heading">
            The machines a business stands on
          </h2>
          <p className="max-w-[35rem] text-body text-soft">
            Shops, kitchens and industrial sites phone us when one of these stops. These are models of
            the kinds of equipment we work on, not of a make.
          </p>
        </div>
        <ul
          className="line-up -mx-5 mt-10 flex snap-x items-end gap-6 px-5 pb-4 lg:mx-0 lg:justify-between lg:gap-0 lg:px-0"
          tabIndex={0}
          aria-label="Equipment we work on"
        >
          {LINE_UP.map((item) => (
            <li key={item.art} className={`flex-shrink-0 snap-center lg:flex-shrink ${item.width}`}>
              <Machine art={item.art} half />
              <p className="mt-3 text-center text-body font-semibold">{item.name}</p>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
