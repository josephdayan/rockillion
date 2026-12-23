import { useState } from 'react';
import type { QuestionDef } from '../data/types';
import { ARCHIVE_PRICE } from '../game/config';
import { boardFor } from '../game/engine';
import { dateOfDay, formatCountdown, formatLongDate, msUntilNextDay, pastDays } from '../game/dates';
import type { Grade } from '../game/scoring';
import { DEPTHS, TIER_ORDER, formatPoints, score } from '../game/scoring';
import { share, shareText } from '../game/share';
import type { Play } from '../game/storage';
import { AdSlot } from '../ads/AdSlot';
import { hrefFor, useCountUp, useNow } from '../hooks';
import { DepthTag, Icon } from './Bits';

interface Props {
  day: number;
  today: number;
  play: Play;
  questions: QuestionDef[];
  unlocked: boolean;
  onToast: (text: string) => void;
}

/** Where each of the seven answers came to rest: one column per question, one row per level. */
function LevelMap({ grades }: { grades: Grade[] }) {
  return (
    <div className="card map" role="img" aria-label="How loud each of your answers played">
      {[...TIER_ORDER].reverse().map((t) => (
        <div key={t} className={`map__row map__row--${t}`}>
          <span className="map__name">{DEPTHS[t].name}</span>
          {grades.map((g, i) => (
            <span key={i} className="map__cell">
              {g >= t && <span className={`lamp ${g === t ? 'lamp--peak' : ''}`} />}
            </span>
          ))}
        </div>
      ))}
      <div className="map__row map__row--head">
        <span className="map__name" />
        {grades.map((g, i) => (
          <span key={i} className={`map__cell ${g === 0 ? 'map__cell--dud' : ''}`}>
            {i + 1}
          </span>
        ))}
      </div>
    </div>
  );
}

/** Every accepted answer to one question, grouped by level. Shown only once the day is over. */
function Board({ q, picked, grade }: { q: QuestionDef; picked: string | null; grade: Grade }) {
  const rows = boardFor(q, picked, 6);
  return (
    <div className="board">
      <div className="board__head">
        <span className="label">The crate</span>
        <span className="board__count">{formatPoints(q.answers.length)} accepted answers</span>
      </div>
      <ol className="board__rows">
        {[...TIER_ORDER].reverse().map((tier) => {
          const row = rows.find((r) => r.tier === tier)!;
          if (row.total === 0) return null;
          const mine = grade === tier;
          return (
            <li key={tier} className={`board__row ${mine ? 'board__row--mine' : ''}`}>
              <div className="board__tier">
                <DepthTag grade={tier} />
                <span className="board__pct">{formatPoints(DEPTHS[tier].points)} pts</span>
              </div>
              <p className="board__names">
                {row.examples.map((name, i) => (
                  <span key={name} className={mine && name === picked ? 'board__you' : undefined}>
                    {i > 0 && <span className="board__sep"> · </span>}
                    {name}
                  </span>
                ))}
                {row.total > row.examples.length && <span className="board__more"> +{formatPoints(row.total - row.examples.length)} more</span>}
              </p>
            </li>
          );
        })}
      </ol>
      {q.asOf && <p className="board__asof">List as of {q.asOf}.</p>}
    </div>
  );
}

export function Results({ day, today, play, questions, unlocked, onToast }: Props) {
  const now = useNow();
  const grades = play.picks.map((p) => p.grade);
  const points = score(grades);
  const shown = useCountUp(0, points, 1400, 200);
  const [copied, setCopied] = useState(false);
  const deepest = Math.max(0, ...grades) as Grade;

  const onShare = async () => {
    const result = await share(shareText(day, grades));
    if (result === 'copied') {
      setCopied(true);
      onToast('Result copied — paste it anywhere.');
      window.setTimeout(() => setCopied(false), 2500);
    } else if (result === 'failed') {
      onToast('Could not share from this browser.');
    }
  };

  return (
    <main className="results">
      <p className="eyebrow eyebrow--stack">
        <span>Results</span>
        <span>{formatLongDate(dateOfDay(day))}</span>
      </p>
      <div className="total total--final">
        <span className="total__num total__num--hot">{formatPoints(shown)}</span>
        <span className="label">points</span>
      </div>
      <p className="results__line">
        {deepest === 0 ? (
          'Nothing landed today. Tomorrow is a new set.'
        ) : (
          <>
            Loudest answer: <DepthTag grade={deepest} />
          </>
        )}
      </p>

      <LevelMap grades={grades} />

      <button className="btn btn--hot btn--xl" onClick={onShare}>
        {copied ? 'Copied' : 'Share your score'} <Icon name={copied ? 'check' : 'share'} />
      </button>

      <p className="label results__hint">Tap a question to see what else counted</p>
      <ol className="blotter" aria-label="Your seven answers">
        {play.picks.map((pick, i) => {
          const q = questions[i];
          return (
            <li key={pick.qid} className="card">
              <details>
                <summary className="blotter__row">
                  <span className="blotter__n">{i + 1}</span>
                  <div className="blotter__body">
                    <span className="blotter__q">{q?.prompt ?? ''}</span>
                    <span className="blotter__a">
                      {pick.answer ?? 'No answer'} <DepthTag grade={pick.grade} />
                    </span>
                  </div>
                  <b className="blotter__pts">+{formatPoints(DEPTHS[pick.grade].points)}</b>
                </summary>
                {q && <Board q={q} picked={pick.answer} grade={pick.grade} />}
              </details>
            </li>
          );
        })}
      </ol>

      <AdSlot placement="results" hidden={unlocked} />

      {day === today ? (
        <p className="countdown">
          Next challenge in <b>{formatCountdown(msUntilNextDay(new Date(now)))}</b>
        </p>
      ) : (
        <a className="btn btn--line" href={hrefFor({ name: 'play', day: today })}>
          Today’s challenge <Icon name="arrow" />
        </a>
      )}

      {today > 0 && (
        <a className="archive-teaser" href={hrefFor({ name: 'archive' })}>
          <Icon name={unlocked ? 'archive' : 'lock'} />
          <span>
            <b>Keep playing</b>
            {unlocked ? `The last ${pastDays(today)} days are in your archive` : `Play the last ${pastDays(today)} days for ${ARCHIVE_PRICE}`}
          </span>
          <Icon name="arrow" />
        </a>
      )}
    </main>
  );
}
