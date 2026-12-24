# Research strategy

## The question

What do people who communicate well actually do, why does it work, when does it stop working, and how can someone else learn it?

Everything in the Atlas is there to answer one of those four parts. A resource that answers none of them is left out, however popular it is.

## How a claim earns its place

1. **Find.** Search by domain, by discipline and by language. Popular lists are used to find names, not to judge them.
2. **Confirm.** Record how the item was confirmed (see below).
3. **Trace.** Follow the claim to the first study or practice tradition behind it. Many popular claims lead back to one small study, or to nobody.
4. **Challenge.** Look for replications, meta-analyses, critics and settings where it fails.
5. **Merge.** If two authors describe the same move under different names, they share one concept record with an `aka` list.
6. **Grade.** Apply the evidence scale, with a written reason.
7. **Teach.** Turn it into original explanation and practice, and record which source informed which lesson.

## Verification levels

| Level | Meaning |
|---|---|
| `registry_matched` | A study: title, first author, year (within one) and journal agree with the Crossref record. A book: title and author agree with Open Library. |
| `search_confirmed` | A live search result showed the item with that title and author |
| `unverified` | Rests on general knowledge; treat as a lead |
| `original` | Written for this project |

Confirming that an item exists does not confirm every detail about it. Each source row therefore has an `unconfirmed_fields` column naming the facts that nobody has yet seen in a live source. Editors should clear that column before a fact reaches a lesson.

## Passes

| Pass | Purpose | Main output | State |
|---|---|---|---|
| 1 | Map the landscape | domains, subdomains, domain_edges | First version complete |
| 2 | Creators and experts | creators | Second tranche |
| 3 | Books | books | Second tranche |
| 4 | Academic research | studies | Second tranche |
| 5 | Videos and episodes | videos, podcasts, articles | Second tranche |
| 6 | Specialised contexts | Deeper rows for D13, D20, D22, D26, D27 | First tranche; expert review open |
| 7 | Unconventional frameworks | frameworks | First tranche |
| 8 | Practice methods | exercises, missions, scenarios | Second tranche |
| 9 | Consolidate concepts | concepts, concept_edges, concept_studies | Second tranche |
| 10 | Curriculum architecture | modules | First version complete |
| 11 | Original lessons | lessons, source_lesson_map | Exemplars only |
| 12 | Application features | features | First version |
| 13 | Competition and business | competitors, market report | First tranche |
| 14 | Gaps | gaps | Kept current |
| 15 | Quality assurance | Verification run, rights review, expert review | Partly done |

Row counts are in the project README. None of this is exhaustive, and the field will not hold still long enough for it to be.

## Where the best material is likely to be found

Self-help publishing repeats itself quickly. These fields are richer and less used:

- **Conversation analysis.** It studies recordings of real talk and has measured what people do rather than what they say they do. It is the least represented field in popular communication teaching and the most directly useful.
- **Clinical communication.** Oncology, palliative care and motivational interviewing have trained difficult talk, with trials, for decades.
- **Crisis negotiation and mediation.** Ordered, practised methods for heated situations.
- **Improvisation, actor voice and clowning.** Exercises refined by constant use, though rarely tested.
- **Oral history, journalism and ethnography.** How to ask without taking.
- **Hospitality.** Noticing and anticipating, as a craft.
- **Deaf, autistic and stuttering communities.** They show which "rules" are only majority habits.
- **Traditions of talk outside the Anglophone world.** Yarning and dadirri, palaver, majlis, sulha, nemawashi, rakugo, council practice. These need researchers from those cultures, not summaries of summaries.

## Languages

English sources still dominate books and studies. Later passes should search in Spanish, Portuguese, French, German, Arabic, Hindi, Mandarin, Japanese, Korean, Indonesian and Swahili, with native readers grading what is found.

## Stopping rule

Leave a subdomain when two consecutive searches in different source types return nothing that changes a concept record. Count changed conclusions, not added rows.

## Known biases of this research

- Most studies use North American or European students, often in short encounters between strangers.
- Search engines favour English, popular and recent items.
- Published effects run larger than replicated ones.
- What is easy to measure (liking after ten minutes) crowds out what matters (being known after ten years).
