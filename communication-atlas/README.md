# The Communication Atlas

A research base, curriculum and product plan for teaching people to communicate. This is the first tranche: the map is complete enough to work from, the library is about half of what the brief hopes for, and three lessons exist out of 582 planned.

**Start with** the [explorer](explorer/index.html) (a map you can click through), or the [taxonomy](docs/reference/taxonomy.md) if you prefer to read.

## What to trust

- **No paper, book or page has been read in full.** Sources were confirmed through search results, which show titles, authors and abstracts. Details nobody has seen in a live source are listed row by row in `unconfirmed_fields`.
- **Existence is well checked, content is not.** 157 of 159 studies match a Crossref record on title, first author, year and journal, and 109 of 121 books match Open Library on title and author. That shows an item is real, not that our summary of it is right.
- **35 of 119 concepts have no confirmed study linked.** They are marked `unverified`.
- **4 books have no link** and 11 have an unconfirmed year.
- **Prompts, exercises, missions, scenarios and lessons are original and untested.** Nobody has tried them with learners.
- **Clinical, domestic abuse, disability and cultural review has not happened.** Do not publish the material on limits, grief, abuse, suicide or anxiety before it has.

The full list of what is missing is in [`data/gaps.csv`](data/gaps.csv).

## The twelve deliverables

| Deliverable | Where | State |
|---|---|---|
| 1. Knowledge encyclopedia | [Taxonomy](docs/reference/taxonomy.md), [research strategy](docs/01-research-strategy.md) | 28 domains, 299 subdomains; seven domains only sketched |
| 2. Creator directory | [Creators](docs/reference/creators.md) | First tranche |
| 3. Master resource library | [Library](docs/reference/library.md) | First tranche |
| 4. Concept database | [Concepts](docs/reference/concepts.md) | First tranche |
| 5. Topic encyclopedia | [Topics](docs/reference/topics.md) | 72 topics, linked by 268 bridges |
| 6. Master curriculum | [Architecture](docs/04-curriculum-architecture.md), [curriculum map](docs/reference/curriculum-map.md), [lessons](lessons/) | All modules mapped, 3 lessons drafted, 43 outlined |
| 7. Practical training library | [Practice](docs/reference/practice.md) | First tranche |
| 8. App product blueprint | [Blueprint](docs/06-product-blueprint.md), `data/features.csv` | First version |
| 9. Competitive intelligence | [Report](docs/07-competitive-intelligence.md), [market notes](docs/market-notes.md) | 36 competitors, from search results only |
| 10. Evidence and ethics framework | [Framework](docs/02-evidence-and-ethics.md) | First version |
| 11. Content production system | [Process](docs/05-content-production.md) | First version |
| 12. Roadmap | [Roadmap](docs/08-roadmap.md) | First version |

## Counts against the brief

| | Now | Ambition |
|---|---|---|
| Creators and experts | 102 | 200+ |
| Books | 121 | 300+ |
| Videos | 73 | 500+ |
| Podcast episodes | 59 | 200+ |
| Studies | 159 | 200+ |
| Courses | 46 | 100+ |
| Concepts | 119 | 300+ |
| Topics and prompts | 1,080 | 1,000+ |
| Exercises and missions | 168 | 500+ |
| Scenarios | 84 | 300+ |
| Modules | 104 | 100 to 200 |
| Lessons written | 3 | 500 to 1,000 |

The low numbers mostly mean "not yet": this is one tranche of work. They will not be filled by padding. The [research strategy](docs/01-research-strategy.md) says when to stop searching a subject.

## Working with the data

`data/*.csv` is the master copy. `schema/schema.json` defines all 26 tables, and [the data dictionary](docs/data-dictionary.md) explains every column. The tools need Python 3 and nothing else.

```sh
python3 tools/atlas.py validate       # check every row and reference
python3 tools/atlas.py build          # write build/atlas.sqlite and schema/schema.sql
python3 tools/atlas.py stats          # counts, evidence mix, coverage by domain
python3 tools/atlas.py verify-dois    # match studies to Crossref
python3 tools/atlas.py verify-books   # match books to Open Library
python3 tools/render.py               # rebuild docs/reference/ and the explorer data
python3 -m http.server -d explorer    # then open http://localhost:8000
```

`schema/schema.sql` creates the same tables in any relational database.
