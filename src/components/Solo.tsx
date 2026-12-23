import { useEffect, useRef } from 'react';
import type { Grade } from '../game/scoring';
import { DEPTHS, TIER_ORDER, formatPoints } from '../game/scoring';
import { prefersReducedMotion } from '../hooks';

/**
 * The solo: a full-screen LED level meter. The answer plays, the columns climb through the five
 * levels and the camera rides up with the loudest one; each lamp has the colour of the level it
 * sits in, so the wall of light turns from white to red on the way to eleven.
 *
 * World units: each level is 100 units tall (Greatest Hit 0-100 … Rockillion 400-500).
 */

const BAND = 100;
const LAMP = 5; // units per lamp, gap included
const COLUMN = 34; // px per column, gap included
const COLORS = ['#5b564f', '#efe3c4', '#58a6e8', '#56c271', '#f2952f', '#ff3b2f'];
const FONT = "'Big Shoulders Variable', 'Arial Narrow', sans-serif";

function rng(seedText: string) {
  let h = 2166136261;
  for (let i = 0; i < seedText.length; i++) h = Math.imul(h ^ seedText.charCodeAt(i), 16777619);
  let a = h >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Where the solo peaks: inside the band of the level reached, a little different for every answer. */
export function soloHeight(grade: Grade, seed: string): number {
  if (grade === 0) return 0;
  return (grade - 1) * BAND + 30 + rng(seed + 'h')() * 50;
}

interface Props {
  grade: Grade;
  /** 0 → 1, how far through the solo we are */
  progress: number;
  seed: string;
  answer: string;
  width: number;
  height: number;
}

export function Solo({ grade, progress, seed, answer, width, height }: Props) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const progressRef = useRef(progress);
  progressRef.current = progress;

  useEffect(() => {
    const canvas = canvasRef.current;
    const ctx = canvas?.getContext('2d');
    if (!canvas || !ctx) return;
    const ratio = Math.min(2, window.devicePixelRatio || 1);
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);

    const peak = soloHeight(grade, seed);
    const scale = (height * 0.6) / BAND; // one level is most of a screen
    const rand = rng(seed);
    const count = Math.max(9, Math.min(33, Math.floor(width / COLUMN))) | 1;
    const pitch = width / count;
    const middle = (count - 1) / 2;
    const columns = Array.from({ length: count }, (_, i) => ({
      // the middle column carries the level, the rest fall away towards the edges
      share: i === middle ? 1 : 1 - 0.1 * Math.pow(Math.abs(i - middle) / middle, 1.4) - rand() * 0.05,
      speed: 5 + rand() * 9,
      phase: rand() * Math.PI * 2,
      cap: 0,
    }));
    const still = prefersReducedMotion();

    const draw = (ms: number) => {
      const p = progressRef.current;
      const t = still ? 0 : ms / 1000;
      const level = peak * p;
      const y = (h: number) => height * 0.5 + (level - h) * scale;
      ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
      ctx.clearRect(0, 0, width, height);

      for (const tier of TIER_ORDER) {
        const line = y((tier - 1) * BAND);
        if (line < -60 || line > height + 60) continue;
        const passed = grade > 0 && level >= (tier - 1) * BAND;
        ctx.globalAlpha = passed ? 0.95 : 0.4;
        ctx.fillStyle = COLORS[tier];
        ctx.fillRect(0, line, width, 2);
      }

      const bounce = p >= 1 ? 9 : 16;
      const lampHeight = LAMP * scale;
      columns.forEach((c, i) => {
        const wobble = 0.5 + 0.5 * Math.sin(t * c.speed + c.phase);
        const h = grade === 0 ? 2 + wobble * 5 * (1 - p) : i === middle ? level : Math.max(2, level * c.share - wobble * bounce);
        const lit = Math.max(1, Math.round(h / LAMP));
        c.cap = Math.max(lit, c.cap - 0.12);
        const x = i * pitch + 3;
        const from = Math.max(0, Math.floor((level - (height * 0.55) / scale) / LAMP));
        const to = Math.ceil((level + (height * 0.55) / scale) / LAMP);
        for (let n = from; n <= to && n < (5 * BAND) / LAMP; n++) {
          const on = n < lit || n === Math.floor(c.cap);
          ctx.globalAlpha = on ? (n === lit - 1 ? 1 : 0.82) : 0.07;
          ctx.fillStyle = COLORS[grade === 0 ? 0 : Math.min(5, Math.floor((n * LAMP) / BAND) + 1)];
          ctx.fillRect(x, y((n + 1) * LAMP) + 2, pitch - 6, lampHeight - 4);
        }
      });

      // level names sit on top of the lamps, so they stay readable as they pass
      ctx.textBaseline = 'alphabetic';
      ctx.lineJoin = 'round';
      ctx.lineWidth = 7;
      ctx.strokeStyle = '#0d0b0a';
      const label = (text: string, x: number, at: number, size: number, color: string, align: CanvasTextAlign) => {
        ctx.font = `800 ${size}px ${FONT}`;
        ctx.textAlign = align;
        ctx.strokeText(text, x, at);
        ctx.fillStyle = color;
        ctx.fillText(text, x, at);
      };
      for (const tier of TIER_ORDER) {
        const line = y((tier - 1) * BAND);
        if (line < -10 || line > height + 60) continue;
        // the "Next question" button takes the bottom of the screen once the needle has landed
        if (p >= 1 && line > height - 110) continue;
        ctx.globalAlpha = grade > 0 && level >= (tier - 1) * BAND ? 1 : 0.6;
        label(DEPTHS[tier].name, 14, line - 10, 28, COLORS[tier], 'left');
        label(`${formatPoints(DEPTHS[tier].points)} pts`, width - 14, line - 10, 22, COLORS[tier], 'right');
      }
      ctx.globalAlpha = 1;
      if (p < 1) label(answer.length > 24 ? answer.slice(0, 23) + '…' : answer, width / 2, y(level) - 16, 30, '#fff8e6', 'center');
    };

    let frame = 0;
    const loop = (ms: number) => {
      draw(ms);
      frame = requestAnimationFrame(loop);
    };
    frame = requestAnimationFrame(loop);
    return () => cancelAnimationFrame(frame);
  }, [grade, seed, answer, width, height]);

  return <canvas ref={canvasRef} className="solo__meter" style={{ width, height }} aria-hidden="true" />;
}
