#!/usr/bin/env python3
"""Communication Atlas toolchain. Standard library only.

  atlas.py validate      check every CSV against schema/schema.json
  atlas.py build         write build/atlas.sqlite and schema/schema.sql
  atlas.py stats         row counts, verification and evidence mix, coverage by domain
  atlas.py dictionary    write docs/data-dictionary.md
  atlas.py verify-dois   check study DOIs against Crossref (needs api.crossref.org)
  atlas.py verify-books  match books to Open Library and fill links (needs openlibrary.org)
"""
import collections
import csv
import datetime
import difflib
import json
import pathlib
import re
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCHEMA = json.loads((ROOT / "schema" / "schema.json").read_text())
TABLES, ENUMS = SCHEMA["tables"], SCHEMA["enums"]
SEP = " | "


def split(value):
    return [v.strip() for v in value.split("|") if v.strip()]


def load(table):
    path = ROOT / "data" / f"{table}.csv"
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def save(table, rows):
    names = [f[0] for f in TABLES[table]["fields"]]
    with (ROOT / "data" / f"{table}.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, names, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def fields(table):
    """Yield (name, base type, argument, required) for each column."""
    for name, spec, _ in TABLES[table]["fields"]:
        base, _, arg = spec.rstrip("!").partition(":")
        yield name, base, arg, spec.endswith("!")


def check_value(base, arg, value, ids):
    if base == "int" and not re.fullmatch(r"-?\d+", value):
        return "not an integer"
    if base == "date" and not re.fullmatch(r"\d{4}-\d\d-\d\d", value):
        return "not a YYYY-MM-DD date"
    if base == "url" and not re.match(r"https?://\S+$", value):
        return "not a URL"
    if base == "enum" and value not in ENUMS[arg]:
        return f"not one of {ENUMS[arg]}"
    if base == "ref" and value not in ids[arg]:
        return f"no such row in {arg}"
    if base == "refs":
        missing = [v for v in split(value) if v not in ids[arg]]
        if missing:
            return f"no such rows in {arg}: {missing}"
    return None


def validate():
    data = {t: load(t) for t in TABLES}
    ids = {t: {r[TABLES[t]["fields"][0][0]] for r in rows} for t, rows in data.items()}
    problems = []
    for table, rows in data.items():
        id_field = TABLES[table]["fields"][0][0]
        expected = [f[0] for f in TABLES[table]["fields"]]
        if rows and list(rows[0]) != expected:
            problems.append(f"{table}: header does not match the schema")
            continue
        for dup, n in collections.Counter(r[id_field] for r in rows).items():
            if n > 1:
                problems.append(f"{table}: duplicate id {dup}")
        for row in rows:
            for name, base, arg, required in fields(table):
                value = row[name].strip()
                if not value:
                    if required or base == "id":
                        problems.append(f"{table} {row[id_field]}: {name} is empty")
                    continue
                message = check_value(base, arg, value, ids)
                if message:
                    problems.append(f"{table} {row[id_field]}: {name} {message} ({value[:60]})")
            if row.get("verification") in ("search_confirmed", "registry_matched") \
                    and "verified_on" in row and not row["verified_on"]:
                problems.append(f"{table} {row[id_field]}: verified but has no date")
    for row in data["source_lesson_map"]:
        if row["source_id"] not in ids.get(row["source_table"], set()):
            problems.append(f"source_lesson_map {row['map_id']}: unknown source {row['source_id']}")
    for line in problems:
        print(line)
    print(f"{sum(map(len, data.values()))} rows in {len(TABLES)} tables, {len(problems)} problems")
    return not problems


def ddl():
    """refs columns become join tables, so the export is properly relational."""
    out = []
    for table in TABLES:
        cols, joins = [], []
        for name, base, arg, required in fields(table):
            null = " NOT NULL" if required else ""
            if base == "id":
                cols.append(f"  {name} TEXT PRIMARY KEY")
            elif base == "int":
                cols.append(f"  {name} INTEGER{null}")
            elif base == "enum":
                allowed = ", ".join(f"'{v}'" for v in ENUMS[arg])
                cols.append(f"  {name} TEXT{null} CHECK ({name} IN ({allowed}))")
            elif base == "ref":
                target = TABLES[arg]["fields"][0][0]
                cols.append(f"  {name} TEXT{null} REFERENCES {arg}({target})")
            elif base == "refs":
                target = TABLES[arg]["fields"][0][0]
                own = TABLES[table]["fields"][0][0]
                joins.append(
                    f"CREATE TABLE {table}__{name} (\n"
                    f"  {own} TEXT NOT NULL REFERENCES {table}({own}),\n"
                    f"  ref_id TEXT NOT NULL REFERENCES {arg}({target}),\n"
                    f"  position INTEGER NOT NULL,\n"
                    f"  PRIMARY KEY ({own}, ref_id)\n);")
            else:
                cols.append(f"  {name} TEXT{null}")
        out.append(f"-- {TABLES[table]['doc']}\nCREATE TABLE {table} (\n" + ",\n".join(cols) + "\n);")
        out += joins
    return "\n\n".join(out) + "\n"


def build():
    if not validate():
        sys.exit("Fix validation problems before building.")
    sql = ddl()
    (ROOT / "schema" / "schema.sql").write_text(sql)
    target = ROOT / "build" / "atlas.sqlite"
    target.parent.mkdir(exist_ok=True)
    target.unlink(missing_ok=True)
    db = sqlite3.connect(target)
    db.executescript(sql)
    for table in TABLES:
        own = TABLES[table]["fields"][0][0]
        for row in load(table):
            names, values = [], []
            for name, base, _, _ in fields(table):
                value = row[name].strip()
                if base == "refs":
                    for i, ref in enumerate(dict.fromkeys(split(value))):
                        db.execute(f"INSERT INTO {table}__{name} VALUES (?,?,?)", (row[own], ref, i))
                    continue
                names.append(name)
                values.append(int(value) if base == "int" and value else (value or None))
            marks = ",".join("?" * len(names))
            db.execute(f"INSERT INTO {table} ({','.join(names)}) VALUES ({marks})", values)
    db.commit()
    broken = db.execute("PRAGMA foreign_key_check").fetchall()
    db.close()
    if broken:
        sys.exit(f"Foreign key violations: {broken[:5]}")
    print(f"Built {target.relative_to(ROOT)} and schema/schema.sql, no foreign key violations")


def stats():
    for table in TABLES:
        rows = load(table)
        line = f"{table:20}{len(rows):6}"
        for column in ("verification", "evidence"):
            if rows and column in rows[0]:
                mix = collections.Counter(r[column] for r in rows).most_common()
                line += f"  {column}: " + ", ".join(f"{k} {v}" for k, v in mix)
        print(line)
    print("\nRows per domain")
    tables = ["creators", "books", "videos", "podcasts", "studies", "articles", "courses", "exercises", "scenarios"]
    counts = {t: collections.Counter(d for r in load(t) for d in split(r["domains"])) for t in tables}
    counts["concepts"] = collections.Counter(r["domain_id"] for r in load("concepts"))
    print(f"{'':44}" + "".join(f"{t[:8]:>10}" for t in counts))
    for d in load("domains"):
        print(f"{d['domain_id']} {d['name'][:39]:40}" + "".join(f"{counts[t][d['domain_id']]:>10}" for t in counts))


def dictionary():
    out = ["# Data dictionary", "", "Generated from `schema/schema.json` by `tools/atlas.py dictionary`. Do not edit by hand.", "",
           f"Lists and multi-references are separated by `{SEP.strip()}` in the CSVs and become join tables in SQLite.", "", "## Controlled vocabularies", ""]
    out += [f"- **{k}**: {', '.join(v)}" for k, v in ENUMS.items()]
    for table, spec in TABLES.items():
        out += ["", f"## {table}", "", f"{spec['doc']} IDs start with `{spec['prefix']}`.", "", "| Column | Type | Required | Meaning |", "|---|---|---|---|"]
        for name, kind, doc in spec["fields"]:
            out.append(f"| {name} | {kind.rstrip('!')} | {'yes' if kind.endswith('!') or kind == 'id' else ''} | {doc} |")
    (ROOT / "docs" / "data-dictionary.md").write_text("\n".join(out) + "\n")
    print("Wrote docs/data-dictionary.md")


def norm(text):
    return re.sub(r"[^a-z0-9 ]", "", re.sub(r"<[^>]+>", "", text).lower())


def fetch(url, pause):
    """GET JSON politely: wait `pause` seconds first, and back off when refused or cut off."""
    request = urllib.request.Request(url, headers={"User-Agent": "communication-atlas/1.0"})
    for attempt in range(5):
        time.sleep(pause + (2 ** attempt if attempt else 0))
        try:
            with urllib.request.urlopen(request, timeout=20) as reply:
                return json.load(reply)
        except urllib.error.HTTPError as err:
            if err.code == 404:
                return None
            if err.code not in (429, 500, 502, 503, 504):
                raise
            last = f"HTTP {err.code}"
        except (urllib.error.URLError, OSError) as err:
            last = str(err)
    raise RuntimeError(f"gave up after 5 tries: {last}")


def verify(table, check):
    """Run check(row) on every row not yet matched. Saves as it goes, so it can be stopped and rerun."""
    rows, key, report = load(table), TABLES[table]["fields"][0][0], []
    todo = [r for r in rows if r["verification"] != "registry_matched"]
    for row in todo:
        try:
            message = check(row)
        except RuntimeError as err:
            message = str(err)
        if message:
            report.append((row[key], message))
        save(table, rows)
    for item, message in report:
        print(item, message)
    print(f"{sum(r['verification'] == 'registry_matched' for r in rows)} of {len(rows)} {table} matched")


def settle(row, names):
    row["verification"], row["verified_on"] = "registry_matched", datetime.date.today().isoformat()
    row["unconfirmed_fields"] = SEP.join(f for f in split(row["unconfirmed_fields"]) if f not in names)


def words(text):
    return norm(text.replace("&amp;", "and").replace("&", "and")).split()


def first_author(row):
    return norm(re.split(r"[,;&]| and ", row["authors"])[0]).split()


def title_score(row, item):
    titles = [" ".join(filter(None, [t, sub])) for t in item.get("title", []) for sub in [None, *item.get("subtitle", [])]]
    mine = norm(row["title"])
    return max((difflib.SequenceMatcher(None, mine, norm(t)).ratio() for t in titles), default=0)


def item_year(item):
    for key in ("published-print", "issued", "published-online", "published"):
        parts = item.get(key, {}).get("date-parts", [[None]])
        if parts[0] and parts[0][0]:
            return parts[0][0]


def verify_study(row):
    """Matched only when title, first author, year (within one) and journal all agree with one Crossref
    record. Without the journal, preprints and conference abstracts with the same title slip through."""
    base = "https://api.crossref.org/works"
    if row["doi"]:
        reply = fetch(f"{base}/{urllib.parse.quote(row['doi'], safe='/')}", 0.3)
        items = [reply["message"]] if reply else []
        if not items:
            return f"DOI not in Crossref: {row['doi']}"
    else:
        query = urllib.parse.urlencode({"query.bibliographic": f"{row['title']} {row['authors'][:80]} {row['year']}", "rows": 8,
                                        "select": "DOI,title,subtitle,author,container-title,issued,published-print,published-online"})
        items = fetch(f"{base}?{query}", 1.1)["message"]["items"]
    names, best = first_author(row), None
    for item in items:
        families = [norm(a.get("family", a.get("name", ""))) for a in item.get("author", [])]
        author = any(part in f.split() or part == f for f in families for part in names)
        year = item_year(item)
        near = year is not None and abs(year - int(row["year"])) <= 1
        journals = [words(t)[:4] for t in item.get("container-title", [])]
        journal = any(j and j == words(row["venue"])[:len(j)] for j in journals)
        mark = (title_score(row, item) >= 0.85 and author and near and journal, title_score(row, item), author, year, item)
        if best is None or mark[:2] > best[:2]:
            best = mark
    if best is None:
        return "no candidate"
    fits, score, author, year, item = best
    if not fits:
        return (f"mismatch: title {score:.2f}, author {author}, year {year} vs {row['year']}, "
                f"journal {(item.get('container-title') or ['none'])[0]!r} vs {row['venue'][:40]!r}, got {(item.get('title') or [''])[0][:60]!r} {item['DOI']}")
    row["doi"] = row["doi"] or item["DOI"]
    row["url"] = row["url"] or f"https://doi.org/{item['DOI']}"
    settle(row, {"doi", "title", "authors"} | ({"year"} if year == int(row["year"]) else set()))


def verify_book(row):
    """Match on title and author, and fill a missing link. A different first-publication year is
    reported and stays unconfirmed, because Open Library often records later editions."""
    head, names = norm(row["title"].split(":")[0].split("(")[0]).strip(), first_author(row)
    query = urllib.parse.urlencode({"title": row["title"].split(":")[0].split("(")[0].strip(), "author": names[-1] if names else "",
                                    "limit": 5, "fields": "key,title,author_name,first_publish_year"})
    reply = fetch(f"https://openlibrary.org/search.json?{query}", 0.4)
    item = next((d for d in (reply or {}).get("docs", []) if norm(d["title"].split(":")[0]).strip() == head
                 and any(names and names[-1] in norm(a).split() for a in d.get("author_name", []))), None)
    if item is None:
        return f"no match for {row['title'][:60]!r}"
    row["url"] = row["url"] or "https://openlibrary.org" + item["key"]
    same = str(item.get("first_publish_year")) == row["year"]
    settle(row, {"title", "authors", "url"} | ({"year"} if same else set()))
    if not same:
        return f"matched, but year {row['year']} here and {item.get('first_publish_year')} there"


if __name__ == "__main__":
    commands = {"validate": lambda: sys.exit(0 if validate() else 1), "build": build, "stats": stats,
                "dictionary": dictionary, "verify-dois": lambda: verify("studies", verify_study), "verify-books": lambda: verify("books", verify_book)}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        sys.exit(__doc__)
    commands[sys.argv[1]]()
