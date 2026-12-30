/**
 * Every photograph on the public site — one registry.
 *
 * TO USE THE COMPANY'S OWN PHOTOS: name each file after the entry it replaces
 * ("cold-stock.jpg"), put them in one folder, and run
 *     py -3.14 tools/site-photos/publish.py FOLDER
 * Then write the alt text by looking at the photo and set `representative: false`.
 * Nothing else in the site needs to change. The tool also takes out the place and
 * time a phone writes into a photo: at a job, that place is a customer's address.
 * Real photos of real jobs are what convince customers; these stock images are
 * a stand-in until those exist.
 *
 * HOW THESE WERE CHOSEN (2026-12-17)
 *
 * The previous gallery hot-linked eight Unsplash IDs whose pictures did not
 * match their captions — "cold rooms" served a solar eclipse, "generators" an
 * industrial pump, two were 404. The IDs had evidently been guessed, not
 * picked. These were not:
 *   - found through Unsplash search with the FREE licence filter (no Unsplash+,
 *     which is paid, and no iStock results, which Unsplash mixes in)
 *   - every one viewed by eye on a contact sheet before being used
 *   - alt text based on Unsplash's description, checked against the picture
 * Two candidates were rejected on sight: a self-storage corridor (not a cold
 * room) and a worker whose shirt read "AUTHORIZED INSTALLER" — another firm's
 * credential, implied on this company's site.
 *
 * Preference was for equipment and hands rather than faces: a stock face
 * implies "this is our technician", which it is not.
 *
 * Unsplash License: free to copy, change and use, for business too, and no
 * attribution is required. The number after each is its Unsplash ID.
 *
 * COPIES, NOT LINKS (2026-12-29). Until then the visitor's browser fetched these
 * from Unsplash, which so learned the internet address of everybody who opened
 * the site. Now the site has its own copies, /privacy says that opening a page
 * contacts no other company, and the build fails if a page does.
 */

export interface Photo {
  /** The widest copy. lib/image-loader.ts picks a narrower one beside it for a smaller screen. */
  src: string;
  alt: string;
  /** True for stock images. The site discloses this wherever photos appear. */
  representative: boolean;
}

const photo = (name: string) => `/photos/${name}-1920.webp`;

export const PHOTOS = {
  distributionBoard: {
    src: photo("distribution-board"), // photo-1544724569-5f546fd6f2b5
    alt: "Distribution board with circuit breakers and coloured wiring",
    representative: true,
  },
  panelTesting: {
    src: photo("panel-testing"), // photo-1758101755915-462eddc23f57
    alt: "Gloved hand testing an electrical panel with a probe",
    representative: true,
  },
  clampMeter: {
    src: photo("clamp-meter"), // photo-1553873002-785d775854c9
    alt: "Clamp meter and an electrician's tools",
    representative: true,
  },
  controlPanel: {
    src: photo("control-panel"), // photo-1780034766312-73825064806c
    alt: "Open industrial electrical control panel",
    representative: true,
  },
  unitServicing: {
    src: photo("unit-servicing"), // photo-1792799888905-8696bd32a11a
    alt: "Technician servicing an outdoor unit with a pressure gauge",
    representative: true,
  },
  coldStock: {
    src: photo("cold-stock"), // photo-1741739813128-cb658a9a0f9a
    alt: "Frozen stock stacked in metal crates in cold storage",
    representative: true,
  },
  acUnits: {
    src: photo("ac-units"), // photo-1776860150250-757406c52438
    alt: "Air conditioning units mounted on a white wall",
    representative: true,
  },
  acFacade: {
    src: photo("ac-facade"), // photo-1545649311-24d0ac00ae82
    alt: "Air conditioning units on the outside of a building",
    representative: true,
  },
  generatorInverters: {
    src: photo("generator-inverters"), // photo-1780445392484-38a4852a1fd8
    alt: "Generator next to wall-mounted power inverters",
    representative: true,
  },
  industrialGenerator: {
    src: photo("industrial-generator"), // photo-1759692071712-adc78a8516c8
    alt: "Industrial generator with an open electrical panel",
    representative: true,
  },
  wireWork: {
    src: photo("wire-work"), // photo-1682345262055-8f95f3c513ea
    alt: "Gloved hands holding electrical wire",
    representative: true,
  },
} satisfies Record<string, Photo>;

/**
 * Main photo per service group, keyed by the ids in lib/services.ts.
 *
 * A Map, not an object: looking an object up by a variable key
 * (`photos[group.id]`) trips eslint-plugin-security's detect-object-injection,
 * and CI fails on any warning. Map#get does not.
 */
export const SERVICE_PHOTOS = new Map<string, Photo>([
  ["refrigeration", PHOTOS.unitServicing],
  ["electrical", PHOTOS.controlPanel],
  ["hvac", PHOTOS.acUnits],
  ["backup-power", PHOTOS.generatorInverters],
  ["emergency", PHOTOS.wireWork],
]);

/** True while any photo on the site is still a stock stand-in. */
export const HAS_REPRESENTATIVE_PHOTOS = Object.values(PHOTOS).some((p) => p.representative);
