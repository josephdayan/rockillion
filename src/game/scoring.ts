import type { Tier } from '../data/types';

/** 0 = no valid answer in time. 1-5 = how high the answer climbed. */
export type Grade = 0 | Tier;

export interface Depth {
  /** the name of the level */
  name: string;
  /** what landing here means */
  blurb: string;
  points: number;
  /** where the amp's volume knob ends up */
  volume: number;
  emoji: string;
}

/**
 * The five levels an answer can reach. The rarer the answer, the louder it plays: the amp's
 * volume goes up two at a time and only the game's namesake turns it to eleven.
 */
export const DEPTHS: Record<Grade, Depth> = {
  0: { name: 'Dead Air', blurb: 'No valid answer in time', points: 0, volume: 0, emoji: '⬛' },
  1: { name: 'Greatest Hit', blurb: 'The answer everybody gives', points: 10, volume: 2, emoji: '⬜' },
  2: { name: 'Radio Single', blurb: 'Well known', points: 30, volume: 4, emoji: '🟦' },
  3: { name: 'Album Track', blurb: 'For people who own the record', points: 60, volume: 6, emoji: '🟩' },
  4: { name: 'B-Side', blurb: 'A deep cut few would find', points: 80, volume: 8, emoji: '🟧' },
  5: { name: 'Rockillion', blurb: 'The single rarest answer in the crate', points: 120, volume: 11, emoji: '🟥' },
};

/** Lowest to highest. */
export const TIER_ORDER: Tier[] = [1, 2, 3, 4, 5];

export const MAX_POINTS_PER_QUESTION = DEPTHS[5].points;

export function score(grades: Grade[]): number {
  return grades.reduce<number>((total, g) => total + DEPTHS[g].points, 0);
}

export function formatPoints(points: number): string {
  return Math.round(points).toLocaleString('en-US');
}
