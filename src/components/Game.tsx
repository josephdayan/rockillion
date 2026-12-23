import { useEffect, useMemo, useRef, useState } from 'react';
import type { QuestionDef } from '../data/types';
import { QUESTIONS_PER_DAY, SECONDS_PER_QUESTION } from '../game/config';
import { indexFor } from '../game/engine';
import { matchAnswer } from '../game/matcher';
import { normalize } from '../game/normalize';
import { logMiss } from '../game/misslog';
import type { Grade } from '../game/scoring';
import { DEPTHS, formatPoints, score } from '../game/scoring';
import type { Pick, Play } from '../game/storage';
import { prefersReducedMotion, useTween } from '../hooks';
import { Icon, Pips } from './Bits';
import { Solo, soloHeight } from './Solo';

interface Props {
  play: Play;
  questions: QuestionDef[];
  onPick: (index: number, pick: Pick) => void;
  onNext: () => void;
  onDone: () => void;
}

const SOLO_DELAY_MS = 300;
const SOLO_BASE_MS = 1300;
const SOLO_PER_LEVEL_MS = 620;

export function Game({ play, questions, onPick, onNext, onDone }: Props) {
  const live = play.live;
  const grades = play.picks.map((p) => p.grade);
  const shown = live ? live.index : Math.max(0, play.picks.length - 1);
  const q = questions[shown];
  const pick = live ? null : play.picks[shown];

  // A game with nothing on the clock and nothing to show needs its first question dealt.
  useEffect(() => {
    if (!live && play.picks.length === 0) onNext();
  }, [live, play.picks.length, onNext]);

  // The solo: once an answer is locked, the meters climb bar by bar up to the level it earned.
  // `progress` runs 0 → 1 over the whole animation.
  const target = pick ? pick.grade : 0;
  const revealKey = pick ? `${shown}:${pick.qid}` : '';
  const [reveal, setReveal] = useState({ key: '', p: 0 });
  const progress = reveal.key === revealKey ? reveal.p : 0;
  useEffect(() => {
    if (!revealKey) return;
    if (prefersReducedMotion()) {
      setReveal({ key: revealKey, p: 1 });
      return;
    }
    setReveal({ key: revealKey, p: 0 });
    const duration = SOLO_BASE_MS + SOLO_PER_LEVEL_MS * target;
    let frame = 0;
    let start = 0;
    const tick = (t: number) => {
      if (!start) start = t + SOLO_DELAY_MS;
      const x = Math.min(1, Math.max(0, (t - start) / duration));
      // a steady climb that eases off as it reaches the top
      setReveal({ key: revealKey, p: x >= 1 ? 1 : 1 - Math.pow(1 - x, 1.7) });
      if (x < 1) frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [revealKey, target]);

  if (!q) return null;
  const before = score(grades.slice(0, shown));
  const total = before + (pick ? Math.round(DEPTHS[pick.grade].points * progress) : 0);

  return (
    <main className="game">
      <header className="hud">
        <p className="eyebrow">
          <span>
            {play.mode === 'archive' ? 'Archive' : 'Daily challenge'}
          </span>
          <span>
            Question {shown + 1} of {QUESTIONS_PER_DAY}
          </span>
        </p>
        <Hud points={total} />
        <Pips grades={pick ? grades.slice(0, shown).concat(progress >= 1 ? [pick.grade] : []) : grades} total={QUESTIONS_PER_DAY} current={live ? shown : undefined} />
      </header>

      {live ? (
        <Question key={q.id} q={q} startedAt={live.startedAt} onLock={(p) => onPick(shown, p)} />
      ) : pick ? (
        <Reveal
          key={q.id}
          q={q}
          pick={pick}
          progress={progress}
          last={shown === QUESTIONS_PER_DAY - 1}
          onContinue={shown === QUESTIONS_PER_DAY - 1 ? onDone : onNext}
        />
      ) : null}
    </main>
  );
}

function Hud({ points }: { points: number }) {
  const value = useTween(points, 320);
  return (
    <div className="total total--hud">
      <span className="total__num">{formatPoints(value)}</span>
      <span className="label">points</span>
    </div>
  );
}

type Feedback = { tone: 'miss' | 'vague'; text: string } | null;

function Question({
  q,
  startedAt,
  onLock,
}: {
  q: QuestionDef;
  startedAt: number;
  onLock: (pick: Pick) => void;
}) {
  const total = SECONDS_PER_QUESTION * 1000;
  const index = useMemo(() => indexFor(q), [q]);
  const [text, setText] = useState('');
  const [feedback, setFeedback] = useState<Feedback>(null);
  const [rejected, setRejected] = useState<string[]>([]);
  const [seconds, setSeconds] = useState(() => Math.ceil(Math.max(0, startedAt + total - Date.now()) / 1000));
  const [shake, setShake] = useState(0);
  /** a corrected reading of what was typed, waiting for the player to confirm it */
  const [suggest, setSuggest] = useState<{ typed: string; name: string; grade: Grade } | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const barRef = useRef<HTMLDivElement>(null);
  const locked = useRef(false);
  const lockRef = useRef(onLock);
  lockRef.current = onLock;

  const lock = (typed: string, hit: { name: string; grade: Grade; corrected: boolean } | null) => {
    if (locked.current) return;
    locked.current = true;
    lockRef.current({
      qid: q.id,
      answer: hit ? hit.name : null,
      grade: hit ? hit.grade : 0,
      typed: typed.trim(),
      corrected: hit ? hit.corrected : false,
      ms: Math.min(total, Date.now() - startedAt),
    });
  };

  // The clock. Driven by the wall-clock deadline, so a reload or a backgrounded tab cannot stop it.
  useEffect(() => {
    let frame = 0;
    const tick = () => {
      const left = startedAt + total - Date.now();
      if (barRef.current) barRef.current.style.transform = `scaleX(${Math.max(0, left / total)})`;
      setSeconds(Math.ceil(Math.max(0, left) / 1000));
      if (left <= 0) {
        // Time: whatever is in the box is the final answer.
        const typed = inputRef.current?.value ?? '';
        const r = matchAnswer(index, typed);
        if (r.status === 'miss' && r.reason !== 'empty') logMiss(q.id, typed, r.reason);
        lock(typed, r.status === 'match' ? { name: r.name, grade: r.tier, corrected: r.corrected } : null);
        return;
      }
      frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [startedAt, index]);

  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  const turnAway = (typed: string) => {
    setShake((n) => n + 1);
    setFeedback({ tone: 'miss', text: 'Not in the crate. Try another.' });
    setRejected((list) => [typed.trim(), ...list.filter((x) => x !== typed.trim())].slice(0, 4));
    setText('');
    inputRef.current?.focus();
  };

  const submit = () => {
    const typed = text;
    const r = matchAnswer(index, typed);
    if (r.status === 'match') {
      // Only the answer's own name, typed out (case, accents and punctuation aside), locks straight away.
      // Anything else that matched — a nickname, an alias, a surname, a typo — is offered first:
      // "Did you mean…?". Pressing enter again on the same text confirms it.
      if (normalize(typed) !== normalize(r.name) && suggest?.typed !== typed) {
        setSuggest({ typed, name: r.name, grade: r.tier });
        setFeedback(null);
        return;
      }
      lock(typed, { name: r.name, grade: r.tier, corrected: r.corrected });
      return;
    }
    setSuggest(null);
    if (r.status === 'miss' && r.reason === 'empty') return;
    logMiss(q.id, typed, r.status === 'ambiguous' ? 'ambiguous' : r.reason === 'known-wrong' ? 'known-wrong' : 'unknown');
    if (r.status === 'ambiguous') {
      setShake((n) => n + 1);
      setFeedback({ tone: 'vague', text: 'More than one answer fits that — be more specific.' });
      inputRef.current?.focus();
      return;
    }
    turnAway(typed);
  };

  const urgent = seconds <= 5;

  return (
    <section className="card question">
      <h1 className="prompt">{q.prompt}</h1>
      {q.note && <p className="prompt__note">{q.note}</p>}

      <div className={`clock ${urgent ? 'clock--urgent' : ''}`} role="timer" aria-label={`${seconds} seconds left`}>
        <div className="clock__track">
          <div className="clock__fill" ref={barRef} />
        </div>
        <span className="clock__num">{seconds}</span>
      </div>

      <form
        className="answer"
        onSubmit={(e) => {
          e.preventDefault();
          submit();
        }}
      >
        <input
          ref={inputRef}
          className={`answer__input ${feedback && shake ? (shake % 2 ? 'shake-a' : 'shake-b') : ''}`}
          value={text}
          onChange={(e) => {
            setText(e.target.value);
            if (feedback) setFeedback(null);
            if (suggest) setSuggest(null);
          }}
          placeholder="Type your answer"
          aria-label="Your answer"
          autoComplete="off"
          autoCorrect="off"
          autoCapitalize="off"
          spellCheck={false}
          enterKeyHint="go"
          maxLength={80}
          autoFocus
        />
        <button className="btn btn--hot answer__go" type="submit" disabled={!text.trim()}>
          Lock in
        </button>
      </form>

      {suggest && (
        <div className="suggest" role="alert">
          <span>
            Did you mean <b>{suggest.name}</b>?
          </span>
          <span className="suggest__actions">
            <button type="button" className="btn btn--hot" onClick={() => lock(suggest.typed, { name: suggest.name, grade: suggest.grade, corrected: true })}>
              Yes
            </button>
            <button
              type="button"
              className="btn btn--line"
              onClick={() => {
                setSuggest(null);
                setText('');
                inputRef.current?.focus();
              }}
            >
              No
            </button>
          </span>
        </div>
      )}

      <p className={`feedback ${feedback ? `feedback--${feedback.tone}` : ''}`} aria-live="polite">
        {feedback?.text ?? (suggest ? 'Enter confirms.' : 'Spelling is forgiven. Keep trying until the clock runs out.')}
      </p>
      {rejected.length > 0 && (
        <ul className="rejected" aria-label="Rejected answers">
          {rejected.map((r) => (
            <li key={r}>{r}</li>
          ))}
        </ul>
      )}
    </section>
  );
}

function Reveal({
  q,
  pick,
  progress,
  last,
  onContinue,
}: {
  q: QuestionDef;
  pick: Pick;
  progress: number;
  last: boolean;
  onContinue: () => void;
}) {
  const landed = progress >= 1;
  const final = DEPTHS[pick.grade];
  const buttonRef = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    buttonRef.current?.focus({ preventScroll: true });
  }, []);
  const [size, setSize] = useState(() => ({ w: window.innerWidth, h: window.innerHeight }));
  useEffect(() => {
    const on = () => setSize({ w: window.innerWidth, h: window.innerHeight });
    window.addEventListener('resize', on);
    return () => window.removeEventListener('resize', on);
  }, []);

  const top = soloHeight(pick.grade, pick.qid + (pick.answer ?? ''));
  const height = top * progress; // roughly how loud it is now, in meter units
  const level = pick.grade === 0 ? 0 : (Math.max(1, Math.min(pick.grade, Math.floor(height / 100) + 1)) as Grade);
  const volume = landed ? final.volume.toFixed(0) : ((height / 500) * 11).toFixed(1);
  const points = landed ? final.points : Math.round(final.points * progress);

  return (
    <section className={`solo solo--${landed ? pick.grade : level} ${landed ? 'is-landed' : ''}`}>
      <Solo
        grade={pick.grade}
        progress={progress}
        seed={pick.qid + (pick.answer ?? '')}
        answer={pick.answer ?? 'DEAD AIR'}
        width={size.w}
        height={size.h}
      />

      <header className="solo__top">
        <div className="solo__stat">
          <span className="solo__statlabel">Volume</span>
          <span className="solo__statnum">{volume}</span>
        </div>
        <p className="solo__prompt">{q.prompt}</p>
        <div className="solo__stat solo__stat--right">
          <span className="solo__statlabel">Points</span>
          <span className="solo__statnum">{formatPoints(points)}</span>
        </div>
      </header>

      {landed && (
        <div className="solo__card">
          <span className="solo__level">{pick.grade === 0 ? 'Dead air' : final.name}</span>
          <strong className="solo__answer">{pick.answer ?? (pick.typed ? `“${pick.typed}”` : 'No answer')}</strong>
          {pick.answer && pick.corrected && pick.typed && <span className="solo__typed">You typed “{pick.typed}”</span>}
          <span className="solo__line">
            {pick.grade === 0 ? (pick.typed ? 'Not in the crate.' : 'The clock ran out.') : `+${formatPoints(final.points)} pts · volume ${final.volume}`}
          </span>
          {pick.grade > 0 && <span className="solo__blurb">{final.blurb}.</span>}
        </div>
      )}

      <footer className="solo__dock">
        <button ref={buttonRef} className={`btn btn--xl ${landed ? 'btn--hot' : 'btn--line'}`} onClick={onContinue}>
          {last ? 'See your results' : 'Next question'} <Icon name="arrow" />
        </button>
      </footer>
    </section>
  );
}
