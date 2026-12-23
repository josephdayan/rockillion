"""Step 2b of the wide-open questions: everything the acts named in one_act.py recorded.

    python3 scripts/catalogue/acts.py <mbdump dir> <wikidata csv dir> <work dir>

Writes <work dir>/one_act.pkl:
  songs    act -> {lower-case title: [title, recordings of it by that act]}
  albums   act -> [title, year, kinds, other titles, languages with an article]
  members  act -> {person: [name, aliases, languages with an article, a member and not only a guest]}
  women    ids of the artists listed as female
"""
import collections
import csv
import os
import pickle
import re
import sys
from multiprocessing import Pool

from one_act import ALBUMS, MEMBERS, SONGS
from songs import TAIL

MB, WD, WORK = sys.argv[1:4]
SKIP = re.compile(
    r"\[|interview|medley|commentary|\bintro\b|introduction|\boutro\b|tuning|applause|crowd|banter|\btalk(?:s|ing)? (?:to|about)|\bspeech|dialogue|"
    r"\bsolo$|\bjam$|soundcheck|encore break|press conference|radio spot|\bpromo\b| / |^track \d+|^\d+$|electronic press|\bdemo\b|rehearsal|karaoke|mash-?up", re.I)


def rows(table):
    with open(f"{MB}/{table}", encoding="utf8") as f:
        for line in f:
            yield line.rstrip("\n").split("\t")


def plain(name):
    return name.lower().replace("’", "'").replace("‐", "-").replace(" and ", " & ")


def titles_worker(job):
    start, end, credits = job
    out = collections.defaultdict(dict)
    with open(f"{MB}/recording", "rb") as f:
        f.seek(start)
        if start:
            f.readline()
        while f.tell() < end:
            for line in f.readlines(min(1 << 23, max(1, end - f.tell()))):
                p = line.split(b"\t", 4)
                acts = credits.get(int(p[3]))
                if not acts:
                    continue
                title = p[2].decode("utf8")
                while True:
                    cut = TAIL.sub("", title)
                    if cut == title or not cut:
                        break
                    title = cut
                if SKIP.search(title) or len(title) > 70:
                    continue
                key = title.lower().replace("’", "'")
                for a in acts:
                    out[a].setdefault(key, [title, 0])[1] += 1
    return dict(out)


def main():
    data = pickle.load(open(f"{WORK}/rock.pkl", "rb"))
    rock, people = data["acts"], data["people"]
    names = {n for _, a, *_ in SONGS + ALBUMS + MEMBERS for n in a}
    spelled = {plain(n): n for n in names}
    best = {}
    for i, a in rock.items():
        n = spelled.get(plain(a["name"]))
        if n and (n not in best or a["fame"] > rock[best[n]]["fame"]):
            best[n] = i
    for n in sorted(names - set(best)):
        print("no such act:", n)
    act_of = {i: n for n, i in best.items()}
    # the singer and the band of that name are two entries
    act_of.update({i: a["name"] for i, a in rock.items() if a["name"] == "Marilyn Manson"})
    credits, first = collections.defaultdict(list), {}
    for r in rows("artist_credit_name"):
        if r[2] in act_of:
            credits[int(r[0])].append(act_of[r[2]])
            if r[1] == "0":
                first[r[0]] = act_of[r[2]]

    size, n = os.path.getsize(f"{MB}/recording"), 32
    songs = collections.defaultdict(dict)
    with Pool(4) as pool:
        for part in pool.imap_unordered(titles_worker, [(size * k // n, size * (k + 1) // n, dict(credits)) for k in range(n)]):
            for a, titles in part.items():
                for k, (title, count) in titles.items():
                    songs[a].setdefault(k, [title, 0])[1] += count

    def wd(name):
        with open(f"{WD}/{name}.csv", encoding="utf8", newline="") as f:
            return list(csv.reader(f))[1:]

    # how many languages have an article about the song, counted only for the act that performs it
    act_by_mbid = {rock[i]["mbid"]: n for n, i in best.items()}
    act_by_page = {q: act_by_mbid[m] for q, _, m in wd("bands_mb") if m in act_by_mbid}
    links = collections.defaultdict(dict)
    for q, count, en, mul, performer in wd("songs"):
        a = act_by_page.get(performer)
        title = re.sub(r"\s*\([^)]*\)$", "", en or mul).strip()
        if a and title:
            k = title.lower().replace("’", "'")
            links[a][k] = max(links[a].get(k, 0), int(count))
            songs[a].setdefault(k, [title, 1])

    prime = {r[0]: r[1] for r in rows("release_group_primary_type")}
    second = {r[0]: r[1] for r in rows("release_group_secondary_type")}
    group = {r[0]: (r[1], r[2], first[r[3]], prime.get(r[4], "")) for r in rows("release_group") if r[3] in first}
    kinds, other = collections.defaultdict(set), collections.defaultdict(list)
    for r in rows("release_group_secondary_type_join"):
        if r[0] in group:
            kinds[r[0]].add(second[r[1]])
    for r in rows("release_group_alias"):
        if r[1] in group:
            other[r[1]].append(r[2])
    year = {r[0]: int(r[2]) for r in rows("release_group_meta") if r[0] in group and r[2] != "\\N"}
    pages = {m: int(count) for _, count, m in wd("albums_mb")}
    albums = collections.defaultdict(list)
    for g, (mbid, title, a, kind) in group.items():
        if kind in ("Album", "EP"):
            albums[a].append((title, year.get(g), kinds[g] | {kind}, other[g], pages.get(mbid, 0)))

    joined = {r[0]: r[6] == "member of band" for r in rows("link_type") if r[4:6] == ["artist", "artist"] and (r[6] == "member of band" or "supporting musician" in r[6])}
    how = {r[0]: joined[r[1]] for r in rows("link") if r[1] in joined}
    members = collections.defaultdict(dict)
    for r in rows("l_artist_artist"):
        if r[1] in how and r[3] in act_of and r[2] in people:
            p = people[r[2]]
            have = members[act_of[r[3]]].get(r[2])
            members[act_of[r[3]]][r[2]] = [p["name"], [x[0] for x in p["alias"]], p.get("links", 0), how[r[1]] or bool(have and have[3])]
    pickle.dump(dict(songs=dict(songs), links=dict(links), albums=dict(albums), members=dict(members), women={r[0] for r in rows("artist") if r[12] == "2"}), open(f"{WORK}/one_act.pkl", "wb"), -1)
    for a in sorted(names):
        print(f"{a}: {len(songs[a])} songs, {len(albums[a])} albums, {len(members[a])} members")


if __name__ == "__main__":
    main()
