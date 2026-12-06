#!/usr/bin/env python3
"""Refreshes data/publications.json from INSPIRE.

    python3 tools/update_publications.py && python3 tools/build.py

Entries already in the file keep their category, their hand-corrected title and
their topics (the areas of the energy scale on the home page).
A new entry is classified by a simple rule (see `classify`); a new title that
contains TeX or MathML is reported so that it can be corrected by hand in the
JSON file.
"""
import json
import os
import re
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "data", "publications.json")
ME = "Robert Szafron"
QUERY = "a R.Szafron.1"
FIELDS = "titles,authors.full_name,author_count,collaborations,arxiv_eprints,publication_info,dois,document_type,earliest_date,texkeys,control_number"
JOURNAL = {"Phys.Rev.Lett.": "Phys. Rev. Lett.", "Phys.Rev.D": "Phys. Rev. D", "Phys.Rev.A": "Phys. Rev. A",
           "Phys.Lett.B": "Phys. Lett. B", "Nucl.Phys.B": "Nucl. Phys. B", "Eur.Phys.J.C": "Eur. Phys. J. C",
           "Eur.Phys.J.ST": "Eur. Phys. J. ST", "J.Phys.G": "J. Phys. G", "Phys.Part.Nucl.": "Phys. Part. Nucl.",
           "Acta Phys.Polon.B": "Acta Phys. Polon. B", "Nucl.Phys.B Proc.Suppl.": "Nucl. Phys. B Proc. Suppl.",
           "Prog.Part.Nucl.Phys.": "Prog. Part. Nucl. Phys.", "J.Univ.Sci.Tech.China": "J. Univ. Sci. Tech. China",
           "CERN Yellow Reports: Monographs": "CERN Yellow Rep. Monogr."}


def name(full):
    if "," in full:
        last, first = [s.strip() for s in full.split(",", 1)]
        full = f"{first} {last}"
    return ME if full in ("R. Szafron", "R Szafron") else full


def journal_ref(m):
    for pi in m.get("publication_info") or []:
        jt = pi.get("journal_title")
        if not jt or pi.get("material") == "erratum":
            continue
        vol, yr = pi.get("journal_volume", ""), pi.get("year", "")
        pg = pi.get("artid") or pi.get("page_start") or ""
        if jt == "JHEP":
            return f"JHEP {vol} ({yr}) {pg}".strip()
        s = f"{JOURNAL.get(jt, jt)} {vol}".strip()
        if yr:
            s += f" ({yr})"
        return s + (f" {pg}" if pg else "")
    return ""


def classify(types, n):
    if "thesis" in types:
        return "thesis"
    if "proceedings" in types or n > 10:
        return "report"
    if "conference paper" in types:
        return "proceedings"
    return "paper"


def main():
    old = {p["key"]: p for p in json.load(open(PATH, encoding="utf-8"))}
    url = "https://inspirehep.net/api/literature?" + urllib.parse.urlencode(
        {"q": QUERY, "size": 500, "sort": "mostrecent", "fields": FIELDS})
    hits = json.load(urllib.request.urlopen(url, timeout=120))["hits"]["hits"]
    out, new = [], []
    for h in hits:
        m = h["metadata"]
        key = m["texkeys"][0]
        n = m.get("author_count", len(m.get("authors", [])))
        prev = old.get(key)
        title = prev["title"] if prev else m["titles"][0]["title"]
        authors = [name(a["full_name"]) for a in m.get("authors", [])]
        if n > 10:
            collab = [c["value"] for c in m.get("collaborations", [])]
            who = ", ".join(c if "ollab" in c else c + " Collaboration" for c in collab) if collab else f"{authors[0]} et al."
            authors = [f"{who} ({n} authors)"]
        date = m.get("earliest_date", "")
        entry = dict(key=key, cat=prev["cat"] if prev else classify(m.get("document_type", []), n), title=title,
                     authors=authors, n_authors=n, date=date, year=int(date[:4]) if date else None,
                     journal=journal_ref(m), arxiv=(m.get("arxiv_eprints") or [{}])[0].get("value"),
                     doi=(m.get("dois") or [{}])[0].get("value"), inspire=m["control_number"],
                     topics=prev.get("topics", []) if prev else [])
        out.append(entry)
        if not prev:
            new.append(entry)
    json.dump(out, open(PATH, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"{len(out)} records, {len(new)} new")
    if new:
        print("Give each new entry its topics (bound, muon, flavor, collider, future, eft, gravity, bsm) in the JSON file.")
    for e in new:
        flag = "  <-- fix the mathematics in this title by hand" if re.search(r"[$\\]|<math", e["title"]) else ""
        print(f"  [{e['cat']}] {e['key']}: {e['title']}{flag}")


if __name__ == "__main__":
    main()
