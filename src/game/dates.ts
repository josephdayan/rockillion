import { ARCHIVE_DAYS, LAUNCH_DATE } from './config';

const DAY_MS = 86_400_000;

function parseLocal(ymd: string): Date {
  const [y, m, d] = ymd.split('-').map(Number);
  return new Date(y, m - 1, d);
}

/** Whole local days between two dates, immune to daylight-saving shifts. */
function daysBetween(a: Date, b: Date): number {
  const ua = Date.UTC(a.getFullYear(), a.getMonth(), a.getDate());
  const ub = Date.UTC(b.getFullYear(), b.getMonth(), b.getDate());
  return Math.round((ub - ua) / DAY_MS);
}

/** 0 on launch day. The puzzle changes at the player's local midnight. */
export function dayIndex(now: Date = new Date(), launch: string = LAUNCH_DATE): number {
  return Math.max(0, daysBetween(parseLocal(launch), now));
}

/** How many past days can be played today. */
export const pastDays = (today: number): number => Math.min(today, ARCHIVE_DAYS);

export function dateOfDay(day: number, launch: string = LAUNCH_DATE): Date {
  const d = parseLocal(launch);
  d.setDate(d.getDate() + day);
  return d;
}

export function msUntilNextDay(now: Date = new Date()): number {
  const next = new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1);
  return next.getTime() - now.getTime();
}

export function formatLongDate(d: Date): string {
  return d.toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' });
}

export function formatShortDate(d: Date): string {
  return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
}

export function formatCountdown(ms: number): string {
  const s = Math.max(0, Math.floor(ms / 1000));
  const pad = (n: number) => String(n).padStart(2, '0');
  return `${pad(Math.floor(s / 3600))}:${pad(Math.floor((s % 3600) / 60))}:${pad(s % 60)}`;
}
