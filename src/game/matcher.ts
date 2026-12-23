import type { Kind, QuestionDef, Tier } from '../data/types';
import {
  GENERIC_WORDS,
  editDistance,
  equivalentForms,
  genreStems,
  isCodeLike,
  normalize,
  personForms,
  squash,
} from './normalize';

/**
 * Answer matching.
 *
 * A typed answer is resolved in stages, most certain first:
 *   1. exact      — equals a name/alias (ignoring case, accents, punctuation, spacing, word order)
 *   2. known-wrong— equals something we know is NOT a valid answer here; stop, never "correct" it
 *   3. partial    — a unique surname, leading word(s) or distinctive word ("Hendrix", "Zeppelin", "Smells Like")
 *   4. typo       — within a small edit distance of exactly one answer
 *
 * If two different answers are equally plausible the result is `ambiguous`
 * and the player is asked to be more specific rather than guessed for.
 */

export type MatchResult =
  | { status: 'match'; index: number; name: string; tier: Tier; corrected: boolean; via: 'exact' | 'partial' | 'typo' }
  | { status: 'ambiguous' }
  | { status: 'miss'; reason: 'unknown' | 'known-wrong' | 'empty' };

interface Key {
  text: string;
  squashed: string;
  answer: number;
  /** strong = a full name/alias; weak = a partial form that only counts when unique */
  strong: boolean;
  /** typo tolerance allowed on this key */
  fuzzy: boolean;
  /** an obscure name in a huge pool: at most one typo */
  strict: boolean;
}

export interface QuestionIndex {
  kind: Kind;
  answers: { name: string; tier: Tier }[];
  /** exact lookup: spaced and squashed forms -> keys */
  exact: Map<string, Key[]>;
  /** keys that may be typo-corrected, by first letter */
  byLetter: Map<string, Key[]>;
  /** normalized forms that are known to be wrong for this question */
  negatives: Set<string>;
  /** normalized forms that fit several answers; the player must be more specific */
  vague: Set<string>;
}

export interface KeyCollision {
  key: string;
  answers: string[];
}

const MAX_INPUT = 80;

/**
 * Past this size a pool comes from a catalogue and nearly every word is part of some name in it.
 * There, short forms and generous typo correction are kept for the names players know; an obscure
 * one has to be typed (almost) as it is written, or any nonsense would pass as one.
 */
const HUGE = 3000;

function sortedTokens(text: string): string | null {
  const t = text.split(' ');
  if (t.length < 2 || t.length > 4) return null;
  const s = [...t].sort().join(' ');
  return s === text ? null : s;
}

/** Every strong (full) form an answer string can be typed as. */
export function strongForms(raw: string, kind: Kind): string[] {
  const forms = new Set<string>();
  const n = normalize(raw);
  if (!n) return [];
  for (const f of equivalentForms(n, kind)) {
    forms.add(f);
    if (kind === 'person') {
      const p = personForms(f);
      if (p.short) forms.add(p.short);
    }
  }
  return [...forms];
}

function weakForms(raw: string, kind: Kind): string[] {
  const out = new Set<string>();
  const n = normalize(raw);
  if (!n) return [];
  if (kind === 'person') {
    for (const f of equivalentForms(n, kind)) for (const s of personForms(f).surnames) out.add(s);
    return [...out];
  }
  if (kind === 'genre') return genreStems(n);
  if (kind !== 'act' && kind !== 'title') return [];
  for (const f of equivalentForms(n, kind)) {
    const tokens = f.split(' ');
    if (tokens.length < 2) continue;
    // leading words: "smashing" for "smashing pumpkins", "smells like" for the Nirvana song
    for (let k = 1; k < tokens.length; k++) {
      const head = tokens.slice(0, k);
      if (head[head.length - 1] === 'and' || head[head.length - 1] === 'of') continue;
      const text = head.join(' ');
      if (k === 1 && (GENERIC_WORDS.has(text) || text.length < 4)) continue;
      out.add(text);
    }
    // the part of a long title everybody uses: "ziggy stardust", "teen spirit"
    if (kind === 'title' && tokens.length > 2) {
      for (let i = 1; i < tokens.length - 1; i++) {
        for (let j = i + 2; j <= tokens.length; j++) {
          const part = tokens.slice(i, j);
          if (part.some((t) => t.length > 3 && !GENERIC_WORDS.has(t)) && !GENERIC_WORDS.has(part[0]) && !GENERIC_WORDS.has(part[part.length - 1])) out.add(part.join(' '));
        }
      }
    }
    // distinctive later words: "zeppelin", "hendrix"
    if (kind !== 'title') {
      for (const t of tokens.slice(1)) {
        if (t.length >= 5 && !GENERIC_WORDS.has(t) && !/^\d+$/.test(t)) out.add(t);
      }
    }
  }
  return [...out];
}

export function buildIndex(q: Pick<QuestionDef, 'kind' | 'answers' | 'rejects' | 'tooVague'>): { index: QuestionIndex; collisions: KeyCollision[] } {
  const huge = q.answers.length > HUGE;
  const strict = (answer: number) => huge && q.answers[answer][1] === 4;
  const answers = q.answers.map(([name, tier]) => ({ name, tier }));
  const strongByText = new Map<string, { answer: number; fuzzy: boolean }>();
  const collisions = new Map<string, Set<number>>();

  q.answers.forEach((def, answer) => {
    const [name, , ...aliases] = def;
    for (const raw of [name, ...aliases]) {
      const fuzzy = !isCodeLike(raw);
      const forms = strongForms(raw, q.kind);
      const withSorted = [...forms];
      for (const f of forms) {
        const s = sortedTokens(f);
        if (s) withSorted.push(s);
      }
      for (const text of withSorted) {
        const existing = strongByText.get(text);
        if (existing && existing.answer !== answer) {
          const set = collisions.get(text) ?? new Set([existing.answer]);
          set.add(answer);
          collisions.set(text, set);
          continue;
        }
        strongByText.set(text, { answer, fuzzy: (existing?.fuzzy ?? false) || fuzzy });
      }
    }
  });

  const keys: Key[] = [];
  for (const [text, v] of strongByText) {
    keys.push({ text, squashed: squash(text), answer: v.answer, strong: true, fuzzy: v.fuzzy, strict: strict(v.answer) });
  }

  // Weak forms never override a strong one, and the same weak form may point at several answers (=> ambiguous).
  const weakSeen = new Set<string>();
  q.answers.forEach((def, answer) => {
    if (strict(answer)) return;
    const [name, , ...aliases] = def;
    for (const raw of [name, ...aliases]) {
      if (isCodeLike(raw)) continue;
      for (const text of weakForms(raw, q.kind)) {
        if (strongByText.has(text)) continue;
        const id = `${text}\u0000${answer}`;
        if (weakSeen.has(id)) continue;
        weakSeen.add(id);
        keys.push({ text, squashed: squash(text), answer, strong: false, fuzzy: true, strict: false });
      }
    }
  });

  const exact = new Map<string, Key[]>();
  const put = (k: string, key: Key) => {
    const list = exact.get(k);
    if (list) list.push(key);
    else exact.set(k, [key]);
  };
  for (const key of keys) {
    put(key.text, key);
    if (key.squashed !== key.text) put(key.squashed, key);
  }

  const byLetter = new Map<string, Key[]>();
  for (const key of keys) {
    if (!key.fuzzy) continue;
    const list = byLetter.get(key.squashed[0]);
    if (list) list.push(key);
    else byLetter.set(key.squashed[0], [key]);
  }

  const negatives = new Set<string>();
  const addNegative = (form: string) => {
    if (!strongByText.has(form) && !exact.get(squash(form))?.some((k) => k.strong)) negatives.add(form);
  };
  for (const r of q.rejects ?? []) for (const f of strongForms(r, q.kind)) addNegative(f);

  const vague = new Set<string>();
  for (const v of q.tooVague ?? []) {
    for (const f of strongForms(v, q.kind)) {
      vague.add(f);
      vague.add(squash(f));
    }
  }

  // Two answers must never share a full form, spaced or squashed ("the who" vs "thewho").
  for (const [k, list] of exact) {
    const owners = new Set(list.filter((x) => x.strong).map((x) => x.answer));
    if (owners.size > 1) {
      const set = collisions.get(k) ?? new Set<number>();
      for (const o of owners) set.add(o);
      collisions.set(k, set);
    }
  }

  return {
    index: { kind: q.kind, answers, exact, byLetter, negatives, vague },
    collisions: [...collisions].map(([key, set]) => ({ key, answers: [...set].map((i) => answers[i].name) })),
  };
}

function inputForms(normalized: string, kind: Kind): string[] {
  const forms = new Set<string>();
  for (const f of equivalentForms(normalized, kind)) {
    forms.add(f);
    const s = sortedTokens(f);
    if (s) forms.add(s);
    forms.add(squash(f));
  }
  if (kind === 'genre') for (const f of genreStems(normalized)) forms.add(f);
  return [...forms];
}

function digitsOf(s: string): string {
  return s.replace(/[^0-9]/g, '');
}

/** How many edits we forgive for a string of this length. */
function allowance(len: number, strong: boolean): number {
  if (strong) {
    if (len < 4) return 0;
    if (len < 6) return 1;
    if (len < 16) return 2;
    return 3;
  }
  if (len < 6) return 0;
  if (len < 10) return 1;
  return 2;
}

function fuzzyBest(index: QuestionIndex, forms: string[], strong: boolean): { answer: number; tie: boolean } | null {
  const best = new Map<number, number>();
  for (const form of forms) {
    const fs = squash(form);
    if (fs.length < 4) continue;
    const fd = digitsOf(fs);
    // Typos rarely hit the first letter (other than swapping the first two), and never change the digits.
    for (const letter of new Set([fs[0], fs[1]])) {
      for (const key of index.byLetter.get(letter) ?? []) {
        if (key.strong !== strong) continue;
        const k = key.squashed;
        let max = allowance(Math.min(fs.length, k.length), strong);
        if (key.strict) max = fs.length < 7 ? 0 : Math.min(max, 1);
        if (max === 0 || Math.abs(fs.length - k.length) > max) continue;
        if (letter !== fs[0] && fs[0] !== k[1]) continue;
        if (fd !== digitsOf(k)) continue;
        const d = Math.min(editDistance(form, key.text, max), editDistance(fs, k, max));
        if (d > max) continue;
        const prev = best.get(key.answer);
        if (prev === undefined || d < prev) best.set(key.answer, d);
      }
    }
  }
  if (best.size === 0) return null;
  const tierOf = (i: number) => index.answers[i].tier;
  // the closest spelling wins; between equally close ones, the better-known name
  const ranked = [...best].sort((a, b) => a[1] - b[1] || tierOf(a[0]) - tierOf(b[0]));
  const tie = ranked.length > 1 && ranked[1][1] === ranked[0][1] && tierOf(ranked[1][0]) === tierOf(ranked[0][0]) && tierOf(ranked[0][0]) < 4;
  return { answer: ranked[0][0], tie };
}

/**
 * Pools of tens of thousands of answers are full of look-alikes. When what was typed fits several
 * of them and all are B-sides, every reading is right and scores the same, so there is nothing to
 * ask: take the plainest name.
 */
function anyDeepCut(index: QuestionIndex, candidates: number[]): number | null {
  if (!candidates.every((i) => index.answers[i].tier >= 4)) return null;
  return [...candidates].sort((a, b) => index.answers[a].name.length - index.answers[b].name.length || index.answers[a].name.localeCompare(index.answers[b].name))[0];
}

export function matchAnswer(index: QuestionIndex, rawInput: string): MatchResult {
  const normalized = normalize(rawInput.slice(0, MAX_INPUT));
  if (!normalized) return { status: 'miss', reason: 'empty' };
  const forms = inputForms(normalized, index.kind);

  const hit = (i: number, via: 'exact' | 'partial' | 'typo', corrected: boolean): MatchResult => ({
    status: 'match',
    index: i,
    name: index.answers[i].name,
    tier: index.answers[i].tier,
    corrected,
    via,
  });

  // 1. exact on full names / aliases
  const strong = new Set<number>();
  const weak = new Set<number>();
  for (const f of forms) {
    for (const key of index.exact.get(f) ?? []) (key.strong ? strong : weak).add(key.answer);
  }
  if (strong.size === 1) return hit([...strong][0], 'exact', false);
  if (strong.size > 1) {
    // a name typed word for word beats one that only
    // matches once the spaces are taken out
    const literal = new Set<number>();
    for (const f of forms) for (const key of index.exact.get(f) ?? []) if (key.strong && key.text === normalized) literal.add(key.answer);
    if (literal.size === 1) return hit([...literal][0], 'exact', false);
    const one = anyDeepCut(index, [...strong]);
    return one === null ? { status: 'ambiguous' } : hit(one, 'exact', false);
  }

  if (forms.some((f) => index.vague.has(f))) return { status: 'ambiguous' };

  // 2. recognised, but not an answer to this question
  if (forms.some((f) => index.negatives.has(f))) return { status: 'miss', reason: 'known-wrong' };

  // 3. unique partial form
  if (weak.size === 1) return hit([...weak][0], 'partial', true);
  if (weak.size > 1) {
    // "Young" fits a dozen acts. When one of them is clearly the best known, that is the
    // one the player means (they are asked to confirm it); a tie stays ambiguous.
    const ranked = [...weak].sort((x, y) => index.answers[x].tier - index.answers[y].tier);
    if (index.answers[ranked[0]].tier < index.answers[ranked[1]].tier) return hit(ranked[0], 'partial', true);
    const one = anyDeepCut(index, ranked);
    return one === null ? { status: 'ambiguous' } : hit(one, 'partial', true);
  }

  // A bare generic word ("rock", "band") is never a typo of something specific.
  if (normalized.split(' ').every((t) => GENERIC_WORDS.has(t))) return { status: 'miss', reason: 'unknown' };

  // 4. typos — against full forms first, then partial ones
  const spaced = forms.filter((f) => f.includes(' ') || f === squash(f));
  for (const tier of [true, false]) {
    const r = fuzzyBest(index, spaced, tier);
    if (!r) continue;
    if (r.tie) return { status: 'ambiguous' };
    return hit(r.answer, 'typo', true);
  }
  return { status: 'miss', reason: 'unknown' };
}
