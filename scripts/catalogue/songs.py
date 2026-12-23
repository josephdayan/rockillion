"""Step 2 of the wide-open questions: every song title by a rock act that fits one of the twists.

    python3 scripts/catalogue/songs.py <mbdump dir> <work dir>

Reads all recordings in MusicBrainz (about 35 million lines) and writes <work dir>/songs.pkl:
lower-case title -> [title, fame of its best-known act, number of recordings, that act, twists].
"""
import os
import pickle
import re
import sys
from multiprocessing import Pool

from words import SONG

MB, WORK = sys.argv[1:3]
CREDITS = pickle.load(open(f"{WORK}/credits.pkl", "rb"))


def song_worker(job):
    start, end = job
    twists = list(SONG.items())
    # "(live at…)", "(remastered)": says which recording it is, and is not part of the title
    tail = re.compile(
        r"\s*[\(\[][^\(\)\[\]]*(?:\b(?:live|remaster\w*|versi\w+|\w*mix\w*|edit\w*|demo|takes?|feat\w*|ft|acoustic\w*|session\w*|instrumental|bonus|mono|stereo|reprise|"
        r"from|with|single|album|outtake|karaoke|cover|unplugged|tracks?|studio|rehearsal|radio|extended|parts?|pt|alternat\w+|original\w*|tv|bbc|soundcheck|intro|outro|excerpt|"
        r"recorded|recording|vocals?|guitar|performed|by|tribute|7\"|12\")\b|\d{4}|^\s*[\(\[]\d+)[^\(\)\[\]]*[\)\]]\s*$",
        re.I,
    )
    skip = re.compile(r"\[(untitled|unknown|silence|data track)|interview|medley|commentary| / |^track \d+", re.I)
    out, dull = {}, set()
    with open(f"{MB}/recording", "rb") as f:
        f.seek(start)
        if start:
            f.readline()
        while f.tell() < end:
            chunk = f.readlines(min(1 << 23, max(1, end - f.tell())))
            if not chunk:
                break
            for line in chunk:
                p = line.split(b"\t", 4)
                credit = CREDITS.get(int(p[3]))
                if credit is None:
                    continue
                fame, act = credit
                title = p[2].decode("utf8")
                if skip.search(title):
                    continue
                while True:
                    cut = tail.sub("", title)
                    if cut == title or not cut:
                        break
                    title = cut
                key = title.lower().replace("’", "'")
                if key in dull:
                    continue
                have = out.get(key)
                if have is None:
                    hits = [k for k, t in twists if t.hit(title)] if len(title) <= 60 else []
                    if not hits:
                        dull.add(key)
                        continue
                    out[key] = [title, fame, 1, act, hits]
                else:
                    have[2] += 1
                    if fame > have[1]:
                        have[0], have[1], have[3] = title, fame, act
    return out


if __name__ == "__main__":
    size = os.path.getsize(f"{MB}/recording")
    n = 32
    merged = {}
    with Pool(4) as pool:
        for part in pool.imap_unordered(song_worker, [(size * k // n, size * (k + 1) // n) for k in range(n)]):
            for k, v in part.items():
                have = merged.get(k)
                if have is None:
                    merged[k] = v
                else:
                    have[2] += v[2]
                    if v[1] > have[1]:
                        have[0], have[1], have[3] = v[0], v[1], v[3]
    print("songs", len(merged))
    pickle.dump(merged, open(f"{WORK}/songs.pkl", "wb"), -1)
