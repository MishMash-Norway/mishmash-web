#!/usr/bin/env python3
"""Course descriptions for the course directory (issue #77, phase 2).

DBH gives every course's code and name but no description, so a course whose
name does not say what it is about is missed by scripts/sync_courses_from_dbh.py.
This script fetches the public course page of every course at the partner
institutions that DBH lists for one year, keeps the page text, and proposes the
courses whose description matches the same keywords as the titles.

Fetching is slow by design: one request per second per institution, with the
institutions in parallel. Each page is appended to
temp/course-descriptions/<institution code>.jsonl as it arrives, so the same
command resumes where it stopped. Nothing on the site changes.

    python3 scripts/fetch_course_descriptions.py                    # fetch, then propose
    python3 scripts/fetch_course_descriptions.py --only 1150 1120   # some institutions
    python3 scripts/fetch_course_descriptions.py --propose-only     # no fetching
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import re
import sys
import threading
import time
from collections import Counter, defaultdict
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sync_courses_from_dbh import LEVELS, PATTERNS, SEMESTERS, fetch, partner_names  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TEMP = ROOT / "temp"
STORE = TEMP / "course-descriptions"
HEADERS = {"User-Agent": "mishmash.no course directory (https://mishmash.no/education/courses/)"}
DELAY = 1.0          # seconds between requests to one institution
MAX_TEXT = 40000     # characters of page text kept per course
# A sentence that mentions AI only to regulate its use in exams and assignments
# says nothing about what the course is about; most course pages now have one.
RULES = re.compile(r"fusk|juks|hjelpemid|eksamen|exam|egenerklæring|plagi|sensur|innlever|kildehenvis|kjeldevis|"
                   r"studiestøtte|læringsstøtte|ureglementert|cheat|source referenc|submission|assignment|"
                   r"retningslinje|guideline|tillat|permitted|allowed|chatgpt|skjema|bruksområde|forklare et begrep|"
                   r"bruk av (generativ )?(kunstig intelligens|ki\b)|om ki:|use of (generative )?(ai|artificial)", re.I)
# One sentence that only names AI in general is a weak sign; a specific term (machine learning, music technology) is not.
GENERAL = {"ki", "ai", "kunstig intelligens", "artificial intelligence"}
BOILERPLATE = 0.2    # a line on more than this share of an institution's pages is navigation


def base(code: str) -> str:
    """DBH code without its version suffix: AIS2375-1 -> AIS2375, DTE-2501-1 -> DTE-2501."""
    return re.sub(r"-\d+$", "", code)


def version(code: str) -> str:
    m = re.search(r"-(\d+)$", code)
    return m.group(1) if m else "1"


# Institution code in DBH -> function from DBH course code to page URL(s), tried in order.
RESOLVERS = {
    "1150": lambda c, y, x: [f"https://www.ntnu.no/studier/emner/{base(c)}"],
    "1120": lambda c, y, x: [f"https://www.uib.no/emne/{base(c)}"],
    "1160": lambda c, y, x: [f"https://www.uis.no/nb/course/{base(c)}_{version(c)}"],
    "1175": lambda c, y, x: [f"https://student.oslomet.no/studier/-/studieinfo/emne/{base(c)}/{y}/H%C3%98ST",
                          f"https://student.oslomet.no/studier/-/studieinfo/emne/{base(c)}/{y}/V%C3%85R"],
    "0238": lambda c, y, x: [f"https://www.hvl.no/studier/studieprogram/emne/{base(c)}"],
    "1174": lambda c, y, x: [f"https://www.nord.no/studier/emner/{base(c)}"],
    "1130": lambda c, y, x: [f"https://uit.no/utdanning/aktivt/emne/{base(c)}"],
    "1177": lambda c, y, x: [f"https://studiekatalog.edutorium.no/inn/nb/emne/{base(c)}"],
    "8223": lambda c, y, x: [f"https://www.nla.no/your-studies/emneplan/{base(c)}"],
    "6220": lambda c, y, x: [f"https://khio.no/emner/{c.lower()}"],
    "1171": lambda c, y, x: [f"https://www.uia.no/studier/emner/{yy}/{s}/{base(c).lower()}.html"
                             for yy, s in ((y, "host"), (y, "var"), (y + 1, "var"), (y - 1, "host"))],
    "1220": lambda c, y, x: [f"https://www.aho.no/{tree}/{yy}/{s}/{base(c).replace(' ', '-').lower()}.html"
                             for tree, sems in (("studier/emner", ("host", "var")), ("english/studies/courses", ("autumn", "spring")))
                             for yy in (y, y + 1) for s in sems],
    "8241": lambda c, y, x: bi_urls(c),
    "1110": lambda c, y, x: [x["index"][base(c).upper()]] if base(c).upper() in x["index"] else search(
        x, f"https://www.uio.no/studier/emner/?vrtx=search&query={base(c)}", rf'href="([^"]*/studier/emner/[^/"]+/[^/"]+/{re.escape(base(c))}/)', "https://www.uio.no"),
    "0256": lambda c, y, x: search(
        x, f"https://www.hiof.no/studier/emner/?vrtx=search&query={base(c)}", rf'href="([^"]*/{re.escape(base(c).lower())}\.html)"', "https://www.hiof.no"),
    "8227": lambda c, y, x: wp_link(x, base(c).lower()),
    "1210": lambda c, y, x: [x["index"][base(c).upper()]] if base(c).upper() in x["index"] else [],
    "8253": lambda c, y, x: [x["index"][base(c).upper()]] if base(c).upper() in x["index"] else [],
}

# Institutions whose pages are found from a listing, fetched once per run: code -> URL.
def uio_index(session: requests.Session, year: int) -> dict[str, str]:
    out = {}
    for n in range(1, 30):
        html = session.get(f"https://www.uio.no/studier/emner/alle/?page={n}&u-page={n}", timeout=60).text
        time.sleep(DELAY)
        links = re.findall(r'href="([^"]*/studier/emner/[^/"]+/[^/"]+/([^/"]+)/index\.html)"', html)
        if not links:
            break
        for href, code in links:
            out.setdefault(code.upper(), "https://www.uio.no" + href if href.startswith("/") else href)
    return out


def nmh_index(session: requests.Session, year: int) -> dict[str, str]:
    out = {}
    for yy in range(year, year - 6, -1):
        r = session.get(f"https://nmh.no/studiehandboker/startkull-{yy}", timeout=60)
        time.sleep(DELAY)
        for href, text in re.findall(r'href="((?:https://nmh\.no)?/studiehandboker/startkull-\d+/emner/[^"]+)"[^>]*>\s*([^<]+)<', r.text):
            code = text.split(" - ")[0].strip().upper()
            out.setdefault(code, href if href.startswith("http") else "https://nmh.no" + href)
    return out


def kristiania_index(session: requests.Session, year: int) -> dict[str, str]:
    items = session.get("https://www.kristiania.no/api/search/syllabus?take=20000", timeout=120).json()["items"]
    rank = {"Active": 0, "Upcoming": 1}
    out, best = {}, {}
    for it in items:
        code = it["name"].rsplit(" ", 1)[-1].upper()
        r = rank.get((it.get("status") or {}).get("value"), 2)
        if code not in best or r < best[code]:
            best[code] = r
            out[code] = "https://www.kristiania.no" + it["url"]
    return out


INDEXES = {"1110": uio_index, "1210": nmh_index, "8253": kristiania_index}

# Kristiania sends the course text as JSON inside a script, not as markup.
JSON_BODIES = {"8253"}


def bi_urls(code: str) -> list[str]:
    """DBH BIK25501 -> BI's BIK-2550 (the last digit is the version), with the full number as a fallback."""
    m = re.match(r"([A-ZÆØÅ]+)\s*(\d+)", base(code).upper())
    if not m:
        return []
    letters, digits = m.groups()
    return [f"https://programmeinfo.bi.no/nb/course/{letters}-{digits[:-1]}",
            f"https://programmeinfo.bi.no/nb/course/{letters}-{digits}"]


def search(ctx: dict, url: str, pattern: str, host: str) -> list[str]:
    """One search request on the institution's site; the first link that matches the pattern."""
    try:
        html = ctx["session"].get(url, timeout=60).text
    except requests.RequestException:
        return []
    time.sleep(DELAY)
    m = re.search(pattern, html, re.I)
    if not m:
        return []
    href = m.group(1)
    return [host + href if href.startswith("/") else href]


def wp_link(ctx: dict, slug: str) -> list[str]:
    """Barratt Due's WordPress knows each course by its code as slug."""
    try:
        items = ctx["session"].get(f"https://barrattdue.no/wp-json/wp/v2/studier?slug={slug}&_fields=link", timeout=60).json()
    except (requests.RequestException, ValueError):
        return []
    time.sleep(DELAY)
    links = [i["link"] for i in items if isinstance(i, dict) and i.get("link")]
    return sorted(links, key=lambda l: "/en/" in l)[:1]  # the Norwegian page first


def json_bodies(html: str) -> str:
    """The "body":{"value":"..."} strings in a page's scripts, decoded and joined."""
    parts = []
    for raw in re.findall(r'"heading":"((?:[^"\\]|\\.)*)","body":\{"value":"((?:[^"\\]|\\.)*)"', html):
        try:
            head, body = (json.loads(f'"{s}"') for s in raw)
        except ValueError:
            continue
        parts.append(head + "\n" + page_text(body))
    title = re.search(r"<title>([^<]*)</title>", html)
    return ((title.group(1) + "\n") if title else "") + "\n".join(parts)


class Text(HTMLParser):
    """Visible text of a page, one line per block, without scripts, styles and page chrome."""
    SKIP = {"script", "style", "noscript", "svg", "nav", "header", "footer", "head"}
    BLOCK = {"p", "div", "li", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "section", "article", "br", "dd", "dt"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.parts: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.depth += 1
        elif tag in self.BLOCK:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.depth:
            self.depth -= 1
        elif tag in self.BLOCK:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.depth:
            self.parts.append(data)

    def text(self) -> str:
        lines = (re.sub(r"\s+", " ", l).strip() for l in "".join(self.parts).split("\n"))
        return "\n".join(l for l in lines if l)


def page_text(html: str) -> str:
    p = Text()
    p.feed(html)
    return p.text()[:MAX_TEXT]


def courses_for(year: int) -> dict[str, dict]:
    """Courses at the partner institutions in DBH for one year, keyed by institution code and course code."""
    rows = []
    for sem in SEMESTERS:
        rows += fetch(year, sem)
    partners = set(partner_names())
    out: dict[str, dict] = {}
    for r in rows:
        if r["Institusjonsnavn"] not in partners:
            continue
        key = f'{r["Institusjonskode"]}|{r["Emnekode"]}'
        c = out.setdefault(key, {
            "institution": r["Institusjonsnavn"], "institution_code": r["Institusjonskode"],
            "code": r["Emnekode"], "title": r["Emnenavn"], "faculty": r.get("Avdelingsnavn") or "",
            "level": LEVELS.get(r.get("Nivåkode"), r.get("Nivånavn") or ""), "credits": r.get("Studiepoeng") or "",
            "language": r.get("Underv.språk") or "", "semesters": set(),
        })
        c["semesters"].add(SEMESTERS[r["Semester"]])
    return out


def about(text: str, code: str, title: str) -> bool:
    """The page is about this course if it names its code or most of the words of its title."""
    low = text.lower()
    if base(code).lower() in low or base(code).replace("-", "").lower() in low.replace(" ", ""):
        return True
    words = [w for w in re.findall(r"\w{4,}", title.lower())]
    return bool(words) and sum(w in low for w in words) >= 0.75 * len(words)


def done_codes(path: Path) -> set[str]:
    if not path.exists():
        return set()
    return {json.loads(l)["code"] for l in path.read_text(encoding="utf-8").splitlines() if l.strip()}


def fetch_institution(inst: str, codes: list[str], title: dict[str, str], year: int, lock: threading.Lock) -> None:
    path = STORE / f"{inst}.jsonl"
    todo = [c for c in codes if c not in done_codes(path)]
    session = requests.Session()
    session.headers.update(HEADERS)
    ctx = {"session": session, "index": {}}
    if todo and inst in INDEXES:
        try:
            ctx["index"] = INDEXES[inst](session, year)
        except (requests.RequestException, ValueError, KeyError) as e:
            print(f"{inst}: listing failed ({e})", flush=True)
    with lock:
        print(f"{inst}: {len(codes)} courses, {len(todo)} to fetch"
              + (f", {len(ctx['index'])} in the listing" if inst in INDEXES else ""), flush=True)
    for i, code in enumerate(todo, 1):
        rec = {"code": code, "url": "", "status": 0, "text": ""}
        for url in RESOLVERS[inst](code, year, ctx):
            try:
                r = session.get(url, timeout=30)
                rec.update(url=r.url, status=r.status_code)
                if r.ok:
                    if "charset" not in r.headers.get("content-type", "").lower():
                        r.encoding = "utf-8"  # Innlandet's catalogue sends no charset; requests would guess Latin-1
                    rec["text"] = json_bodies(r.text) if inst in JSON_BODIES else page_text(r.text)
                    if not about(rec["text"], code, title[code]):
                        rec["status"] = 204  # a page, but not this course's (a redirect to a front page, an empty shell)
            except requests.RequestException as e:
                rec.update(url=url, status=-1, text=str(e)[:200])
            time.sleep(DELAY)
            if rec["status"] == 200:
                break
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        if i % 200 == 0:
            with lock:
                print(f"{inst}: {i} of {len(todo)}", flush=True)
    with lock:
        print(f"{inst}: finished", flush=True)


def strip_boilerplate(texts: list[str]) -> list[str]:
    """Drop the lines that recur on many of an institution's pages (menus, footers, cookie text)."""
    counts = Counter(l for t in texts for l in set(t.splitlines()))
    limit = max(5, BOILERPLATE * len(texts))
    return ["\n".join(l for l in t.splitlines() if counts[l] <= limit) for t in texts]


def repair(text: str) -> str:
    """UTF-8 read as Latin-1 (mÃ¥ter for måter), from pages fetched before the charset fix."""
    if "Ã" not in text:
        return text
    try:
        return text.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return text


def content(text: str) -> str:
    """The page text without the sentences that only set rules for the use of AI."""
    sentences = re.split(r"(?<=[.!?])\s+|\n", text)
    return "\n".join(s for s in sentences if not RULES.search(s))


def propose(courses: dict[str, dict], year: int) -> Path:
    by_inst = defaultdict(list)
    for path in sorted(STORE.glob("*.jsonl")):
        for l in path.read_text(encoding="utf-8").splitlines():
            if l.strip():
                by_inst[path.stem].append(json.loads(l))
    rows, stats = [], Counter()
    for inst, recs in by_inst.items():
        ok = [{**r, "text": repair(r["text"])} for r in recs if r["status"] == 200 and r["text"]]
        cleaned = strip_boilerplate([r["text"] for r in ok])
        stats[inst, "fetched"] = len(recs)
        stats[inst, "ok"] = len(ok)
        for r, text in zip(ok, cleaned):
            text = content(text)
            c = courses.get(f"{inst}|{r['code']}")
            if not c:
                continue
            title_hits = [k for k, p in PATTERNS.items() if p.search(c["title"])]
            terms = {k: sorted({m.group(0).lower() for m in p.finditer(text)}) for k, p in PATTERNS.items()}
            desc_hits = [k for k, t in terms.items() if t]
            if not (title_hits or desc_hits):
                continue
            sentences = sum(1 for s in text.split("\n") if any(p.search(s) for p in PATTERNS.values()))
            first = next((p.search(text) for p in PATTERNS.values() if p.search(text)), None)
            snippet = text[max(0, first.start() - 120): first.end() + 120].replace("\n", " ") if first else ""
            rows.append({**c, "semesters": " ".join(sorted(c["semesters"])), "url": r["url"],
                         "match_title": " ".join(title_hits), "match_description": " ".join(desc_hits),
                         "sentences": sentences,
                         "strength": "title" if title_hits else (
                             "strong" if sentences >= 2 or any(t not in GENERAL for k in terms for t in terms[k])
                             and sentences >= 1 else "weak"),
                         "terms": "; ".join(t for k in terms for t in terms[k]), "snippet": snippet})
            stats[inst, "title"] += bool(title_hits)
            stats[inst, "description only"] += bool(desc_hits and not title_hits)
    # Title matches first, then by how many sentences of the description match.
    rows.sort(key=lambda r: (not r["match_title"], -r["sentences"], r["institution"], r["code"]))
    out = TEMP / f"course-candidates-descriptions-{year}.csv"
    fields = ["institution", "code", "title", "level", "credits", "language", "semesters", "faculty",
              "strength", "match_title", "match_description", "sentences", "terms", "url", "snippet", "institution_code"]
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    names = {c["institution_code"]: c["institution"] for c in courses.values()}
    print(f"{'institution':55} fetched   ok  title  description only")
    for inst in sorted(by_inst):
        print(f"{names.get(inst, inst):55} {stats[inst, 'fetched']:7} {stats[inst, 'ok']:4} {stats[inst, 'title']:6} "
              f"{stats[inst, 'description only']:6}")
    print(f"Candidates: {len(rows)}, of which {sum(1 for r in rows if not r['match_title'])} by description only")
    for k, v in Counter(r["strength"] for r in rows).most_common():
        print(f"  {k}: {v}")
    print(f"Written: {out.relative_to(ROOT)}")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--year", type=int, default=date.today().year, help="DBH year (default: this year)")
    ap.add_argument("--only", nargs="*", help="Institution codes in DBH to fetch")
    ap.add_argument("--limit", type=int, help="Fetch a random sample of this many courses per institution (for testing)")
    ap.add_argument("--propose-only", action="store_true", help="Do not fetch, only propose from what is stored")
    args = ap.parse_args()

    courses = courses_for(args.year)
    STORE.mkdir(parents=True, exist_ok=True)
    if not args.propose_only:
        by_inst = defaultdict(list)
        for c in courses.values():
            by_inst[c["institution_code"]].append(c["code"])
        lock = threading.Lock()
        threads = []
        for inst, codes in sorted(by_inst.items()):
            if inst not in RESOLVERS:
                print(f"{inst}: no resolver yet ({courses[f'{inst}|{codes[0]}']['institution']}), skipped", flush=True)
                continue
            if args.only and inst not in args.only:
                continue
            codes = sorted(codes)
            if args.limit:
                codes = random.Random(1).sample(codes, min(args.limit, len(codes)))
            title = {c: courses[f"{inst}|{c}"]["title"] for c in codes}
            t = threading.Thread(target=fetch_institution, args=(inst, codes, title, args.year, lock))
            t.start()
            threads.append(t)
        for t in threads:
            t.join()
    propose(courses, args.year)
    return 0


if __name__ == "__main__":
    sys.exit(main())
