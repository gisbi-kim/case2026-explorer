"""Build the public CASE 2026 programme index. Python 3.10+, requests, bs4."""

import argparse
from collections import Counter, defaultdict
import html
import json
from pathlib import Path
import re
import time
import unicodedata

import requests
from bs4 import BeautifulSoup

BASE = "https://ras.papercept.net/conferences/conferences/CASE26/program/"
DOI_PREFIX = "10.1109/case69030.2026."
CROSSREF = (
    "https://api.crossref.org/works?query.container-title=2026%20IEEE%2022nd%20"
    "International%20Conference%20on%20Automation%20Science%20and%20Engineering%20CASE"
    "&select=title,author,DOI,container-title,page"
    "&filter=from-pub-date:2026-08-01,type:proceedings-article,prefix:10.1109&rows=600"
)
DATES = {2: "2026-08-18", 3: "2026-08-19", 4: "2026-08-20"}

# Reviewed title variants between the programme and the IEEE proceedings.
# Both the title fragment and exact identifier must agree. The final entry
# differs by a leading article and has no Crossref byline to compare.
VARIANTS = {
    "ThCT2.4": ("11704217", "Boundary H"),
    "WeAT2.2": ("11704390", "CGGT"),
    "ThBT2.5": ("11704160", "Underactuated Hotend Switching"),
    "ThCT9.6": ("11704507", "EffNet-B4-SE"),
    "ThCT10.1": ("11704447", "Closed-Loop Type 1 Diabetes Control"),
    "TuAT7.3": ("11704279", "LLM-Based Maritime Risk Scenario Generation"),
    "TuCT7.2": ("11704137", "Signal Anomaly Inspection and Localization"),
    "TuCT6.4": ("11704152", "Robotic Agentic Platform for Intelligent"),
    "ThBT9.1": ("11704535", "3D Multi-UAV Pursuit-Evasion"),
    "WeAT3.6": ("11704310", "VacGrasp"),
    "TuCT7.5": ("11704531", "Facilitating Pricing Strategies"),
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def download(url):
    for pause in (3, 10, 30, 0):
        try:
            response = requests.get(url, timeout=(12, 100))
            response.raise_for_status()
            return response.content
        except requests.RequestException:
            if not pause:
                raise
            time.sleep(pause)


def text(node):
    return " ".join(node.get_text(" ", strip=True).replace("\u200c", "").split())


def key(title):
    title = html.unescape(re.sub(r"<[^>]*>", "", title))
    title = unicodedata.normalize("NFKD", title).casefold()
    return "".join(c for c in title if c.isalnum())


def papers(raw, day):
    soup = BeautifulSoup(raw, "html.parser", from_encoding="windows-1252")
    require(f"August {day+16}, 2026" in text(soup.title), f"Check programme day {day}")
    for table in soup.select("table.trk"):
        if not table.select_one("tr.pHdr"):
            continue
        header, topic = table.select("tr.sHdr")
        code, room = map(text, header.select("td"))
        session, kind = map(text, topic.select("td"))
        if session.startswith("Best Paper Award Session"):
            kind = "Best Paper Award Session"
        groups = defaultdict(list)
        for row in table.select("tr[data-paper-anchor]"):
            groups[row["data-paper-anchor"]].append(row)
        for anchor, group in groups.items():
            label = group[0].select_one("a[name]")
            require(label and label["name"] == anchor, f"Unknown paper anchor {anchor}")
            slot, paper = text(label).split(", Paper ")
            require(paper.startswith(code + "."), f"Invalid session code for {paper}")
            authors, affiliations, keywords = [], [], []
            title = ""
            for row in group:
                if "author-row" in row.get("class", []):
                    name, organisation = map(text, row.select("td"))
                    family, given = name.split(",")
                    authors.append(given.strip() + " " + family.strip().rstrip("*"))
                    if organisation and organisation.casefold() not in {a.casefold() for a in affiliations}:
                        affiliations.append(organisation)
                if node := row.select_one(".pTtl"):
                    title = text(node).removesuffix(" (I)")
                for node in row.select('a[href^="CASE26_KeywordIndexWeb.html#"]'):
                    if text(node) not in keywords:
                        keywords.append(text(node))
            item = {
                "id": paper, "title": title, "authors": authors, "affiliations": affiliations,
                "session": session, "code": code, "date": DATES[day],
                "time": slot.replace("-", "–"), "room": room, "type": kind,
                "url": BASE + f"CASE26_ContentListWeb_{day}.html#{anchor}",
            }
            if keywords:
                item["keywords"] = keywords
            yield item


def add_dois(items, works):
    by_doi = {w["DOI"].lower(): w for w in works if w["DOI"].lower().startswith(DOI_PREFIX)}
    by_title = {key(w["title"][0]): doi for doi, w in by_doi.items()}
    require(len(by_title) == len(by_doi) == 424, "Review IEEE proceedings coverage")
    for item in items:
        title = key(item["title"])
        doi = by_title.get(title)
        if not doi and item["id"] in VARIANTS:
            suffix, fragment = VARIANTS[item["id"]]
            doi = DOI_PREFIX + suffix
            work = by_doi[doi]
            require(key(fragment) in title and key(fragment) in key(work["title"][0]), doi)
            if work.get("author"):
                family = key(work["author"][0]["family"])
                require(key(item["authors"][0]).endswith(family), f"Check first author for {doi}")
        if doi:
            item["doi"] = doi


def validate(items):
    required = {"id", "title", "authors", "affiliations", "session", "code",
                "date", "time", "room", "type", "url"}
    require(Counter(p["date"] for p in items) == dict(zip(DATES.values(), [169, 158, 197])),
            "Unexpected schedule")
    require(Counter(p["type"] for p in items) == {
        "Regular Session": 318, "Special Session": 190, "Best Paper Award Session": 16
    }, "Unexpected session types")
    for field in ("id", "title", "url"):
        require(len({p[field] for p in items}) == 524, f"Duplicate {field}")
    require(len({p["code"] for p in items}) == 92, "Unexpected session count")
    dois = [p["doi"] for p in items if "doi" in p]
    require(len(dois) == len(set(dois)) == 424, "Incomplete DOI reconciliation")
    for p in items:
        require(required <= p.keys() <= required | {"keywords", "doi"}, p["id"])
        require(all(p.values()) and all(p["authors"]) and all(p["affiliations"]), p["id"])
        require(len(p["affiliations"]) == len({a.casefold() for a in p["affiliations"]}), p["id"])
        require(re.fullmatch(r"\d{2}:\d{2}–\d{2}:\d{2}", p["time"]), p["id"])
        require(re.fullmatch(re.escape(BASE) + r"CASE26_ContentListWeb_[234]\.html#\w+", p["url"]), p["id"])
        if "doi" in p:
            require(re.fullmatch(re.escape(DOI_PREFIX) + r"\d+", p["doi"]), p["doi"])
        require(not re.search(r"@|\.pdf\b|abstract:", json.dumps(p), re.I), p["id"])
    print(f"{len(items)} papers in 92 sessions, {len(dois)} proceedings DOIs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("data.json"))
    parser.add_argument("--check", action="store_true", help="Validate existing JSON offline")
    args = parser.parse_args()
    if args.check:
        validate(json.loads(args.output.read_text(encoding="utf-8")))
        return
    items = []
    for day in DATES:
        raw = download(BASE + f"CASE26_ContentListWeb_{day}.html")
        items.extend(papers(raw, day))
    works = json.loads(download(CROSSREF))["message"]["items"]
    add_dois(items, works)
    validate(items)
    args.output.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
