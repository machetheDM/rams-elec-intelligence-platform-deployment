import { Box, Cable, Face, Fan, OnRight, type P3, Shadow, at, path, points } from "./iso";
import { AirUnit, Bakkie, Board, Generator } from "./things";

/**
 * The house in the company's logo, with its front wall taken off.
 *
 * The roofline is the logo's own (public/brand/re-logo.svg): a small roof on the
 * left, a larger one with a chimney on the right, traced from its path and scaled
 * to 10 units wide. Where the logo has an R there is a cold room; where it has an
 * E there is the shop, with the board on the wall. One gold cable joins
 * everything the company looks after. No other firm can use this picture,
 * because no other firm has this roof.
 *
 * The roof is the logo's red because it IS the logo's roof. That is the one place
 * the mark's red appears outside the logo and the danger states.
 *
 * On load the front wall, carrying the real logo, lifts away once and the cable
 * runs through the rooms (globals.css, .house-front and .cable-run; under two
 * seconds). The finished picture is the resting state, so with reduced motion, or
 * with no animation support at all, the house is simply open.
 *
 * Decorative: the paragraph beside it says the same thing, so the SVG carries a
 * short title rather than a long description.
 */

const D = 2.4; // depth of the house
const W = 10;
const EDGE = D + 0.3; // the roof overhangs the front by this much

/** Outer roofline, left to right, in (x, z). */
const ROOF: Array<[number, number]> = [
  [-0.55, 3.0],
  [2.4, 5.75],
  [4.15, 4.2],
  [6.5, 7.2],
  [10.6, 3.1],
];
const THICK = 0.42;

/** The logo file's own size. */
const LOGO_W = 102.4;
const LOGO_H = 66.05;
/** The sign on the front wall is 4.3 units wide. */
const SIGN = 4.3 / LOGO_W;

const roofBand = (from: number, to: number): P3[] => {
  const run = ROOF.slice(from, to + 1);
  return [
    ...run.map(([x, z]): P3 => [x, EDGE, z]),
    ...[...run].reverse().map(([x, z]): P3 => [x, EDGE, z - THICK]),
  ];
};

function Slope({ from, fill }: { from: number; fill: string }) {
  const [a, b] = ROOF.slice(from, from + 2);
  return <Face fill={fill} pts={[[a[0], EDGE, a[1]], [b[0], EDGE, b[1]], [b[0], -0.25, b[1]], [a[0], -0.25, a[1]]]} />;
}

export default function OpenHouse({ className }: { className?: string }) {
  const lamp = at(6.35, 1.7, 3.35);
  const [signX, signY] = at(4.55, D, 3.55);
  return (
    <svg viewBox="-190 -196 672 552" className={className} role="img" aria-labelledby="open-house-title">
      <title id="open-house-title">
        The house from the Rams @Elec logo with its front wall off: a cold room, a distribution board, an air
        conditioner and a generator, joined by one gold cable.
      </title>
      <defs>
        <linearGradient id="oh-roof" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="var(--art-red-top)" />
          <stop offset="1" stopColor="var(--art-red-right)" />
        </linearGradient>
        <linearGradient id="oh-side" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="var(--art-pale-left)" />
          <stop offset="1" stopColor="var(--art-pale-right)" />
        </linearGradient>
        <linearGradient id="oh-shop" x1="0" y1="0" x2="0.6" y2="1">
          <stop offset="0" stopColor="var(--art-room-lit)" />
          <stop offset="1" stopColor="var(--art-room)" />
        </linearGradient>
        <linearGradient id="oh-cold" x1="0" y1="0" x2="0.4" y2="1">
          <stop offset="0" stopColor="var(--art-ice-top)" />
          <stop offset="1" stopColor="var(--art-ice-right)" />
        </linearGradient>
        <radialGradient id="oh-lamp">
          <stop offset="0" stopColor="var(--art-gold-top)" stopOpacity="0.75" />
          <stop offset="1" stopColor="var(--art-gold-top)" stopOpacity="0" />
        </radialGradient>
        {/* the inside of the house, as seen through the missing front wall */}
        <clipPath id="oh-front">
          <polygon points={points([[0, D, 0], [W, D, 0], ...[...ROOF].reverse().map(([x, z]): P3 => [x, D, z])])} />
        </clipPath>
      </defs>

      {/* ground */}
      <Shadow x={0} y={0} w={W} d={D} reach={1.5} />
      <Box x={-0.35} y={-0.2} z={-0.22} w={W + 0.7} d={D + 0.75} h={0.22} m="steel" />

      <g clipPath="url(#oh-front)">
        {/* cold room */}
        <Face fill="url(#oh-cold)" pts={[[0, 0, 0], [4, 0, 0], [4, 0, 6], [0, 0, 6]]} />
        <Face fill="var(--art-ice-left)" pts={[[0, 0, 0], [0, D, 0], [0, D, 6], [0, 0, 6]]} />
        <Face fill="var(--art-ice-floor)" pts={[[0, 0, 0], [4, 0, 0], [4, D, 0], [0, D, 0]]} />
        {[0.75, 1.5].map((y) => (
          <path key={y} d={path([[0, y, 0], [0, y, 6]])} stroke="var(--art-ice-right)" strokeWidth={1.3} />
        ))}
        {/* shop */}
        <Face fill="url(#oh-shop)" pts={[[4, 0, 0], [W, 0, 0], [W, 0, 8], [4, 0, 8]]} />
        <Face fill="var(--art-floor)" pts={[[4, 0, 0], [W, 0, 0], [W, D, 0], [4, D, 0]]} />
        <Face fill="var(--art-room-lit)" pts={[[4.15, 0, 0], [4.15, D, 0], [4.15, D, 8], [4.15, 0, 8]]} />

        {/* the evaporator that keeps the room cold */}
        <Box x={0.15} y={0.35} z={2.3} w={0.6} d={1.5} h={0.62} m="pale" />
        <Fan face="right" x={0.75} y={0.75} z={2.6} r={0.24} />
        <Fan face="right" x={0.75} y={1.42} z={2.6} r={0.24} />
        {/* shelving and stock */}
        {[0.1, 0.85, 1.6].map((z, i) => (
          <g key={z}>
            <Box x={1.35} y={0.3} z={z} w={2.35} d={0.85} h={0.07} m="steel" />
            {i < 3 && (
              <>
                <Box x={1.5} y={0.42} z={z + 0.07} w={0.55} d={0.6} h={0.42} m={i === 1 ? "steel" : "gold"} />
                <Box x={2.22} y={0.42} z={z + 0.07} w={0.55} d={0.6} h={i === 2 ? 0.28 : 0.48} m={i === 1 ? "gold" : "pale"} />
                <Box x={2.95} y={0.42} z={z + 0.07} w={0.55} d={0.6} h={0.38} m={i === 0 ? "steel" : "gold"} />
              </>
            )}
          </g>
        ))}
        {[[1.38, 1.12], [3.64, 1.12]].map(([x, y]) => (
          <path key={x} d={path([[x, y, 0], [x, y, 2.15]])} stroke="var(--art-steel-right)" strokeWidth={2.6} />
        ))}

        {/* the board on the partition, and the counter */}
        <Board x={4.15} y={0.55} z={1.35} />
        <circle className="lamp-glow" cx={lamp[0]} cy={lamp[1]} r={105} fill="url(#oh-lamp)" />
        <Box x={5.75} y={1.15} z={0} w={2.6} d={0.75} h={0.95} m="dark" />
        <Box x={5.65} y={1.05} z={0.95} w={2.8} d={0.95} h={0.1} m="gold" />
        <Box x={6.1} y={1.3} z={1.05} w={0.5} d={0.35} h={0.42} m="steel" />

        {/* the cable, from the generator to the board and on to each thing */}
        <Cable pts={[[W, 2.05, 0.06], [4.7, 2.05, 0.06], [4.2, 2.05, 0.06], [4.2, 1.3, 0.06], [4.2, 1.3, 1.35]]} />
        <Cable pts={[[4.2, 1.3, 3.3], [4.2, 1.3, 4.4]]} />
        <Cable pts={[[4, 1.1, 3.3], [2.2, 1.1, 3.3], [0.45, 1.1, 3.3], [0.45, 1.1, 2.92]]} />
        <Cable pts={[[6.35, 1.7, 6.8], [6.35, 1.7, 3.75]]} thin />
        <g>
          <Face fill="var(--art-dark-top)" pts={[[6.2, 1.85, 3.75], [6.5, 1.55, 3.75], [6.85, 1.2, 3.35], [5.85, 2.2, 3.35]]} />
          <Face fill="var(--art-gold-top)" pts={[[5.85, 2.2, 3.35], [6.85, 1.2, 3.35], [6.6, 1.45, 3.22], [6.1, 1.95, 3.22]]} />
        </g>
      </g>

      {/* cut edges of the walls */}
      {[0, 4, W - 0.18].map((x) => (
        <Face key={x} fill="var(--art-pale-top)" pts={[[x, D, 0], [x + 0.18, D, 0], [x + 0.18, D, x === 4 ? 4.2 : 3.4], [x, D, x === 4 ? 4.2 : 3.4]]} />
      ))}

      {/* the side of the house */}
      <Face fill="url(#oh-side)" pts={[[W, 0, 0], [W, D, 0], [W, D, 3.6], [W, 0, 3.6]]} />
      <OnRight x={W} y={0.75} z={1.65} d={0.95} h={1.05} fill="var(--art-pale-top)" />
      <OnRight x={W} y={0.83} z={1.73} d={0.79} h={0.89} fill="var(--art-gold-left)" />
      <path d={path([[W, 1.225, 1.73], [W, 1.225, 2.62]])} stroke="var(--art-pale-top)" strokeWidth={2.5} />

      {/* the logo's roof */}
      <Slope from={1} fill="url(#oh-roof)" />
      <Slope from={3} fill="url(#oh-roof)" />
      {[0.32, 0.64].map((k) => {
        const x = 6.5 + 4.1 * k;
        const z = 7.2 - 4.1 * k;
        return <path key={k} d={path([[x, EDGE, z], [x, -0.25, z]])} stroke="var(--art-red-right)" strokeWidth={1.4} opacity={0.7} />;
      })}
      <g>
        <Face fill="var(--art-red-left)" pts={[[8.3, 1.65, 5.4], [9.25, 1.65, 4.45], [9.25, 1.65, 6.4], [8.3, 1.65, 6.4]]} />
        <Face fill="var(--art-red-right)" pts={[[9.25, 0.85, 4.45], [9.25, 1.65, 4.45], [9.25, 1.65, 6.4], [9.25, 0.85, 6.4]]} />
        <Face fill="var(--art-red-top)" pts={[[8.3, 0.85, 6.4], [9.25, 0.85, 6.4], [9.25, 1.65, 6.4], [8.3, 1.65, 6.4]]} />
      </g>
      <Face fill="var(--art-red-left)" pts={roofBand(0, 2)} />
      <Face fill="var(--art-red-left)" pts={roofBand(2, 4)} />
      <path d={path(ROOF.map(([x, z]): P3 => [x, EDGE, z]))} fill="none" stroke="var(--art-red-top)" strokeWidth={3} strokeLinejoin="round" />

      {/* outside: the air conditioner's other half, and the generator */}
      <Shadow x={10.75} y={-0.35} w={1.9} d={0.85} />
      <AirUnit x={10.75} y={-0.35} />
      <Cable pts={[[10.4, 2.05, 0], [10.4, 0.55, 0], [10.95, 0.55, 0], [10.95, 0.5, 0.4]]} />
      <Shadow x={10.9} y={2.1} w={2.5} d={1.2} />
      <Cable pts={[[11, 2.05, 0], [10.35, 2.05, 0], [W, 2.05, 0]]} />
      <Generator x={10.9} y={1.9} />

      {/* the door of the cold room, standing open at the front */}
      <Face fill="var(--art-pale-right)" pts={[[0.05, D, 0.05], [-0.35, D + 1.75, 0.05], [-0.35, D + 1.75, 2.35], [0.05, D, 2.35]]} />
      <Face fill="var(--art-pale-left)" pts={[[-0.58, D + 1.7, 0.05], [-0.35, D + 1.75, 0.05], [-0.35, D + 1.75, 2.35], [-0.58, D + 1.7, 2.35]]} />
      <Face fill="var(--art-pale-top)" pts={[[-0.18, D, 2.35], [0.05, D, 2.35], [-0.35, D + 1.75, 2.35], [-0.58, D + 1.7, 2.35]]} />
      <path d={path([[-0.28, D + 1.42, 1], [-0.28, D + 1.42, 1.45]])} stroke="var(--art-dark-left)" strokeWidth={5} strokeLinecap="round" />

      {/* the front wall with the logo on it: seen for a moment, then lifted away */}
      <g className="house-front" aria-hidden="true">
        <Face fill="url(#oh-side)" pts={[[0, D, 0], [W, D, 0], [W, D, 3.4], [6.5, D, 6.8], [4.15, D, 4], [2.4, D, 5.4], [0, D, 3.2]]} />
        <image
          href="/brand/re-logo.svg"
          width={LOGO_W}
          height={LOGO_H}
          transform={`matrix(${SIGN * 34.64} ${SIGN * 20} 0 ${SIGN * 40} ${signX} ${signY})`}
        />
      </g>

      <Bakkie x={1.5} y={5} />
    </svg>
  );
}
