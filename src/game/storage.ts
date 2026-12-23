import type { Grade } from './scoring';
import { score } from './scoring';

export interface Pick {
  qid: string;
  /** canonical answer, or null when the clock ran out */
  answer: string | null;
  grade: Grade;
  /** what the player actually typed */
  typed: string;
  /** true when the typed text was auto-corrected into the answer */
  corrected: boolean;
  /** time taken, ms */
  ms: number;
}

export interface Play {
  day: number;
  /** archive plays never count toward stats or streaks */
  mode: 'daily' | 'archive';
  /** the seven questions as dealt — frozen so later schedule edits cannot change a game in progress */
  qids: string[];
  picks: Pick[];
  /** the question currently on the clock; survives a reload so refreshing cannot stop time */
  live: { index: number; startedAt: number } | null;
  startedAt: number;
  finishedAt: number | null;
}

export interface Save {
  v: 1;
  plays: Record<string, Play>;
  unlock: { token: string; at: number } | null;
  /** a Checkout Session we came back with but could not confirm yet (still clearing, or the check failed) */
  pendingSession?: string | null;
  seenIntro: boolean;
}

const KEY = 'rockillion:v2';
/** Until 2026-12-23 day 0 was 2026-12-19; 30 archive days were then put in front of it. */
const OLD_KEY = 'rockillion:v1';
const DAYS_ADDED = 30;
const empty = (): Save => ({ v: 1, plays: {}, unlock: null, seenIntro: false });

let memory: Save | null = null;

function parse(raw: string | null): Save | null {
  const save = raw ? (JSON.parse(raw) as Save) : null;
  return save && save.v === 1 && save.plays ? { ...empty(), ...save } : null;
}

/** A save from before the archive days were added, with its games moved to their new day numbers. */
export function renumber(save: Save): Save {
  const plays = Object.values(save.plays).map((p) => ({ ...p, day: p.day + DAYS_ADDED }));
  return { ...save, plays: Object.fromEntries(plays.map((p) => [p.day, p])) };
}

export function loadSave(): Save {
  try {
    const save = parse(localStorage.getItem(KEY));
    if (save) return save;
    const old = parse(localStorage.getItem(OLD_KEY));
    if (old) return renumber(old);
  } catch {
    // private mode / blocked storage: play on from memory
  }
  return memory ?? empty();
}

export function storeSave(save: Save): void {
  memory = save;
  try {
    localStorage.setItem(KEY, JSON.stringify(save));
  } catch {
    // nothing to do — the session still works from memory
  }
}

export interface Stats {
  played: number;
  streak: number;
  bestStreak: number;
  bestScore: number;
  averageScore: number;
  /** how many answers of each grade, index 0-5 */
  grades: number[];
}

export function computeStats(save: Save, today: number): Stats {
  const done = Object.values(save.plays).filter((p) => p.mode === 'daily' && p.finishedAt !== null);
  const days = new Set(done.map((p) => p.day));
  const scores = done.map((p) => score(p.picks.map((x) => x.grade)));
  const grades = [0, 0, 0, 0, 0, 0];
  for (const p of done) for (const pick of p.picks) grades[pick.grade]++;

  // the streak is alive if today or yesterday was played
  let streak = 0;
  for (let d = days.has(today) ? today : today - 1; d >= 0 && days.has(d); d--) streak++;

  let bestStreak = 0;
  let run = 0;
  let prev = -2;
  for (const d of [...days].sort((a, b) => a - b)) {
    run = d === prev + 1 ? run + 1 : 1;
    bestStreak = Math.max(bestStreak, run);
    prev = d;
  }

  return {
    played: done.length,
    streak,
    bestStreak,
    bestScore: scores.length ? Math.max(...scores) : 0,
    averageScore: scores.length ? Math.round(scores.reduce((a, b) => a + b, 0) / scores.length) : 0,
    grades,
  };
}
