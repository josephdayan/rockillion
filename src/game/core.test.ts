import { describe, expect, it } from 'vitest';
import { dateOfDay, dayIndex, formatCountdown } from './dates';
import { formatPoints, score } from './scoring';
import { questionIdsForDay } from './schedule';
import { shareText } from './share';
import type { Play, Save } from './storage';
import { computeStats, renumber } from './storage';

describe('scoring', () => {
  it('adds up points by level', () => {
    expect(score([])).toBe(0);
    expect(score([1])).toBe(10);
    expect(score([4, 0, 5])).toBe(200);
    expect(score([5, 5, 5, 5, 5, 5, 5])).toBe(840);
    expect(score([0, 0, 0, 0, 0, 0, 0])).toBe(0);
    expect(score([1, 2, 3, 4, 5])).toBe(300);
    expect(formatPoints(1750)).toBe('1,750');
  });
});

describe('dates', () => {
  it('counts days from launch in local time', () => {
    expect(dayIndex(new Date(2026, 10, 12, 0, 0, 1), '2026-11-12')).toBe(0);
    expect(dayIndex(new Date(2026, 10, 12, 23, 59, 59), '2026-11-12')).toBe(0);
    expect(dayIndex(new Date(2026, 10, 13, 0, 0, 0), '2026-11-12')).toBe(1);
    expect(dayIndex(new Date(2027, 2, 29, 12), '2026-11-12')).toBe(137);
    expect(dayIndex(new Date(2026, 5, 1), '2026-11-12')).toBe(0);
    expect(dateOfDay(137, '2026-11-12').getDate()).toBe(29);
    expect(formatCountdown(3_723_000)).toBe('01:02:03');
  });
});

describe('saves from before the archive days', () => {
  it('keeps every game on its date', () => {
    const play = { day: 4, mode: 'daily', qids: [], picks: [], live: null, startedAt: 1, finishedAt: 2 } as Play;
    const save = renumber({ v: 1, plays: { 3: { ...play, day: 3 }, 4: play }, unlock: null, seenIntro: true });
    expect(Object.keys(save.plays)).toEqual(['33', '34']);
    expect(dateOfDay(save.plays[34].day)).toEqual(new Date(2026, 11, 23));
    expect(computeStats(save, 34).streak).toBe(2);
  });
});

describe('schedule', () => {
  it('deals seven distinct available questions, the same ones every time', () => {
    const ids = Array.from({ length: 30 }, (_, i) => `q-${i}`);
    for (const day of [0, 1, 99, 5000]) {
      const dealt = questionIdsForDay(day, ids);
      expect(dealt).toHaveLength(7);
      expect(new Set(dealt).size).toBe(7);
      expect(dealt.every((id) => ids.includes(id))).toBe(true);
      expect(questionIdsForDay(day, ids)).toEqual(dealt);
    }
  });
});

describe('share + stats', () => {
  it('builds the share card', () => {
    const text = shareText(14, [1, 2, 0, 5, 4, 3, 2]);
    expect(text.split('\n').slice(1, 3)).toEqual(['330 pts', '⬜🟦⬛🟥🟧🟩🟦']);
    expect(text).toMatch(/^ROCKILLION · /);
  });
  it('tracks streaks from daily plays only', () => {
    const play = (day: number, mode: Play['mode'] = 'daily', done = true): Play => ({
      day,
      mode,
      qids: [],
      picks: [{ qid: 'x', answer: 'A', grade: 5, typed: 'a', corrected: false, ms: 1000 }],
      live: null,
      startedAt: 0,
      finishedAt: done ? 1 : null,
    });
    const save: Save = {
      v: 1,
      unlock: null,
      seenIntro: true,
      plays: { 3: play(3), 4: play(4), 5: play(5), 7: play(7), 8: play(8), 2: play(2, 'archive'), 9: play(9, 'daily', false) },
    };
    expect(computeStats(save, 8)).toMatchObject({ played: 5, streak: 2, bestStreak: 3, bestScore: 120 });
    expect(computeStats(save, 9).streak).toBe(2);
    expect(computeStats(save, 10).streak).toBe(0);
  });
});
