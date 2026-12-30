import BuildUp, { type BuildStep } from "@/components/motion/BuildUp";
import coldRoom from "@/content/builds/cold_room.json";

/**
 * A cold room that builds itself: what each part does, and what we do to it.
 *
 * The work named here is the list in lib/services.ts (sizing, compressors, refrigerant,
 * thermostats, door seals, condenser and evaporator servicing), told part by part.
 */
const STEPS: readonly BuildStep[] = [
  {
    parts: ["floor", "back_wall", "left_wall"],
    title: "An insulated box",
    body: "Thick panels keep the heat out. We size a new room to what you store.",
  },
  {
    parts: ["racking", "evaporator", "ceiling"],
    title: "The unit that does the cooling",
    body: "Fans pull the room’s air over a cold coil. When that coil ices up or its drain blocks, the room warms. We service it.",
  },
  {
    parts: ["condensing_unit", "pipework"],
    title: "The unit that throws the heat away",
    body: "The heat travels through the pipes and leaves here. We repair the compressor, recharge the refrigerant and service the condenser.",
  },
  {
    parts: ["controls"],
    title: "The power and the thermostat",
    body: "A cold room is also an electrical job. We do that side ourselves.",
  },
  {
    parts: ["front_wall", "door"],
    title: "The door",
    body: "A worn seal lets warm air in all day. We replace it, test the room at temperature, and hand it over.",
  },
];

export default function ColdRoomSection() {
  return (
    <BuildUp
      art="cold_room"
      data={coldRoom}
      steps={STEPS}
      field="field-dark"
      headingId="cold-room-title"
      heading={
        <h2 id="cold-room-title" className="max-w-[17ch] font-display text-heading">
          Inside a cold room
        </h2>
      }
      alt="A walk-in cold room cut open to show its insulated panels, shelves, evaporator with fans, pipes, control box, door and the condensing unit outside."
    />
  );
}
