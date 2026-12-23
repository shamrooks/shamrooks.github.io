# Data dictionary

Generated from `schema/schema.json` by `tools/atlas.py dictionary`. Do not edit by hand.

Lists and multi-references are separated by `|` in the CSVs and become join tables in SQLite.

## Controlled vocabularies

- **evidence**: strong, moderate, preliminary, practitioner, context_dependent, speculative, unsupported, cultural
- **verification**: registry_matched, search_confirmed, unverified, original
- **sensitivity**: low, medium, high
- **difficulty**: 1, 2, 3, 4, 5
- **priority**: core, recommended, specialist, historical, critique_only
- **design**: meta_analysis, systematic_review, experiment, field_experiment, longitudinal, correlational, observational, qualitative, replication, review, theory
- **replication**: replicated, mixed, failed, not_known, not_applicable
- **study_role**: supports, contradicts, qualifies
- **edge**: prerequisite_of, component_of, variant_of, same_as, contrasts_with, supports, in_tension_with
- **prompt_kind**: starter, follow_up, light, deep, playful, philosophical, story, share
- **level**: 1, 2, 3, 4, 5, 6, 7, 8
- **verdict**: build_first, build_later, test_cheaply, avoid
- **status**: not_started, seeded, partial, mature
- **framework_class**: validated_model, partially_supported, weak_or_contested, entertainment_or_cultural
- **curriculum_use**: core_evidence, taught_with_caveats, conversation_material_only, critique_case_study

## domains

The 28 knowledge domains. IDs start with `D`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| domain_id | id | yes | D01 to D28 |
| code | text | yes | Three-letter code |
| name | text | yes |  |
| scope | text | yes | What belongs here |
| boundary | text |  | What belongs elsewhere |
| brief_sections | text |  | Sections of the founding brief covered |
| coverage | enum:status | yes | Research maturity after the latest pass |

## subdomains

Second level of the taxonomy. IDs start with `SD`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| subdomain_id | id | yes |  |
| domain_id | ref:domains | yes |  |
| name | text | yes |  |
| key_questions | text | yes | What the research must answer |
| origin | text |  | brief, or added (found missing from the brief) |

## domain_edges

Knowledge map between domains. IDs start with `DE`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| edge_id | id | yes |  |
| from_id | ref:domains | yes |  |
| to_id | ref:domains | yes |  |
| relation | text | yes | Reads as: FROM relation TO |
| why | text | yes |  |

## creators

Experts, researchers, educators, creators. IDs start with `CRE`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| creator_id | id | yes |  |
| name | text | yes |  |
| background | text | yes | Professional background and qualifications |
| expertise_basis | text | yes | academic_research, clinical_practice, professional_practice, performance, journalism, self_taught |
| domains | refs:domains | yes |  |
| website | url |  |  |
| youtube | url |  |  |
| podcast | text |  |  |
| newsletter | text |  |  |
| books | list |  |  |
| courses | list |  |  |
| best_entry_point | text |  | Most valuable single resource |
| core_principles | text |  |  |
| signature_frameworks | list |  |  |
| audience | text |  |  |
| teaching_style | text |  |  |
| language_region | text |  |  |
| credibility_1to5 | int |  | Scientific credibility |
| usefulness_1to5 | int |  |  |
| originality_1to5 | int |  |  |
| biases | text |  | Commercial interests, overclaiming, narrow samples |
| criticisms | text |  | Documented controversies or criticism |
| licensing | text |  |  |
| placement | text |  | Where in the curriculum |
| verification | enum:verification | yes |  |
| source_url | url |  | Page that confirmed the record |
| unconfirmed_fields | list |  | Fields not confirmed by a live source |
| verified_on | date |  |  |

## books

Books. IDs start with `BOK`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| book_id | id | yes |  |
| title | text | yes |  |
| authors | text | yes |  |
| year | int | yes | First edition |
| domains | refs:domains | yes |  |
| thesis | text | yes |  |
| key_concepts | list |  |  |
| unique_contribution | text |  | What it adds that others do not |
| exercises | text |  |  |
| evidence | enum:evidence | yes |  |
| limitations | text |  |  |
| reading_level | text |  | general, professional, academic |
| priority | enum:priority | yes |  |
| overlaps_with | text |  | Titles that make it redundant or that it makes redundant |
| publisher | text |  |  |
| url | url |  | Publisher or author page |
| verification | enum:verification | yes |  |
| unconfirmed_fields | list |  |  |
| verified_on | date |  |  |

## videos

Individual talks, lectures and videos. IDs start with `VID`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| video_id | id | yes |  |
| title | text | yes | Exact title |
| creator | text | yes |  |
| published | text |  | Date or year |
| platform | text | yes |  |
| url | url | yes |  |
| duration | text |  |  |
| domains | refs:domains | yes |  |
| subject | text | yes |  |
| key_concepts | list |  |  |
| techniques | list |  |  |
| evidence | enum:evidence | yes |  |
| applications | text |  |  |
| unique_insight | text |  | Why this one and not another |
| transcript | text |  | Authorized transcript, if known |
| reuse | text |  | Permission needed for reuse |
| verification | enum:verification | yes |  |
| unconfirmed_fields | list |  |  |
| verified_on | date |  |  |

## podcasts

Individual podcast episodes. IDs start with `POD`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| podcast_id | id | yes |  |
| episode_title | text | yes |  |
| show | text | yes |  |
| host_guest | text |  |  |
| published | text |  |  |
| url | url | yes |  |
| duration | text |  |  |
| domains | refs:domains | yes |  |
| subject | text | yes |  |
| key_concepts | list |  |  |
| techniques | list |  |  |
| evidence | enum:evidence | yes |  |
| unique_insight | text |  |  |
| transcript | text |  |  |
| reuse | text |  |  |
| verification | enum:verification | yes |  |
| unconfirmed_fields | list |  |  |
| verified_on | date |  |  |

## studies

Academic research. IDs start with `STU`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| study_id | id | yes |  |
| authors | text | yes |  |
| year | int | yes |  |
| title | text | yes |  |
| venue | text | yes | Journal or publisher |
| doi | text |  | Bare DOI, only when seen in a live source or registry |
| url | url |  |  |
| domains | refs:domains | yes |  |
| question | text | yes |  |
| design | enum:design | yes |  |
| sample | text |  |  |
| findings | text | yes |  |
| effect_size | text |  | Only as reported by a source actually seen |
| limitations | text |  |  |
| replication | enum:replication | yes |  |
| replication_note | text |  |  |
| implication | text |  |  |
| access | text |  | open, paywalled, unknown |
| verification | enum:verification | yes |  |
| unconfirmed_fields | list |  |  |
| verified_on | date |  |  |

## articles

Articles, essays, newsletters, professional material. IDs start with `ART`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| article_id | id | yes |  |
| title | text | yes |  |
| author | text |  |  |
| publication | text | yes |  |
| kind | text | yes | article, essay, newsletter, toolkit, guideline |
| published | text |  |  |
| url | url | yes |  |
| domains | refs:domains | yes |  |
| why_it_matters | text | yes |  |
| evidence | enum:evidence | yes |  |
| reuse | text |  |  |
| verification | enum:verification | yes |  |
| unconfirmed_fields | list |  |  |
| verified_on | date |  |  |

## courses

Courses, masterclasses, training programmes. IDs start with `CRS`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| course_id | id | yes |  |
| title | text | yes |  |
| provider | text | yes |  |
| instructor | text |  |  |
| url | url | yes |  |
| domains | refs:domains | yes |  |
| format | text |  |  |
| price | text |  | As seen, with date |
| practice_method | text |  | How learners actually practise |
| strength | text |  |  |
| weakness | text |  |  |
| evidence | enum:evidence | yes |  |
| verification | enum:verification | yes |  |
| unconfirmed_fields | list |  |  |
| verified_on | date |  |  |

## frameworks

Personality and conversational frameworks, conventional and unconventional. IDs start with `FRM`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| framework_id | id | yes |  |
| name | text | yes |  |
| family | text | yes |  |
| origin | text | yes |  |
| claims | text | yes |  |
| popularity | text |  |  |
| evidence_summary | text | yes |  |
| limitations | text | yes |  |
| conversational_use | text | yes |  |
| stereotyping_risk | enum:sensitivity | yes |  |
| playful_opener | text | yes | Original wording |
| predicts_behaviour | text | yes | yes, weakly, no, with explanation |
| framework_class | enum:framework_class | yes |  |
| curriculum_use | enum:curriculum_use | yes |  |
| source_urls | list |  |  |
| verification | enum:verification | yes |  |
| unconfirmed_fields | list |  |  |
| verified_on | date |  |  |

## concepts

Deduplicated principles and techniques. IDs start with `CON`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| concept_id | id | yes |  |
| name | text | yes |  |
| aka | list |  | Other names for substantially the same idea |
| domain_id | ref:domains | yes | Primary domain |
| also_in | refs:domains |  |  |
| definition | text | yes |  |
| mechanism | text | yes | Why it may work |
| origin | text |  |  |
| evidence | enum:evidence | yes |  |
| evidence_rationale | text | yes |  |
| context_sensitivity | enum:sensitivity | yes |  |
| use_when | text | yes |  |
| avoid_when | text | yes |  |
| common_mistake | text | yes |  |
| ethics | text |  |  |
| example | text | yes | Original short dialogue or line |
| counterexample | text |  |  |
| practice | text | yes |  |
| difficulty | enum:difficulty | yes |  |
| verification | enum:verification | yes | search_confirmed when at least one linked study is confirmed; unverified when the evidence note rests on general knowledge; original for project-made standards |

## concept_edges

Knowledge graph between concepts. IDs start with `CE`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| edge_id | id | yes |  |
| from_id | ref:concepts | yes |  |
| to_id | ref:concepts | yes |  |
| relation | enum:edge | yes |  |
| note | text |  |  |

## concept_studies

Which study bears on which concept, and which way. IDs start with `CS`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| link_id | id | yes |  |
| concept_id | ref:concepts | yes |  |
| study_id | ref:studies | yes |  |
| role | enum:study_role | yes |  |
| note | text |  |  |

## topics

Conversation topics. IDs start with `TOP`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| topic_id | id | yes |  |
| name | text | yes |  |
| cluster | text | yes |  |
| depth_range | text | yes | 1 to 5, for example 1-4 |
| contexts | text | yes | Where it fits |
| story_opportunity | text | yes |  |
| sensitivities | text | yes |  |
| interest_signs | text | yes |  |
| exit_signs | text | yes |  |
| verification | enum:verification | yes |  |

## topic_prompts

Original prompts for each topic. IDs start with `TP`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| prompt_id | id | yes |  |
| topic_id | ref:topics | yes |  |
| kind | enum:prompt_kind | yes |  |
| text | text | yes |  |

## topic_edges

Conversation Atlas: how one topic opens into another. IDs start with `TE`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| edge_id | id | yes |  |
| from_id | ref:topics | yes |  |
| to_id | ref:topics | yes |  |
| bridge | text | yes | The line or observation that makes the move natural |

## exercises

Practice library. IDs start with `EXE`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| exercise_id | id | yes |  |
| name | text | yes |  |
| skill | text | yes |  |
| domains | refs:domains | yes |  |
| mode | text | yes | solo, pair, group, ai_partner, real_world |
| difficulty | enum:difficulty | yes |  |
| minutes | int | yes |  |
| instructions | text | yes |  |
| success_criteria | text | yes | Observable |
| common_mistakes | text | yes |  |
| progression | text | yes |  |
| feedback | text | yes |  |
| adaptation | text |  | For social anxiety, access needs, culture |
| verification | enum:verification | yes |  |

## missions

Progressive real-world missions. IDs start with `MIS`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| mission_id | id | yes |  |
| name | text | yes |  |
| level | enum:level | yes |  |
| domains | refs:domains | yes |  |
| task | text | yes |  |
| done_when | text | yes | Within the learner's own control |
| gentler_version | text | yes |  |
| stretch_version | text | yes |  |
| safety_consent | text | yes |  |
| reflection | text | yes |  |
| verification | enum:verification | yes |  |

## scenarios

Realistic situations with several defensible responses. IDs start with `SCN`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| scenario_id | id | yes |  |
| title | text | yes |  |
| context | text | yes | everyday, friendship, romantic, family, work, leadership, negotiation, public, digital, crosscultural |
| domains | refs:domains | yes |  |
| situation | text | yes |  |
| goal | text | yes |  |
| response_a | text | yes |  |
| a_works_when | text | yes |  |
| response_b | text | yes |  |
| b_works_when | text | yes |  |
| response_c | text | yes |  |
| c_works_when | text | yes |  |
| weak_response | text | yes |  |
| why_weak | text | yes |  |
| watch_for | text | yes | Signals that should change your approach |
| exit_line | text |  |  |
| difficulty | enum:difficulty | yes |  |
| verification | enum:verification | yes |  |

## modules

Curriculum modules. IDs start with `MOD`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| module_id | id | yes |  |
| level | enum:level | yes |  |
| sequence | int | yes |  |
| title | text | yes |  |
| domain_id | ref:domains | yes |  |
| outcome | text | yes | What the learner can do afterwards |
| prerequisites | refs:modules |  |  |
| performance_check | text | yes |  |
| planned_lessons | int | yes |  |

## lessons

Individual lessons. IDs start with `LES`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| lesson_id | id | yes |  |
| module_id | ref:modules | yes |  |
| sequence | int | yes |  |
| title | text | yes |  |
| objective | text | yes |  |
| concepts | refs:concepts |  |  |
| exercises | refs:exercises |  |  |
| scenarios | refs:scenarios |  |  |
| state | text | yes | planned, outlined, drafted, reviewed |
| file | text |  |  |

## source_lesson_map

Provenance: which source informed which lesson, and how. IDs start with `SLM`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| map_id | id | yes |  |
| lesson_id | ref:lessons | yes |  |
| source_table | text | yes |  |
| source_id | text | yes |  |
| used_for | text | yes |  |
| use_type | text | yes | fact, principle, example_inspiration, link_only |
| rights_basis | text | yes | idea_not_expression, licence, permission, public_domain, link |

## competitors

Existing products. IDs start with `CMP`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| competitor_id | id | yes |  |
| name | text | yes |  |
| url | url | yes |  |
| category | text | yes |  |
| audience | text |  |  |
| value_proposition | text |  |  |
| features | list |  |  |
| teaching_method | text |  |  |
| pricing | text |  | As seen, with date |
| strengths | text |  |  |
| weaknesses | text |  |  |
| user_reviews | text |  |  |
| gap_left_open | text |  |  |
| verification | enum:verification | yes |  |
| source_urls | list |  |  |
| unconfirmed_fields | list |  |  |
| verified_on | date |  |  |

## features

Product features, judged by learning value. IDs start with `FEA`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| feature_id | id | yes |  |
| name | text | yes |  |
| description | text | yes |  |
| learning_rationale | text | yes |  |
| evidence | enum:evidence | yes |  |
| learning_value_1to5 | int | yes |  |
| build_cost_1to5 | int | yes |  |
| risk | text | yes |  |
| verdict | enum:verdict | yes |  |
| phase | text |  |  |

## gaps

What has not been researched, and why it matters. IDs start with `GAP`.

| Column | Type | Required | Meaning |
|---|---|---|---|
| gap_id | id | yes |  |
| area | text | yes |  |
| domain_id | ref:domains |  |  |
| description | text | yes |  |
| why_it_matters | text | yes |  |
| next_step | text | yes |  |
| priority_1to3 | int | yes | 1 is most urgent |
| blocked_by | text |  |  |
| pass | text |  | Research pass that should close it |
