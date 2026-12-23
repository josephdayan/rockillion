import type { ReactNode } from 'react';
import { useEffect, useRef } from 'react';
import type { Grade } from '../game/scoring';
import { DEPTHS, TIER_ORDER, formatPoints } from '../game/scoring';
import { useEscape } from '../hooks';

/** The wordmark: the front of an amp, with every knob on eleven. */
export function Badge({ size = 'md' }: { size?: 'sm' | 'md' | 'lg' }) {
  return (
    <span className={`amp amp--${size}`} role="img" aria-label="Rockillion">
      <span className="amp__name" aria-hidden="true">
        Rockillion
      </span>
      {size === 'lg' && (
        <span className="amp__panel" aria-hidden="true">
          <span className="amp__lamp" />
          {['Gain', 'Bass', 'Mid', 'Treble', 'Volume'].map((knob) => (
            <span key={knob} className="amp__knob">
              <i />
              {knob}
            </span>
          ))}
        </span>
      )}
    </span>
  );
}

/** Coloured label for a level: "B-SIDE". */
export function DepthTag({ grade, withPoints = false }: { grade: Grade; withPoints?: boolean }) {
  const d = DEPTHS[grade];
  return (
    <span className={`tag tag--${grade}`}>
      <span className="tag__dot" aria-hidden="true" />
      {d.name}
      {withPoints && <span className="tag__pts">+{formatPoints(d.points)}</span>}
    </span>
  );
}

/** Seven lamps: one per question, lit in the colour of the level reached. */
export function Pips({ grades, total, current }: { grades: Grade[]; total: number; current?: number }) {
  return (
    <span className="pips" role="img" aria-label={`${grades.length} of ${total} answered`}>
      {Array.from({ length: total }, (_, i) => (
        <span
          key={i}
          className={`pip ${i < grades.length ? `pip--${grades[i]}` : ''} ${i === current ? 'pip--live' : ''}`}
        />
      ))}
    </span>
  );
}

/** The five levels as a meter: the rarer the answer, the more lamps light up. */
export function Levels() {
  return (
    <ol className="levels">
      {[...TIER_ORDER].reverse().map((t) => (
        <li key={t} className={`level level--${t}`}>
          <span className="level__name">{DEPTHS[t].name}</span>
          <span className="level__lamps" aria-hidden="true">
            {Array.from({ length: 11 }, (_, i) => (
              <i key={i} className={i < DEPTHS[t].volume ? 'is-on' : undefined} />
            ))}
          </span>
          <span className="level__pts">{formatPoints(DEPTHS[t].points)}</span>
        </li>
      ))}
    </ol>
  );
}

export function Modal({ title, onClose, children }: { title: string; onClose: () => void; children: ReactNode }) {
  const ref = useRef<HTMLDivElement>(null);
  useEscape(onClose);
  useEffect(() => {
    const previous = document.activeElement as HTMLElement | null;
    ref.current?.focus();
    return () => previous?.focus?.();
  }, []);
  return (
    <div className="scrim" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <div className="modal" role="dialog" aria-modal="true" aria-label={title} tabIndex={-1} ref={ref}>
        <header className="modal__head">
          <h2>{title}</h2>
          <button className="iconbtn" onClick={onClose} aria-label="Close">
            <Icon name="close" />
          </button>
        </header>
        <div className="modal__body">{children}</div>
      </div>
    </div>
  );
}

const PATHS: Record<string, ReactNode> = {
  help: (
    <>
      <circle cx="12" cy="12" r="9" />
      <path d="M9.5 9.2a2.6 2.6 0 0 1 5 .9c0 1.7-2.5 2.2-2.5 3.9" />
      <path d="M12 17.2v.1" />
    </>
  ),
  stats: <path d="M5 20V10M12 20V4M19 20v-7" />,
  archive: (
    <>
      <rect x="3.5" y="5" width="17" height="15" rx="2" />
      <path d="M3.5 10h17M8 3v4M16 3v4" />
    </>
  ),
  close: <path d="M6 6l12 12M18 6L6 18" />,
  lock: (
    <>
      <rect x="5" y="11" width="14" height="9" rx="2" />
      <path d="M8 11V8a4 4 0 0 1 8 0v3" />
    </>
  ),
  arrow: <path d="M5 12h14M13 6l6 6-6 6" />,
  share: <path d="M12 15V4M8 8l4-4 4 4M5 13v5a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-5" />,
  check: <path d="M5 12.5l4.5 4.5L19 7.5" />,
};

export function Icon({ name }: { name: keyof typeof PATHS }) {
  return (
    <svg
      className="icon"
      viewBox="0 0 24 24"
      width="20"
      height="20"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      {PATHS[name]}
    </svg>
  );
}
