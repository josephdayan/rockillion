import { track } from '@vercel/analytics';
import { useCallback, useEffect, useMemo, useState } from 'react';
import { loadIds, loadQuestions } from './data';
import type { QuestionDef } from './data/types';
import { Archive } from './components/Archive';
import { Badge, Icon } from './components/Bits';
import { Game } from './components/Game';
import { Home } from './components/Home';
import { HowTo, Paywall, StatsModal, SubmitIdea } from './components/Modals';
import { Results } from './components/Results';
import { PAYMENT_LINK, QUESTIONS_PER_DAY, SECONDS_PER_QUESTION } from './game/config';
import { dateOfDay, dayIndex, formatLongDate, pastDays } from './game/dates';
import { indexFor } from './game/engine';
import { feedbackEnabled } from './game/misslog';
import { questionIdsForDay } from './game/schedule';
import type { Pick, Save } from './game/storage';
import { computeStats, loadSave, storeSave } from './game/storage';
import { hrefFor, navigate, useNow, useRoute } from './hooks';

type ModalName = 'howto' | 'stats' | 'paywall' | 'idea' | null;

/** Development only: `?day=20` pretends today is challenge #020. */
function devDayOverride(): number | null {
  if (!import.meta.env.DEV) return null;
  const v = new URLSearchParams(window.location.search).get('day');
  return v && /^\d+$/.test(v) ? Math.max(0, Number(v) - 1) : null;
}

export function App() {
  const route = useRoute();
  const now = useNow(20_000);
  const today = useMemo(() => devDayOverride() ?? dayIndex(new Date(now)), [now]);

  const [save, setSave] = useState<Save>(loadSave);
  /** every question id that exists; the questions themselves are downloaded a day at a time */
  const [ids, setIds] = useState<string[] | null>(null);
  const [loaded, setLoaded] = useState<ReadonlyMap<string, QuestionDef>>(new Map());
  const [modal, setModal] = useState<ModalName>(() => (loadSave().seenIntro ? null : 'howto'));
  const [toast, setToast] = useState<string | null>(null);
  /** the day whose final answer is still being shown before the closing report */
  const [justFinished, setJustFinished] = useState<number | null>(null);

  const update = useCallback((fn: (s: Save) => void) => {
    setSave((prev) => {
      const next = structuredClone(prev);
      fn(next);
      storeSave(next);
      return next;
    });
  }, []);

  // Testing aid: opening the site with ?reset wipes today's game so it can be played again.
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    if (!params.has('reset')) return;
    update((s) => void delete s.plays[today]);
    params.delete('reset');
    const qs = params.toString();
    window.history.replaceState(null, '', window.location.pathname + (qs ? `?${qs}` : ''));
    setToast('Today’s game was reset.');
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    let alive = true;
    loadIds()
      .then((list) => alive && setIds(list))
      .catch(() => alive && setToast('Could not load the questions. Check your connection and reload.'));
    return () => {
      alive = false;
    };
  }, []);

  /** Downloads the given questions (once) and resolves when they are ready to play. */
  const ensure = useCallback(async (qids: readonly string[]) => {
    const qs = await loadQuestions(qids);
    // Big lists take a moment to index; do it now, one at a time, not when the clock is running.
    for (const q of qs) {
      await new Promise((r) => setTimeout(r, 0));
      indexFor(q);
    }
    setLoaded((prev) => {
      if (qs.every((q) => prev.has(q.id))) return prev;
      const next = new Map(prev);
      for (const q of qs) next.set(q.id, q);
      return next;
    });
  }, []);

  // Today's questions are fetched up front so the clock never waits on a download.
  const todayIds = useMemo(() => (ids ? questionIdsForDay(today, ids) : null), [ids, today]);
  useEffect(() => {
    if (todayIds) ensure(todayIds).catch(() => setToast('Could not load today’s questions. Check your connection and reload.'));
  }, [todayIds, ensure]);

  // Back from Stripe: confirm the payment server-side, then unlock. The session is kept in the save
  // until Stripe gives a final answer, so a slow payment (Boleto) or a failed check is retried on the
  // next visit instead of being lost with the URL.
  useEffect(() => {
    // Nothing is on sale without a link, so nothing can have been bought.
    if (!PAYMENT_LINK) return;
    const params = new URLSearchParams(window.location.search);
    // Any other checkout (Lemon Squeezy, Paddle, …): send buyers back to /?paid=1. Unlocks on trust.
    if (params.has('paid')) {
      params.delete('paid');
      const qs = params.toString();
      window.history.replaceState(null, '', window.location.pathname + (qs ? `?${qs}` : '') + window.location.hash);
      if (!loadSave().unlock) {
        const at = Date.now();
        update((s) => {
          s.unlock = { token: 'unverified:paid', at };
          s.pendingSession = null;
        });
        setToast('Archive unlocked. Thank you!');
        navigate({ name: 'archive' });
      }
      return;
    }
    const fromUrl = params.get('session_id');
    if (fromUrl) {
      params.delete('session_id');
      const qs = params.toString();
      window.history.replaceState(null, '', window.location.pathname + (qs ? `?${qs}` : '') + window.location.hash);
    }
    const saved = loadSave();
    if (saved.unlock) return;
    const session = fromUrl ?? saved.pendingSession;
    if (!session) return;
    if (fromUrl) update((s) => void (s.pendingSession = fromUrl));

    const settle = () => update((s) => void (s.pendingSession = null));
    fetch(`/api/verify?session_id=${encodeURIComponent(session)}`)
      .then(async (r) => {
        const data = (await r.json().catch(() => ({}))) as { ok?: boolean; token?: string };
        if (r.status === 200 && data.ok && data.token) {
          const at = Date.now();
          update((s) => {
            s.unlock = { token: data.token!, at };
            s.pendingSession = null;
          });
          setToast('Archive unlocked. Thank you!');
          navigate({ name: 'archive' });
        } else if (r.status === 501) {
          // No Stripe key on the server: trust the return from the Payment Link. Anyone who wants the
          // archive for free can already edit localStorage, so a server check adds little here.
          const at = Date.now();
          update((s) => {
            s.unlock = { token: `unverified:${session}`, at };
            s.pendingSession = null;
          });
          setToast('Archive unlocked. Thank you!');
          navigate({ name: 'archive' });
        } else if (r.status === 202) {
          if (fromUrl) setToast('Payment received and still clearing. The archive unlocks on your next visit after it does.');
        } else if (r.status >= 500) {
          if (fromUrl) setToast('We could not confirm that payment yet. We will try again next time you open Rockillion.');
        } else {
          settle();
          if (fromUrl) setToast('That payment was not completed, so the archive is still locked.');
        }
      })
      .catch(() => {
        if (fromUrl) setToast('We could not confirm that payment yet. We will try again next time you open Rockillion.');
      });
  }, [update]);

  useEffect(() => {
    if (!toast) return;
    const id = window.setTimeout(() => setToast(null), 3200);
    return () => window.clearTimeout(id);
  }, [toast]);

  const byId = loaded;
  const known = useMemo(() => new Set(ids ?? []), [ids]);
  const stats = useMemo(() => computeStats(save, today), [save, today]);
  const unlocked = save.unlock !== null;

  const closeModal = useCallback(() => {
    if (modal === 'howto') update((s) => void (s.seenIntro = true));
    setModal(null);
  }, [modal, update]);

  const start = useCallback(
    async (day: number) => {
      if (!ids) return;
      const qids = questionIdsForDay(day, ids);
      try {
        await ensure(qids);
      } catch {
        setToast('Could not load the questions. Check your connection and try again.');
        return;
      }
      const mode = day === today ? 'daily' : 'archive';
      // Counted next to the visitors in Vercel → Analytics; nothing about the player or the answers is sent.
      if (!loadSave().plays[day]) track('Game started', { mode });
      const at = Date.now();
      update((s) => {
        s.seenIntro = true;
        if (!s.plays[day]) {
          s.plays[day] = {
            day,
            mode,
            qids,
            picks: [],
            live: { index: 0, startedAt: at },
            startedAt: at,
            finishedAt: null,
          };
        }
      });
      navigate({ name: 'play', day });
    },
    [ids, today, update, ensure],
  );

  const playDay = route.name === 'play' ? route.day : null;
  const play = playDay !== null ? save.plays[playDay] : undefined;

  const onPick = useCallback(
    (index: number, pick: Pick) => {
      if (playDay === null) return;
      const at = Date.now();
      update((s) => {
        const p = s.plays[playDay];
        if (!p || !p.live || p.live.index !== index || p.picks.length !== index) return;
        p.picks.push(pick);
        p.live = null;
        if (p.picks.length >= QUESTIONS_PER_DAY) p.finishedAt = at;
      });
      // keep the last answer on screen until the player asks for the closing report
      if (index === QUESTIONS_PER_DAY - 1) {
        setJustFinished(playDay);
        track('Game finished', { mode: play?.mode ?? 'daily' });
      }
    },
    [playDay, play?.mode, update],
  );

  const onNext = useCallback(() => {
    if (playDay === null) return;
    const at = Date.now();
    update((s) => {
      const p = s.plays[playDay];
      if (!p || p.live || p.picks.length >= QUESTIONS_PER_DAY) return;
      p.live = { index: p.picks.length, startedAt: at };
    });
    window.scrollTo(0, 0);
  }, [playDay, update]);

  // Routes that cannot be shown bounce somewhere sensible.
  useEffect(() => {
    if (playDay === null || !ids) return;
    if (playDay > today || playDay < today - pastDays(today)) navigate({ name: 'home' });
    else if (!play && playDay === today) navigate({ name: 'home' });
    else if (!play && !unlocked) {
      navigate({ name: 'archive' });
      setModal('paywall');
    } else if (play && !play.finishedAt && play.qids.some((id) => !known.has(id))) {
      // a question was retired mid-game: deal the day again
      update((s) => void delete s.plays[playDay]);
    }
  }, [playDay, play, ids, today, unlocked, known, update]);

  // A game in progress (or a finished one being reviewed) needs its questions back after a reload.
  useEffect(() => {
    if (play && ids && play.qids.every((id) => known.has(id))) ensure(play.qids).catch(() => setToast('Could not load the questions. Check your connection and reload.'));
  }, [play, ids, known, ensure]);

  let screen;
  if (route.name === 'archive') {
    screen = <Archive today={today} save={save} unlocked={unlocked} onLocked={() => setModal('paywall')} />;
  } else if (route.name === 'play' && playDay !== null && playDay <= today) {
    if (!ids || (play && !play.qids.every((id) => byId.has(id)))) {
      screen = <p className="loading">Loading…</p>;
    } else if (!play) {
      screen =
        playDay < today && unlocked ? (
          <main className="home">
            <div className="home__mark">
              <Badge size="lg" />
            </div>
            <p className="eyebrow eyebrow--stack">
              <span>From the archive</span>
              <span>{formatLongDate(dateOfDay(playDay))}</span>
            </p>
            <h1 className="home__pitch">
              Same rules: {QUESTIONS_PER_DAY} questions, {SECONDS_PER_QUESTION} seconds each. The clock starts when you
              do.
            </h1>
            <button className="btn btn--hot btn--xl" onClick={() => start(playDay)}>
              Start this challenge <Icon name="arrow" />
            </button>
            <a className="linkbtn" href={hrefFor({ name: 'archive' })}>
              Back to the archive
            </a>
          </main>
        ) : null;
    } else {
      const questions = play.qids.map((id) => byId.get(id)).filter((q): q is QuestionDef => !!q);
      screen =
        play.finishedAt && justFinished !== playDay ? (
          <Results
            day={playDay}
            today={today}
            play={play}
            questions={questions}
            unlocked={unlocked}
            onToast={setToast}
          />
        ) : questions.length === play.qids.length ? (
          <Game
            play={play}
            questions={questions}
            onPick={onPick}
            onNext={onNext}
            onDone={() => {
              setJustFinished(null);
              window.scrollTo(0, 0);
            }}
          />
        ) : null;
    }
  } else {
    screen = (
      <Home
        today={today}
        play={save.plays[today]}
        stats={stats}
        ready={todayIds !== null && todayIds.every((id) => byId.has(id))}
        unlocked={unlocked}
        onStart={() => start(today)}
        onHowTo={() => setModal('howto')}
        onIdea={() => setModal('idea')}
      />
    );
  }

  return (
    <div className="shell">
      <header className="topbar">
        <a href={hrefFor({ name: 'home' })} className="topbar__home" aria-label="Rockillion home">
          <Badge size="sm" />
        </a>
        <nav className="topbar__nav" aria-label="Main">
          <button className="iconbtn" onClick={() => setModal('howto')} aria-label="How to play">
            <Icon name="help" />
          </button>
          <button className="iconbtn" onClick={() => setModal('stats')} aria-label="Your stats">
            <Icon name="stats" />
          </button>
          <a className="iconbtn" href={hrefFor({ name: 'archive' })} aria-label="Archive">
            <Icon name="archive" />
          </a>
        </nav>
      </header>

      {screen}

      <footer className="footer">
        <span>Rockillion · the daily rock game</span>
        <span>
          {feedbackEnabled && (
            <>
              <button className="footer__link" onClick={() => setModal('idea')}>
                Submit a question
              </button>{' '}
              ·{' '}
            </>
          )}
          <a href="privacy.html">Privacy</a>
        </span>
      </footer>

      {modal === 'howto' && <HowTo onClose={closeModal} />}
      {modal === 'stats' && <StatsModal stats={stats} onClose={closeModal} />}
      {modal === 'idea' && <SubmitIdea onClose={closeModal} />}
      {modal === 'paywall' && (
        <Paywall
          today={today}
          onClose={closeModal}
          onDevUnlock={
            import.meta.env.DEV
              ? () => {
                  const at = Date.now();
                  update((s) => {
                    s.unlock = { token: 'dev', at };
                  });
                  setModal(null);
                  setToast('Archive unlocked (development build).');
                }
              : undefined
          }
        />
      )}
      {toast && (
        <div className="toast" role="status">
          {toast}
        </div>
      )}
    </div>
  );
}
