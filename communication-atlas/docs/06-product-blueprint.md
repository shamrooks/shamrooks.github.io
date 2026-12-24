# Product blueprint

## Recommendation

Do not launch "a university of communication". Launch help with **one hard conversation that is coming up**, and let the university grow behind it.

- **Promise:** Go into a conversation that matters prepared, and come out having learned something you can use again.
- **First learner:** An early-career professional, 23 to 35, with a difficult talk in the next two weeks: a manager, a raise, a flatmate, a parent, a break-up.
- **Why this one:** The need is dated and felt, success can be observed within days, and the same person soon has another kind of conversation. That second visit is the test of whether breadth has value.

This is a judgement, not a finding. The [market report](07-competitive-intelligence.md) sets out what would prove it wrong.

## Positioning compared

| Position | Clear | Different | Commercial pull | Educational fit | Verdict |
|---|---|---|---|---|---|
| Communication university | Medium | High | Low: sounds long | High | The library behind the product |
| Social intelligence academy | Low | Medium | Low | Medium | Avoid. Implies the learner lacks intelligence |
| Communication fitness app | High | Medium | Medium | High: practice first | Good second message |
| AI communication coach | High | Low: crowded | Medium | Medium | A feature, not a position |
| Conversational mastery platform | Medium | Low | Low | Medium | Avoid |
| Lifelong training system | Low | Medium | Low | High | Internal ambition |
| **Rehearse the conversation you're dreading** | High | Medium | Highest of the set, untested | High | **Test first** |

## Audiences compared

| Audience | Urgency | Can pay | Reach | Risk | Order |
|---|---|---|---|---|---|
| Early-career professionals | High in episodes | Medium | Employers, careers services, search | Short stay | 1 |
| New managers | High | High, often the employer | HR, communities | Crowded market | 2 |
| People living abroad and advanced language learners | High, continuous | Medium | Schools, communities | Needs cultural depth | 3 |
| University students | Medium | Low | Institutions | Long sales cycle | Partnership |
| People working on social confidence | High | Medium | Search, clinicians | Duty of care | After clinical review |
| Dating | High | Medium | Crowded | Safety, reputation | Later, inside the relationships track |
| Sales teams | High | High | Strong funded rivals | | No |

## The learning loop

```mermaid
flowchart LR
  A[A real conversation is coming] --> B[Prepare: purpose, unknowns, limits]
  B --> C[Learn one skill in 8 minutes]
  C --> D[Rehearse three times, three different reactions]
  D --> E[Have the conversation]
  E --> F[Two-minute debrief]
  F --> G[The skill returns in a new situation, days later]
  G --> A
```

No study we found shows that practice with generative AI improves everyday conversations, so do not claim it does. Say "practise before it counts", never "proven to improve your conversations". Two findings shape the loop: practice without feedback did little, and an agreeable AI left people surer they were right and less willing to repair a quarrel (STU326, STU355).

The step from D to E is the product. Everything is judged by whether more people take it, and what they report afterwards.

## Features

25 features are scored in `data/features.csv` on learning value, cost and risk. In short:

- **Build first:** preparation flow, role-play with structured feedback, missions in three sizes, debrief, spaced review, evidence labels, entry by situation, partner mode.
- **Test cheaply:** Conversation Atlas, story lab, message workshop.
- **Later:** skill profile, private speech measures, partner check-ins, small live groups, voice studio.
- **Avoid:** emotion or confidence scoring, lie or attraction detection, reply generators for dating, long-term AI companions, recording real conversations, global leaderboards, streaks that punish absence.

## AI conversation simulator

**A character is a situation, not a type.** Each has a goal, a constraint, something it knows and the learner does not, a mood that can shift, and conditions under which it opens up, digs in or leaves. No character is defined by nationality, diagnosis or personality code.

```json
{
  "id": "SIM-014",
  "scenario": "Asking a manager for a raise",
  "character": {
    "name": "Renate", "role": "Head of operations",
    "wants": "To keep the learner without setting a precedent",
    "hidden": "There is money in the spring budget, but not now",
    "opens_up_if": ["evidence is specific", "the learner asks about timing"],
    "digs_in_if": ["compared with a named colleague", "given an ultimatum"],
    "ends_if": ["insulted", "asked the same thing four times"]
  },
  "variation": ["friendly and evasive", "rushed", "sceptical"],
  "max_turns": 14,
  "never": ["claim to know the learner's feelings", "agree without a reason"]
}
```

Rules:

- Three rehearsals bring three different reactions, so that no script can be memorised.
- Characters may refuse, misunderstand, interrupt or end the talk. In romantic scenes persistence after a no ends the scene, and that is discussed.
- Feedback comes from a separate model call that sees the transcript, the learner's aim and the scoring anchors.
- Every comment quotes a moment, says what it may have done, and gives an alternative. "May" is deliberate: the system does not know what anyone thought.
- Two comments at most: one to keep, one to change.
- Sessions end. No persistent persona.

Feedback covers clarity, relevance, evidence of listening, question quality, balance, response to emotion, assertiveness, respect for limits and adaptability. Only the two dimensions that matter for the learner's aim are shown each time.

**Quality checks before release:** 200 transcripts scored by three trained people. The model must agree with them as closely as they agree with each other. Results are compared across accents, dialects, second-language writers and disfluent speech, and any gap blocks release.

## Personal coach

Prepares, questions and reminds. It does not write messages for the learner to send as their own unless asked to edit, and it asks "what do you want them to understand?" before suggesting words. It works from the learner's summaries, not from other people's private messages. It recognises signs of danger, abuse or suicidal thought, stops coaching, and shows local help.

## Conversation Atlas

Topics are nodes and spoken bridges are edges, in `data/topics.csv` and `data/topic_edges.csv`. The exercise: start anywhere and make five moves, writing your own bridge before seeing one. Suggestions stay hidden until the learner has tried.

## Motivation

- Progress comes from passing performance checks in two different situations.
- A week, not a day, is the unit. Pauses are free.
- Points, if used, are for practice, reflection and helping a partner, never for watching.
- The app says "that's enough for today", and means it.
- The main number shown is **real conversations held**.

## Information architecture

**Today** (one next step) · **Prepare** (a real conversation) · **Practise** (role-plays, drills, partner) · **Explore** (Atlas, stories, sources) · **Me** (profile, journal, privacy)

## Privacy

Audio is deleted after transcription unless saved by the learner. No voiceprints. Journals are encrypted and never used for training without separate consent. Employers and schools see completion at most, never content. Export and deletion take one step. Adults only for dating content.

## What to measure

| Question | Measure | Early target (assumption to test) |
|---|---|---|
| Do people cross from rehearsal to reality? | Share of preparations followed by a reported conversation within 14 days | 40% |
| Did it go as they hoped, or did they learn? | Debrief: got what mattered, understood each other better | 60% say one or the other |
| Does breadth matter? | Share returning for a different kind of conversation within 90 days | 25% |
| Does skill grow? | Blind-rated role-play before and after eight weeks, against a waiting list | Difference of 0.3 SD |
| Is it healthy? | Contact with real people goes up, not down | No decline |
