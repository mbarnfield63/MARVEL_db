"""Union new citing works into the worklist: OpenAlex citers of the four seeds + Web of Science exports.

    python wos_union.py [wos_export ...]

WoS exports: "Tab delimited file" (savedrecs.txt; columns DI, UT, PY, AU, TI) or BibTeX
(savedrecs.bib; doi / unique-id fields). A work is new when neither its DOI nor, failing a
DOI, its WoS UT is in worklist.tsv or extra_worklist.tsv. New works are appended to
extra_worklist.tsv (tracked) with ranks from 310 up and tier "extra"; existing ranks never
change. Then: python harvest.py extra_worklist.tsv extra, and verdicts in decisions.py.
"""
import csv, os, re, sys
from harvest import MAILTO, get

ROOT = os.path.dirname(os.path.abspath(__file__))
EXTRA = os.path.join(ROOT, "extra_worklist.tsv")
COLS = ["rank", "doi", "year", "first_author", "title", "molecules_mentioned",
        "has_marvel_data_guess", "data_location", "notes"]
SEEDS = {  # label -> OpenAlex work id
    "MARVEL-I": "W2139332694", "MARVEL-II": "W2168850167",
    "MARVEL-III": "W2909363400", "MARVEL-IV": "W4390670550",  # 10.1038/s41598-023-46665-0
}


def norm(doi):
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", (doi or "").strip().lower())


def openalex(label, wid):
    cursor = "*"
    while cursor:
        params = {"filter": f"cites:{wid}", "per-page": 200, "cursor": cursor, "mailto": MAILTO,
                  "select": "id,doi,title,publication_year,authorships"}
        if os.environ.get("OPENALEX_API_KEY"):
            params["api_key"] = os.environ["OPENALEX_API_KEY"]
        for _ in range(3):
            r = get("https://api.openalex.org/works", params=params)
            if r is not None and r.status_code == 200:
                break
        else:
            sys.exit(f"OpenAlex failed for {label}")
        js = r.json()
        for w in js["results"]:
            au = w.get("authorships") or []
            fam = ((au[0].get("author") or {}).get("display_name") or "").split()[-1:] if au else []
            yield {"doi": norm(w.get("doi")), "year": str(w.get("publication_year") or ""),
                   "first_author": "".join(fam), "title": w.get("title") or "", "src": f"openalex:{label}"}
        cursor = js["meta"].get("next_cursor")


def wos(path):
    raw = open(path, "rb").read()
    txt = raw.decode("utf-16") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else raw.decode("utf-8-sig", "replace")
    if txt.lstrip().startswith("@"):  # BibTeX export
        for e in re.split(r"\n(?=@)", txt):
            f = dict((k.lower(), " ".join(v.split())) for k, v in
                     re.findall(r"(\w[\w-]*)\s*=\s*[{\"]\{?(.*?)\}?[}\"],?\s*$", e, re.M))
            if f:
                yield {"doi": norm(f.get("doi")), "ut": f.get("unique-id", ""), "year": f.get("year", ""),
                       "first_author": f.get("author", "").split(",")[0], "title": f.get("title", ""),
                       "src": "wos:" + os.path.basename(path)}
        return
    for r in csv.DictReader(txt.splitlines(), delimiter="\t"):  # tab-delimited export
        yield {"doi": norm(r.get("DI")), "ut": r.get("UT", ""), "year": r.get("PY", ""),
               "first_author": (r.get("AU") or "").split(";")[0].split(",")[0].replace(" et al.", ""), "title": r.get("TI", ""),
               "src": "wos:" + os.path.basename(path)}


def keys(w):
    """DOI and WoS UT; the title (+year) only for works with neither, e.g. theses and no-DOI OpenAlex records."""
    k = {x for x in (w.get("doi"), (w.get("ut") or "").lower()) if x}
    return k or {"t:" + re.sub(r"[^a-z0-9]", "", (w.get("title") or "").lower())[:80] + str(w.get("year") or "")}


def main():
    rows = []
    for p in (os.path.join(ROOT, "worklist.tsv"), EXTRA):
        if os.path.exists(p):
            rows += list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"))
    seen = {}
    for r in rows:
        ut = re.search(r"WOS:\w+", r.get("notes", ""))
        for k in keys({"doi": norm(r["doi"]), "ut": ut and ut.group(0), "title": r["title"], "year": r["year"]}):
            seen[k] = r
    extra = [r for r in rows if int(r["rank"]) > 309]
    nxt = max([309] + [int(r["rank"]) for r in extra]) + 1
    found = [w for lab, wid in SEEDS.items() for w in openalex(lab, wid)]
    for p in sys.argv[1:]:
        found += list(wos(p))
    added = 0
    for w in found:
        old = next((seen[k] for k in keys(w) if k in seen), None)
        if old is not None:
            if old in extra and w["src"] not in old["notes"]:
                old["notes"] += f"; {w['src']}"
            continue
        r = {"rank": str(nxt), "doi": w["doi"], "year": w["year"], "first_author": w["first_author"],
             "title": " ".join(w["title"].split()), "molecules_mentioned": "", "has_marvel_data_guess": "extra",
             "data_location": "", "notes": "; ".join(x for x in (w["src"], w.get("ut") and w["ut"].upper()) if x)}
        nxt += 1; added += 1
        extra.append(r)
        for k in keys(w):
            seen[k] = r
    with open(EXTRA, "w", encoding="utf-8", newline="\n") as f:
        wr = csv.DictWriter(f, COLS, delimiter="\t", lineterminator="\n")
        wr.writeheader()
        wr.writerows(extra)
    print(f"{len(found)} works read, {added} new -> extra_worklist.tsv ({len(extra)} rows)")


def selftest():
    import tempfile
    d = tempfile.mkdtemp()
    open(f"{d}/a.txt", "w").write("PT\tAU\tTI\tPY\tDI\tUT\nJ\tSmith, J; Doe, A\tT1\t2025\t10.1/X\tWOS:0001\n")
    open(f"{d}/b.bib", "w").write("@article{ WOS:0002,\nAuthor = {Roe, B and Poe, C},\nTitle = {T2},\n"
                                  "Year = {2024},\nDOI = {10.2/Y},\nUnique-ID = {WOS:0002},\n}\n")
    a, b = list(wos(f"{d}/a.txt")), list(wos(f"{d}/b.bib"))
    assert (a[0]["doi"], a[0]["ut"], a[0]["first_author"], a[0]["year"]) == ("10.1/x", "WOS:0001", "Smith", "2025"), a
    assert (b[0]["doi"], b[0]["ut"], b[0]["first_author"], b[0]["year"]) == ("10.2/y", "WOS:0002", "Roe", "2024"), b
    assert keys({"doi": "", "ut": "WOS:1"}) == {"wos:1"}
    assert keys({"title": "A b-C", "year": "2015"}) == {"t:abc2015"}
    print("selftest ok")


if __name__ == "__main__":
    selftest() if sys.argv[1:] == ["--selftest"] else main()
