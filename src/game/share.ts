import { SHARE_URL } from './config';
import { dateOfDay } from './dates';
import type { Grade } from './scoring';
import { DEPTHS, formatPoints, score } from './scoring';

export function shareText(day: number, grades: Grade[]): string {
  const date = dateOfDay(day).toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
  return [
    `ROCKILLION · ${date}`,
    `${formatPoints(score(grades))} pts`,
    grades.map((g) => DEPTHS[g].emoji).join(''),
    SHARE_URL,
  ]
    .filter(Boolean)
    .join('\n');
}

/** Native share sheet on phones, clipboard elsewhere. Resolves to what happened. */
export async function share(text: string): Promise<'shared' | 'copied' | 'failed'> {
  const touch = typeof navigator !== 'undefined' && navigator.maxTouchPoints > 0;
  if (touch && typeof navigator.share === 'function') {
    try {
      await navigator.share({ text });
      return 'shared';
    } catch (e) {
      if (e instanceof DOMException && e.name === 'AbortError') return 'failed';
    }
  }
  try {
    await navigator.clipboard.writeText(text);
    return 'copied';
  } catch {
    return 'failed';
  }
}
