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


def crossref(path):
    request = urllib.request.Request(f"https://api.crossref.org/{path}", headers={"User-Agent": "communication-atlas/1.0"})
    with urllib.request.urlopen(request, timeout=30) as reply:
        return json.load(reply)["message"]


def title_score(row, item):
    title = " ".join(item.get("title") or [""])
    full = title + " " + " ".join(item.get("subtitle") or [])
    return max(difflib.SequenceMatcher(None, norm(row["title"]), norm(t)).ratio() for t in (title, full))


def item_year(item):
    parts = (item.get("issued") or {}).get("date-parts") or [[None]]
    return parts[0][0]


def verify_dois():
    """Mark a study registry_matched only when title, first author and year all agree."""
    rows, today, report = load("studies"), datetime.date.today().isoformat(), []
    for row in rows:
        first = norm(re.split(r"[,;&]| and ", row["authors"])[0]).split()
        try:
            if row["doi"]:
                item = crossref("works/" + urllib.parse.quote(row["doi"], safe="/"))
            else:
                query = urllib.parse.urlencode({"query.bibliographic": f"{row['title']} {row['authors']}", "rows": 5})
                found = crossref("works?" + query)["items"]
                item = max(found, key=lambda i: title_score(row, i), default=None)
                if item is None:
                    report.append((row["study_id"], "no candidate"))
                    continue
        except urllib.error.HTTPError as err:
            report.append((row["study_id"], f"HTTP {err.code} for {row['doi'] or 'search'}"))
            continue
        except urllib.error.URLError as err:
            sys.exit(f"Crossref is not reachable: {err.reason}")
        families = [norm(a.get("family", a.get("name", ""))) for a in item.get("author", [])]
        score, year = title_score(row, item), item_year(item)
        author_ok = any(part and any(part in f.split() or part == f for f in families) for part in first)
        year_ok = year is not None and abs(year - int(row["year"])) <= 1
        if score >= 0.85 and author_ok and year_ok:
            row["doi"], row["verification"], row["verified_on"] = item["DOI"], "registry_matched", today
            row["url"] = row["url"] or f"https://doi.org/{item['DOI']}"
            settled = {"doi", "title", "authors"} | ({"year"} if year == int(row["year"]) else set())
            row["unconfirmed_fields"] = SEP.join(f for f in split(row["unconfirmed_fields"]) if f not in settled)
        else:
            report.append((row["study_id"], f"mismatch: title {score:.2f}, author {author_ok}, year {year} vs {row['year']}, got {(item.get('title') or [''])[0][:80]!r} {item.get('DOI')}"))
        time.sleep(0.1)
    save("studies", rows)
    for study, message in report:
        print(study, message)
    print(f"{len(rows) - len(report)} of {len(rows)} studies matched")


def verify_books():
    """Match books to Open Library by title and author, and fill missing links.

    The recorded year is only cleared when it equals the first publication year;
    a different year is reported, because later editions are common.
    """
    rows, today, report = load("books"), datetime.date.today().isoformat(), []
    for row in rows:
        first = norm(re.split(r"[,;&]| and ", row["authors"])[0]).split()
        query = urllib.parse.urlencode({"title": row["title"].split(":")[0], "author": " ".join(first[-1:]),
                                        "limit": 5, "fields": "key,title,author_name,first_publish_year"})
        request = urllib.request.Request(f"https://openlibrary.org/search.json?{query}",
                                         headers={"User-Agent": "communication-atlas"})
        try:
            with urllib.request.urlopen(request, timeout=30) as reply:
                found = json.load(reply)["docs"]
        except urllib.error.HTTPError as err:
            report.append((row["book_id"], f"HTTP {err.code}"))
            continue
        except urllib.error.URLError as err:
            sys.exit(f"Open Library is not reachable: {err.reason}")
        head = norm(row["title"].split(":")[0])
        item = next((d for d in found if norm(d["title"].split(":")[0]) == head
                     and any(first and first[-1] in norm(a).split() for a in d.get("author_name", []))), None)
        if item is None:
            report.append((row["book_id"], f"no match for {row['title'][:60]!r}"))
            continue
        row["url"] = row["url"] or "https://openlibrary.org" + item["key"]
        row["verification"], row["verified_on"] = "registry_matched", today
        settled = {"title", "authors", "url"}
        if str(item.get("first_publish_year")) == row["year"]:
            settled.add("year")
        else:
            report.append((row["book_id"], f"year {row['year']}, first published {item.get('first_publish_year')}"))
        row["unconfirmed_fields"] = SEP.join(f for f in split(row["unconfirmed_fields"]) if f not in settled)
        time.sleep(0.5)
    save("books", rows)
    for book, message in report:
        print(book, message)
    print(f"{sum(r['verification'] == 'registry_matched' for r in rows)} of {len(rows)} books matched")


if __name__ == "__main__":
    commands = {"validate": lambda: sys.exit(0 if validate() else 1), "build": build, "stats": stats,
                "dictionary": dictionary, "verify-dois": verify_dois, "verify-books": verify_books}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        sys.exit(__doc__)
    commands[sys.argv[1]]()
