import { useEffect, useRef, useState } from 'react';
import { dateOfDay, dayIndex } from './game/dates';

export type Route = { name: 'home' } | { name: 'archive' } | { name: 'play'; day: number };

function parse(hash: string): Route {
  const parts = hash.replace(/^#\/?/, '').split('/').filter(Boolean);
  if (parts[0] === 'archive') return { name: 'archive' };
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(parts[1] ?? '');
  if (parts[0] === 'play' && m) return { name: 'play', day: dayIndex(new Date(+m[1], +m[2] - 1, +m[3])) };
  return { name: 'home' };
}

export function hrefFor(route: Route): string {
  if (route.name === 'archive') return '#/archive';
  if (route.name === 'play') {
    const d = dateOfDay(route.day);
    const pad = (n: number) => String(n).padStart(2, '0');
    return `#/play/${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
  }
  return '#/';
}

export function navigate(route: Route): void {
  window.location.hash = hrefFor(route);
}

export function useRoute(): Route {
  const [route, setRoute] = useState<Route>(() => parse(window.location.hash));
  useEffect(() => {
    const on = () => {
      setRoute(parse(window.location.hash));
      window.scrollTo(0, 0);
    };
    window.addEventListener('hashchange', on);
    return () => window.removeEventListener('hashchange', on);
  }, []);
  return route;
}

/** Re-renders once a second with the current time. */
export function useNow(intervalMs = 1000): number {
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const id = window.setInterval(() => setNow(Date.now()), intervalMs);
    const onVisible = () => setNow(Date.now());
    document.addEventListener('visibilitychange', onVisible);
    return () => {
      window.clearInterval(id);
      document.removeEventListener('visibilitychange', onVisible);
    };
  }, [intervalMs]);
  return now;
}

const reducedMotion = () =>
  typeof window !== 'undefined' && window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;

/** Eases a number from `from` to `to` once on mount. */
export function useCountUp(from: number, to: number, ms = 900, delay = 0): number {
  const [value, setValue] = useState(reducedMotion() || from === to ? to : from);
  const frame = useRef(0);
  useEffect(() => {
    if (reducedMotion() || from === to) {
      setValue(to);
      return;
    }
    const start = performance.now() + delay;
    const tick = (t: number) => {
      const p = Math.min(1, Math.max(0, (t - start) / ms));
      const eased = 1 - Math.pow(1 - p, 3);
      setValue(from + (to - from) * eased);
      if (p < 1) frame.current = requestAnimationFrame(tick);
    };
    frame.current = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame.current);
  }, [from, to, ms, delay]);
  return value;
}

/** Follows `target`, easing from whatever is currently shown whenever it changes. */
export function useTween(target: number, ms = 350): number {
  const [value, setValue] = useState(target);
  const shown = useRef(target);
  useEffect(() => {
    const from = shown.current;
    if (reducedMotion() || from === target) {
      shown.current = target;
      setValue(target);
      return;
    }
    let frame = 0;
    const start = performance.now();
    const tick = (t: number) => {
      const p = Math.min(1, (t - start) / ms);
      const v = from + (target - from) * (1 - Math.pow(1 - p, 3));
      shown.current = v;
      setValue(v);
      if (p < 1) frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [target, ms]);
  return value;
}

export const prefersReducedMotion = reducedMotion;

export function useEscape(onEscape: () => void): void {
  useEffect(() => {
    const on = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onEscape();
    };
    window.addEventListener('keydown', on);
    return () => window.removeEventListener('keydown', on);
  }, [onEscape]);
}
