import type { Kind } from '../data/types';

const SPECIAL_LETTERS: Record<string, string> = {
  ß: 'ss',
  æ: 'ae',
  œ: 'oe',
  ø: 'o',
  đ: 'd',
  ð: 'd',
  ł: 'l',
  þ: 'th',
  ı: 'i',
};

/**
 * Canonical comparison form: lowercase ASCII words separated by single spaces.
 *
 *   "Mötley Crüe"              -> "motley crue"
 *   "R.E.M."                   -> "rem"
 *   "Guns N' Roses"            -> "guns and roses"
 *   "Florence + the Machine"   -> "florence and the machine"
 *   "AC/DC"                    -> "ac dc"
 */
export function normalize(raw: string): string {
  let s = raw.normalize('NFKD').replace(/[̀-ͯ]/g, '').toLowerCase();
  s = s.replace(/[ßæœøđðłþı]/g, (c) => SPECIAL_LETTERS[c] ?? c);
    s = s.replace(/&|\s\+\s/g, ' and ').replace(/\+/g, ' plus ').replace(/%/g, ' percent ').replace(/\$(?=[a-z$])/g, 's').replace(/\$/g, '');
  // "rock 'n' roll", "Guns N' Roses", "rock & roll": all the same word
  s = s.replace(/(^|\s)['’‘`´]?n['’‘`´]?(?=\s)/g, '$1and');
  s = s.replace(/['’‘`´.]/g, '');
  const plain = s.replace(/[^a-z0-9]+/g, ' ').trim();
  // names in other scripts, or made only of symbols ("★", "!!!"), keep their own characters
  return plain || s.replace(/\s+/g, ' ').trim();
}

export function squash(normalized: string): string {
  return normalized.replace(/ /g, '');
}

/** Words that may be dropped from the end of an act's name: "Dave Matthews (Band)", "Steve Miller (Band)". */
const ACT_SUFFIXES = new Set(['band', 'group', 'and']);
/** "shoegaze rock", "punk music", "djent metal"… and "wah pedal", "chorus effect" */
const GENRE_SUFFIXES = new Set(['rock', 'metal', 'music', 'genre']);
const TERM_SUFFIXES = new Set(['pedal', 'pedals', 'effect', 'effects', 'technique', 'unit']);
const AND_ONLY = new Set(['and']);
const TERM_FILLERS = new Set(['and', 'to', 'of', 'the', 'on', 'in', 'for', 'per', 'a', 'an']);
const GENERATION_SUFFIXES = new Set(['jr', 'sr', 'ii', 'iii', 'iv']);
const ARTICLES = new Set(['the', 'a', 'an']);
const NAME_PARTICLES = new Set(['de', 'del', 'della', 'di', 'da', 'dos', 'du', 'van', 'von', 'der', 'den', 'la', 'le', 'bin', 'al', 'el', 'ter', 'ten', 'st']);

function stripTrailing(tokens: string[], suffixes: Set<string>): string[][] {
  const out: string[][] = [];
  let cur = tokens;
  while (cur.length > 1 && suffixes.has(cur[cur.length - 1])) {
    cur = cur.slice(0, -1);
    // a name left ending in "and" is only a waypoint
    if (cur[cur.length - 1] !== 'and') out.push(cur);
  }
  return out;
}

/**
 * Equivalent spellings of one normalized string — the forms that should all be
 * treated as "the same thing typed differently". Used for both stored answers
 * and player input, so the two always meet in the middle.
 */
export function equivalentForms(normalized: string, kind: Kind): string[] {
  const forms = new Set<string>();
  // "Hall Oates" = "Hall and Oates"; for technique and effect names, "bend release" = "bend and release".
  const fillers = kind === 'term' ? TERM_FILLERS : AND_ONLY;
  const add = (tokens: string[]) => {
    if (tokens.length === 0) return;
    forms.add(tokens.join(' '));
    const lean = tokens.filter((t) => !fillers.has(t));
    if (lean.length > 0 && lean.length !== tokens.length) forms.add(lean.join(' '));
  };

  const base = normalized.split(' ').filter(Boolean);
  if (base.length === 0) return [];
  const stems: string[][] = [base];
  if (base.length > 1 && (base[0] === 'the' || (kind === 'title' && ARTICLES.has(base[0])))) {
    stems.push(base.slice(1));
  }

  for (const stem of stems) {
    add(stem);
    if (kind === 'act') {
      for (const v of stripTrailing(stem, ACT_SUFFIXES)) add(v);
    } else if (kind === 'term') {
      for (const v of stripTrailing(stem, TERM_SUFFIXES)) add(v);
    } else if (kind === 'person') {
      for (const v of stripTrailing(stem, GENERATION_SUFFIXES)) add(v);
    }
  }
  return [...forms];
}

/** "Glam rock" -> "glam". Loose on purpose: "glam" may be glam rock or glam metal. */
export function genreStems(normalized: string): string[] {
  return stripTrailing(normalized.split(' ').filter(Boolean), GENRE_SUFFIXES).map((t) => t.join(' '));
}

export interface PersonForms {
  /** first + last, middle names dropped */
  short: string | null;
  /** surname on its own, with and without a leading particle ("de larosiere", "larosiere") */
  surnames: string[];
}

export function personForms(normalized: string): PersonForms {
  let tokens = normalized.split(' ').filter(Boolean);
  while (tokens.length > 1 && GENERATION_SUFFIXES.has(tokens[tokens.length - 1])) tokens = tokens.slice(0, -1);
  if (tokens.length < 2) return { short: null, surnames: [] };
  const last = tokens[tokens.length - 1];
  const surnames = [last];
  // Walk back over particles: "jacques de larosiere" -> "de larosiere"
  let i = tokens.length - 2;
  while (i > 0 && NAME_PARTICLES.has(tokens[i])) i--;
  if (i < tokens.length - 2) surnames.push(tokens.slice(i + 1).join(' '));
  const short = tokens.length > 2 ? `${tokens[0]} ${surnames[surnames.length - 1]}` : null;
  return { short, surnames };
}

/** Words too common in band names and titles to identify one on their own. */
export const GENERIC_WORDS = new Set([
  'the', 'and', 'of', 'for', 'in', 'on', 'at', 'to', 'by', 'my', 'your', 'you', 'me', 'we', 'it', 'is', 'im', 'dont', 'with', 'from', 'this', 'that',
  'what', 'when', 'where', 'love', 'rock', 'roll', 'metal', 'punk', 'band', 'group', 'music', 'song', 'songs', 'album', 'black', 'white', 'blue', 'red',
  'green', 'big', 'little', 'young', 'old', 'new', 'good', 'bad', 'boys', 'girls', 'brothers', 'sisters', 'kids', 'king', 'kings', 'queen', 'queens',
  'dead', 'death', 'night', 'day', 'dark', 'light', 'heart', 'soul', 'blood', 'fire', 'city', 'street', 'road', 'river', 'american', 'british', 'super',
  'machine', 'orchestra', 'quartet', 'trio', 'experience', 'project', 'family', 'blues', 'live', 'baby', 'girl', 'boy', 'man', 'woman', 'time', 'world',
  'one', 'two', 'three', 'four', 'five', 'los', 'las', 'les', 'die', 'der', 'das', 'saint', 'san', 'van', 'von', 'del', 'state', 'house', 'home', 'life',
]);

/** A short all-caps code (ABBA, U2, TNT) — matched exactly, never typo-corrected. */
export function isCodeLike(raw: string): boolean {
  const t = raw.trim();
  return t.length <= 5 && /^[A-Z0-9][A-Z0-9.\-/&+]*$/.test(t);
}

/**
 * Optimal string alignment distance (Levenshtein + adjacent transposition),
 * abandoning early once the result must exceed `max`.
 */
export function editDistance(a: string, b: string, max: number): number {
  if (a === b) return 0;
  const la = a.length;
  const lb = b.length;
  if (Math.abs(la - lb) > max) return max + 1;
  if (la === 0) return lb;
  if (lb === 0) return la;
  let prev2 = new Array<number>(lb + 1).fill(0);
  let prev = new Array<number>(lb + 1);
  let cur = new Array<number>(lb + 1).fill(0);
  for (let j = 0; j <= lb; j++) prev[j] = j;
  for (let i = 1; i <= la; i++) {
    cur[0] = i;
    let rowMin = cur[0];
    const ca = a.charCodeAt(i - 1);
    for (let j = 1; j <= lb; j++) {
      const cb = b.charCodeAt(j - 1);
      const cost = ca === cb ? 0 : 1;
      let v = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost);
      if (i > 1 && j > 1 && ca === b.charCodeAt(j - 2) && a.charCodeAt(i - 2) === cb) {
        v = Math.min(v, prev2[j - 2] + 1);
      }
      cur[j] = v;
      if (v < rowMin) rowMin = v;
    }
    if (rowMin > max) return max + 1;
    const tmp = prev2;
    prev2 = prev;
    prev = cur;
    cur = tmp;
  }
  return prev[lb];
}
