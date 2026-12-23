import { ARCHIVE_DAYS, ARCHIVE_PRICE, QUESTIONS_PER_DAY, SECONDS_PER_QUESTION } from '../game/config';
import { dateOfDay, formatCountdown, formatLongDate, msUntilNextDay } from '../game/dates';
import { feedbackEnabled } from '../game/misslog';
import { formatPoints, score } from '../game/scoring';
import type { Play, Stats } from '../game/storage';
import { AdSlot } from '../ads/AdSlot';
import { hrefFor, useNow } from '../hooks';
import { Badge, Icon, Levels, Pips } from './Bits';

interface Props {
  today: number;
  play: Play | undefined;
  stats: Stats;
  ready: boolean;
  unlocked: boolean;
  onStart: () => void;
  onHowTo: () => void;
  onIdea: () => void;
}

export function Home({ today, play, stats, ready, unlocked, onStart, onHowTo, onIdea }: Props) {
  const now = useNow();
  const finished = play?.finishedAt != null;
  const grades = play?.picks.map((p) => p.grade) ?? [];
  const points = score(grades);

  return (
    <main className="home">
      <div className="home__mark">
        <Badge size="lg" />
      </div>
      <p className="eyebrow eyebrow--stack">
        <span>Daily challenge</span>
        <span>{formatLongDate(dateOfDay(today))}</span>
      </p>

      {!finished ? (
        <>
          <h1 className="home__pitch">
            {QUESTIONS_PER_DAY} questions. {SECONDS_PER_QUESTION} seconds each. The rarer your answer, the louder it
            plays.
          </h1>
          {play ? (
            <div className="total">
              <span className="total__num">{formatPoints(points)}</span>
              <span className="label">points so far</span>
              <Pips grades={grades} total={QUESTIONS_PER_DAY} />
            </div>
          ) : (
            <div className="home__levels">
              <Levels />
            </div>
          )}
          <button className="btn btn--hot btn--xl" onClick={onStart} disabled={!ready}>
            {!ready ? 'Loading…' : play ? 'Keep playing' : 'Play today’s challenge'}
            {ready && <Icon name="arrow" />}
          </button>
          <div className="home__links">
            <button className="linkbtn" onClick={onHowTo}>
              How it works
            </button>
            {feedbackEnabled && (
              <button className="linkbtn" onClick={onIdea}>
                Submit a question
              </button>
            )}
          </div>
        </>
      ) : (
        <>
          <h1 className="home__pitch">Done for today. Come back tomorrow for a new set.</h1>
          <div className="total">
            <span className="total__num total__num--hot">{formatPoints(points)}</span>
            <span className="label">points</span>
            <Pips grades={grades} total={QUESTIONS_PER_DAY} />
          </div>
          <a className="btn btn--hot btn--xl" href={hrefFor({ name: 'play', day: today })}>
            See your results <Icon name="arrow" />
          </a>
          <p className="countdown">
            Next challenge in <b>{formatCountdown(msUntilNextDay(new Date(now)))}</b>
          </p>
          {feedbackEnabled && (
            <button className="linkbtn" onClick={onIdea}>
              Got a question idea? Submit it
            </button>
          )}
        </>
      )}

      <div className="home__foot">
        {stats.played > 0 && (
          <div className="mini-stats">
            <div>
              <b>{stats.streak}</b>
              <span>day streak</span>
            </div>
            <div>
              <b>{stats.played}</b>
              <span>played</span>
            </div>
            <div>
              <b>{formatPoints(stats.bestScore)}</b>
              <span>best score</span>
            </div>
          </div>
        )}
        {today > 0 && (
          <a className="archive-teaser" href={hrefFor({ name: 'archive' })}>
            <Icon name={unlocked ? 'archive' : 'lock'} />
            <span>
              <b>The archive</b>
              {unlocked
                ? `The last ${Math.min(today, ARCHIVE_DAYS)} days, yours to play`
                : `Play the last ${Math.min(today, ARCHIVE_DAYS)} days · ${ARCHIVE_PRICE}`}
            </span>
            <Icon name="arrow" />
          </a>
        )}
        <AdSlot placement="home" hidden={unlocked} />
      </div>
    </main>
  );
}
