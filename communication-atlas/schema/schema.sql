-- The 28 knowledge domains.
CREATE TABLE domains (
  domain_id TEXT PRIMARY KEY,
  code TEXT NOT NULL,
  name TEXT NOT NULL,
  scope TEXT NOT NULL,
  boundary TEXT,
  brief_sections TEXT,
  coverage TEXT NOT NULL CHECK (coverage IN ('not_started', 'seeded', 'partial', 'mature'))
);

-- Second level of the taxonomy.
CREATE TABLE subdomains (
  subdomain_id TEXT PRIMARY KEY,
  domain_id TEXT NOT NULL REFERENCES domains(domain_id),
  name TEXT NOT NULL,
  key_questions TEXT NOT NULL,
  origin TEXT
);

-- Knowledge map between domains.
CREATE TABLE domain_edges (
  edge_id TEXT PRIMARY KEY,
  from_id TEXT NOT NULL REFERENCES domains(domain_id),
  to_id TEXT NOT NULL REFERENCES domains(domain_id),
  relation TEXT NOT NULL,
  why TEXT NOT NULL
);

-- Experts, researchers, educators, creators.
CREATE TABLE creators (
  creator_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  background TEXT NOT NULL,
  expertise_basis TEXT NOT NULL,
  website TEXT,
  youtube TEXT,
  podcast TEXT,
  newsletter TEXT,
  books TEXT,
  courses TEXT,
  best_entry_point TEXT,
  core_principles TEXT,
  signature_frameworks TEXT,
  audience TEXT,
  teaching_style TEXT,
  language_region TEXT,
  credibility_1to5 INTEGER,
  usefulness_1to5 INTEGER,
  originality_1to5 INTEGER,
  biases TEXT,
  criticisms TEXT,
  licensing TEXT,
  placement TEXT,
  verification TEXT NOT NULL CHECK (verification IN ('registry_matched', 'search_confirmed', 'unverified', 'original')),
  source_url TEXT,
  unconfirmed_fields TEXT,
  verified_on TEXT
);

CREATE TABLE creators__domains (
  creator_id TEXT NOT NULL REFERENCES creators(creator_id),
  ref_id TEXT NOT NULL REFERENCES domains(domain_id),
  position INTEGER NOT NULL,
  PRIMARY KEY (creator_id, ref_id)
);

-- Books.
CREATE TABLE books (
  book_id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  authors TEXT NOT NULL,
  year INTEGER NOT NULL,
  thesis TEXT NOT NULL,
  key_concepts TEXT,
  unique_contribution TEXT,
  exercises TEXT,
  evidence TEXT NOT NULL CHECK (evidence IN ('strong', 'moderate', 'preliminary', 'practitioner', 'context_dependent', 'speculative', 'unsupported', 'cultural')),
  limitations TEXT,
  reading_level TEXT,
  priority TEXT NOT NULL CHECK (priority IN ('core', 'recommended', 'specialist', 'historical', 'critique_only')),
  overlaps_with TEXT,
  publisher TEXT,
  url TEXT,
  verification TEXT NOT NULL CHECK (verification IN ('registry_matched', 'search_confirmed', 'unverified', 'original')),
  unconfirmed_fields TEXT,
  verified_on TEXT
);

CREATE TABLE books__domains (
  book_id TEXT NOT NULL REFERENCES books(book_id),
  ref_id TEXT NOT NULL REFERENCES domains(domain_id),
  position INTEGER NOT NULL,
  PRIMARY KEY (book_id, ref_id)
);

-- Individual talks, lectures and videos.
CREATE TABLE videos (
  video_id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  creator TEXT NOT NULL,
  published TEXT,
  platform TEXT NOT NULL,
  url TEXT NOT NULL,
  duration TEXT,
  subject TEXT NOT NULL,
  key_concepts TEXT,
  techniques TEXT,
  evidence TEXT NOT NULL CHECK (evidence IN ('strong', 'moderate', 'preliminary', 'practitioner', 'context_dependent', 'speculative', 'unsupported', 'cultural')),
  applications TEXT,
  unique_insight TEXT,
  transcript TEXT,
  reuse TEXT,
  verification TEXT NOT NULL CHECK (verification IN ('registry_matched', 'search_confirmed', 'unverified', 'original')),
  unconfirmed_fields TEXT,
  verified_on TEXT
);

CREATE TABLE videos__domains (
  video_id TEXT NOT NULL REFERENCES videos(video_id),
  ref_id TEXT NOT NULL REFERENCES domains(domain_id),
  position INTEGER NOT NULL,
  PRIMARY KEY (video_id, ref_id)
);

-- Individual podcast episodes.
CREATE TABLE podcasts (
  podcast_id TEXT PRIMARY KEY,
  episode_title TEXT NOT NULL,
  show TEXT NOT NULL,
  host_guest TEXT,
  published TEXT,
  url TEXT NOT NULL,
  duration TEXT,
  subject TEXT NOT NULL,
  key_concepts TEXT,
  techniques TEXT,
  evidence TEXT NOT NULL CHECK (evidence IN ('strong', 'moderate', 'preliminary', 'practitioner', 'context_dependent', 'speculative', 'unsupported', 'cultural')),
  unique_insight TEXT,
  transcript TEXT,
  reuse TEXT,
  verification TEXT NOT NULL CHECK (verification IN ('registry_matched', 'search_confirmed', 'unverified', 'original')),
  unconfirmed_fields TEXT,
  verified_on TEXT
);

CREATE TABLE podcasts__domains (
  podcast_id TEXT NOT NULL REFERENCES podcasts(podcast_id),
  ref_id TEXT NOT NULL REFERENCES domains(domain_id),
  position INTEGER NOT NULL,
  PRIMARY KEY (podcast_id, ref_id)
);

-- Academic research.
CREATE TABLE studies (
  study_id TEXT PRIMARY KEY,
  authors TEXT NOT NULL,
  year INTEGER NOT NULL,
  title TEXT NOT NULL,
  venue TEXT NOT NULL,
  doi TEXT,
  url TEXT,
  question TEXT NOT NULL,
  design TEXT NOT NULL CHECK (design IN ('meta_analysis', 'systematic_review', 'experiment', 'field_experiment', 'longitudinal', 'correlational', 'observational', 'qualitative', 'replication', 'review', 'theory')),
  sample TEXT,
  findings TEXT NOT NULL,
  effect_size TEXT,
  limitations TEXT,
  replication TEXT NOT NULL CHECK (replication IN ('replicated', 'mixed', 'failed', 'not_known', 'not_applicable')),
  replication_note TEXT,
  implication TEXT,
  access TEXT,
  verification TEXT NOT NULL CHECK (verification IN ('registry_matched', 'search_confirmed', 'unverified', 'original')),
  unconfirmed_fields TEXT,
  verified_on TEXT
);

CREATE TABLE studies__domains (
  study_id TEXT NOT NULL REFERENCES studies(study_id),
  ref_id TEXT NOT NULL REFERENCES domains(domain_id),
  position INTEGER NOT NULL,
  PRIMARY KEY (study_id, ref_id)
);

-- Articles, essays, newsletters, professional material.
CREATE TABLE articles (
  article_id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  author TEXT,
  publication TEXT NOT NULL,
  kind TEXT NOT NULL,
  published TEXT,
  url TEXT NOT NULL,
  why_it_matters TEXT NOT NULL,
  evidence TEXT NOT NULL CHECK (evidence IN ('strong', 'moderate', 'preliminary', 'practitioner', 'context_dependent', 'speculative', 'unsupported', 'cultural')),
  reuse TEXT,
  verification TEXT NOT NULL CHECK (verification IN ('registry_matched', 'search_confirmed', 'unverified', 'original')),
  unconfirmed_fields TEXT,
  verified_on TEXT
);

CREATE TABLE articles__domains (
  article_id TEXT NOT NULL REFERENCES articles(article_id),
  ref_id TEXT NOT NULL REFERENCES domains(domain_id),
  position INTEGER NOT NULL,
  PRIMARY KEY (article_id, ref_id)
);

-- Courses, masterclasses, training programmes.
CREATE TABLE courses (
  course_id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  provider TEXT NOT NULL,
  instructor TEXT,
  url TEXT NOT NULL,
  format TEXT,
  price TEXT,
  practice_method TEXT,
  strength TEXT,
  weakness TEXT,
  evidence TEXT NOT NULL CHECK (evidence IN ('strong', 'moderate', 'preliminary', 'practitioner', 'context_dependent', 'speculative', 'unsupported', 'cultural')),
  verification TEXT NOT NULL CHECK (verification IN ('registry_matched', 'search_confirmed', 'unverified', 'original')),
  unconfirmed_fields TEXT,
  verified_on TEXT
);

CREATE TABLE courses__domains (
  course_id TEXT NOT NULL REFERENCES courses(course_id),
  ref_id TEXT NOT NULL REFERENCES domains(domain_id),
  position INTEGER NOT NULL,
  PRIMARY KEY (course_id, ref_id)
);

-- Personality and conversational frameworks, conventional and unconventional.
CREATE TABLE frameworks (
  framework_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  family TEXT NOT NULL,
  origin TEXT NOT NULL,
  claims TEXT NOT NULL,
  popularity TEXT,
  evidence_summary TEXT NOT NULL,
  limitations TEXT NOT NULL,
  conversational_use TEXT NOT NULL,
  stereotyping_risk TEXT NOT NULL CHECK (stereotyping_risk IN ('low', 'medium', 'high')),
  playful_opener TEXT NOT NULL,
  predicts_behaviour TEXT NOT NULL,
  framework_class TEXT NOT NULL CHECK (framework_class IN ('validated_model', 'partially_supported', 'weak_or_contested', 'entertainment_or_cultural')),
  curriculum_use TEXT NOT NULL CHECK (curriculum_use IN ('core_evidence', 'taught_with_caveats', 'conversation_material_only', 'critique_case_study')),
  source_urls TEXT,
  verification TEXT NOT NULL CHECK (verification IN ('registry_matched', 'search_confirmed', 'unverified', 'original')),
  unconfirmed_fields TEXT,
  verified_on TEXT
);

-- Deduplicated principles and techniques.
CREATE TABLE concepts (
  concept_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  aka TEXT,
  domain_id TEXT NOT NULL REFERENCES domains(domain_id),
  definition TEXT NOT NULL,
  mechanism TEXT NOT NULL,
  origin TEXT,
  evidence TEXT NOT NULL CHECK (evidence IN ('strong', 'moderate', 'preliminary', 'practitioner', 'context_dependent', 'speculative', 'unsupported', 'cultural')),
  evidence_rationale TEXT NOT NULL,
  context_sensitivity TEXT NOT NULL CHECK (context_sensitivity IN ('low', 'medium', 'high')),
  use_when TEXT NOT NULL,
  avoid_when TEXT NOT NULL,
  common_mistake TEXT NOT NULL,
  ethics TEXT,
  example TEXT NOT NULL,
  counterexample TEXT,
  practice TEXT NOT NULL,
  difficulty TEXT NOT NULL CHECK (difficulty IN ('1', '2', '3', '4', '5')),
  verification TEXT NOT NULL CHECK (verification IN ('registry_matched', 'search_confirmed', 'unverified', 'original'))
);

CREATE TABLE concepts__also_in (
  concept_id TEXT NOT NULL REFERENCES concepts(concept_id),
  ref_id TEXT NOT NULL REFERENCES domains(domain_id),
  position INTEGER NOT NULL,
  PRIMARY KEY (concept_id, ref_id)
);

-- Knowledge graph between concepts.
CREATE TABLE concept_edges (
  edge_id TEXT PRIMARY KEY,
  from_id TEXT NOT NULL REFERENCES concepts(concept_id),
  to_id TEXT NOT NULL REFERENCES concepts(concept_id),
  relation TEXT NOT NULL CHECK (relation IN ('prerequisite_of', 'component_of', 'variant_of', 'same_as', 'contrasts_with', 'supports', 'in_tension_with')),
  note TEXT
);

-- Which study bears on which concept, and which way.
CREATE TABLE concept_studies (
  link_id TEXT PRIMARY KEY,
  concept_id TEXT NOT NULL REFERENCES concepts(concept_id),
  study_id TEXT NOT NULL REFERENCES studies(study_id),
  role TEXT NOT NULL CHECK (role IN ('supports', 'contradicts', 'qualifies')),
  note TEXT
);

-- Conversation topics.
CREATE TABLE topics (
  topic_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  cluster TEXT NOT NULL,
  depth_range TEXT NOT NULL,
  contexts TEXT NOT NULL,
  story_opportunity TEXT NOT NULL,
  sensitivities TEXT NOT NULL,
  interest_signs TEXT NOT NULL,
  exit_signs TEXT NOT NULL,
  verification TEXT NOT NULL CHECK (verification IN ('registry_matched', 'search_confirmed', 'unverified', 'original'))
);

-- Original prompts for each topic.
CREATE TABLE topic_prompts (
  prompt_id TEXT PRIMARY KEY,
  topic_id TEXT NOT NULL REFERENCES topics(topic_id),
  kind TEXT NOT NULL CHECK (kind IN ('starter', 'follow_up', 'light', 'deep', 'playful', 'philosophical', 'story', 'share')),
  text TEXT NOT NULL
);

-- Conversation Atlas: how one topic opens into another.
CREATE TABLE topic_edges (
  edge_id TEXT PRIMARY KEY,
  from_id TEXT NOT NULL REFERENCES topics(topic_id),
  to_id TEXT NOT NULL REFERENCES topics(topic_id),
  bridge TEXT NOT NULL
);

-- Practice library.
CREATE TABLE exercises (
  exercise_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  skill TEXT NOT NULL,
  mode TEXT NOT NULL,
  difficulty TEXT NOT NULL CHECK (difficulty IN ('1', '2', '3', '4', '5')),
  minutes INTEGER NOT NULL,
  instructions TEXT NOT NULL,
  success_criteria TEXT NOT NULL,
  common_mistakes TEXT NOT NULL,
  progression TEXT NOT NULL,
  feedback TEXT NOT NULL,
  adaptation TEXT,
  verification TEXT NOT NULL CHECK (verification IN ('registry_matched', 'search_confirmed', 'unverified', 'original'))
);

CREATE TABLE exercises__domains (
  exercise_id TEXT NOT NULL REFERENCES exercises(exercise_id),
  ref_id TEXT NOT NULL REFERENCES domains(domain_id),
  position INTEGER NOT NULL,
  PRIMARY KEY (exercise_id, ref_id)
);

-- Progressive real-world missions.
CREATE TABLE missions (
  mission_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  level TEXT NOT NULL CHECK (level IN ('1', '2', '3', '4', '5', '6', '7', '8')),
  task TEXT NOT NULL,
  done_when TEXT NOT NULL,
  gentler_version TEXT NOT NULL,
  stretch_version TEXT NOT NULL,
  safety_consent TEXT NOT NULL,
  reflection TEXT NOT NULL,
  verification TEXT NOT NULL CHECK (verification IN ('registry_matched', 'search_confirmed', 'unverified', 'original'))
);

CREATE TABLE missions__domains (
  mission_id TEXT NOT NULL REFERENCES missions(mission_id),
  ref_id TEXT NOT NULL REFERENCES domains(domain_id),
  position INTEGER NOT NULL,
  PRIMARY KEY (mission_id, ref_id)
);

-- Realistic situations with several defensible responses.
CREATE TABLE scenarios (
  scenario_id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  context TEXT NOT NULL,
  situation TEXT NOT NULL,
  goal TEXT NOT NULL,
  response_a TEXT NOT NULL,
  a_works_when TEXT NOT NULL,
  response_b TEXT NOT NULL,
  b_works_when TEXT NOT NULL,
  response_c TEXT NOT NULL,
  c_works_when TEXT NOT NULL,
  weak_response TEXT NOT NULL,
  why_weak TEXT NOT NULL,
  watch_for TEXT NOT NULL,
  exit_line TEXT,
  difficulty TEXT NOT NULL CHECK (difficulty IN ('1', '2', '3', '4', '5')),
  verification TEXT NOT NULL CHECK (verification IN ('registry_matched', 'search_confirmed', 'unverified', 'original'))
);

CREATE TABLE scenarios__domains (
  scenario_id TEXT NOT NULL REFERENCES scenarios(scenario_id),
  ref_id TEXT NOT NULL REFERENCES domains(domain_id),
  position INTEGER NOT NULL,
  PRIMARY KEY (scenario_id, ref_id)
);

-- Curriculum modules.
CREATE TABLE modules (
  module_id TEXT PRIMARY KEY,
  level TEXT NOT NULL CHECK (level IN ('1', '2', '3', '4', '5', '6', '7', '8')),
  sequence INTEGER NOT NULL,
  title TEXT NOT NULL,
  domain_id TEXT NOT NULL REFERENCES domains(domain_id),
  outcome TEXT NOT NULL,
  performance_check TEXT NOT NULL,
  planned_lessons INTEGER NOT NULL
);

CREATE TABLE modules__prerequisites (
  module_id TEXT NOT NULL REFERENCES modules(module_id),
  ref_id TEXT NOT NULL REFERENCES modules(module_id),
  position INTEGER NOT NULL,
  PRIMARY KEY (module_id, ref_id)
);

-- Individual lessons.
CREATE TABLE lessons (
  lesson_id TEXT PRIMARY KEY,
  module_id TEXT NOT NULL REFERENCES modules(module_id),
  sequence INTEGER NOT NULL,
  title TEXT NOT NULL,
  objective TEXT NOT NULL,
  state TEXT NOT NULL,
  file TEXT
);

CREATE TABLE lessons__concepts (
  lesson_id TEXT NOT NULL REFERENCES lessons(lesson_id),
  ref_id TEXT NOT NULL REFERENCES concepts(concept_id),
  position INTEGER NOT NULL,
  PRIMARY KEY (lesson_id, ref_id)
);

CREATE TABLE lessons__exercises (
  lesson_id TEXT NOT NULL REFERENCES lessons(lesson_id),
  ref_id TEXT NOT NULL REFERENCES exercises(exercise_id),
  position INTEGER NOT NULL,
  PRIMARY KEY (lesson_id, ref_id)
);

CREATE TABLE lessons__scenarios (
  lesson_id TEXT NOT NULL REFERENCES lessons(lesson_id),
  ref_id TEXT NOT NULL REFERENCES scenarios(scenario_id),
  position INTEGER NOT NULL,
  PRIMARY KEY (lesson_id, ref_id)
);

-- Provenance: which source informed which lesson, and how.
CREATE TABLE source_lesson_map (
  map_id TEXT PRIMARY KEY,
  lesson_id TEXT NOT NULL REFERENCES lessons(lesson_id),
  source_table TEXT NOT NULL,
  source_id TEXT NOT NULL,
  used_for TEXT NOT NULL,
  use_type TEXT NOT NULL,
  rights_basis TEXT NOT NULL
);

-- Existing products.
CREATE TABLE competitors (
  competitor_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  url TEXT NOT NULL,
  category TEXT NOT NULL,
  audience TEXT,
  value_proposition TEXT,
  features TEXT,
  teaching_method TEXT,
  pricing TEXT,
  strengths TEXT,
  weaknesses TEXT,
  user_reviews TEXT,
  gap_left_open TEXT,
  verification TEXT NOT NULL CHECK (verification IN ('registry_matched', 'search_confirmed', 'unverified', 'original')),
  source_urls TEXT,
  unconfirmed_fields TEXT,
  verified_on TEXT
);

-- Product features, judged by learning value.
CREATE TABLE features (
  feature_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  description TEXT NOT NULL,
  learning_rationale TEXT NOT NULL,
  evidence TEXT NOT NULL CHECK (evidence IN ('strong', 'moderate', 'preliminary', 'practitioner', 'context_dependent', 'speculative', 'unsupported', 'cultural')),
  learning_value_1to5 INTEGER NOT NULL,
  build_cost_1to5 INTEGER NOT NULL,
  risk TEXT NOT NULL,
  verdict TEXT NOT NULL CHECK (verdict IN ('build_first', 'build_later', 'test_cheaply', 'avoid')),
  phase TEXT
);

-- What has not been researched, and why it matters.
CREATE TABLE gaps (
  gap_id TEXT PRIMARY KEY,
  area TEXT NOT NULL,
  domain_id TEXT REFERENCES domains(domain_id),
  description TEXT NOT NULL,
  why_it_matters TEXT NOT NULL,
  next_step TEXT NOT NULL,
  priority_1to3 INTEGER NOT NULL,
  blocked_by TEXT,
  pass TEXT
);
