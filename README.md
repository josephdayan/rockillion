# Rockillion

The daily rock game. Seven "Name a…" questions a day, 25 seconds each. Every question has dozens to
tens of thousands of correct answers; the rarer yours is, the louder it plays and the more it scores.

| Level | Points | Your answer is… |
|-------|-------:|-----------------|
| Greatest Hit | 10 | the one everybody gives |
| Radio Single | 30 | well known |
| Album Track | 60 | known to people who follow rock |
| B-Side | 80 | a deep cut |
| **Rockillion** | 120 | the single rarest answer of the question |

"Rock" is meant in the widest sense: Elvis, the Beatles, the Monkees, Bowie, Nirvana, the Offspring,
Greta Van Fleet. The layout and rules come from [Bullion](https://github.com/josephdayan/bullion-game).

## Run it

```bash
npm install
npm run dev
```

| Command | What it does |
|---------|--------------|
| `npm run dev` | Local dev server. Add `?day=9` to the URL to jump to challenge #9. |
| `npm run build` | Packs the questions, type-checks and builds to `dist/`. |
| `npm test` | Unit tests: answer matching, scoring, dates, schedule, stats. |
| `npm run pack` | Checks every question and writes `public/q/` (what the browser downloads). |
| `npm run check -- <id> <file>` | Tests a question against a list of real answers and prints those it turns away. |

## How it fits together

- `bank/*.txt`: the questions. 59 closed lists written by hand and 433 generated from MusicBrainz and
  Wikidata, most of them wide open. `bank/added/<id>.txt` holds names found missing later.
  Format and rules: [docs/AUTHORING.md](docs/AUTHORING.md).
- `src/data/schedule.json`: which seven questions run on which day. A question runs once. Days already
  played must not change. **It covers 70 days, from 2026-11-19 to 2027-01-27; after that the plan starts
  over**, so add days before then. The game opened on 2026-12-19: the first 30 days exist only in the archive.
- `src/game/config.ts`: `LAUNCH_DATE` (first day of the plan; moving it renumbers saved games), timer length, price label.
- `src/game/matcher.ts`, `normalize.ts`: the answer matcher (nicknames, short names, typos).
- `scripts/pack.ts`: refuses to build if two answers share a name, an alias leads to the wrong answer, or
  a question lacks its one Rockillion answer.
- `scripts/catalogue/`: generates the wide-open questions.
- Progress, stats and the archive unlock stay in the browser (`localStorage`).

## Optional services

All are off until their variable in `.env.example` is set.

- **Rejected answers and question ideas** (recommended): run `supabase/migrations/001_feedback.sql` in a
  Supabase project of Rockillion's own, then set `VITE_SUPABASE_URL` and `VITE_SUPABASE_KEY`.
- **Ads:** `VITE_ADSENSE_CLIENT` and its slots.

## Visitor counts

Vercel → project rockillion → Analytics shows visitors and page views per day, plus two events: `Game started`
and `Game finished`, each with `mode` (`daily` or `archive`). On in every Vercel build (`vite.config.ts`), off in
builds made elsewhere. Counting began when this was first deployed; earlier days have no numbers.

## Selling the archive

The past days (60 at most, `ARCHIVE_DAYS`) cost $4.99 once, through the Stripe Payment Link in `PAYMENT_LINK` (`src/game/config.ts`;
`VITE_STRIPE_PAYMENT_LINK` overrides it). The link must send buyers back to
`https://rockillion.app/?session_id={CHECKOUT_SESSION_ID}`.

To have `api/verify.ts` confirm each payment with Stripe, set these in Vercel, marked Sensitive, and redeploy:
`STRIPE_SECRET_KEY` (a restricted key with only *Checkout Sessions: Read*), `STRIPE_PAYMENT_LINK_ID` (`plink_…`)
and `UNLOCK_SIGNING_SECRET` (any long random string). Until then the archive still unlocks when a buyer returns
from the link, unverified.

The unlock is saved in the buyer's browser. A payment that is still clearing is checked again on the next visit.
The price shown is `ARCHIVE_PRICE` in `src/game/config.ts`; Stripe charges what the link says.

Question data: [MusicBrainz](https://musicbrainz.org) core data and [Wikidata](https://www.wikidata.org), both CC0.
