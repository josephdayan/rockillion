"""Step 3 of the wide-open questions: writes their files in bank/.

    python3 scripts/catalogue/questions.py <wikidata csv dir> <work dir> <bank dir> [regex: only these ids]

Levels follow how widely a name is known: Wikidata counts how many languages have an article about
it, MusicBrainz how often it was tagged, released and recorded. The first names of each question
were then set by hand in picks.py.
"""
import collections
import csv
import math
import pickle
import os
import re
import sys
import unicodedata

from one_act import ALBUMS, MEMBERS, SONGS
import picks_more
from picks import FIVE, ONE, OUT
from twists import ACT, ACT_LETTERS, ALBUM, SONG, twists_of

ONE.update(picks_more.ONE)
FIVE.update(picks_more.FIVE)

WD, WORK, BANK = sys.argv[1:4]
ONLY = re.compile(sys.argv[4] if len(sys.argv) > 4 else "")
data = pickle.load(open(f"{WORK}/rock.pkl", "rb"))
songs = pickle.load(open(f"{WORK}/songs.pkl", "rb"))
acts, people, albums = data["acts"], data["people"], data["albums"]

PLAIN = str.maketrans({"’": "'", "‘": "'", "‐": "-", "‑": "-", "–": "-", "“": '"', "”": '"', "…": "...", ";": ",", "|": "/", "\u200b": "", "\u202a": "", "\xa0": " "})


def tidy(s):
    return re.sub(r"\s+", " ", s.translate(PLAIN)).strip().replace("[Led Zeppelin IV]", "Led Zeppelin IV") if s else ""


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
    if not ONLY.search(id):
        return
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
                    if len(a) <= 75 and norm(a) not in names and norm(a) not in map(norm, extra):
                        extra.append(a)
                f.write("|".join([name] + extra[: 12 if t < 4 else 2]) + "\n")
    show = lambda t, k: ", ".join(r[0] for r in levels[t][:k])
    print(f"{id}: {len(best)}\n   1: {show(1, 12)}\n   2: {show(2, 40)}\n   3: {show(3, 12)}\n   5: {show(5, 1)}")


# What people mean by "Nirvana" or "the Beatles": a small band of the same name must not
# make the famous one a right answer for the wrong country or decade.
MEANT = {}
for a in sorted(acts.values(), key=lambda a: -a["rank"])[:400]:
    MEANT.setdefault(norm(named(a)[0]), a)


def act_rows(test):
    for a in acts.values():
        if test(a) and MEANT.get(norm(named(a)[0]), a) is a:
            yield (*named(a), a["rank"])


def acts_from(id, prompt, test, note=""):
    """Acts of one country or decade. Famous acts from elsewhere are rejects, so that no typo match lets them in."""
    if not ONLY.search(id):
        return
    rows = list(act_rows(test))
    # the matcher ignores spaces, word order, "the" and a closing "Band" or "Group"
    key = lambda x: "".join(sorted(w for w in norm(x).split() if w not in ("the", "band", "group")))
    flat = lambda x: re.sub(r"^the|(band|group)$", "", norm(x).replace(" ", ""))
    names = [x for name, alias, _ in rows for x in [name, *alias]]
    added = f"{BANK}/added/{id}.txt"
    if os.path.exists(added):
        names += [x.strip() for x in re.split(r"[;|\n]", open(added, encoding="utf8").read())]
    taken = {f(x) for x in names for f in (key, flat)}
    write(id, prompt, "act", "acts", rows, note, [n for n in (named(a)[0] for a in MEANT.values()) if ";" not in n and key(n) not in taken and flat(n) not in taken])


def twist(t):
    return lambda a: ACT[t].hit(named(a)[0])


# MusicBrainz files these under the United Kingdom
NORTH = {"stiff little fingers", "the undertones", "ash", "snow patrol", "therapy", "them", "van morrison", "gary moore", "two door cinema club", "the divine comedy", "and so i watch you from afar", "the answer", "foy vance", "ricky warwick", "eric bell", "rory gallagher", "duke special", "in case of fire", "fighting with wire", "la faro", "the desert hearts", "rudi", "the outcasts", "protex", "sweet savage", "david holmes", "silent running", "that petrol emotion", "joshua burnside", "bicep", "new pagans", "general fiasco", "andy cairns"}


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
            hits = twists_of(title)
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

# ---------------------------------------------------------------- where acts come from, and since when
acts_from("act-american", "Name an American rock act.", land("United States", "Puerto Rico"), "Bands or solo artists.")
acts_from("act-irish", "Name an Irish rock act.", lambda a: "Ireland" in a["country"] or "Northern Ireland" in a["country"] or norm(a["name"]) in NORTH, "North or south, bands or solo artists.")
acts_from("act-french", "Name a rock act from France.", land("France"), "Bands or solo artists.")
acts_from("act-italian", "Name a rock act from Italy.", land("Italy", "San Marino"), "Bands or solo artists.")
acts_from("act-iberian", "Name a rock act from Spain or Portugal.", land("Spain", "Portugal", "Andorra", "Gibraltar"), "Bands or solo artists.")
acts_from("act-benelux", "Name a rock act from the Netherlands, Belgium or Luxembourg.", land("Netherlands", "Kingdom of the Netherlands", "Belgium", "Luxembourg"), "Bands or solo artists.")
acts_from("act-brazilian", "Name a rock act from Brazil.", land("Brazil"), "Bands or solo artists.")
acts_from("act-argentine", "Name a rock act from Argentina or Chile.", land("Argentina", "Chile"), "Bands or solo artists.")
acts_from("act-mexican", "Name a rock act from Mexico.", land("Mexico"), "Bands or solo artists.")
acts_from("act-swedish", "Name a rock act from Sweden.", land("Sweden"), "Bands or solo artists.")
acts_from("act-finnish", "Name a rock act from Finland or Norway.", land("Finland", "Norway"), "Bands or solo artists.")
EAST = ["Poland", "Czechia", "Czechoslovakia", "Slovakia", "Hungary", "Romania", "Bulgaria", "Serbia", "Croatia", "Slovenia", "Bosnia and Herzegovina", "Montenegro", "North Macedonia", "Albania", "Kosovo", "Yugoslavia", "Serbia and Montenegro", "Greece", "Cyprus", "Türkiye", "Turkey", "Moldova"]
acts_from("act-central-europe", "Name a rock act from Poland, Czechia, Hungary, Greece, Turkey or the Balkans.", land(*EAST, "Austria-Hungary"), "Romania, Bulgaria and Slovakia count too.")
SOVIET = ["Russia", "Soviet Union", "Ukraine", "Belarus", "Estonia", "Latvia", "Lithuania", "Georgia", "Armenia", "Azerbaijan", "Kazakhstan", "Uzbekistan", "Kyrgyzstan", "Tajikistan", "Turkmenistan", "Moldova"]
acts_from("act-soviet", "Name a rock act from Russia, Ukraine or anywhere else in the former Soviet Union.", land(*SOVIET), "Bands or solo artists.")
KNOWN = {"United States", "United Kingdom", "Canada", "Australia", "New Zealand", "Ireland", "Germany", "East Germany", "West Germany", "Austria", "Switzerland", "Liechtenstein", "Japan", "France", "Italy", "San Marino", "Spain", "Portugal", "Andorra", "Gibraltar", "Netherlands", "Kingdom of the Netherlands", "Belgium",
         "Luxembourg", "Sweden", "Norway", "Finland", "Denmark", "Iceland", "Faroe Islands", "Greenland", "Malta", "Monaco", "Isle of Man", "Jersey", "Guernsey", "Northern Ireland", "Trinidad and Tobago", "Jamaica", "Barbados", "Bahamas", "Haiti", "Martinique", "Guadeloupe", "Bermuda", "Curaçao", "Aruba", "Suriname", "Guyana",
         "French Guiana", "Belize", "Fiji", "Papua New Guinea", "New Caledonia", "French Polynesia", "Guam", "Samoa", "Vatican City", "Europe", "[Worldwide]", "Åland Islands", "Svalbard and Jan Mayen", "Cook Islands", "Tonga", "Vanuatu", "American Samoa", "U.S. Virgin Islands", "British Virgin Islands", "Dominica", "Grenada",
         "Saint Lucia", "Antigua and Barbuda", "Saint Vincent and The Grenadines", "Cayman Islands", "Northern Mariana Islands", "Solomon Islands"} | set(LATIN) | set(EAST) | set(SOVIET)
acts_from("act-asia-africa", "Name a rock act from Africa or Asia, Japan excluded.", lambda a: any(c not in KNOWN for c in a["country"]) or "Türkiye" in a["country"], "The Middle East and Turkey count.")
since = lambda y: lambda a: a["band"] and (y <= a["begin"] < y + 10 if a["begin"] else bool(a["debut"]) and y <= a["debut"] < y + 11)
for y in (1960, 1970, 1980, 1990, 2000, 2010):
    acts_from(f"band-{y}s", f"Name a rock band formed in the {y}s.", since(y))

# ---------------------------------------------------------------- names of acts
NAMED = {
    "body": ("a part of the body in its name", ""),
    "place": ("a real place in its name", "Continents, countries, states, cities, nationalities…"),
    "weapon": ("a weapon, a war or soldiers in its name", ""),
    "death": ("death in its name", "Dead, killers, graves, skeletons, murder…"),
    "family": ("a member of the family in its name", "Mothers, sons, brothers, cousins…"),
    "religion": ("religion in its name", "Gods, devils, angels, churches, heaven, hell…"),
    "clothes": ("something to wear, or what it is made of, in its name", ""),
    "time": ("a time in its name", "Hours, days, months, seasons, years, midnight…"),
    "space": ("something from space or the sky in its name", "Stars, planets, rockets, the moon, the sun…"),
    "storm": ("the weather in its name", "Rain, sun, clouds, thunder…"),
    "and": ("“and” or “&” in its name", ""),
    "girl": ("a woman or a girl in its name", "Any word for one: lady, sister, queen, widow…"),
    "man": ("a man or a boy in its name", "Any word for one: men, brothers, kings, guys…"),
    "vehicle": ("a vehicle in its name", "On land, at sea, in the air or in space."),
    "metal": ("a metal, a gem or a mineral in its name", ""),
    "monster": ("a monster, a ghost or a mythical creature in its name", ""),
    "water": ("water in its name", "Seas, rivers, waves, beaches…"),
    "fire": ("fire in its name", "Flames, burning, ashes…"),
    "building": ("a building, or part of one, in its name", ""),
    "instrument": ("a musical instrument in its name", ""),
    "nature": ("a plant, a flower or a tree in its name", "Or a part of one: roots, leaves, petals…"),
    "light": ("light or darkness in its name", "Shadows, lamps, the sun's rays…"),
    "medicine": ("medicine, a drug or a disease in its name", ""),
    "job": ("a job in its name", "Doctors, cowboys, soldiers, spies…"),
    "crazy": ("madness in its name", "Crazy, mad, insane, maniacs, psychos…"),
    "size": ("a word for size in its name", "Big, little, giant, mini…"),
}
for k, (what, note) in NAMED.items():
    write(f"act-{k}", f"Name a rock act with {what}.", "act", "acts", act_rows(twist(k)), note)
for k, letters in ACT_LETTERS.items():
    start = re.compile(rf"^(?:the\s+)?[^\w]*[{k}]", re.I)
    write(f"act-letter-{k}", f"Name a rock act whose name starts with {letters}.", "act", "acts", act_rows(lambda a, s=start: s.search(norm(named(a)[0]))), "A leading “The” doesn't matter.")

# ---------------------------------------------------------------- songs by theme
TITLED = {
    "royal": ("with royalty or nobility in the title", "Kings, queens, princes, knights…"),
    "fire": ("with “fire”, “flame” or “burn” in the title", "Any form counts: burning, wildfire…"),
    "water": ("with a sea, a river or any other water in the title", "Lakes, waves, beaches, floods…"),
    "storm": ("with rain, snow, wind or storms in the title", "Clouds, thunder, lightning and rainbows count too."),
    "sun": ("with “sun” in the title", "Sunshine and sunset count, Sunday doesn't."),
    "moon": ("with the moon, a star or a planet in the title", "Anything in space counts."),
    "night": ("with “night” in the title", "Tonight, midnight and nightmare count."),
    "god": ("with God, the Devil, heaven or hell in the title", ""),
    "monster": ("with a monster, a ghost or a witch in the title", "Any imaginary creature counts."),
    "kill": ("with “die”, “dead”, “death” or “kill” in the title", "Any form counts."),
    "dance": ("with “dance” in the title", "Dancing and dancer count."),
    "vehicle": ("with a vehicle in the title", "Cars, trains, ships, planes, rockets…"),
    "road": ("with “road”, “street”, “avenue” or “highway” in the title", ""),
    "city": ("with a city or a town in the title", "By name: “London”, not “City”."),
    "country": ("with a country, a U.S. state or a nationality in the title", "Continents count too."),
    "girl": ("with “girl” in the title", "Girls and girlfriend count."),
    "man": ("with “man” or “boy” in the title", "Men, boys and words like superman count."),
    "home": ("with “home” or “house” in the title", ""),
    "money": ("with money in the title", "Cash, dollars, pennies, millionaires, banks, taxes…"),
    "clothes": ("with something to wear in the title", ""),
    "time": ("with a unit of time in the title", "Minutes, hours, days, weeks, years…"),
    "dream": ("with “dream” or “sleep” in the title", "Any form counts."),
    "weapon": ("with a weapon, a war or a soldier in the title", ""),
    "crazy": ("with “crazy”, “mad” or “insane” in the title", "Madness, insanity and madman count."),
    "run": ("with “run”, “walk” or “ride” in the title", "Any form counts."),
    "cry": ("with “cry” or “tears” in the title", "Any form counts."),
    "light": ("with “light” or “dark” in the title", "Moonlight, darkness and lightning count."),
    "man-name": ("with a man's name in the title", "First names, nicknames included."),
    "hello": ("with “hello”, “goodbye” or “farewell” in the title", ""),
    "flower": ("with a flower, a tree or another plant in the title", "Gardens, forests and leaves count too."),
    "instrument": ("with a musical instrument in the title", ""),
    "family": ("with a member of the family in the title", "Mama, daddy, sister, son…"),
    "drug": ("with a drug, a medicine or a doctor in the title", ""),
    "media": ("with radio, TV, the phone or the movies in the title", ""),
    "compass": ("with north, south, east or west in the title", "Southern, western and so on count."),
    "metal": ("with a metal or a gem in the title", "Gold, silver, iron, diamonds, pearls…"),
    "building": ("with a door, a window, a wall, a floor or a roof in the title", ""),
    "world": ("with “world” in the title", ""),
    "life": ("with “life”, “lives” or “alive” in the title", ""),
    "free": ("with “free” or “freedom” in the title", ""),
    "baby": ("with “baby” or “babe” in the title", ""),
    "blues": ("with “blues” in the title", ""),
    "question": ("whose title starts with who, what, when, where, why, which or how", "What's, who's and so on count."),
    "repeat": ("whose title says the same word twice", "Three times or more is fine. Any word."),
    "letter-j": ("whose title starts with J", ""),
    "letter-k": ("whose title starts with K", ""),
    "letter-v": ("whose title starts with V", ""),
    "letter-u": ("whose title starts with U", ""),
    "letter-qxz": ("whose title starts with Q, X or Z", ""),
    "alone": ("with “alone” or “lonely” in the title", "Lonesome and loneliness count."),
    "beautiful": ("with “beautiful”, “beauty” or “pretty” in the title", ""),
    "old-young": ("with “old” or “young” in the title", "Older, youth and so on count."),
    "big-little": ("with “big” or “little” in the title", "Bigger, biggest and so on count."),
    "party": ("with “party” in the title", ""),
    "kiss": ("with “kiss” in the title", "Any form counts."),
    "smile": ("with “smile” or “laugh” in the title", "Any form counts."),
    "forever": ("with “forever”, “always” or “never” in the title", ""),
    "today": ("with “today”, “tomorrow” or “yesterday” in the title", ""),
    "sweet": ("with “sweet” in the title", "Sweetheart, sweetness and so on count."),
    "fool": ("with “fool” in the title", "Any form counts."),
    "wild": ("with “wild” in the title", ""),
    "magic": ("with “magic” in the title", "Magical and magician count."),
    "break": ("with “break”, “broke” or “broken” in the title", "Breakdown, heartbreak and so on count."),
    "lost": ("with “lost”, “lose” or “loser” in the title", ""),
    "stop": ("with “stop” in the title", "Any form counts."),
    "soul": ("with “soul” in the title", ""),
    "believe": ("with “believe” or “believer” in the title", ""),
    "good-bad": ("with “good” or “bad” in the title", "Goodbye and goodnight count too."),
    "happy-sad": ("with “happy” or “sad” in the title", "Any form counts."),
    "hot-cold": ("with “hot” or “cold” in the title", "Any form counts."),
    "fly": ("with “fly” or “wings” in the title", "Any form counts, butterfly too."),
    "stone": ("with “stone” in the title", "Any form counts."),
    "high-low": ("with “high” or “low” in the title", "Any form counts, highway too."),
    "song": ("with “song” or “music” in the title", "Any form counts."),
    "school": ("with school in the title", "Teachers, students, lessons, college…"),
}
for k, (what, note) in TITLED.items():
    write(f"song-{k}", f"Name a rock song {what}.", "title", "songs", song_rows(k), note or any_song)

# ---------------------------------------------------------------- albums by year and theme
RECORD = lambda first, last: lambda t, a, y, k: bool(y) and first <= y <= last and proper(k)
for y in (1960, 2000, 2010, 2020):
    write(f"album-{y}s", f"Name a rock album released in the {y}s.", "title", "albums", album_rows(RECORD(y, y + 9)))
for y in (1969, 1971, 1973, 1975, 1977, 1979, 1980, 1984, 1987, 1991, 1994, 1997):
    write(f"album-{y}", f"Name a rock album released in {y}.", "title", "albums", album_rows(RECORD(y, y)), "Studio, live or greatest hits.")
ALBUM_TITLED = {
    "animal": ("an animal", ""),
    "body": ("a part of the body", ""),
    "woman": ("a woman's name", ""),
    "night": ("“night”", "Tonight and midnight count."),
    "fire": ("“fire”, “flame” or “burn”", "Any form counts."),
    "water": ("a sea, a river or any other water", ""),
    "death": ("death", "Dead, killers, graves, funerals, murder…"),
    "city": ("a city or a town", "By name: “London”, not “City”."),
    "country": ("a country, a U.S. state or a nationality", "Continents count too."),
    "god": ("God, the Devil, heaven or hell", ""),
    "food": ("something to eat or drink", ""),
    "royal": ("royalty or nobility", "Kings, queens, princes, knights…"),
    "calendar": ("a day, a month or a season", ""),
    "love": ("“love”", "Any form counts."),
    "world": ("“world”", ""),
    "dream": ("“dream” or “sleep”", "Any form counts."),
    "weapon": ("a weapon, a war or a soldier", ""),
    "moon": ("the moon, a star or a planet", "Anything in space counts."),
    "rock": ("“rock”", "Rocks, rocker, rockin'… all count."),
    "man": ("“man” or “boy”", "Men, boys and words like superman count."),
    "light": ("“light” or “dark”", "Any form counts."),
    "vehicle": ("a vehicle", ""),
    "home": ("“home” or “house”", ""),
    "metal": ("a metal or a gem", ""),
}
for k, (what, note) in ALBUM_TITLED.items():
    write(f"album-{k}", f"Name a rock album with {what} in the title.", "title", "albums", album_rows(lambda t, a, y, kinds, w=ALBUM[k]: w.hit(t)), note)

# ---------------------------------------------------------------- people
CALLED = {
    "john": ("John, Jon or Johnny", "john|jon|johnny|johnnie"),
    "david": ("David or Dave", "david|dave|davey|davy"),
    "paul": ("Paul or Pablo", "paul|pablo|paulo|paolo|pauli|pål"),
    "mike": ("Mike, Michael or Mick", "mike|michael|mick|micky|mickey|micke|mikey|mikael|miguel|mikkey|michel|michele"),
    "chris": ("Chris, Christopher or Christian", "chris|christopher|christian|kris|christoph|christophe|kristian|topher"),
    "tom": ("Tom, Tommy or Thomas", "tom|tommy|thomas|thom|tomas|tomás|tomi|tommi|tomasz|tomáš"),
    "steve": ("Steve, Steven or Stephen", "steve|steven|stephen|stevie|stephan|stefan|esteban|stéphane|steffen|steph|stephanie"),
    "james": ("James, Jim or Jimmy", "james|jim|jimmy|jimi|jimmie|jamie|jaime|jaimie"),
    "peter": ("Peter or Pete", "peter|pete|petey|pedro|petter|pierre|pietro|petr|petri"),
    "mark": ("Mark, Marc or Marco", "mark|marc|marco|marcus|markus|marcos|marko|marek|marcel|marcelo"),
    "robert": ("Robert, Rob or Bob", "robert|rob|bob|bobby|robbie|robby|roberto|robb|robertinho"),
    "brian": ("Brian or Bryan", "brian|bryan|bryn|brien|briain"),
    "nick": ("Nick, Nicky or Nicholas", "nick|nicky|nicholas|nicolas|nico|nicko|nikki|nic|nicola|nik|niko|nicolás|nichole|nicole|nikolai|nicke"),
    "joe": ("Joe, Joey or Joseph", "joe|joey|joseph|josé|jose|josef|jo|joel"),
    "jeff": ("Jeff, Jeffrey or Geoff", "jeff|jeffrey|geoff|geoffrey|jeffery|jeffree"),
    "matt": ("Matt or Matthew", "matt|matthew|mat|matty|mathew|matthias|mattias|mats|matts|mateo|matteo|matthieu|mathieu|matheus|mateus"),
    "tony": ("Tony, Anthony or Antonio", "tony|anthony|antony|antonio|toni|anton|antoni|antônio|antónio|antoine|ant"),
    "richard": ("Richard, Rick or Richie", "richard|rick|richie|ricky|ritchie|rich|dick|ricardo|dickey|dickie|rikki|riccardo|rik|richey|rickey"),
    "charlie": ("Charlie, Charles or Chuck", "charlie|charles|chuck|charley|carlos|carl|karl|chas|chaz|carlo"),
}


def called(names):
    first = re.compile(rf"^(?:{names})\b(?!['’-])", re.I)
    for p in people.values():
        name, alias = named(p)
        known = bool(first.search(name))
        if known or any(first.search(x) for x in alias):
            # Paul Hewson counts as a Paul, but knowing that is not the easy answer
            yield (name, alias, (1 if known else 0.03) * (p.get("links", 0) * (1 if p["band"] or p.get("solo") else 0.3) + min(p["band"], 60) * 0.35))


for k, (what, names) in CALLED.items():
    write(f"called-{k}", f"Name a rock musician called {what}.", "person", "people", called(names), "Stage name or real name. Full names, please.")

# ---------------------------------------------------------------- particular acts
wide_open = pickle.load(open(f"{WORK}/one_act.pkl", "rb"))


def near(a, b, most):
    """Edit distance, given up past `most`."""
    if abs(len(a) - len(b)) > most:
        return False
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        new = [i]
        for j, y in enumerate(b, 1):
            new.append(min(row[j] + 1, new[-1] + 1, row[j - 1] + (x != y)))
        if min(new) > most:
            return False
        row = new
    return row[-1] <= most


def fold(rows, known=120):
    """Bootlegs spell one song ten ways; the misspelled ones must not pass for rare songs."""
    plain = lambda n: "".join(sorted(re.sub(r"\b(?:the|a|an|and|n)\b", "", re.sub(r"ing\b", "in", norm(n))).split())) or norm(n)
    kept, where = [], {}
    for name, alias, rank in sorted(rows, key=lambda r: (-r[2], r[0])):
        keys = [plain(x) for x in [name, *alias]]
        hit = next((where[k] for k in keys if k in where), None)
        if hit is None and len(kept) >= 20:
            k = norm(name).replace(" ", "")
            most = 0 if len(k) < 6 else 1 if len(k) < 10 else 2
            digits = re.sub(r"\D", "", k)
            hit = next((r for r in kept[:known] if most and r[3][:2] == k[:2] and r[4] == digits and near(k, r[3], most)), None)
        if hit is None:
            k = norm(name).replace(" ", "")
            hit = [name, list(alias), rank, k, re.sub(r"\D", "", k)]
            kept.append(hit)
        else:
            hit[1] += [name, *alias]
        for k in keys:
            where.setdefault(k, hit)
    return [(n, a, r) for n, a, r, *_ in kept]


def by_acts(names):
    for a in names:
        rows = {}
        for k, (title, count) in wide_open["songs"].get(a, {}).items():
            shown = tidy(title)
            if re.search(r"[<>→~]|\bpart \d+ of\b|^\W*$", shown) or re.match(r"^\d{4}[-.‐]\d", shown):
                continue
            bare = re.sub(r"\s*[\(\[][^\(\)\[\]]*[\)\]]\s*", " ", shown).strip()
            rank = min(wide_open["links"].get(a, {}).get(k, 0), 25) * 1.2 + math.log2(1 + count) * 6
            if len(bare) < 3 or bare == shown:
                yield (shown, [], rank)
            else:
                yield (shown, [bare], rank if wide_open["links"].get(a, {}).get(k) else min(rank, 38))


def records_by(names):
    for a in names:
        for name, year, kinds, others, links in wide_open["albums"].get(a, []):
            title = re.sub(r"\s*[\(\[][^\(\)\[\]]*[\)\]]$", "", tidy(name)) or tidy(name)
            if not proper(kinds - {"Demo"}) or re.match(r"^\d{4}[-‐./]\d\d", title):
                continue
            studio = not kinds & {"Live", "Compilation", "Demo", "Remix", "EP", "Soundtrack"}
            yield (title, [tidy(o) for o in others if latin(o)] + main_title(title) + ([tidy(name)] if tidy(name) != title else []), links * 4 + (12 if studio else 0))


def players_in(names):
    for a in names:
        for i, (name, alias, links, full) in wide_open["members"].get(a, {}).items():
            shown, more = named(people[i])
            yield (shown, more, links * (1 if full else 0.4) + (3 if full else 0))


for id, names, what, five in SONGS:
    FIVE.setdefault(f"by-{id}", five)
    n = len(names)
    write(f"by-{id}", f"Name a song by {what}.", "title", "songs", fold(by_acts(names)), "Covers and live favorites count." if n == 1 else "Covers they played count too.", sizes=(6, 18, 45) if n == 1 else (8, 24, 60))
for id, names, what, five in ALBUMS:
    FIVE.setdefault(f"albums-{id}", five)
    write(f"albums-{id}", f"Name an album by {what}.", "title", "albums", fold(records_by(names), 60), "Studio, live or greatest hits.", sizes=(6, 18, 30))
for id, names, what, five in MEMBERS:
    FIVE.setdefault(f"members-{id}", five)
    write(f"members-{id}", f"Name a past or present member of {what}.", "person", "people", fold(players_in(names), 0), "Touring members count.", sizes=(7, 18, 22))
