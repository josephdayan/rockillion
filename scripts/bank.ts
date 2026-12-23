/** Reads the question files in bank/ (format: docs/AUTHORING.md). */
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { resolve } from 'node:path';
import type { AnswerDef, Group, Kind, QuestionDef, Tier } from '../src/data/types';

export const ROOT = resolve(import.meta.dirname, '..');
const BANK = resolve(ROOT, 'bank');
const KINDS = new Set<string>(['act', 'person', 'title', 'genre', 'term'] satisfies Kind[]);
const GROUPS = new Set<string>(['songs', 'albums', 'acts', 'people', 'lists', 'concepts'] satisfies Group[]);

const split = (s: string): string[] => s.split(';').map((x) => x.trim()).filter(Boolean);

export function parseQuestion(id: string, text: string): QuestionDef {
  const head: Record<string, string> = {};
  const answers: AnswerDef[] = [];
  let tier: Tier | null = null;
  text.split('\n').forEach((raw, n) => {
    const line = raw.trim();
    if (!line || line.startsWith('# ')) return;
    const section = /^\[([1-5])\]$/.exec(line);
    if (section) {
      tier = Number(section[1]) as Tier;
      return;
    }
    if (tier === null) {
      const at = line.indexOf(':');
      if (at < 0) throw new Error(`${id}: line ${n + 1} is not "key: value"`);
      head[line.slice(0, at).trim()] = line.slice(at + 1).trim();
      return;
    }
    for (const entry of split(line)) {
      const [name, ...aliases] = entry.split('|').map((x) => x.trim()).filter(Boolean);
      answers.push([name, tier, ...new Set(aliases)]);
    }
  });
  if (!KINDS.has(head.kind)) throw new Error(`${id}: unknown kind "${head.kind}"`);
  if (!GROUPS.has(head.group)) throw new Error(`${id}: unknown group "${head.group}"`);
  return {
    id,
    prompt: head.prompt,
    kind: head.kind as Kind,
    group: head.group as Group,
    ...(head.note && { note: head.note }),
    ...(head.asOf && { asOf: head.asOf }),
    ...(head.rejects && { rejects: split(head.rejects) }),
    ...(head.tooVague && { tooVague: split(head.tooVague) }),
    answers,
  };
}

/** One question: bank/<id>.txt, plus the names found missing later in bank/added/<id>.txt. */
export function loadQuestion(id: string): QuestionDef {
  const added = resolve(BANK, 'added', `${id}.txt`);
  const text = readFileSync(resolve(BANK, `${id}.txt`), 'utf8') + (existsSync(added) ? `\n${readFileSync(added, 'utf8')}` : '');
  return parseQuestion(id, text);
}

/** Generated from MusicBrainz and Wikidata (scripts/catalogue), not written by hand. */
export const fromCatalogue = (id: string): boolean => /^source:.*scripts\/catalogue/m.test(readFileSync(resolve(BANK, `${id}.txt`), 'utf8').slice(0, 2000));

export const bankIds = (): string[] => readdirSync(BANK).filter((f) => f.endsWith('.txt')).map((f) => f.slice(0, -4)).sort();

export const loadBank = (): QuestionDef[] => bankIds().map(loadQuestion);
