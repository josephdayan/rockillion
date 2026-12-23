-- Answers players typed that the game did not accept.
-- Reviewed regularly to find correct answers missing from the bank.
create table if not exists public.misses (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  qid text not null check (char_length(qid) between 1 and 80),
  typed text not null check (char_length(typed) between 1 and 80),
  reason text not null check (reason in ('unknown', 'known-wrong', 'ambiguous'))
);

create index if not exists misses_qid_idx on public.misses (qid);

-- Questions suggested by players.
create table if not exists public.question_ideas (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  question text not null check (char_length(question) between 5 and 200),
  answers text check (char_length(answers) <= 500)
);

alter table public.misses enable row level security;
alter table public.question_ideas enable row level security;

-- The browser may add rows and nothing else: no reading, editing or deleting.
create policy "anyone can log a miss" on public.misses for insert to anon with check (true);
create policy "anyone can send an idea" on public.question_ideas for insert to anon with check (true);

-- The review query: most-typed rejected answers per question.
create or replace view public.misses_top with (security_invoker = true) as
  select qid, lower(trim(typed)) as typed, count(*) as times, max(created_at) as last_seen
  from public.misses
  where reason = 'unknown'
  group by qid, lower(trim(typed))
  order by times desc;
