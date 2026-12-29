/**
 * How a vehicle arrives: at an even speed, then braking evenly, then standing. Its nose goes
 * down while it brakes, and it rocks back once when it stands. Kept apart from the drawing
 * (DriveIn.tsx) so that tests/machines.test.ts can check it.
 */

/** The whole arrival, in ms. */
export const ARRIVES = 2900;
/** How far away it starts, in metres: just out of sight. */
export const COMES_FROM = 8.4;

/** Shares of the whole time: when it begins to brake, and when it stands. */
const BRAKES = 0.28;
const STANDS = 0.76;
/** What it covers in the whole time at the speed it comes in with: about 20 km/h. */
const EVEN = COMES_FROM / (BRAKES + (STANDS - BRAKES) / 2);

/** How deep the nose goes, in degrees. The springs of a loaded bakkie swing 1.5 times a second and die down fast. */
const DIP = 1.1;
const SWING = 2 * Math.PI * 1.5;
const DAMP = 4.5;
/** What springs do when something begins to push on them: 0 before, 1 in the end, too far in between. */
const pushed = (seconds: number) =>
  seconds <= 0
    ? 0
    : 1 - Math.exp(-DAMP * seconds) * (Math.cos(SWING * seconds) + (DAMP / SWING) * Math.sin(SWING * seconds));

export interface Moment {
  /** Metres still to go. */
  left: number;
  /** Metres a second. */
  speed: number;
  /** Degrees the nose is down. */
  nod: number;
}

/** @param p how much of the arrival has passed, from 0 to 1 */
export function moment(p: number): Moment {
  const seconds = (share: number) => (share * ARRIVES) / 1000;
  const braking = Math.min(1, Math.max(0, (STANDS - p) / (STANDS - BRAKES))); // 1 until it brakes, 0 when it stands
  return {
    left: p < BRAKES ? COMES_FROM - EVEN * p : (EVEN * (STANDS - BRAKES) * braking * braking) / 2,
    speed: (EVEN * braking) / seconds(1),
    nod: DIP * (pushed(seconds(p - BRAKES)) - pushed(seconds(p - STANDS))),
  };
}
