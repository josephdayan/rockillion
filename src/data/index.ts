import type { QuestionDef } from './types';

/**
 * The question bank is far too big to ship in one piece, so the build writes every
 * question to its own file (scripts/pack.ts -> q/<id>.json) and the game
 * downloads only the ones it is about to ask.
 */
const cache = new Map<string, Promise<QuestionDef>>();

async function get<T>(path: string): Promise<T> {
  const r = await fetch(import.meta.env.BASE_URL + path);
  if (!r.ok) throw new Error(`${path}: ${r.status}`);
  return (await r.json()) as T;
}

/** ids of every question that exists */
export const loadIds = (): Promise<string[]> => get<string[]>('q/index.json');

export function loadQuestion(id: string): Promise<QuestionDef> {
  let hit = cache.get(id);
  if (!hit) {
    hit = get<QuestionDef>(`q/${id}.json`);
    hit.catch(() => cache.delete(id));
    cache.set(id, hit);
  }
  return hit;
}

export const loadQuestions = (ids: readonly string[]): Promise<QuestionDef[]> => Promise.all(ids.map(loadQuestion));
