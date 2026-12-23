import type { ReactNode } from "react";

import { Box, Cable, Face, Shadow } from "./iso";
import { AirUnit, Bakkie, Board, ColdRoom, Generator, Phone, Sheet, WallUnit } from "./things";

/**
 * The small drawings: the same objects as the open house, on their own.
 * All decorative (aria-hidden) because the heading beside each one names it.
 */
function Scene({ box, className, children }: { box: string; className?: string; children: ReactNode }) {
  return (
    <svg viewBox={box} className={className} aria-hidden="true" focusable="false">
      {children}
    </svg>
  );
}

type Props = { className?: string };

export function ColdRoomScene({ className }: Props) {
  return (
    <Scene box="-160 -140 330 290" className={className}>
      <Shadow x={0} y={0} w={3.3} d={2.7} reach={1.1} />
      <Cable pts={[[4.6, 1.1, 0], [3.7, 1.1, 0], [3.45, 1.1, 0], [3.33, 1.1, 0.1], [3.33, 1.1, 2.8]]} />
      <ColdRoom />
    </Scene>
  );
}

export function BoardScene({ className }: Props) {
  return (
    <Scene box="-134 -142 262 268" className={className}>
      <Shadow x={0} y={0} w={0.4} d={3.6} reach={2} />
      <Box x={0} y={0} w={0.35} d={3.6} h={3.3} m="pale" />
      <Cable pts={[[2.7, 1.95, 0], [0.6, 1.95, 0], [0.4, 1.95, 0.1], [0.4, 1.95, 0.8]]} />
      <Cable pts={[[0.4, 1.95, 2.7], [0.4, 1.95, 3.05], [0.4, 0.2, 3.05]]} />
      <Board x={0.35} y={1.2} z={0.78} />
    </Scene>
  );
}

export function AirScene({ className }: Props) {
  return (
    <Scene box="-26 -132 220 262" className={className}>
      <Shadow x={0} y={0} w={4.4} d={0.35} reach={0.8} />
      <Box x={0} y={0} w={4.4} d={0.35} h={3.3} m="steel" />
      <WallUnit x={0.45} y={0.35} z={2.3} />
      <Cable pts={[[1.9, 0.42, 2.45], [2.6, 0.42, 2.45], [2.6, 0.42, 0.5], [3, 0.9, 0.1]]} />
      <Shadow x={2.3} y={1.05} w={1.9} d={0.85} />
      <AirUnit x={2.3} y={1.05} />
    </Scene>
  );
}

export function GeneratorScene({ className }: Props) {
  return (
    <Scene box="-75 -95 230 210" className={className}>
      <Cable pts={[[4, 0.7, 0], [2.4, 0.7, 0]]} />
      <Shadow x={0} y={0} w={2.5} d={1.2} />
      <Generator />
    </Scene>
  );
}

export function BakkieScene({ className }: Props) {
  return (
    <Scene box="-80 -70 270 210" className={className}>
      <Bakkie />
    </Scene>
  );
}

export function CertificateScene({ className }: Props) {
  return (
    <Scene box="-105 -30 200 145" className={className}>
      <Sheet seal />
    </Scene>
  );
}

export function QuoteScene({ className }: Props) {
  return (
    <Scene box="-105 -30 200 145" className={className}>
      <Sheet />
    </Scene>
  );
}

export function PhoneScene({ className }: Props) {
  return (
    <Scene box="-60 -130 160 180" className={className}>
      <Phone />
    </Scene>
  );
}

/** Work finished: the board shut, one light on. */
export function LightOnScene({ className }: Props) {
  return (
    <Scene box="-110 -140 230 250" className={className}>
      <Shadow x={0} y={0} w={0.4} d={2.6} reach={1.4} />
      <Box x={0} y={0} w={0.35} d={2.6} h={3} m="pale" />
      <Box x={0.35} y={0.55} z={0.7} w={0.22} d={1.5} h={1.7} m="steel" />
      <Face fill="var(--art-steel-top)" pts={[[0.57, 0.68, 0.83], [0.57, 1.92, 0.83], [0.57, 1.92, 2.27], [0.57, 0.68, 2.27]]} />
      <Face fill="var(--art-gold-top)" pts={[[0.57, 1.08, 1.3], [0.57, 1.52, 1.3], [0.57, 1.52, 1.86], [0.57, 1.08, 1.86]]} />
      <Cable pts={[[2.3, 1.3, 0], [0.6, 1.3, 0], [0.4, 1.3, 0.1], [0.4, 1.3, 0.7]]} />
    </Scene>
  );
}
