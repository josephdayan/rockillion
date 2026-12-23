/**
 * Checks a list of real answers against a question as it is played, and prints the ones the game
 * would turn away: the test that a pool is complete.
 *
 *   npm run check -- <question id> <file>
 *
 * The file has one answer per line, `Name | alias | alias`, with `#` starting a comment.
 * With --aliases it also prints names that only got through by typo correction, or that landed elsewhere.
 */
import { readFileSync } from 'node:fs';
import { buildIndex, matchAnswer } from '../src/game/matcher';
import { loadQuestion } from './bank';

const [id, file] = process.argv.slice(2).filter((a) => !a.startsWith('--'));
const { index } = buildIndex(loadQuestion(id));

const missing: string[][] = [];
const misread: string[] = [];
let total = 0;
for (const raw of readFileSync(file, 'utf8').split('\n')) {
  const line = raw.replace(/\s+#.*$/, '').trim();
  if (!line || line.startsWith('#')) continue;
  const names = line.split('|').map((s) => s.trim()).filter(Boolean);
  if (!names.length) continue;
  total++;
  const results = names.map((n) => matchAnswer(index, n));
  const hits = results.filter((r) => r.status === 'match' && r.via !== 'typo');
  if (!hits.length) { missing.push(names); continue; }
  // aliases of one answer that land on different answers, or only by typo-correction, deserve a look
  const landed = new Set(hits.map((r) => (r.status === 'match' ? r.name : '')));
  const loose = names.filter((_, i) => results[i].status !== 'match' || (results[i] as { via: string }).via === 'typo');
  if (landed.size > 1 || loose.length) misread.push(`${names[0]}: ${names.map((n, i) => { const r = results[i]; return `${n} → ${r.status === 'match' ? `${r.name}${r.via === 'exact' ? '' : ` (${r.via})`}` : r.status}`; }).join(' · ')}`);
}
console.log(`${id}: ${total} candidates, ${missing.length} not accepted, ${misread.length} with a name that lands elsewhere or needs correcting`);
for (const m of missing) console.log('  ✗ ' + m.join(' | '));
if (process.argv.includes('--aliases')) for (const m of misread) console.log('  ~ ' + m);
