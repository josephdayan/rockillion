import { ARCHIVE_DAYS, ARCHIVE_PRICE } from '../game/config';
import { dateOfDay, formatShortDate } from '../game/dates';
import { formatPoints, score } from '../game/scoring';
import type { Save } from '../game/storage';
import { hrefFor } from '../hooks';
import { Icon, Pips } from './Bits';
import { QUESTIONS_PER_DAY } from '../game/config';

interface Props {
  today: number;
  save: Save;
  unlocked: boolean;
  onLocked: () => void;
}

export function Archive({ today, save, unlocked, onLocked }: Props) {
  const days = Array.from({ length: Math.min(today, ARCHIVE_DAYS) }, (_, i) => today - 1 - i);

  return (
    <main className="archive">
      <p className="eyebrow eyebrow--left">
        <span>The archive</span>
      </p>
      <h1 className="archive__title">The last {ARCHIVE_DAYS} days.</h1>

      {!unlocked && (
        <div className="card upsell">
          <div>
            <strong>Unlock the full archive</strong>
            <span>
              Replay any of the last {ARCHIVE_DAYS} days, every day. {ARCHIVE_PRICE}, once. Archive games never touch
              your daily streak.
            </span>
          </div>
          <button className="btn btn--hot" onClick={onLocked}>
            Unlock · {ARCHIVE_PRICE}
          </button>
        </div>
      )}

      {days.length === 0 ? (
        <p className="empty">Nothing here yet — the first set is still being played. Come back tomorrow.</p>
      ) : (
        <ul className="daylist">
          {days.map((day) => {
            const play = save.plays[day];
            const done = play?.finishedAt != null;
            const grades = play?.picks.map((p) => p.grade) ?? [];
            const points = score(grades);
            const open = unlocked || done;
            const inner = (
              <>
                <span className="daylist__body">
                  <b>{formatShortDate(dateOfDay(day))}</b>
                  {done ? (
                    <span>{formatPoints(points)} pts</span>
                  ) : play ? (
                    <span>In progress</span>
                  ) : (
                    <span>Not played</span>
                  )}
                </span>
                {play ? <Pips grades={grades} total={QUESTIONS_PER_DAY} /> : null}
                <Icon name={open ? 'arrow' : 'lock'} />
              </>
            );
            return (
              <li key={day}>
                {open ? (
                  <a className="daylist__row" href={hrefFor({ name: 'play', day })}>
                    {inner}
                  </a>
                ) : (
                  <button className="daylist__row daylist__row--locked" onClick={onLocked}>
                    {inner}
                  </button>
                )}
              </li>
            );
          })}
        </ul>
      )}
    </main>
  );
}
