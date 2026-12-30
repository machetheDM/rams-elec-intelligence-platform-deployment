import sizes from "@/content/art-sizes.json";

const [width, height] = sizes.house;

/**
 * The house in the company's logo, opened, at dusk.
 *
 * Three pictures of one 3D scene from one camera (tools/site-renders/objects/house.py):
 * the front wall carrying the real logo, the house with its power off, and the house with
 * its power on. On load the wall lifts away once and the lights come on, in under two
 * seconds (globals.css, .house-*). The lit picture is the resting state, so with reduced
 * motion, or with no animation at all, the page simply shows it.
 *
 * The lit picture is the largest thing on the first screen, so it is asked for first. The
 * other two are only decoration for the opening and never delay it.
 */
export default function HousePicture() {
  return (
    <div className="house-open relative" style={{ aspectRatio: `${width} / ${height}` }}>
      {/* Plain img tags: already the right size and format for a static export. */}
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        src="/art/house.webp"
        width={width}
        height={height}
        alt="The house from the Rams @Elec logo at dusk with its front wall off: a cold room and a lit shop inside, a generator, an air conditioner and a white bakkie outside."
        fetchPriority="high"
        className="absolute inset-0 h-full w-full"
      />
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src="/art/house_dark.webp" alt="" className="house-dark absolute inset-0 h-full w-full" />
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src="/art/house_front.webp" alt="" className="house-front absolute inset-0 h-full w-full" />
    </div>
  );
}
