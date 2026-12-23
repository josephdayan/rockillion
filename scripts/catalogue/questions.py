"""Step 3 of the wide-open questions: writes their files in bank/.

    python3 scripts/catalogue/questions.py <wikidata csv dir> <work dir> <bank dir>

Levels follow how widely a name is known: Wikidata counts how many languages have an article about
it, MusicBrainz how often it was tagged, released and recorded. The first names of each question
were then set by hand in picks.py.
"""
import collections
import csv
import math
import pickle
import re
import sys
import unicodedata

from picks import FIVE, ONE, OUT
from words import ACT, SONG, Twist

WD, WORK, BANK = sys.argv[1:4]
data = pickle.load(open(f"{WORK}/rock.pkl", "rb"))
songs = pickle.load(open(f"{WORK}/songs.pkl", "rb"))
acts, people, albums = data["acts"], data["people"], data["albums"]

PLAIN = str.maketrans({"’": "'", "‘": "'", "‐": "-", "‑": "-", "–": "-", "“": '"', "”": '"', "…": "...", ";": ",", "|": "/", "\u200b": "", "\u202a": "", "\xa0": " "})


def tidy(s):
    return re.sub(r"\s+", " ", s.translate(PLAIN)).strip() if s else ""


def latin(s):
    letters = [c for c in s if c.isalpha()]
    return all("LATIN" in unicodedata.name(c, "") for c in letters)


def norm(s):
    """The same folding as src/game/normalize.ts, near enough to spot duplicates."""
    s = "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c))
    s = re.sub(r"&|\s\+\s", " and ", s).replace("$", "s")
    s = re.sub(r"['’.`]", "", s)
    return " ".join(re.sub(r"[^a-z0-9]+", " ", s).split()) or s.strip()


def named(entry):
    """(display name, aliases): the Latin-script name first, the native one still accepted."""
    if "shown" in entry:
        return entry["shown"]
    name = tidy(entry["name"])
    others = [tidy(a) for a, *_ in entry["alias"]]
    if not latin(name):
        english = [tidy(a) for a, loc, *_ in entry["alias"] if loc.startswith("en") and latin(a)]
        sort = tidy(entry["sort"])
        if ", " in sort and latin(sort):
            last, rest = sort.split(", ", 1)
            sort = f"{rest} {last}"
        better = english + ([sort] if latin(sort) else []) + [a for a in others if latin(a)]
        if better:
            others = [name] + others
            name = min(english, key=len) if english else better[0]
    seen, keep = {norm(name)}, []
    for a in others:
        if a and norm(a) not in seen and (latin(a) or a == tidy(entry["name"])) and len(a) <= 60:
            seen.add(norm(a))
            keep.append(a)
    entry["shown"] = (name, keep)
    return entry["shown"]


# What a phone can load and index in about a second. Only some song titles go past it, and what
# falls off the end are titles recorded once by acts nobody has written about.
CAP = 80000

for a in acts.values():
    a["rank"] = a["fame"] * min(1, 0.25 + a["share"] * 1.3)


def write(id, prompt, kind, group, rows, note="", rejects=(), sizes=(8, 30, 170)):
    """rows: (name, aliases, rank). Files are sorted by level, then alphabetically."""
    best = {}
    for name, alias, rank in rows:
        k = norm(name)
        if not k or len(name) > 70 or k in OUT.get(id, ()):
            continue
        if k in best:
            if rank > best[k][2]:
                best[k][0], best[k][2] = name, rank
            best[k][1].extend(alias)
        else:
            best[k] = [name, list(alias), rank]
    ranked = sorted(best.values(), key=lambda r: (-r[2], r[0]))
    one = [norm(x) for x in ONE.get(id, [])]
    five = norm(FIVE.get(id, ""))
    for shown in ONE.get(id, []) + [FIVE.get(id, "")]:
        x = norm(shown)
        if x and x not in best:
            # filed under another name (Edward Van Halen): show the one people know
            hit = next((r for r in ranked if x in map(norm, r[1])), None)
            if hit:
                hit[1].append(hit[0])
                hit[0] = shown
                best[x] = hit
            else:
                print(f"  {id}: {shown!r} is not in the pool")
    if len(ranked) > CAP:
        print(f"  {id}: {len(ranked)} names, keeping the best-known {CAP}")
        ranked = ranked[:CAP]
        best = {norm(r[0]): r for r in ranked}
    levels = collections.defaultdict(list)
    n = 0
    for r in ranked:
        k = norm(r[0])
        if k == five:
            t = 5
        elif one and k in one:
            t = 1
        else:
            n += 1
            t = 1 if not one and n <= sizes[0] else 2 if n <= sizes[1] else 3 if n <= sizes[1] + sizes[2] else 4
        levels[t].append(r)
    if not five:
        i = min(range(len(levels[4])), key=lambda i: abs(i - 400))
        levels[5] = [levels[4].pop(i)]
    names = set(best)
    with open(f"{BANK}/{id}.txt", "w", encoding="utf8") as f:
        f.write(f"prompt: {prompt}\n" + (f"note: {note}\n" if note else "") + f"kind: {kind}\ngroup: {group}\nsource: MusicBrainz, Wikidata (scripts/catalogue)\n")
        if rejects:
            f.write("rejects: " + "; ".join(rejects) + "\n")
        for t in (1, 2, 3, 5, 4):
            f.write(f"[{t}]\n")
            rows_ = levels[t] if t < 4 else sorted(levels[t], key=lambda r: norm(r[0]))
            for name, alias, _ in rows_:
                extra = []
                for a in alias:
                    if norm(a) not in names and norm(a) not in map(norm, extra):
                        extra.append(a)
                f.write("|".join([name] + extra[: 12 if t < 4 else 2]) + "\n")
    show = lambda t, k: ", ".join(r[0] for r in levels[t][:k])
    print(f"{id}: {len(best)}\n   1: {show(1, 12)}\n   2: {show(2, 40)}\n   3: {show(3, 12)}\n   5: {show(5, 1)}")


def act_rows(test):
    for a in acts.values():
        if test(a):
            yield (*named(a), a["rank"])


def twist(t):
    return lambda a: ACT[t].hit(named(a)[0])


def land(*names):
    return lambda a: bool(a["country"] & set(names))


wide = "Rock in the widest sense, from rockabilly to metal."
write("act-colour", "Name a rock act with a color in its name.", "act", "acts", act_rows(twist("colour")), "Any language counts.")
write("act-number", "Name a rock act with a number in its name.", "act", "acts", act_rows(twist("number")), "Digits or words.")
write("act-animal", "Name a rock act with an animal in its name.", "act", "acts", act_rows(twist("animal")), "Misspelled animals count too.")
write("act-food", "Name a rock act with something to eat or drink in its name.", "act", "acts", act_rows(twist("food")))
write("act-royal", "Name a rock act with royalty or nobility in its name.", "act", "acts", act_rows(twist("royal")), "Kings, queens, knights, crowns…")
short = lambda a: len(re.sub(r"[^\w]|_", "", named(a)[0])) <= 4
write("act-short", "Name a rock act whose whole name has four letters or fewer.", "act", "acts", act_rows(short), "Digits count as letters.")
write("act-ends-s", "Name a rock band whose name ends in S.", "act", "acts", act_rows(lambda a: a["band"] and re.search(r"[sS$][^\w]*$", named(a)[0])))
write("act-before-1970", "Name a rock act that had a record out before 1970.", "act", "acts", act_rows(lambda a: (a["debut"] or 9999) < 1970 and (a["begin"] or 0) < 1970))
write("act-british", "Name a British rock act.", "act", "acts", act_rows(land("United Kingdom")), "Bands or solo artists.")
write("act-canadian", "Name a Canadian rock act.", "act", "acts", act_rows(land("Canada")), "Bands or solo artists.")
write("act-down-under", "Name a rock act from Australia or New Zealand.", "act", "acts", act_rows(land("Australia", "New Zealand")), "Bands or solo artists.")
write("act-nordic", "Name a rock act from Sweden, Norway, Finland, Denmark or Iceland.", "act", "acts", act_rows(land("Sweden", "Norway", "Finland", "Denmark", "Iceland", "Faroe Islands")), "Bands or solo artists.")
LATIN = ["Mexico", "Argentina", "Brazil", "Chile", "Colombia", "Peru", "Uruguay", "Venezuela", "Ecuador", "Bolivia", "Paraguay", "Costa Rica", "Panama", "Guatemala", "Honduras", "El Salvador", "Nicaragua", "Cuba", "Dominican Republic", "Puerto Rico"]
write("act-latin-america", "Name a rock act from Latin America.", "act", "acts", act_rows(land(*LATIN)), "Mexico to Argentina, Brazil included.")
write("act-german", "Name a rock act from Germany, Austria or Switzerland.", "act", "acts", act_rows(land("Germany", "Austria", "Switzerland")), "Bands or solo artists.")
write("act-japanese", "Name a rock act from Japan.", "act", "acts", act_rows(land("Japan")), "Bands or solo artists.")

song_links = collections.Counter()
for q, n, en, mul, p in list(csv.reader(open(f"{WD}/songs.csv", encoding="utf8")))[1:]:
    title = tidy(re.sub(r"\s*\([^)]*\)$", "", en or mul))
    if title:
        k = title.lower()
        song_links[k] = max(song_links[k], int(n))
        if k not in songs:
            hits = [w for w, t in SONG.items() if t.hit(title)]
            if hits:
                songs[k] = [title, 0, 1, "", hits]


def song_rows(t):
    for k, (title, fame, count, act, hits) in songs.items():
        # a title only one obscure act ever recorded once is still right, just very rare
        # "Angie [Rolling Stones]" says whose song it is; the plain title is in the pool anyway
        if t in hits and "[" not in title:
            shown = tidy(title)
            bare = re.sub(r"\s*[\(\[][^\(\)\[\]]*[\)\]]\s*", " ", shown).strip()
            common = math.log2(1 + count) * 3
            if len(bare) < 3 or bare == shown:
                yield (shown, [], song_links[k] * 4 + min(30, common + fame / 8))
            elif SONG[t].hit(bare):
                # "Black Dog (soundboard)" is "Black Dog"; "Cat People (Putting Out Fire)" may be typed in full
                yield (bare, [shown] if count > 2 else [], song_links[bare.lower()] * 4 + min(30, common + fame / 8))
            elif song_links[k]:
                # the brackets are part of the real title: "Alabama Song (Whisky Bar)" is typed as "Alabama Song"
                yield (shown, [bare], song_links[k] * 4 + min(30, common + fame / 8))
            elif count > 2:
                # the word is only in brackets somebody added ("Zombie (Your Mother Ate My Dog)"), so the plain
                # title must not count, and the act's fame says nothing about the variant
                yield (shown, [], min(30, common))


any_song = "Any song recorded by a rock act counts."
write("song-woman", "Name a rock song with a woman's name in the title.", "title", "songs", song_rows("woman"), any_song)
write("song-colour", "Name a rock song with a color in the title.", "title", "songs", song_rows("colour"), any_song)
write("song-number", "Name a rock song with a number in the title.", "title", "songs", song_rows("number"), any_song)
write("song-calendar", "Name a rock song with a day, month or season in the title.", "title", "songs", song_rows("calendar"), any_song)
write("song-animal", "Name a rock song with an animal in the title.", "title", "songs", song_rows("animal"), any_song)
write("song-body", "Name a rock song with a part of the body in the title.", "title", "songs", song_rows("body"), any_song)
write("song-food", "Name a rock song with something to eat or drink in the title.", "title", "songs", song_rows("food"), any_song)
write("song-rock", "Name a song with the word “rock” in the title.", "title", "songs", song_rows("rock"), "Rocks, rocker, rockin'… all count.")


def main_title(title):
    """"Bergtatt: Et eeventyr i 5 capitler" is typed as "Bergtatt"."""
    short = re.split(r":\s| - | / |\.\.\.\s|,? (?:Part|Pt\.?|Volume|Vol\.?) ", title)[0].strip()
    return [short] if short != title and len(short) > 3 and not short.endswith((",", "The")) and short.lower() not in ("live", "the best of", "greatest hits", "live in", "live at") else []


def album_rows(test):
    for name, act, year, kinds, links, fame, others in albums:
        # an EP is let in where people file it among the albums (Jar of Flies)
        if "EP" in kinds and links < 2 and fame < 40:
            continue
        title = re.sub(r"\s*[\(\[][^\(\)\[\]]*[\)\]]$", "", tidy(name)) or tidy(name)
        if test(title, act, year, kinds) and not re.match(r"^\d{4}[-‐/]\d\d", title):
            yield (title, [tidy(o) for o in others if latin(o)] + main_title(title) + ([tidy(name)] if tidy(name) != title else []), links * 4 + min(20, fame / 6) - (15 if "EP" in kinds else 0))


proper = lambda kinds: not kinds & {"Interview", "Audiobook", "Spokenword", "Audio drama", "DJ-mix", "Mixtape/Street", "Demo", "Field recording"}
write("album-1970s", "Name a rock album released in the 1970s.", "title", "albums", album_rows(lambda t, a, y, k: y and 1970 <= y < 1980 and proper(k)))
write("album-1980s", "Name a rock album released in the 1980s.", "title", "albums", album_rows(lambda t, a, y, k: y and 1980 <= y < 1990 and proper(k)))
write("album-1990s", "Name a rock album released in the 1990s.", "title", "albums", album_rows(lambda t, a, y, k: y and 1990 <= y < 2000 and proper(k)))
write("album-live", "Name a live rock album.", "title", "albums", album_rows(lambda t, a, y, k: "Live" in k))
write("album-colour", "Name a rock album with a color in the title.", "title", "albums", album_rows(lambda t, a, y, k: SONG["colour"].hit(t)))
write("album-number", "Name a rock album with a number in the title.", "title", "albums", album_rows(lambda t, a, y, k: SONG["number"].hit(t) and "Live" not in k))

titled = collections.Counter()
for name, act, year, kinds, links, fame, others in albums:
    if act and norm(re.sub(r"\s*[\(\[][^\(\)\[\]]*[\)\]]$", "", name)) == norm(act):
        titled[act] = max(titled[act], links * 3 + 1)
write("album-self-titled", "Name a rock act with an album named after itself.", "act", "acts",
      ((*named(a), titled[a["name"]] + a["rank"] / 3) for a in acts.values() if titled[a["name"]]), "The album title is just the act's name.")


def player(pattern, not_=None, main=None, solo=False):
    want, no = re.compile(pattern), re.compile(not_) if not_ else None
    for p in people.values():
        fronts = solo and p.get("solo") and ("eponymous" in p["plays"] or not p["plays"])
        if fronts or any(want.search(x) and not (no and no.search(x)) for x in p["plays"]):
            name, alias = named(p)
            rank = p.get("links", 0) * (1 if p["band"] or p.get("solo") else 0.3) + min(p["band"], 60) * 0.35
            # known for this instrument, or for something else and also plays it?
            yield (name, alias, rank if main is None or main in p.get("known", ()) else rank * 0.3)


band = "Bands and solo careers both count."
write("guitarist", "Name a rock guitarist.", "person", "people", player("guitar", "bass", "guitar"), band)
write("drummer", "Name a rock drummer.", "person", "people", player(r"^drum|drum set|membranophone", main="drums"), band)
write("bassist", "Name a rock bassist.", "person", "people", player(r"bass guitar|^bass$|electric bass|acoustic bass", main="bass"), band)
write("singer", "Name a rock singer.", "person", "people", player("vocal", main="vocals", solo=True), "Lead or backing, in a band or solo.")
write("keyboardist", "Name a rock keyboard or piano player.", "person", "people", player(r"keyboard|piano|organ|synth|mellotron|rhodes", main="keyboard"), band)
