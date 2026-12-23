/**
 * The things Rams @Elec works on, drawn once and used at any size.
 * Each stands on the ground at (x, y). See iso.tsx for the angle and the light.
 */
import { Box, Disc, Face, Fan, OnLeft, OnRight, type P3, Shadow, path } from "./iso";

type Spot = { x?: number; y?: number; z?: number };

/** A cold room with its door standing open and stock on the shelves inside. */
export function ColdRoom({ x = 0, y = 0, z = 0 }: Spot) {
  const w = 3.3;
  const d = 2.7;
  const h = 2.75;
  const Y = y + d;
  // The doorway on the left-hand face.
  const dx = x + 0.55;
  const dw = 1.55;
  const dh = 2.15;
  return (
    <g>
      <Box x={x} y={y} z={z} w={w} d={d} h={h} m="pale" />
      {/* panel joints */}
      {[1.35, 2].map((k) => (
        <path key={k} d={path([[x + w, y + k, z], [x + w, y + k, z + h]])} stroke="var(--art-steel-top)" strokeWidth={1.2} opacity={0.7} />
      ))}
      {/* the opening, and the cold inside */}
      <OnLeft y={Y} x={dx - 0.08} z={z} w={dw + 0.16} h={dh + 0.08} fill="var(--art-steel-left)" />
      <OnLeft y={Y} x={dx} z={z + 0.05} w={dw} h={dh - 0.05} fill="var(--art-ice-right)" />
      <Face fill="var(--art-ice-left)" pts={[[dx + 0.42, Y, z + 0.4], [dx + dw, Y, z + 0.4], [dx + dw, Y, z + dh], [dx + 0.42, Y, z + dh]]} />
      <Face fill="var(--art-ice-top)" pts={[[dx, Y, z + 0.05], [dx + dw, Y, z + 0.05], [dx + dw, Y, z + 0.4], [dx + 0.42, Y, z + 0.4]]} />
      {/* shelves with crates */}
      {[0.55, 1.15, 1.72].map((s, i) => (
        <g key={s}>
          <OnLeft y={Y} x={dx + 0.46} z={z + s} w={dw - 0.5} h={0.055} fill="var(--art-steel-right)" />
          <OnLeft y={Y} x={dx + 0.54} z={z + s + 0.06} w={0.36} h={0.29} fill={i === 1 ? "var(--art-steel-left)" : "var(--art-gold-left)"} />
          <OnLeft y={Y} x={dx + 0.98} z={z + s + 0.06} w={0.4} h={i === 2 ? 0.2 : 0.33} fill={i === 1 ? "var(--art-gold-top)" : "var(--art-steel-top)"} />
        </g>
      ))}
      {/* the thick insulated door, swung out towards us on its left hinge */}
      <Face fill="var(--art-pale-right)" pts={[[dx, Y, z + 0.05], [dx - 0.16, Y + 1.42, z + 0.05], [dx - 0.16, Y + 1.42, z + dh], [dx, Y, z + dh]]} />
      <Face fill="var(--art-pale-left)" pts={[[dx - 0.34, Y + 1.4, z + 0.05], [dx - 0.16, Y + 1.42, z + 0.05], [dx - 0.16, Y + 1.42, z + dh], [dx - 0.34, Y + 1.4, z + dh]]} />
      <Face fill="var(--art-pale-top)" pts={[[dx - 0.18, Y, z + dh], [dx, Y, z + dh], [dx - 0.16, Y + 1.42, z + dh], [dx - 0.34, Y + 1.4, z + dh]]} />
      <path d={path([[dx - 0.13, Y + 1.16, z + 0.95], [dx - 0.13, Y + 1.16, z + 1.35]])} stroke="var(--art-dark-left)" strokeWidth={4.5} strokeLinecap="round" />
      {/* the condensing unit on the roof */}
      <Box x={x + 1.75} y={y + 0.45} z={z + h} w={1.15} d={1.25} h={0.72} m="steel" />
      <Fan face="right" x={x + 2.9} y={y + 1.08} z={z + h + 0.36} r={0.3} />
      {[0.2, 0.36, 0.52].map((k) => (
        <OnLeft key={k} y={y + 1.7} x={x + 1.9} z={z + h + k} w={0.85} h={0.05} fill="var(--art-steel-right)" />
      ))}
    </g>
  );
}

/** A distribution board on a wall that faces right (constant x). `open` shows the breakers. */
export function Board({ x = 0, y = 0, z = 0 }: Spot) {
  const w = 0.28;
  const d = 1.55;
  const h = 1.95;
  const X = x + w;
  return (
    <g>
      <Box x={x} y={y} z={z} w={w} d={d} h={h} m="steel" />
      <OnRight x={X} y={y + 0.12} z={z + 0.12} d={d - 0.24} h={h - 0.24} fill="var(--art-dark-right)" />
      {[0, 1].map((row) => (
        <g key={row}>
          <OnRight x={X} y={y + 0.2} z={z + 0.36 + row * 0.75} d={d - 0.4} h={0.5} fill="var(--art-pale-right)" />
          {[0, 1, 2, 3, 4].map((i) => (
            <g key={i}>
              <OnRight x={X} y={y + 0.24 + i * 0.225} z={z + 0.42 + row * 0.75} d={0.17} h={0.38} fill="var(--art-pale-top)" />
              <OnRight
                x={X}
                y={y + 0.275 + i * 0.225}
                z={z + 0.6 + row * 0.75}
                d={0.1}
                h={0.14}
                fill={row === 1 && i === 4 ? "var(--art-red-top)" : "var(--art-gold-right)"}
              />
            </g>
          ))}
        </g>
      ))}
      {/* the door, swung back flat against the wall */}
      <Face fill="var(--art-steel-top)" pts={[[X, y, z], [X + 1.05, y - 0.35, z], [X + 1.05, y - 0.35, z + h], [X, y, z + h]]} />
      <Face fill="var(--art-steel-left)" pts={[[X + 1.05, y - 0.35, z], [X + 1.12, y - 0.33, z], [X + 1.12, y - 0.33, z + h], [X + 1.05, y - 0.35, z + h]]} />
    </g>
  );
}

/** The outside unit of an air conditioner. */
export function AirUnit({ x = 0, y = 0, z = 0 }: Spot) {
  return (
    <g>
      <Box x={x + 0.15} y={y + 0.1} z={z} w={0.18} d={0.7} h={0.16} m="dark" />
      <Box x={x + 1.55} y={y + 0.1} z={z} w={0.18} d={0.7} h={0.16} m="dark" />
      <Box x={x} y={y} z={z + 0.16} w={1.9} d={0.85} h={1.45} m="pale" />
      <Fan face="left" x={x + 0.72} y={y + 0.85} z={z + 0.88} r={0.56} />
      {[0.42, 0.62, 0.82, 1.02, 1.22].map((k) => (
        <OnLeft key={k} y={y + 0.85} x={x + 1.42} z={z + k} w={0.36} h={0.07} fill="var(--art-steel-left)" />
      ))}
    </g>
  );
}

/** The inside unit of an air conditioner, on a wall that faces left (constant y). */
export function WallUnit({ x = 0, y = 0, z = 0 }: Spot) {
  return (
    <g>
      <Box x={x} y={y} z={z} w={1.7} d={0.42} h={0.58} m="pale" />
      <OnLeft y={y + 0.42} x={x + 0.12} z={z + 0.07} w={1.46} h={0.1} fill="var(--art-dark-left)" />
      <OnLeft y={y + 0.42} x={x + 1.4} z={z + 0.36} w={0.14} h={0.06} fill="var(--art-gold-right)" />
    </g>
  );
}

/** A standby generator on its slab. */
export function Generator({ x = 0, y = 0, z = 0 }: Spot) {
  const w = 2.5;
  const d = 1.2;
  return (
    <g>
      <Box x={x - 0.18} y={y - 0.18} z={z} w={w + 0.36} d={d + 0.36} h={0.14} m="steel" />
      <Box x={x} y={y} z={z + 0.14} w={w} d={d} h={0.24} m="dark" />
      <Box x={x} y={y} z={z + 0.38} w={w} d={d} h={1.12} m="gold" />
      {[0, 1, 2, 3, 4].map((i) => (
        <OnLeft key={i} y={y + d} x={x + 0.22} z={z + 0.62 + i * 0.15} w={0.95} h={0.075} fill="var(--art-dark-left)" />
      ))}
      <OnLeft y={y + d} x={x + 1.5} z={z + 0.6} w={0.72} h={0.62} fill="var(--art-dark-left)" />
      <OnLeft y={y + d} x={x + 1.6} z={z + 0.92} w={0.34} h={0.2} fill="var(--art-ice-top)" />
      <Disc face="left" x={x + 2.08} y={y + d} z={z + 0.8} r={0.07} fill="var(--art-red-top)" />
      <Fan face="right" x={x + w} y={y + 0.6} z={z + 0.94} r={0.42} />
      <Box x={x + 0.4} y={y + 0.4} z={z + 1.5} w={0.22} d={0.22} h={0.42} m="dark" />
    </g>
  );
}

/** A hanging lamp. It lights when the cable reaches it. */
export function Lamp({ x = 0, y = 0, z = 0, drop = 0.7 }: Spot & { drop?: number }) {
  return (
    <g>
      <path d={path([[x, y, z], [x, y, z - drop]])} stroke="var(--art-steel-right)" strokeWidth={2} />
      <Face fill="var(--art-dark-top)" pts={[[x - 0.1, y + 0.1, z - drop], [x + 0.1, y - 0.1, z - drop], [x + 0.34, y - 0.34, z - drop - 0.32], [x - 0.34, y + 0.34, z - drop - 0.32]]} />
      <Face fill="var(--art-gold-top)" pts={[[x - 0.34, y + 0.34, z - drop - 0.32], [x + 0.34, y - 0.34, z - drop - 0.32], [x + 0.2, y - 0.2, z - drop - 0.42], [x - 0.2, y + 0.2, z - drop - 0.42]]} />
    </g>
  );
}

/** The bakkie a technician arrives in, seen from its left side, facing right. */
export function Bakkie({ x = 0, y = 0 }: Spot) {
  const d = 1.75;
  const Y = y + d;
  const X = x + 4.7;
  const side = (pts: Array<[number, number]>): P3[] => pts.map(([a, z]) => [x + a, Y, z]);
  return (
    <g>
      <Shadow x={x + 0.1} y={y} w={4.6} d={d} reach={0.8} />
      {/* far-side dark underneath */}
      <Box x={x + 0.15} y={y + 0.1} z={0.22} w={4.4} d={d - 0.12} h={0.25} m="dark" />
      {/* load bed: floor, far side, then what is carried */}
      <Face fill="var(--art-dark-left)" pts={[[x, y, 0.72], [x + 2.2, y, 0.72], [x + 2.2, Y, 0.72], [x, Y, 0.72]]} />
      <Face fill="var(--art-steel-left)" pts={[[x, y, 0.72], [x + 2.2, y, 0.72], [x + 2.2, y, 1.16], [x, y, 1.16]]} />
      <Box x={x + 0.3} y={y + 0.25} z={0.72} w={0.8} d={0.62} h={0.66} m="gold" />
      <Box x={x + 1.25} y={y + 0.3} z={0.72} w={0.7} d={0.55} h={0.95} m="steel" />
      {/* cab */}
      <Face fill="var(--art-pale-top)" pts={[[x + 2.3, y + 0.1, 1.98], [x + 3.35, y + 0.1, 1.98], [x + 3.35, Y - 0.1, 1.98], [x + 2.3, Y - 0.1, 1.98]]} />
      <Face fill="var(--art-dark-top)" pts={[[x + 3.35, y + 0.1, 1.98], [x + 3.35, Y - 0.1, 1.98], [x + 3.95, Y - 0.04, 1.2], [x + 3.95, y + 0.04, 1.2]]} />
      <Face fill="var(--art-pale-left)" pts={side([[2.2, 1.16], [3.95, 1.16], [3.38, 1.98], [2.28, 1.98]])} />
      <Face fill="var(--art-dark-left)" pts={side([[2.38, 1.22], [3.74, 1.22], [3.3, 1.88], [2.4, 1.88]])} />
      <Face fill="var(--art-pale-left)" pts={side([[2.86, 1.22], [2.95, 1.22], [2.95, 1.88], [2.86, 1.88]])} />
      {/* bonnet */}
      <Face fill="var(--art-pale-top)" pts={[[x + 3.95, y, 1.2], [X, y, 1.06], [X, Y, 1.06], [x + 3.95, Y, 1.2]]} />
      {/* near side, with the wheel arches cut by the wheels */}
      <Face fill="var(--art-pale-left)" pts={side([[0, 0.42], [4.7, 0.42], [4.7, 1.06], [3.95, 1.2], [0, 1.2]])} />
      <Face fill="var(--art-gold-left)" pts={side([[0, 0.66], [4.7, 0.66], [4.7, 0.76], [0, 0.76]])} />
      <Face fill="var(--art-steel-left)" pts={side([[2.18, 0.5], [2.23, 0.5], [2.23, 1.18], [2.18, 1.18]])} />
      {/* front */}
      <Face fill="var(--art-pale-right)" pts={[[X, y, 0.42], [X, Y, 0.42], [X, Y, 1.06], [X, y, 1.06]]} />
      <OnRight x={X} y={y + 0.42} z={0.66} d={d - 0.84} h={0.22} fill="var(--art-dark-right)" />
      <OnRight x={X} y={y + 0.08} z={0.7} d={0.26} h={0.17} fill="var(--art-gold-top)" />
      <OnRight x={X} y={Y - 0.34} z={0.7} d={0.26} h={0.17} fill="var(--art-gold-top)" />
      {[0.95, 3.85].map((a) => (
        <g key={a}>
          <Disc face="left" x={x + a} y={Y} z={0.42} r={0.45} fill="var(--art-dark-right)" />
          <Disc face="left" x={x + a} y={Y} z={0.42} r={0.24} fill="var(--art-steel-top)" />
          <Disc face="left" x={x + a} y={Y} z={0.42} r={0.09} fill="var(--art-dark-left)" />
        </g>
      ))}
    </g>
  );
}

/** A sheet of paper lying on a slab: a quote, or a certificate with its seal. */
export function Sheet({ x = 0, y = 0, z = 0, seal }: Spot & { seal?: boolean }) {
  const line = (k: number, len: number) => (
    <Face
      key={k}
      fill="var(--art-steel-top)"
      pts={[[x + 0.25, y + k, z + 0.13], [x + 0.25 + len, y + k, z + 0.13], [x + 0.25 + len, y + k + 0.09, z + 0.13], [x + 0.25, y + k + 0.09, z + 0.13]]}
    />
  );
  return (
    <g>
      <Shadow x={x} y={y} w={2} d={2.5} reach={0.3} />
      <Box x={x - 0.12} y={y - 0.12} z={z} w={2.24} d={2.74} h={0.1} m="dark" />
      <Box x={x} y={y} z={z + 0.1} w={2} d={2.5} h={0.03} m="pale" />
      <Face fill="var(--art-dark-left)" pts={[[x + 0.25, y + 0.25, z + 0.13], [x + 1.2, y + 0.25, z + 0.13], [x + 1.2, y + 0.42, z + 0.13], [x + 0.25, y + 0.42, z + 0.13]]} />
      {line(0.68, 1.5)}
      {line(0.92, 1.25)}
      {line(1.16, 1.5)}
      {seal ? (
        <g>
          <Disc face="top" x={x + 1.42} y={y + 1.9} z={z + 0.13} r={0.36} fill="var(--art-gold-right)" />
          <Disc face="top" x={x + 1.42} y={y + 1.9} z={z + 0.2} r={0.36} fill="var(--art-gold-left)" />
          <Disc face="top" x={x + 1.42} y={y + 1.9} z={z + 0.2} r={0.2} fill="var(--art-gold-top)" />
        </g>
      ) : (
        <Face fill="var(--art-gold-left)" pts={[[x + 0.25, y + 1.75, z + 0.13], [x + 1.75, y + 1.75, z + 0.13], [x + 1.75, y + 2.1, z + 0.13], [x + 0.25, y + 2.1, z + 0.13]]} />
      )}
    </g>
  );
}

/** A phone standing up, ringing. */
export function Phone({ x = 0, y = 0, z = 0 }: Spot) {
  const Y = y + 0.28;
  return (
    <g>
      <Shadow x={x} y={y} w={1.5} d={0.28} reach={0.6} />
      <Box x={x} y={y} z={z} w={1.5} d={0.28} h={2.8} m="steel" />
      <OnLeft y={Y} x={x + 0.12} z={z + 0.16} w={1.26} h={2.46} fill="var(--art-pale-left)" />
      <OnLeft y={Y} x={x + 0.3} z={z + 1.95} w={0.9} h={0.13} fill="var(--art-steel-left)" />
      <OnLeft y={Y} x={x + 0.42} z={z + 1.7} w={0.66} h={0.1} fill="var(--art-steel-top)" />
      <Disc face="left" x={x + 0.75} y={Y} z={z + 0.85} r={0.34} fill="var(--art-gold-left)" />
      <Disc face="left" x={x + 0.75} y={Y} z={z + 0.85} r={0.13} fill="var(--art-dark-left)" />
    </g>
  );
}
