"""Step 1 of the wide-open questions: reduce the MusicBrainz and Wikidata dumps to the rock part.

    python3 -I scripts/catalogue/prepare.py <mbdump dir> <wikidata csv dir> <work dir>

Writes <work dir>/rock.pkl: every rock act, person, and album, with a fame score,
and credits.pkl, which songs.py uses to find the rock recordings.
What the two input folders hold and how to fetch them is in docs/AUTHORING.md.
"""
import collections
import csv
import os
import pickle
import re
import sys

MB, WD, WORK = sys.argv[1:4]
csv.field_size_limit(10**9)


def rows(table):
    with open(f"{MB}/{table}", encoding="utf8") as f:
        for line in f:
            yield line.rstrip("\n").split("\t")


def wd(name):
    with open(f"{WD}/{name}.csv", encoding="utf8", newline="") as f:
        return list(csv.reader(f))[1:]


qid = lambda url: url.rsplit("/", 1)[-1]

# Genre tags that make an act a rock act. "Rock" is meant in the widest sense: rockabilly to nu metal.
ROCK = re.compile(
    r"\b(rock|metal|punk|grunge|shoegaz\w*|emo|post-?hardcore|melodic hardcore|metalcore|deathcore|mathcore|grindcore|deathgrind|"
    r"crustcore|screamo|britpop|new wave|no wave|rockabilly|psychobilly|merseybeat|power ?pop|noise pop|dream pop|jangle pop|madchester|"
    r"baggy|goth|krautrock|powerviolence|djent|doom|sludge|stoner|heavy psych|neo-?psychedelia|psychedelic pop|psychedelic|indie pop|"
    r"alternative|indie|visual kei|surf|skiffle|british invasion|slowcore|sadcore|post-?punk|nwobhm|queercore|riot grrrl|oi|thrash|"
    r"hardcore|ska|aor|jam band|coldwave|dark ?wave|industrial|beat music|freakbeat|mod|swamp|art pop)\b"
)
NOT = re.compile(r"hip ?hop|rap\b(?! rock| metal)|techno|trance|house|r&b|dubstep|dance(?![- ]rock|[- ]punk)|gabber|edm|jazz|breakbeat|future|drum")
STRONG = re.compile(r"\b(rock|metal|punk|grunge|britpop|shoegaz\w*|new wave|rockabilly|post-hardcore|metalcore|grindcore|emo)\b")


def main():
    tags = {}
    for r in rows("tag"):
        name = r[1].lower()
        if ROCK.search(name) and not NOT.search(name):
            tags[r[0]] = 2 if STRONG.search(name) else 1

    rock, strong, total = collections.Counter(), collections.Counter(), collections.Counter()
    for a, t, c, *_ in rows("artist_tag"):
        c = int(c)
        if c > 0:
            total[a] += c
            if t in tags:
                rock[a] += c
                if tags[t] == 2:
                    strong[a] += c

    links = {}
    for q, n, mbid in wd("bands_mb"):
        links[mbid] = max(int(n), links.get(mbid, 0))
    # one Wikidata page can cover several MusicBrainz names (a singer and an alter ego): the most tagged one keeps the fame
    tagged = {r[1]: total[r[0]] for r in rows("artist") if r[1] in links}
    main = {}
    for q, n, mbid in wd("bands_mb"):
        if q not in main or tagged.get(mbid, 0) > tagged.get(main[q], 0):
            main[q] = mbid
    aside = {m for q, n, m in wd("bands_mb") if main[q] != m}
    for m in aside:
        links[m] = 0
    aliases_wd = collections.defaultdict(list)
    q2mb = {qid(q): m for q, n, m in wd("bands_mb")}
    for q, a in wd("alias"):
        if qid(q) in q2mb:
            aliases_wd[q2mb[qid(q)]].append(a)

    # who each credit belongs to; a credit counts for its first artist
    first = {r[0]: r[2] for r in rows("artist_credit_name") if r[1] == "0"}

    # albums carry genre tags too: they show that an untagged act plays rock
    rg_strong, rg_total = collections.Counter(), collections.Counter()
    for g, t, c, *_ in rows("release_group_tag"):
        c = int(c)
        if c > 0:
            rg_total[g] += c
            if tags.get(t) == 2:
                rg_strong[g] += c
    prime = {r[0]: r[1] for r in rows("release_group_primary_type")}
    second = {r[0]: r[1] for r in rows("release_group_secondary_type")}
    kinds = collections.defaultdict(set)
    for r in rows("release_group_secondary_type_join"):
        kinds[r[0]].add(second[r[1]])
    year = {r[0]: int(r[2]) for r in rows("release_group_meta") if r[2] != "\\N"}
    groups = []
    debut = {}
    al_strong, al_total, releases = collections.Counter(), collections.Counter(), collections.Counter()
    for r in rows("release_group"):
        a = first.get(r[3])
        al_strong[a] += rg_strong[r[0]]
        al_total[a] += rg_total[r[0]]
        kind = prime.get(r[4], "")
        releases[a] += kind == "Album"
        if r[0] in year and year[r[0]] < debut.get(a, 9999):
            debut[a] = year[r[0]]
        if kind in ("Album", "EP"):
            kinds[r[0]].add(kind)
            groups.append((r[0], r[1], r[2], a))

    # whoever is in the Rock & Roll Hall of Fame counts as rock here, whatever the tags say
    hall = set()
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bank/rock-hall.txt"), encoding="utf8") as f:
        for line in f.read().split("[1]")[1].splitlines():
            hall |= {x.split("|")[0].strip().lower() for x in line.split(";")}
    acts, people_names = {}, {}
    member_ids = set()
    for r in rows("l_artist_artist"):
        member_ids.add(r[2])
    for r in rows("artist"):
        i, mbid, name = r[0], r[1], r[2]
        if r[10] in ("1", "\\N", "3", "4"):
            if i in member_ids:
                people_names[i] = (name, r[3], mbid)
        n, w = total[i], links.get(mbid)
        share = rock[i] / n if n else 0
        yes = (strong[i] and share >= 0.04) or (rock[i] and share >= 0.25)
        yes = yes or (w is not None and (n < 4 or share >= 0.04))
        yes = yes or (al_strong[i] and al_strong[i] / al_total[i] >= 0.25 and share >= (0.1 if n > 3 else 0))
        yes = yes or (name.replace("‐", "-").replace("’", "'").lower() in hall and n > 3)
        if yes and name not in ("Various Artists", "[unknown]", "[no artist]", "[traditional]", "[anonymous]"):
            acts[i] = dict(
                name=name, sort=r[3], mbid=mbid, begin=int(r[4]) if r[4] != "\\N" else None, person=r[10] == "1", area=r[11],
                begin_area=r[17] if len(r) > 17 else "", fame=(w or 0) + min(20, n / 4) + min(8, releases[i] / 3), share=max(share, 0.2 if w and n < 4 else 0), alias=[],
                debut=debut.get(i), band=r[10] != "1",
            )
    for r in rows("artist_alias"):
        a = acts.get(r[1])
        if a is not None and r[2] != a["name"]:
            # legal names (type 2) of soloists are fine; machine search hints (type 3) help spelling
            a["alias"].append((r[2], r[3], r[14] if len(r) > 14 else ""))
    for a in acts.values():
        a["alias"] += [(x, "en", "") for x in aliases_wd.get(a["mbid"], [])]
    print("acts", len(acts), flush=True)

    # countries: follow "part of" upwards to an area of type country
    parent = collections.defaultdict(list)
    part_of = {r[0] for r in rows("link_type") if r[4:7] == ["area", "area", "part of"]}
    part_links = {r[0] for r in rows("link") if r[1] in part_of}
    for r in rows("l_area_area"):
        if r[1] in part_links:
            parent[r[3]].append(r[2])
    area_name = {}
    country = {}
    for r in rows("area"):
        area_name[r[0]] = r[2]
        if r[3] == "1":
            country[r[0]] = r[2]
    def countries(area):
        out, seen, todo = set(), set(), [area]
        while todo:
            x = todo.pop()
            if x in seen or x in ("", "\\N"):
                continue
            seen.add(x)
            if x in country:
                out.add(country[x])
            todo += parent.get(x, [])
        return out
    memo = {}
    for a in acts.values():
        for x in (a["area"], a["begin_area"]):
            if x not in memo:
                memo[x] = countries(x)
        a["country"] = memo[a["area"]] or memo[a["begin_area"]]

    # members of rock bands and what they play
    kind = {r[0]: r[5] for r in rows("link_attribute_type")}
    played = collections.defaultdict(set)
    for r in rows("link_attribute"):
        if r[1] in kind:
            played[r[0]].add(kind[r[1]])
    member_types = {r[0] for r in rows("link_type") if r[4:7] == ["artist", "artist", "member of band"] or (r[4:6] == ["artist", "artist"] and "supporting musician" in r[6])}
    linktype = {r[0]: r[1] for r in rows("link") if r[1] in member_types}
    people = {}
    for r in rows("l_artist_artist"):
        if r[1] in linktype and r[3] in acts and r[2] in people_names:
            p = people.setdefault(r[2], dict(name=people_names[r[2]][0], sort=people_names[r[2]][1], mbid=people_names[r[2]][2], plays=set(), band=0, alias=[]))
            p["plays"] |= played.get(r[1], set())
            p["band"] = max(p["band"], acts[r[3]]["fame"])
    for i, a in acts.items():
        if a["person"]:
            p = people.setdefault(i, dict(name=a["name"], sort=a["sort"], mbid=a["mbid"], plays=set(), band=0, alias=[]))
            p["solo"] = a["fame"]
    for r in rows("artist_alias"):
        if r[1] in people:
            people[r[1]]["alias"].append((r[2], r[3], ""))
    bymb = {p["mbid"]: p for p in people.values()}
    for f, what in (("play_guitar", "guitar"), ("play_bass", "bass"), ("play_drums", "drums"), ("play_keys", "keyboard")):
        for q, n, m in wd(f):
            if m in bymb:
                bymb[m]["plays"].add(what)
                bymb[m]["links"] = 0 if m in aside else int(n)
    jobs = {"Q855091": "guitar", "Q386854": "drums", "Q584301": "bass", "Q1075651": "keyboard", "Q486748": "keyboard", "Q18814623": "keyboard"}
    for q, o, m in wd("occ") + wd("occ2") + wd("singers"):
        if m in bymb:
            what = jobs.get(qid(o), "vocals")
            bymb[m]["plays"].add(what)
            bymb[m].setdefault("known", set()).add(what)
    for q, n, m in wd("bands_mb"):
        if m in bymb:
            bymb[m]["links"] = 0 if m in aside else int(n)
    print("people", len(people), flush=True)

    other_titles = collections.defaultdict(list)
    for r in rows("release_group_alias"):
        other_titles[r[1]].append(r[2])
    alinks = {m: int(n) for q, n, m in wd("albums_mb")}
    albums = []
    for g, mbid, name, a in groups:
        if a in acts or (rg_strong[g] and rg_strong[g] / rg_total[g] >= 0.2) or mbid in alinks:
            act = acts.get(a)
            albums.append((name, act["name"] if act else "", year.get(g), frozenset(kinds.get(g, ())), alinks.get(mbid, 0), act["fame"] if act else 0, other_titles.get(g, [])))
    print("albums", len(albums), flush=True)
    pickle.dump(dict(acts=acts, people=people, albums=albums), open(f"{WORK}/rock.pkl", "wb"), -1)

    credits = {int(c): (acts[a]["fame"], acts[a]["name"]) for c, a in first.items() if a in acts}
    pickle.dump(credits, open(f"{WORK}/credits.pkl", "wb"), -1)


if __name__ == "__main__":
    main()
