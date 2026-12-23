"""Step 0 of the wide-open questions: fetch the rock part of Wikidata as CSV files.

    python3 -I scripts/catalogue/wikidata.py <output dir> [table ...]

"Rock" is the genre rock music (Q11399) and everything below it. Name tables to fetch only those.
"""
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

OUT = sys.argv[1]
ROCK = "?g wdt:P279* wd:Q11399 . ?i wdt:P136 ?g ."
FAST = 'hint:Query hint:optimizer "None". '
LABEL = (
    'OPTIONAL{?i rdfs:label ?en FILTER(LANG(?en)="en")} '
    'OPTIONAL{?i rdfs:label ?mul FILTER(LANG(?mul)="mul")}'
)
# rock and musical groups, duos, supergroups, and similar
GROUPS = (
    "VALUES ?t {wd:Q215380 wd:Q5741069 wd:Q56816954 wd:Q2088357 wd:Q9212979 "
    "wd:Q641066 wd:Q216337 wd:Q56816265 wd:Q19464263}"
)


def rock_items(extra, kind, optional):
    """Rock items of one kind, with their labels and number of Wikipedia articles (?n, our measure of fame)."""
    return (
        f"SELECT DISTINCT ?i ?n ?en ?mul {extra} WHERE {{ {FAST}"
        f"{{SELECT DISTINCT ?i WHERE{{ ?g wdt:P279* wd:Q11399 . ?i wdt:P136 ?g . {kind} }}}} "
        f"?i wikibase:sitelinks ?n . {LABEL} {optional} }}"
    )


def plays(instruments):
    return (
        f"SELECT DISTINCT ?i ?n ?mb WHERE{{ VALUES ?k {{{instruments}}} "
        "?i wdt:P1303 ?k ; wdt:P434 ?mb ; wikibase:sitelinks ?n }"
    )


def works_as(occupations):
    return f"SELECT DISTINCT ?i ?o ?mb WHERE{{ VALUES ?o {{{occupations}}} ?i wdt:P106 ?o ; wdt:P434 ?mb }}"


TABLES = {
    "people": rock_items(
        "?mb ?c ?y", "?i wdt:P31 wd:Q5 .", "OPTIONAL{?i wdt:P434 ?mb} OPTIONAL{?i wdt:P27 ?c}"
    ),
    "songs": rock_items(
        "?p",
        "?i wdt:P31 ?t . VALUES ?t {wd:Q134556 wd:Q7366 wd:Q105543609 wd:Q207628 wd:Q55850593}",
        "OPTIONAL{?i wdt:P175 ?p}",
    ),
    "bands_mb": f"SELECT DISTINCT ?i ?n ?mb WHERE{{ {FAST}{ROCK} ?i wdt:P434 ?mb ; wikibase:sitelinks ?n . }}",
    "bands_nomb": (
        f"SELECT DISTINCT ?i ?n ?en WHERE{{ {FAST}{ROCK} ?i wdt:P31 ?t . {GROUPS} "
        'FILTER NOT EXISTS{?i wdt:P434 ?mb} ?i wikibase:sitelinks ?n ; rdfs:label ?en FILTER(LANG(?en)="en")}'
    ),
    "albums_mb": f"SELECT DISTINCT ?i ?n ?mb WHERE{{ {FAST}{ROCK} ?i wdt:P436 ?mb ; wikibase:sitelinks ?n . }}",
    "albums_nomb": (
        f"SELECT DISTINCT ?i ?n ?en WHERE{{ {FAST}{ROCK} ?i wdt:P31 wd:Q482994 . "
        'FILTER NOT EXISTS{?i wdt:P436 ?mb} ?i wikibase:sitelinks ?n ; rdfs:label ?en FILTER(LANG(?en)="en")}'
    ),
    "alias": (
        f"SELECT DISTINCT ?i ?a WHERE{{ {FAST}{ROCK} ?i wdt:P434 ?mb ; wikibase:sitelinks ?n . "
        'FILTER(?n>9) ?i skos:altLabel ?a FILTER(LANG(?a)="en") }'
    ),
    "play_guitar": plays("wd:Q6607"),
    "play_bass": plays("wd:Q46185"),
    "play_drums": plays("wd:Q128309"),
    # piano, synthesizer, keyboard, organ and the like
    "play_keys": plays("wd:Q5994 wd:Q52954 wd:Q163829 wd:Q1444 wd:Q211502 wd:Q853854 wd:Q1343007 wd:Q3512924"),
    # guitarist, drummer, bassist
    "occ": works_as("wd:Q855091 wd:Q386854 wd:Q584301"),
    # keyboardist, pianist, and the like
    "occ2": works_as("wd:Q1075651 wd:Q486748 wd:Q18814623"),
    "singers": (
        f"SELECT DISTINCT ?i ?o ?mb WHERE{{ {FAST}"
        "{SELECT DISTINCT ?i WHERE{ ?g wdt:P279* wd:Q11399 . ?i wdt:P136 ?g . ?i wdt:P31 wd:Q5 }} "
        "VALUES ?o {wd:Q177220 wd:Q488205 wd:Q2643890 wd:Q753110} ?i wdt:P106 ?o ; wdt:P434 ?mb }"
    ),
}


def fetch(name):
    request = urllib.request.Request(
        "https://query.wikidata.org/sparql",
        data=urllib.parse.urlencode({"query": TABLES[name]}).encode(),
        headers={"User-Agent": "rock-quiz-builder/0.1", "Accept": "text/csv"},
    )
    for attempt in range(4):
        try:
            data = urllib.request.urlopen(request, timeout=90).read()
            # a query that runs out of time still answers 200, with the error at the end
            if b"java.util.concurrent" in data or b"Exception" in data[-3000:]:
                raise RuntimeError("the query timed out")
            with open(f"{OUT}/{name}.csv", "wb") as f:
                f.write(data)
            print(name, data.count(b"\n") - 1, "rows", flush=True)
            return True
        except Exception as error:
            print(name, "failed:", error, flush=True)
            time.sleep(3 + 5 * attempt)
    return False


with ThreadPoolExecutor(3) as pool:
    done = list(pool.map(fetch, sys.argv[2:] or TABLES))
sys.exit(0 if all(done) else 1)
