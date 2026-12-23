import { ARCHIVE_PRICE, PAYMENT_LINK, QUESTIONS_PER_DAY, SECONDS_PER_QUESTION } from '../game/config';
import { pastDays } from '../game/dates';
import type { Grade } from '../game/scoring';
import { DEPTHS, TIER_ORDER, formatPoints } from '../game/scoring';
import type { Stats } from '../game/storage';
import { adsEnabled } from '../ads/adsense';
import { useState } from 'react';
import { submitIdea } from '../game/misslog';
import { DepthTag, Modal } from './Bits';

export function HowTo({ onClose }: { onClose: () => void }) {
  return (
    <Modal title="How to play" onClose={onClose}>
      <ol className="steps">
        <li>
          <b>{QUESTIONS_PER_DAY} questions a day.</b> Each one starts “Name a…” and has dozens, hundreds or thousands of
          correct answers.
        </li>
        <li>
          <b>{SECONDS_PER_QUESTION} seconds each.</b> Type one answer and lock it in. A wrong guess costs nothing but
          time; keep trying until the clock runs out.
        </li>
        <li>
          <b>Rarer plays louder.</b> The answer everybody gives barely moves the needle. The one almost nobody would
          think of turns the amp up to 11: a Rockillion.
        </li>
      </ol>

      <table className="paytable">
        <thead>
          <tr>
            <th>Level</th>
            <th>Your answer is…</th>
            <th>Points</th>
          </tr>
        </thead>
        <tbody>
          {[...TIER_ORDER].reverse().map((t) => (
            <tr key={t}>
              <td>
                <DepthTag grade={t} />
              </td>
              <td>{t === 5 ? 'The one rarest answer in the crate' : DEPTHS[t].blurb}</td>
              <td className="num">{formatPoints(DEPTHS[t].points)}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <p className="fine">
        Spelling is forgiven: nicknames, short names, missing accents and typos all count (“Zepplin” reads as Led
        Zeppelin). If what you typed fits more than one answer, you’ll be asked to be more specific.
      </p>
      <p className="fine">“Rock” is meant in the widest sense, from Elvis and the Monkees to Nirvana and Greta Van Fleet. A new set opens every day at midnight, your time.</p>
      <button className="btn btn--hot btn--block" onClick={onClose}>
        Got it
      </button>
    </Modal>
  );
}

export function StatsModal({ stats, onClose }: { stats: Stats; onClose: () => void }) {
  const total = stats.grades.reduce((a, b) => a + b, 0);
  return (
    <Modal title="Your stats" onClose={onClose}>
      {stats.played === 0 ? (
        <p className="empty">Nothing yet. Finish today’s challenge and your record starts here.</p>
      ) : (
        <>
          <div className="statgrid">
            <div>
              <b>{stats.played}</b>
              <span>Played</span>
            </div>
            <div>
              <b>{stats.streak}</b>
              <span>Current streak</span>
            </div>
            <div>
              <b>{stats.bestStreak}</b>
              <span>Best streak</span>
            </div>
            <div>
              <b>{formatPoints(stats.bestScore)}</b>
              <span>Best score</span>
            </div>
            <div>
              <b>{formatPoints(stats.averageScore)}</b>
              <span>Average score</span>
            </div>
            <div>
              <b>{total ? Math.round(((total - stats.grades[0]) / total) * 100) : 0}%</b>
              <span>Answered</span>
            </div>
          </div>
          <p className="label mix__label">Where your answers landed</p>
          <ul className="mix">
            {([5, 4, 3, 2, 1, 0] as Grade[]).map((g) => (
              <li key={g}>
                <DepthTag grade={g} />
                <span className="mix__bar">
                  {stats.grades[g] > 0 && (
                    <span
                      className={`mix__fill mix__fill--${g}`}
                      style={{ width: `${(stats.grades[g] / total) * 100}%` }}
                    />
                  )}
                </span>
                <span className="num">{stats.grades[g]}</span>
              </li>
            ))}
          </ul>
        </>
      )}
      <p className="fine">Only the daily challenge counts here. Archive games are for practice.</p>
    </Modal>
  );
}

export function Paywall({
  today,
  onClose,
  onDevUnlock,
}: {
  today: number;
  onClose: () => void;
  onDevUnlock?: () => void;
}) {
  return (
    <Modal title="Unlock the archive" onClose={onClose}>
      <p className="paywall__price">
        {ARCHIVE_PRICE} <span>one-time</span>
      </p>
      <ul className="ticks">
        <li>Replay any of the last {pastDays(today)} days</li>
        <li>Every new challenge joins your archive the day after it runs</li>
        <li>No subscription. Archive games never affect your daily streak</li>
        {adsEnabled && <li>No more ads on this device</li>}
      </ul>
      {PAYMENT_LINK ? (
        <a className="btn btn--hot btn--block btn--xl" href={PAYMENT_LINK}>
          Unlock for {ARCHIVE_PRICE}
        </a>
      ) : (
        <button className="btn btn--hot btn--block btn--xl" disabled>
          Checkout opens soon
        </button>
      )}
      {onDevUnlock && (
        <button className="linkbtn" onClick={onDevUnlock}>
          Development build: unlock without paying
        </button>
      )}
      <p className="fine">
        Payment is handled by Stripe. The unlock is saved on this device; today’s challenge is always free.
      </p>
    </Modal>
  );
}

export function SubmitIdea({ onClose }: { onClose: () => void }) {
  const [question, setQuestion] = useState('');
  const [answers, setAnswers] = useState('');
  const [state, setState] = useState<'idle' | 'sending' | 'sent' | 'failed'>('idle');
  const ready = question.trim().length >= 5 && state !== 'sending';

  if (state === 'sent')
    return (
      <Modal title="Thanks!" onClose={onClose}>
        <p className="fine">Your idea is in. We read every one, and the best end up on the daily set.</p>
        <button className="btn btn--hot btn--block" onClick={onClose}>
          Back to the game
        </button>
      </Modal>
    );

  return (
    <Modal title="Submit a question" onClose={onClose}>
      <form
        className="idea"
        onSubmit={async (e) => {
          e.preventDefault();
          if (!ready) return;
          setState('sending');
          setState((await submitIdea(question, answers)) ? 'sent' : 'failed');
        }}
      >
        <p className="fine">
          Got a rock question with one obvious answer and plenty of obscure ones? Send it in.
        </p>
        <label className="idea__label">
          Your question
          <input
            className="idea__input"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            maxLength={200}
            placeholder="Name a…"
            autoFocus
          />
        </label>
        <label className="idea__label">
          <span>
            A few answers <span className="idea__opt">(optional)</span>
          </span>
          <textarea
            className="idea__input idea__input--area"
            value={answers}
            onChange={(e) => setAnswers(e.target.value)}
            maxLength={500}
            rows={3}
          />
        </label>
        {state === 'failed' && <p className="fine">That didn’t go through. Please try again.</p>}
        <button className="btn btn--hot btn--block" type="submit" disabled={!ready}>
          {state === 'sending' ? 'Sending…' : 'Submit'}
        </button>
      </form>
    </Modal>
  );
}
