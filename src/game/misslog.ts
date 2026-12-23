/**
 * Reports answers the game turned away, so correct ones missing from the bank
 * can be found and added. Fire-and-forget: it never blocks or breaks play, and
 * is off until VITE_SUPABASE_URL and VITE_SUPABASE_KEY point at Rockillion's own Supabase project.
 *
 * Only the question id, the typed text and the reason are sent — nothing about the player.
 */
// The publishable key is meant to ship in the browser; the table only accepts inserts.
const URL_ = (import.meta.env?.VITE_SUPABASE_URL as string | undefined) ?? '';
const KEY = (import.meta.env?.VITE_SUPABASE_KEY as string | undefined) ?? '';

/** Whether there is anywhere to send misses and question ideas. */
export const feedbackEnabled = !!URL_ && !!KEY;

const sent = new Set<string>();

export function logMiss(qid: string, typed: string, reason: 'unknown' | 'known-wrong' | 'ambiguous'): void {
  const text = typed.trim().slice(0, 80);
  if (!URL_ || !KEY || !text) return;
  const id = `${qid}\u0000${text.toLowerCase()}`;
  if (sent.has(id) || sent.size > 200) return;
  sent.add(id);
  try {
    void fetch(`${URL_.replace(/\/$/, '')}/rest/v1/misses`, {
      method: 'POST',
      headers: { apikey: KEY, Authorization: `Bearer ${KEY}`, 'Content-Type': 'application/json', Prefer: 'return=minimal' },
      body: JSON.stringify({ qid, typed: text, reason }),
      keepalive: true,
    }).catch(() => {});
  } catch {
    // logging must never affect the game
  }
}

/**
 * Sends a player's idea for a question to the review queue (table question_ideas, insert-only).
 * Resolves true when the server took it.
 */
export async function submitIdea(question: string, answers: string): Promise<boolean> {
  const q = question.trim().slice(0, 200);
  const a = answers.trim().slice(0, 500);
  if (!feedbackEnabled || q.length < 5) return false;
  try {
    const res = await fetch(`${URL_.replace(/\/$/, '')}/rest/v1/question_ideas`, {
      method: 'POST',
      headers: { apikey: KEY, Authorization: `Bearer ${KEY}`, 'Content-Type': 'application/json', Prefer: 'return=minimal' },
      body: JSON.stringify({ question: q, answers: a || null }),
    });
    return res.ok;
  } catch {
    return false;
  }
}
