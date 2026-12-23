# Writing Rockillion questions

Every question is "Name a …" with a long list of accepted answers. The size and accuracy of the
lists is the product. The rules that come first are in [CLAUDE.md](../CLAUDE.md).

## File format

One file per question, `bank/<id>.txt`. The id is never reused.

```
prompt: Name a song on Are You Experienced, Axis: Bold as Love or Electric Ladyland.
kind: title
group: songs
source: UK and US track listings of the three albums
rejects: Machine Gun; Angel
[1]
Purple Haze; Hey Joe
[2]
Foxy Lady|Foxey Lady; Fire
[5]
Moon, Turn the Tides... Gently Gently Away
```

- `kind`: `act`, `person`, `title`, `genre` or `term`. It decides which short forms the matcher takes.
- `group`: `songs`, `albums`, `acts`, `people`, `lists` or `concepts`.
- `note` (optional): one short line shown under the prompt, for scope.
- `rejects` (optional): tempting wrong answers, so a typo match never accepts them.
- `tooVague` (optional): answers that get "be more specific".
- `[1]` to `[5]` start a level. Answers are split by `;`, aliases by `|`. Lines starting with `# ` are comments.

| Level | Meaning |
|------:|---------|
| 1 | The first thing everybody says; 2 to 10 answers |
| 2 | Well known |
| 3 | Known to people who follow rock |
| 4 | Everything else |
| 5 | Rockillion: **exactly one** answer, real, checkable and very hard to think of |

Rank by how widely a name is known worldwide, not by one country's charts.

## What the matcher does by itself

Case, accents, punctuation, `&`/`and`, a leading "The", typos, word order; surnames that are unique in
the list; unique leading words of a name; well-known phrases inside a title ("teen spirit").
In pools of more than 3,000 answers, level 4 answers must be typed nearly in full, otherwise any word would match
something. Add aliases for nicknames, abbreviations, former names and names in other languages.

## Closing gaps

1. Write a few hundred real answers without looking at the list, spread over regions and eras, one per line.
2. `npm run check -- <id> <file>` prints the ones turned away.
3. Put those that are truly correct in `bank/added/<id>.txt` (same level headings). `npm run pack` stops on duplicates.
4. Repeat with a fresh list until nothing correct is missing.

For generated questions, fix the word list in `scripts/catalogue/words.py` when a whole group is missing.

## Planning days

Add rows of seven ids to `src/data/schedule.json`. Mix closed lists with wide-open ones, and songs,
albums, acts and people. Never change a day already played, and never repeat a question.

## Regenerating the wide-open questions

Files in `bank/` whose source line names `scripts/catalogue` are generated: never edit them by hand,
because the next run overwrites them. Use `bank/added/` or the scripts' own lists.

- `words.py`: which words count for each twist (animals, colours, women's names…)
- `picks.py`: level 1 answers, the Rockillion answer, and names to leave out
- `picks_more.py`: the same two lists for the later questions
- `twists.py`, `themes.py`: the words behind later twists (weather, money, weapons…); `cities.txt`: city names
- `one_act.py`: questions about the songs, albums or members of particular acts
- `questions.py`: the prompts and which names go in. A last argument, a regular expression, limits which files it writes.

Needs Python 3.10+, about 25 GB of disk and 8 GB of memory:

```bash
# 1. MusicBrainz: mbdump.tar.bz2 of the latest full export, https://metabrainz.org/datasets
#    (unpack it into a folder of its own; the tables end up in <mb>/mbdump)
# 2. Wikidata. A table that times out can be fetched again by name.
python3 -I scripts/catalogue/wikidata.py <wd>
# 3. Rock acts, people and albums, then songs (about 3 minutes)
python3 -I scripts/catalogue/prepare.py <mb>/mbdump <wd> <work>
python3 scripts/catalogue/songs.py <mb>/mbdump <work>
python3 scripts/catalogue/acts.py <mb>/mbdump <wd> <work>
# 4. The question files (about 8 minutes), then check them
python3 scripts/catalogue/questions.py <wd> <work> bank
npm run pack
```

A phone has to index a pool before it can play, so a pool stops at 80,000 names; the least-known ones drop off.
