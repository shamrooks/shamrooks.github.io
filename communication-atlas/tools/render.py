#!/usr/bin/env python3
"""Turn data/*.csv into readable documents in docs/reference/.

The CSV files are the master copy. Do not edit the output by hand: change the
data and run this again.
"""
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "reference"
NOTE = "_Generated from `data/` by `tools/render.py`. Edit the data, not this page._\n"

CHECKED = {
    "registry_matched": "matched to a registry",
    "search_confirmed": "confirmed by search",
    "unverified": "**not confirmed**",
    "original": "written for this project",
}


def read(table):
    with open(ROOT / "data" / f"{table}.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def split(cell):
    return [x.strip() for x in cell.split("|") if x.strip()]


def cell(text):
    return str(text).replace("|", "/").strip()


def link(text, url):
    text = text.replace("[", "(").replace("]", ")")
    return f"[{text}]({url})" if url else text


def anchor(text):
    return re.sub(r"[^\w\- ]", "", text.lower()).replace(" ", "-")


def save(name, title, body):
    OUT.mkdir(parents=True, exist_ok=True)
    text = f"# {title}\n\n{NOTE}\n" + "\n".join(body).rstrip() + "\n"
    (OUT / name).write_text(text, encoding="utf-8")
    print(f"wrote docs/reference/{name} ({len(text) // 1024} KB)")


domains = read("domains")
dname = {d["domain_id"]: d["name"] for d in domains}
short = {d["domain_id"]: d["name"].split(":")[0].split(",")[0] for d in domains}


def in_domains(value):
    return ", ".join(short[d] for d in split(value) if d in short)


def fields(row, pairs):
    return [f"- **{label}:** {'; '.join(split(row[key]))}" for label, key in pairs if row.get(key)]


def taxonomy():
    subs = defaultdict(list)
    for s in read("subdomains"):
        subs[s["domain_id"]].append(s)
    b = [f"{len(domains)} domains and {sum(map(len, subs.values()))} subdomains. "
         "Those marked + were added to the original brief.\n",
         "## How the domains connect\n", "```mermaid", "graph LR"]
    b += [f'  {d["domain_id"]}["{short[d["domain_id"]]}"]' for d in domains]
    edges = read("domain_edges")
    b += [f'  {e["from_id"]} -->|{e["relation"].replace("_", " ")}| {e["to_id"]}' for e in edges]
    b += ["```\n"]
    for d in domains:
        i = d["domain_id"]
        b += [f"## {i} {d['name']}\n", f"{d['scope']}. {d['boundary']}. Coverage so far: **{d['coverage']}**.\n"]
        out = [f"{e['relation'].replace('_', ' ')} {short[e['to_id']]} ({e['why'][0].lower() + e['why'][1:]})"
               for e in edges if e["from_id"] == i]
        if out:
            b.append("Connections: " + "; ".join(out) + ".\n")
        b += ["| Subdomain | Key question |", "|---|---|"]
        b += [f"| {cell(s['name'])}{'' if s['origin'] == 'brief' else ' +'} | {cell(s['key_questions'])} |" for s in subs[i]]
        b.append("")
    save("taxonomy.md", "Research taxonomy", b)


def concepts():
    studies = {s["study_id"]: s for s in read("studies")}
    rows = read("concepts")
    names = {c["concept_id"]: c["name"] for c in rows}
    src, rel = defaultdict(list), defaultdict(list)
    for l in read("concept_studies"):
        s = studies[l["study_id"]]
        who = s["authors"].split(";")[0].split(",")[0].strip()
        src[l["concept_id"]].append(f"{l['role']}: {link(who + ' ' + s['year'], s['url'])}")
    for e in read("concept_edges"):
        rel[e["from_id"]].append(f"{e['relation'].replace('_', ' ')} *{names[e['to_id']]}*")
    n = sum(c["verification"] == "unverified" for c in rows)
    b = [f"{len(rows)} principles and techniques, each recorded once however many authors teach it. "
         f"**{n} have no confirmed study linked yet**; their ratings rest on general knowledge and may change.\n"]
    for d in domains:
        mine = [c for c in rows if c["domain_id"] == d["domain_id"]]
        if not mine:
            continue
        b.append(f"## {d['name']}\n")
        for c in mine:
            b += [f"### {c['name']}\n", c["definition"] + "\n"]
            b.append(f"**Evidence: {c['evidence'].replace('_', ' ')}.** {c['evidence_rationale']} "
                     f"Depends on context: {c['context_sensitivity']}. Record {CHECKED[c['verification']]}.\n")
            b += fields(c, [("Also called", "aka"), ("Why it may work", "mechanism"), ("Origin", "origin"),
                            ("Use when", "use_when"), ("Avoid when", "avoid_when"), ("Common mistake", "common_mistake"),
                            ("Ethics", "ethics"), ("Example", "example"), ("Counterexample", "counterexample"),
                            ("Practice", "practice")])
            if src[c["concept_id"]]:
                b.append("- **Studies:** " + "; ".join(src[c["concept_id"]]))
            if rel[c["concept_id"]]:
                b.append("- **Related:** " + "; ".join(rel[c["concept_id"]]))
            b.append("")
    save("concepts.md", "Concept encyclopedia", b)


def creators():
    rows = read("creators")
    b = [f"{len(rows)} people and organisations. Scores from 1 to 5 are the project's own judgement. "
         "Criticisms are reported as others made them, and were seen in search results rather than read in full.\n"]
    for r in sorted(rows, key=lambda r: r["name"].lower()):
        b += [f"## {r['name']}\n", f"{r['background']} {link('Source', r['source_url'])}, {CHECKED[r['verification']]}.\n",
              f"Credibility {r['credibility_1to5']}, usefulness {r['usefulness_1to5']}, originality {r['originality_1to5']}. "
              f"Domains: {in_domains(r['domains'])}.\n"]
        r["expertise_basis"] = r["expertise_basis"].replace("_", " ")
        b += fields(r, [("Expertise", "expertise_basis"), ("Start with", "best_entry_point"), ("Principles", "core_principles"),
                        ("Frameworks", "signature_frameworks"), ("Books", "books"), ("Podcast", "podcast"),
                        ("Language and region", "language_region"), ("Possible bias", "biases"),
                        ("Criticism", "criticisms"), ("Use here", "placement")])
        b.append("")
    save("creators.md", "Creator directory", b)


def library():
    parts = [("Books", "books", "title", "authors", "year", "unique_contribution", "url"),
             ("Studies", "studies", "title", "authors", "year", "findings", "url"),
             ("Videos", "videos", "title", "creator", "published", "unique_insight", "url"),
             ("Podcast episodes", "podcasts", "episode_title", "show", "published", "unique_insight", "url"),
             ("Articles and newsletters", "articles", "title", "author", "published", "why_it_matters", "url"),
             ("Courses", "courses", "title", "provider", None, "strength", "url")]
    data = [(p, read(p[1])) for p in parts]
    b = ["Every item with its source, grouped by type and then by main domain. "
         "Items marked * could not be confirmed. Items without a link were seen in search results but no page address was recorded. Full records are in `data/`.\n",
         "| Type | Items | Not confirmed |", "|---|---|---|"]
    b += [f"| [{p[0]}](#{anchor(p[0])}) | {len(r)} | {sum(x['verification'] == 'unverified' for x in r)} |" for p, r in data]
    b.append("")
    for (head, _, t, who, when, why, url), rows in data:
        b.append(f"## {head}\n")
        by = defaultdict(list)
        for r in rows:
            by[split(r["domains"])[0]].append(r)
        for d in domains:
            if not by[d["domain_id"]]:
                continue
            b += [f"### {head}: {short[d['domain_id']]}\n"]
            for r in by[d["domain_id"]]:
                names = split(r[who].replace(";", "|"))
                by_line = "Author not recorded" if not names else names[0] + (" and others" if len(names) > 3 else "".join(", " + n for n in names[1:]))
                star = " *" if r["verification"] == "unverified" else ""
                date = f" ({r[when]})" if when and r[when] else ""
                b.append(f"- {link(r[t], r[url])}{star}. {by_line}{date}. {r[why]}")
            b.append("")
    save("library.md", "Master resource library", b)


def topics():
    rows = read("topics")
    names = {t["topic_id"]: t["name"] for t in rows}
    prompts, near = defaultdict(lambda: defaultdict(list)), defaultdict(list)
    for p in read("topic_prompts"):
        prompts[p["topic_id"]][p["kind"]].append(p["text"])
    for e in read("topic_edges"):
        near[e["from_id"]].append(f"*{names[e['to_id']]}*: {e['bridge']}")
    b = [f"{len(rows)} topics with {sum(len(x) for t in prompts.values() for x in t.values())} original prompts. "
         "Sensitivity notes are editorial judgement and have not had community review.\n"]
    for c in sorted({t["cluster"] for t in rows}):
        b.append(f"## {c}\n")
        for t in (t for t in rows if t["cluster"] == c):
            b += [f"### {t['name']}\n"]
            b += fields(t, [("Depth", "depth_range"), ("Good for", "contexts"), ("Stories", "story_opportunity"),
                            ("Take care", "sensitivities"), ("Signs of interest", "interest_signs"),
                            ("Signs to move on", "exit_signs")])
            b.append("")
            for kind, texts in prompts[t["topic_id"]].items():
                b.append(f"**{kind.replace('_', ' ').capitalize()}**\n")
                b += [f"- {x}" for x in texts] + [""]
            if near[t["topic_id"]]:
                b += ["**Bridges to other topics**\n"] + [f"- {x}" for x in near[t["topic_id"]]] + [""]
    save("topics.md", "Conversation topic encyclopedia", b)


def practice():
    ex, mi, sc = read("exercises"), read("missions"), read("scenarios")
    b = [f"{len(ex)} exercises, {len(mi)} real-world missions and {len(sc)} scenarios, all written for this project "
         "and not yet tried with learners.\n", "## Exercises\n"]
    for r in ex:
        b += [f"### {r['name']}\n", f"{r['skill']}. {r['mode'].replace('_', ' ').capitalize()}, {r['minutes']} minutes, "
              f"difficulty {r['difficulty']} of 5. {in_domains(r['domains'])}.\n", r["instructions"] + "\n"]
        b += fields(r, [("Done well", "success_criteria"), ("Common mistakes", "common_mistakes"),
                        ("Next step", "progression"), ("Feedback", "feedback"), ("Adaptation", "adaptation")]) + [""]
    b.append("## Missions\n")
    for r in mi:
        b += [f"### {r['name']} (level {r['level']})\n", r["task"] + "\n"]
        b += fields(r, [("Done when", "done_when"), ("Gentler", "gentler_version"), ("Stretch", "stretch_version"),
                        ("Safety and consent", "safety_consent"), ("Reflect", "reflection")]) + [""]
    b.append("## Scenarios\n")
    for r in sc:
        b += [f"### {r['title']}\n", f"{r['context'].capitalize()}, difficulty {r['difficulty']} of 5. {in_domains(r['domains'])}.\n",
              r["situation"] + "\n", f"**Goal:** {r['goal']}\n"]
        b += [f"- **{x.upper()}.** {r['response_' + x]} *Works when:* {r[x + '_works_when']}" for x in "abc"]
        b += [f"- **Weak.** {r['weak_response']} *Why:* {r['why_weak']}"]
        b += fields(r, [("Watch for", "watch_for"), ("Way out", "exit_line")]) + [""]
    save("practice.md", "Practical training library", b)


def curriculum():
    mods, les = read("modules"), defaultdict(list)
    for l in read("lessons"):
        les[l["module_id"]].append(l)
    code = {m["module_id"]: f"{m['level']}.{int(m['sequence']):02d}" for m in mods}
    b = [f"{len(mods)} modules and {sum(int(m['planned_lessons']) for m in mods)} planned lessons. "
         f"{sum(l['state'] == 'drafted' for x in les.values() for l in x)} lessons are drafted and "
         f"{sum(l['state'] == 'outlined' for x in les.values() for l in x)} outlined.\n"]
    level = None
    for m in mods:
        if m["level"] != level:
            level = m["level"]
            b.append(f"## Level {level}\n")
        need = ", ".join(code[p] for p in split(m["prerequisites"])) or "none"
        b += [f"### {code[m['module_id']]} {m['title']}\n",
              f"{m['outcome']}. **Check:** {m['performance_check']}. Needs: {need}. "
              f"{m['planned_lessons']} lessons planned.\n".replace("..", ".")]
        for l in les[m["module_id"]]:
            title = f"[{l['title']}](../../{l['file']})" if l["file"] else l["title"]
            b.append(f"- {title}: {l['objective'][0].lower() + l['objective'][1:]}")
        if les[m["module_id"]]:
            b.append("")
    save("curriculum-map.md", "Curriculum map", b)


def explorer():
    """One JSON record per line for explorer/index.html. `t` is the record type."""
    out = []
    subs, concepts_, links = defaultdict(list), read("concepts"), defaultdict(list)
    for s in read("subdomains"):
        subs[s["domain_id"]].append(s["name"])
    for d in domains:
        out.append(dict(t="domain", id=d["domain_id"], name=d["name"], scope=d["scope"], cov=d["coverage"], subs=subs[d["domain_id"]]))
    out += [dict(t="route", a=e["from_id"], b=e["to_id"], rel=e["relation"].replace("_", " "), why=e["why"]) for e in read("domain_edges")]
    studies = {s["study_id"]: s for s in read("studies")}
    for l in read("concept_studies"):
        s = studies[l["study_id"]]
        links[l["concept_id"]].append([l["role"], s["authors"].split(";")[0].split(",")[0].strip() + " " + s["year"], s["url"]])
    for c in concepts_:
        out.append(dict(t="concept", id=c["concept_id"], name=c["name"], dom=[c["domain_id"]] + split(c["also_in"]), aka=split(c["aka"]),
                        text=c["definition"], ev=c["evidence"], note=c["evidence_rationale"], ctx=c["context_sensitivity"], use=c["use_when"],
                        avoid=c["avoid_when"], slip=c["common_mistake"], eg=c["example"], do=c["practice"], ok=c["verification"] != "unverified",
                        src=links[c["concept_id"]]))
    prompts, bridges = defaultdict(dict), defaultdict(list)
    for p in read("topic_prompts"):
        prompts[p["topic_id"]].setdefault(p["kind"], []).append(p["text"])
    for e in read("topic_edges"):
        bridges[e["from_id"]].append([e["to_id"], e["bridge"]])
    for t in read("topics"):
        out.append(dict(t="topic", id=t["topic_id"], name=t["name"], group=t["cluster"], care=t["sensitivities"], more=t["interest_signs"],
                        stop=t["exit_signs"], p=prompts[t["topic_id"]], to=bridges[t["topic_id"]]))
    for kind, table, title, who, when, why, url in [
            ("Book", "books", "title", "authors", "year", "unique_contribution", "url"),
            ("Study", "studies", "title", "authors", "year", "findings", "url"),
            ("Video", "videos", "title", "creator", "published", "unique_insight", "url"),
            ("Podcast", "podcasts", "episode_title", "show", "published", "unique_insight", "url"),
            ("Article", "articles", "title", "publication", "published", "why_it_matters", "url"),
            ("Course", "courses", "title", "provider", None, "strength", "url"),
            ("Person", "creators", "name", None, None, "background", "source_url")]:
        for r in read(table):
            by = split(r[who].replace(";", "|")) if who else []
            out.append(dict(t="source", kind=kind, title=r[title], by=", ".join(by[:3]) + (" and others" if len(by) > 3 else ""),
                            year=(r[when] or "")[:4] if when else "", why=r[why], url=r[url], dom=split(r["domains"]), ok=r["verification"] != "unverified"))
    lessons = defaultdict(list)
    for l in read("lessons"):
        lessons[l["module_id"]].append([l["title"], l["state"]])
    for m in read("modules"):
        out.append(dict(t="module", lv=int(m["level"]), code=f"{m['level']}.{int(m['sequence']):02d}", name=m["title"], dom=m["domain_id"],
                        out=m["outcome"], check=m["performance_check"], n=int(m["planned_lessons"]), les=lessons[m["module_id"]]))
    out += [dict(t="gap", area=g["area"], dom=g["domain_id"], text=g["description"], why=g["why_it_matters"], next=g["next_step"],
                 pr=int(g["priority_1to3"]), block=g["blocked_by"]) for g in read("gaps")]
    for kind in ("exercises", "missions", "scenarios"):
        out.append(dict(t="count", kind=kind, n=len(read(kind))))
    path = ROOT / "explorer" / "atlas.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in out) + "\n]\n", encoding="utf-8")
    print(f"wrote explorer/atlas.json ({path.stat().st_size // 1024} KB, {len(out)} records)")


if __name__ == "__main__":
    for make in (taxonomy, concepts, creators, library, topics, practice, curriculum, explorer):
        make()
