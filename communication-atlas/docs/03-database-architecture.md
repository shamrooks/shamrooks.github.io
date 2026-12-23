# Database architecture

`schema/schema.json` is the only definition. From it, `tools/atlas.py` validates the CSVs, writes `schema/schema.sql`, builds `build/atlas.sqlite`, and writes the [data dictionary](data-dictionary.md).

## Shape

```mermaid
erDiagram
  DOMAINS ||--o{ SUBDOMAINS : contains
  DOMAINS ||--o{ DOMAIN_EDGES : "linked by"
  DOMAINS ||--o{ CONCEPTS : "is home to"
  CONCEPTS ||--o{ CONCEPT_EDGES : "linked by"
  CONCEPTS ||--o{ CONCEPT_STUDIES : "tested by"
  STUDIES ||--o{ CONCEPT_STUDIES : "bears on"
  DOMAINS ||--o{ MODULES : "taught in"
  MODULES ||--o{ LESSONS : contains
  LESSONS }o--o{ CONCEPTS : teaches
  LESSONS }o--o{ EXERCISES : uses
  LESSONS }o--o{ SCENARIOS : uses
  LESSONS ||--o{ SOURCE_LESSON_MAP : "traced by"
  TOPICS ||--o{ TOPIC_PROMPTS : has
  TOPICS ||--o{ TOPIC_EDGES : "opens into"
  CREATORS }o--o{ DOMAINS : covers
  BOOKS }o--o{ DOMAINS : covers
```

Videos, podcasts, articles, courses, exercises, missions and scenarios link to domains in the same way as books. Frameworks, competitors, features and gaps stand mostly alone.

## Design choices

- **CSV is the master copy.** Researchers can edit it, and every change can be reviewed in version control. SQLite is a build product.
- **Stable IDs.** `CON012` keeps its number forever. Retired rows are marked, never reused.
- **Join tables on export.** A CSV cell such as `D04 | D09` becomes rows in `studies__domains`, so the export has real foreign keys.
- **Doubt is stored.** `verification`, `unconfirmed_fields`, `verified_on`, `evidence` and `evidence_rationale` are columns, so an editor can query what is shaky.
- **Contradiction is stored.** `concept_studies.role` can be `supports`, `contradicts` or `qualifies`.
- **Provenance is stored.** `source_lesson_map` says what a source was used for and on what rights basis.

## Commands

```bash
python3 tools/atlas.py validate
python3 tools/atlas.py build
python3 tools/atlas.py stats
python3 tools/atlas.py verify-dois   # needs api.crossref.org
```

## Useful queries

```sql
-- Concepts taught as fact whose support is thin or contested
SELECT c.name, c.evidence, s.authors, s.year, cs.role
FROM concepts c JOIN concept_studies cs USING (concept_id) JOIN studies s USING (study_id)
WHERE cs.role <> 'supports';

-- Study records that still need checking before use in a lesson
SELECT study_id, title, unconfirmed_fields FROM studies
WHERE verification <> 'registry_matched' OR unconfirmed_fields IS NOT NULL;

-- Two-step paths out of a conversation topic
SELECT b.name, d.name, f.bridge FROM topics a
JOIN topic_edges e ON e.from_id = a.topic_id JOIN topics b ON b.topic_id = e.to_id
JOIN topic_edges f ON f.from_id = b.topic_id JOIN topics d ON d.topic_id = f.to_id
WHERE a.name = 'Travel' AND d.topic_id <> a.topic_id;
```

## Moving to production

PostgreSQL accepts the generated DDL as it stands. Add there, not here: translations, per-region sensitivities, editorial workflow, learner data. Learner data must live in a separate database with its own retention rules, never beside the content.
