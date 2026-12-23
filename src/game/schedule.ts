import plan from '../data/schedule.json';
import { QUESTIONS_PER_DAY } from './config';

const DAYS = plan.days as string[][];

/**
 * The seven question ids for a day (src/data/schedule.json). Past the end of the plan it repeats;
 * ids that have since left the bank are replaced by a stable stand-in so a day is never short.
 */
export function questionIdsForDay(day: number, available: readonly string[]): string[] {
  const have = new Set(available);
  const out = (DAYS.length ? DAYS[day % DAYS.length] : []).filter((id) => have.has(id));
  const pool = [...available].sort();
  for (let i = 0; out.length < Math.min(QUESTIONS_PER_DAY, pool.length); i++) {
    const id = pool[(day * 7 + i) % pool.length];
    if (!out.includes(id)) out.push(id);
  }
  return out.slice(0, QUESTIONS_PER_DAY);
}
