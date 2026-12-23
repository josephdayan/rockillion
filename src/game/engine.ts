import type { QuestionDef, Tier } from '../data/types';
import type { QuestionIndex } from './matcher';
import { buildIndex } from './matcher';

const indexes = new Map<string, QuestionIndex>();

/** Lookup index for a question, built on first use. */
export function indexFor(q: QuestionDef): QuestionIndex {
  let index = indexes.get(q.id);
  if (!index) {
    index = buildIndex(q).index;
    indexes.set(q.id, index);
  }
  return index;
}

function hash(s: string): number {
  let h = 2166136261;
  for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619);
  return h >>> 0;
}

export interface BoardRow {
  tier: Tier;
  total: number;
  /** a few example answers of this rarity */
  examples: string[];
}

/**
 * What the answer board looked like: for each rarity, how many answers there
 * were and a few examples. The player's own answer always leads its row.
 */
export function boardFor(q: QuestionDef, picked: string | null, perRow = 3): BoardRow[] {
  const rows: BoardRow[] = [];
  for (const tier of [1, 2, 3, 4, 5] as Tier[]) {
    const names = q.answers.filter((a) => a[1] === tier).map((a) => a[0]);
    const ordered = [...names].sort((a, b) => hash(q.id + a) - hash(q.id + b));
    const mine = picked !== null && names.includes(picked) ? [picked] : [];
    const examples = [...mine, ...ordered.filter((n) => n !== picked)].slice(0, perRow);
    rows.push({ tier, total: names.length, examples });
  }
  return rows;
}
