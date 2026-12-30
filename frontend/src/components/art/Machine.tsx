import BuildInline from "@/components/motion/BuildInline";
import DriveIn from "@/components/motion/DriveIn";
import { BUILDS, VEHICLES } from "@/lib/equipment";

/**
 * One of our models, which moves as it comes into view: a machine puts itself together
 * (BuildInline.tsx), a vehicle drives in (DriveIn.tsx). Use this, not <Art>, wherever one is
 * shown larger than an icon: people notice when one of them stands still.
 */
export default function Machine(props: {
  /** A name in BUILDS or VEHICLES, lib/equipment.ts. */
  art: string;
  /** Leave out where the words beside it say the same. */
  alt?: string;
  /** For one shown less than about 480 pixels wide. */
  half?: boolean;
}) {
  const vehicle = VEHICLES.get(props.art);
  if (vehicle) return <DriveIn {...props} data={vehicle} />;
  const build = BUILDS.get(props.art);
  // Said while the site is built. A machine that is quietly missing is how /services lost five of them.
  if (!build) throw new Error(`lib/equipment.ts does not say how "${props.art}" is put together`);
  return <BuildInline {...props} {...build} />;
}
