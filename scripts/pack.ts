/**
 * Checks the bank and writes public/q/<id>.json, one file per question, plus index.json.
 *
 *   npm run pack               everything
 *   npm run pack -- some-id    only that question
 *
 * Errors fail the build; warnings are advice.
 */
import { mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import type { QuestionDef } from '../src/data/types';
import { buildIndex, matchAnswer } from '../src/game/matcher';
import { QUESTIONS_PER_DAY } from '../src/game/config';
import { ROOT, loadBank } from './bank';

const OUT = resolve(ROOT, 'public/q');
/** Pools past this size come from a catalogue: two entries may share a spelling, and every name is not re-typed here. */
const HUGE = 2000;

function check(q: QuestionDef): { errors: string[]; warnings: string[] } {
  const errors: string[] = [];
  const warnings: string[] = [];
  if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(q.id)) errors.push('id must be kebab-case');
  if (!/^Name .*\.$/.test(q.prompt ?? '')) errors.push('prompt must start with "Name " and end with a period');
  if ((q.prompt ?? '').length > 95) warnings.push(`long prompt (${q.prompt.length} characters)`);
  const tiers = [0, 0, 0, 0, 0, 0];
  const names = new Set<string>();
  for (const [name, tier] of q.answers) {
    tiers[tier]++;
    if (names.has(name)) errors.push(`duplicate answer "${name}"`);
    names.add(name);
  }
  if (tiers[1] === 0) errors.push('no tier-1 answer');
  if (tiers[5] !== 1) errors.push(`needs exactly one tier-5 answer, has ${tiers[5]}`);
  if (q.answers.length < 20) warnings.push(`only ${q.answers.length} answers`);

  const huge = q.answers.length > HUGE;
  const { index, collisions } = buildIndex(q);
  if (!huge) for (const c of collisions) errors.push(`"${c.key}" is claimed by ${c.answers.join(' / ')}`);
  // every name and alias must come back as its own answer (in huge pools: every one a player is likely to type)
  q.answers.forEach(([name, tier, ...aliases], i) => {
    if (huge && tier === 4) return;
    for (const raw of [name, ...aliases]) {
      const r = matchAnswer(index, raw);
      if (r.status !== 'match' || (r.index !== i && !(huge && r.tier <= tier))) {
        errors.push(`typing "${raw}" should give "${name}" but gives ${r.status === 'match' ? `"${r.name}"` : r.status}`);
      }
    }
  });
  for (const no of [...(q.rejects ?? []), ...(q.tooVague ?? [])]) {
    const r = matchAnswer(index, no);
    if (r.status === 'match') errors.push(`"${no}" must not be accepted, but reads as "${r.name}"`);
  }
  return { errors, warnings };
}

const only = process.argv.slice(2);
const all = loadBank();
let failed = 0;
let total = 0;
mkdirSync(OUT, { recursive: true });
for (const q of all) {
  total += q.answers.length;
  if (only.length && !only.includes(q.id)) continue;
  const { errors, warnings } = check(q);
  failed += errors.length;
  if (errors.length || warnings.length) {
    console.log(`${errors.length ? '✗' : '!'} ${q.id} (${q.answers.length} answers)`);
    for (const e of errors.slice(0, 25)) console.log(`    error: ${e}`);
    if (errors.length > 25) console.log(`    …and ${errors.length - 25} more`);
    for (const w of warnings) console.log(`    note: ${w}`);
  }
  writeFileSync(resolve(OUT, `${q.id}.json`), JSON.stringify(q));
}

const ids = new Set(all.map((q) => q.id));
for (const f of readdirSync(OUT)) if (!ids.has(f.slice(0, -5))) rmSync(resolve(OUT, f));
writeFileSync(resolve(OUT, 'index.json'), JSON.stringify([...ids].sort()));

const plan = JSON.parse(readFileSync(resolve(ROOT, 'src/data/schedule.json'), 'utf8')) as { days: string[][] };
const used = new Map<string, number>();
plan.days.forEach((day, n) => {
  const fail = (m: string) => {
    failed++;
    console.log(`✗ schedule, day ${n}: ${m}`);
  };
  if (day.length !== QUESTIONS_PER_DAY) fail(`has ${day.length} questions`);
  for (const id of day) {
    if (!ids.has(id)) fail(`"${id}" is not in the bank`);
    if (used.has(id)) fail(`"${id}" was already asked on day ${used.get(id)}`);
    used.set(id, n);
  }
});

const spare = [...ids].filter((id) => !used.has(id));
console.log(`${all.length} questions, ${total.toLocaleString('en-US')} answers, ${plan.days.length} days planned${spare.length ? `, ${spare.length} unscheduled` : ''}. ${failed} errors.`);
if (failed) process.exit(1);
