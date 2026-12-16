# Knowledge-building pedagogy: graph-shaped discourse, learner-built concept maps, teachable agents

Scope: systems whose core interaction is a graph of notes or a concept map the learner builds (Knowledge Forum/CSILE, Betty's Brain, CmapTools, Cognitive Tutor as the ITS comparison point, LLM teachable agents, CSCL/wikis), with evidence, failure modes, and how each could be adapted to one adult programmer working with an LLM tutor (Python stdlib server, SQLite, Obsidian vault, canvas whiteboard).

Evidence-type flags used below: **[K-12]** = classroom, children; **[Post-sec]** = university or adult; **[Lab]** = short lab study.

---

## 1. Knowledge Forum / CSILE (Scardamalia & Bereiter)

### Takeaway
Knowledge Forum (KF) is the canonical "discourse as a graph" design. Notes are nodes, and "build-on", reference and rise-above are edges. Views are spatial canvases of notes. Scaffold sentence-starters ("My theory", "I need to understand") type each contribution. The evidence is real but weak: mostly small, single-site, non-randomized K-12 classroom studies. I found no meta-analytic effect size. Rise-above is central to the theory, but learners rarely do it unprompted.

### Cited Findings
- Design primitives. Rise-above notes "subsume other notes", and learners are encouraged to build "increasingly high-level 'rise-above' views that point to other views". This is the design source, not an outcome finding — [Scardamalia 2002, "Collective Cognitive Responsibility"](https://web.eecs.umich.edu/~mjguz/csl/home.cc.gatech.edu/allison/uploads/4/scardamalia2002.pdf)
- KF is described as a web environment with tools for asynchronous problem-solving, idea development, synthesis and reflection — [Wikipedia: Knowledge Forum](https://en.wikipedia.org/wiki/Knowledge_Forum) (descriptive only)
- Idea improvement is a core principle: collective responsibility for "sustained improvement of ideas". The authors themselves moved terminology from "intentional learning" to "knowledge building" to "knowledge creation" because constructivism blurred the distinction — [Scardamalia & Bereiter, ISLS NAPLeS webinar notes](https://www.isls-naples.psy.uni-muenchen.de/intro/all-webinars/scardamalia-bereiter/knowledge-building.pdf)
- [K-12] Chan, Lam & Leung: KF participation and collaboration indices predicted scientific understanding over and above prior science achievement. This is correlational — [EJ1114421](https://files.eric.ed.gov/fulltext/EJ1114421.pdf)
- [K-12] A quasi-experiment with 5th-grade science found "significantly stronger effects for the knowledge-building group compared with the regular class". Scaffolds such as "I need to understand" were used to revise theories — [ISLS repository](https://repository.isls.org/bitstream/1/968/1/126-133.pdf)
- [K-12] Notes in the later stage showed greater explanatory power and more theory-building and rise-above activity than earlier notes. This is descriptive and within-group — [ED601194](https://files.eric.ed.gov/fulltext/ED601194.pdf)
- Failure mode, from a literary knowledge-building study:
  - A pilot found KF's built-in scaffolds inadequate, so the team replaced them with custom sentence starters and explicit practice in rise-above thinking.
  - The authors credit rise-above and "justifying ideas" for the positive outcomes.
  - Yet there was "little evidence of students selecting and applying this [rise-above] scaffold during Knowledge Forum discussions".
  - [EJ1191486](https://files.eric.ed.gov/fulltext/EJ1191486.pdf); [ResearchGate copy](https://www.researchgate.net/publication/327387271_Scaffolding_Progressive_Online_Discourse_for_Literary_Knowledge_Building)
- [K-12] Principle-based analytic tools increased individuals' use of key terms. This is a single study — summarized in search results via [PMC7088907](https://pmc.ncbi.nlm.nih.gov/articles/PMC7088907)
- Analytics dashboards are being built on top of KF to make collaborative activity visible — [Springer, Technology, Knowledge and Learning 2023](https://link.springer.com/article/10.1007/s10758-023-09644-y)

### Inferences
- KF's data model maps almost one-to-one onto what this tutor needs:
  - a note table;
  - a typed edge table (`builds_on`, `references`, `rises_above`);
  - note types from the scaffolds (`theory`, `need_to_understand`, `evidence`, `better_theory`, `rise_above`);
  - "views" as named 2D layouts on the whiteboard canvas.
- Each learner question becomes a typed note, not a chat turn.
- Learners skip rise-above when left alone, so the LLM should *propose* rise-above drafts and the learner should *edit and accept* them. A trigger could be a cluster of 5 or more linked notes, or a period like end of week, written to Obsidian. Making the learner write the synthesis from scratch is the step students skip.
- KF's evidence is K-12 and community-based. A single adult learner loses the "community" mechanism. The LLM can partially stand in by posting "build-on" notes that challenge or extend the learner's theory.

### Gaps
- I found no meta-analysis or randomized trial with a pooled effect size for KF or Knowledge Building. I also found no adult self-learner studies.
- I did not locate a published external critique; the searches returned none. Known concerns (small n, teacher-dependence) are inferred from study designs, not cited.

---

## 2. Betty's Brain and teachable agents (Biswas, Leelawong, Schwartz; Chase et al. 2009)

### Takeaway
In Betty's Brain, the learner "teaches" an agent by building a causal concept map. The agent answers questions by chaining through the map and explaining its reasoning, and it takes quizzes graded by a mentor agent.

In a 56-student randomized study [K-12], learning-by-teaching beat a matched coaching control on map quality, with d of about 0.8 to 1.0. Multiple-choice gains were not significant. Metacognitive feedback (SRL) added value.

The "protégé effect" is that students try harder for their agent than for themselves. The main failure mode is guess-and-check: edit the map, re-quiz, repeat, without reasoning.

### Cited Findings
- Mechanics [K-12, Biswas et al. 2010]:
  - **Teach:** students build a concept map with causal links.
  - **Query:** students ask Betty questions through a template. She answers "using qualitative reasoning methods… reasoning through chains of links" and, if asked, explains her reasoning via text, speech and animation.
  - **Quiz:** Betty takes a predefined quiz; Mr. Davis (the mentor) grades it and, if asked, gives feedback on finding errors.
  - Students reflect on Betty's wrong answers and revise the map.
  - [Biswas, Jeong, Kinnebrew, Sulcer, Roscoe 2010, RPTEL 5(2):123–152](https://rptel.apsce.net/index.php/RPTEL/article/download/2010-05007/268)
- Probing: students check one causal chain by querying it. When Betty's answer is wrong, they ask "was there an error in one of the direct links?" and re-read the resources. Spontaneous agent feedback is triggered by activity patterns — [same](https://rptel.apsce.net/index.php/RPTEL/article/download/2010-05007/268)
- Guess-and-check failure mode. If a student "repeatedly uses the quiz and edit features with no intervening activities, implying a guess-and-check behavior", the mentor intervenes. It tells the student to ask relevant questions and check Betty's explanations instead — [same](https://rptel.apsce.net/index.php/RPTEL/article/download/2010-05007/268)
- [K-12] Design of the RPTEL study: 56 5th graders, stratified random assignment, five 45-minute sessions, river ecosystem. There were three conditions:
  - ICS: the student takes the quiz and gets corrective feedback;
  - LBT: the student teaches Betty;
  - SRL: LBT plus metacognitive feedback.
  - [same](https://rptel.apsce.net/index.php/RPTEL/article/download/2010-05007/268)
- [K-12] Results of the RPTEL study:
  - Multiple-choice gains: no significant differences between groups.
  - Free response: SRL > ICS, p < .1, d = 0.72.
  - Correct concepts in the final map: SRL > ICS (p < .05, d = 0.81) and SRL > LBT (p < .01, d = 1.05).
  - Correct links: SRL > ICS (p < .05, d = 0.97) and SRL > LBT (p < .1, d = 0.72).
  - Activity: SRL students used far more queries (SRL > ICS, d = 3.35) and explanation requests (SRL > ICS, d = 1.70).
  - [same](https://rptel.apsce.net/index.php/RPTEL/article/download/2010-05007/268)
- [K-12] Leelawong & Biswas 2008 (5th grade, river ecosystems) compared being taught by an agent, LBT, and LBT plus SRL feedback. All groups gained, and both teaching groups outperformed the taught group. Transfer was tested on a new domain (nitrogen cycle) — [Wikipedia: Betty's Brain](https://en.wikipedia.org/wiki/Betty%27s_Brain); [ACM DL record](https://dl.acm.org/doi/abs/10.5555/1454278.1454280)
- [K-12] The 2016 IJAIED retrospective says LBT gave better pre-post gains, and metacognitive feedback produced more effective learning behaviors. Collaborative groups built more correct causal maps. I could not reach the full text for numbers — [Biswas, Segedy & Bunchongchit 2016](https://link.springer.com/article/10.1007/s40593-015-0057-9)
- [K-12] A later adaptive-scaffolding version with 98 6th graders reported significant pre-post science gains, d = 1.28. This is within-group, not vs. control — via search snippet of [Munshi et al., JCAL draft](https://learninganalytics.upenn.edu/ryanbaker/Munshi_et_al_JCAL_Accepted_Draft_Nov_2022.pdf)
- [K-12] A Betty's Brain study titled "Shallow strategy development in a teachable agent environment designed to support SRL" reports overall disappointing learning gains and shallow strategies. I could not read the full text (403) — [Computers & Education 2012](https://www.sciencedirect.com/science/article/abs/pii/S0360131512002734)
- [K-12] Protégé effect, Chase, Chin, Oppezzo & Schwartz 2009 (J. Sci. Educ. Technol. 18(4):334–352):
  - Students "make greater effort to learn for their TAs than they do for themselves".
  - Study 1 was 8th-grade biology; Study 2 was a 5th-grade verbal-protocol study of causes.
  - [Stanford PURL](https://purl.stanford.edu/zm369yx3532); [Springer](https://link.springer.com/doi/10.1007/s10956-009-9180-4)
- [K-12] Swedish follow-up (grades 5–6): the protégé effect correlated with perceived agent intelligence (r = .64), but not with knowledge-test score. Effort did not equal learning in that sample — [LUCS ETG poster 2017](https://www.lucs.lu.se/fileadmin/user_upload/project/lucs/ETG-pub/etg2017-conference-SweCog-poster.pdf)
- [Post-sec] Learning by teaching without an agent (Fiorella & Mayer):
  - Preparing to teach and then explaining on video beat studying-for-a-test, both immediately and at one week.
  - A secondary chart gives d of about 0.82 and 0.79, against 0.59 and 0.24 for preparing only. **I could not verify these against the original.**
  - Early studies did not control time on task.
  - [UNH summary of Fiorella](https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-learning-by-teaching-fiorella.pdf); [Koji chart (secondary)](https://www.koji.so/visuals/learning-by-teaching-effect-sizes-fiorella-mayer-2013); [Educ Psychol Rev 2021 review noting nulls and detrimental effects](https://link.springer.com/article/10.1007/s10648-021-09643-4)

### Inferences
- The transferable primitive is **"the learner's map is the agent's knowledge; the agent reasons only from it"**. For this tutor:
  1. The learner edits a concept map (canvas or Obsidian links), e.g. `misaligned load → split across cache lines → extra memory access`.
  2. The LLM is constrained to answer queries *only* from the map's edges and to show the chain it used. This is like TeachYou's Respond-from-knowledge-state step, below.
  3. A fixed quiz of probe questions per topic (e.g. "why can `memcpy` sidestep strict-aliasing UB?") is run against the map. Wrong answers point to missing or wrong edges.
- Build in an anti-guess-and-check rule. If the learner edits and re-quizzes repeatedly with no reading or querying in between, the mentor persona says "query the chain and inspect the explanation".
- The adult evidence for learning by teaching is the Fiorella & Mayer line; the Betty's Brain effects are K-12.
- The protégé effect's motivational mechanism may matter less for a self-motivated adult. The structural benefits should still carry: externalizing the model, and seeing reasoning fail along a chain.

### Gaps
- No reliable pooled effect size for Betty's Brain vs. control across studies. The 2008 and 2016 paper numbers were not retrievable (paywall/403).
- I found no adult or programmer study of a map-based teachable agent.

---

## 3. Concept maps: CmapTools, expert skeleton maps, map-learning meta-analyses

### Takeaway
Constructing concept maps beats lecture and discussion substantially, with g of about 0.74. It beats writing text or outlines only slightly (g of about 0.19), and the authors doubt that small advantage is meaningful. Much of the benefit is engagement, not the map format itself.

For postsecondary learners, constructing maps gave g of about 0.77 (k = 7) and studying maps g of about 0.36 (k = 38). Studying maps helps low-ability learners and does nothing for high-ability learners (–0.13 to –0.33, not significant). That matters for a strong adult programmer. Expert skeleton maps (a partial expert map the learner extends) are the CmapTools scaffold.

### Cited Findings
- Nesbit & Adesope 2006 (Rev. Educ. Res. 76:413–448): 55 studies, 67 effect sizes, N = 5,818, Grade 4 to postsecondary. Overall weighted mean ES = .604. Maps constructed = .819 (k = 27); maps studied = .373 (k = 40) — [Nesbit & Adesope 2006, full text](https://zenodo.org/record/894664/files/article.pdf); [SFU page](https://www.sfu.ca/~jcnesbit/articles/nesbitadesope2006.htm)
- Constructing maps by educational level (US/Canada studies): Grades 4–8 = .905; Grades 9–12 = .165; **postsecondary = .773 (k = 7, N = 401)**. Studying maps, postsecondary = .363 (k = 38) — [same, Tables 3–4](https://zenodo.org/record/894664/files/article.pdf)
- Construction by comparison treatment:
  - vs. lecture or discussion = .742;
  - **vs. constructing text or outline = .194**.
  - The authors write: "Much of this benefit may be due to greater learner engagement… rather than the properties of the concept map as an information medium". They also say the small advantage over summaries "raises doubts about its authenticity and pedagogical significance".
  - [same, Table 6 and Conclusion](https://zenodo.org/record/894664/files/article.pdf)
- Individual map construction (k = 5) gave .119, not significant. "Mixed group and individual" (construct, then discuss) gave .955 — [same, Table 5](https://zenodo.org/record/894664/files/article.pdf)
- Studying maps by learner ability:
  - low ability .404*, high ability –.133 (n.s.);
  - low verbal ability .436*, high verbal ability –.327 (n.s.).
  - [same, Table 7](https://zenodo.org/record/894664/files/article.pdf)
- Studying maps by map type: animated .739; static .393; **hyperlinked .017 (n.s.)**. Maps help central ideas (.596) more than detail ideas (.204) — [same, Tables 4 and 8](https://zenodo.org/record/894664/files/article.pdf)
- Constructing maps was more effective in studies of 5 weeks or less (.701) than in longer ones (.363). Concept maps showed heterogeneity in most subsets — [same, Table 3](https://zenodo.org/record/894664/files/article.pdf)
- Schroeder, Nesbit, Anguiano & Adesope 2018 update: 142 effect sizes, g = .58 overall — [Educ Psychol Rev](https://link.springer.com/doi/10.1007/s10648-017-9403-9) (via search abstract; full moderators not retrieved)
- Novak & Cañas, "The Theory Underlying Concept Maps…" (IHMC tech report 2006/2008):
  - Maps are rooted in Ausubel's assimilation theory and were developed in 1972 at Cornell.
  - The report covers focus questions, "parking lots", and **expert skeleton maps**, which are partial expert maps given to learners as scaffolds to extend.
  - [Northwestern-hosted PDF](https://users.cs.northwestern.edu/~paritosh/papers/sketch-to-models/Novak-Canas-TheoryUnderlyingConceptMapsHQ.pdf); [BetterEvaluation summary](https://www.betterevaluation.org/node/532)
- CmapTools was built at IHMC by Cañas's team — [Wikipedia: CmapTools](https://Www.Wikipedia.org/wiki/CmapTools)

### Inferences
- For an adult programmer, *building* the map is the active ingredient, and *studying* a map the AI generated is likely near-useless. That follows from the high-ability null and the hyperlinked-map null, which is relevant because Obsidian's graph view is essentially a hyperlinked map.
- Mapping vs. writing a summary is a near-tie. The win over linear chat comes from forcing construction and relation-labelling, not from the picture.
- Design implications:
  - Use labelled edges ("causes", "is a special case of", "violates") rather than bare `[[wikilinks]]`.
  - Give a focus question per map.
  - Let the LLM provide an **expert skeleton**: 5–8 seed nodes for "vectorization", which the learner extends.
  - Keep a "parking lot" for nodes not yet placed, i.e. the question backlog.
- The ".955 for construct-then-discuss" result suggests a construct, LLM-critique, revise loop.

### Gaps
- No subgroup in Nesbit & Adesope is specific to adult self-directed learners or programming. The postsecondary k = 7 for construction is small.

---

## 4. Cognitive Tutor / ITS effect sizes (comparison baseline for "structured" tutoring)

### Takeaway
Model-tracing tutors (Anderson and Koedinger's Cognitive Tutor) follow a hidden skill graph rather than a learner-visible map. In meta-analyses they produce median ES of about 0.66 against conventional instruction. Effects shrink to about 0.4 against instructed controls and to about 0.13 to 0.2 on standardized tests at scale.

### Cited Findings
- Kulik & Fletcher 2016, 50 controlled evaluations: median ES = 0.66 (50th to 75th percentile) — [Rev. Educ. Res.](https://journals.sagepub.com/doi/abs/10.3102/0034654315581420); [IDA report](https://www.ida.org/research-and-publications/publications/all/e/ef/effectiveness-of-intelligent-tutoring-systems-a-meta-analytic-review)
- Ma et al. 2014: g = .41 when the comparison group received instruction — [Ma et al. 2014 PDF](https://www.cs.uky.edu/~sgware/reading/papers/ma2014intelligent.pdf)
- [K-12] Pane et al. 2014 RAND cluster RCT of Cognitive Tutor Algebra I: no effect in year 1; about 0.20 SD in year 2 for high schools (roughly 8 percentile points); not significant in middle schools — [RAND brief](https://www.rand.org/pubs/research_briefs/RB9746.html); [RAND EP50410](https://www.rand.org/pubs/external_publications/EP50410.html)
- A secondary source reports about 0.13 for ITS on standardized tests. Unverified against the original — [via search on Kulik & Fletcher](https://apps.dtic.mil/sti/pdfs/AD1030353.pdf)

### Inferences
- The ITS skill-graph (knowledge components plus mastery tracking) is the "graph under the hood" complement to a learner-built map. The SQLite store could track per-node mastery (the Anki side) while the learner sees and edits the map.

### Gaps
- No ITS studies found on adult systems-programming topics.

---

## 5. LLM-era teachable agents and LLM concept-map assessment (2023–2026)

### Takeaway
LLM tutees work, but out of the box they are too competent: they self-correct and lecture, which reduces the learner to retelling. Constraining the LLM to an explicit knowledge state, and having it periodically switch to asking "why/how", raised knowledge-building dialogue (d = 0.71) in an adult study (n = 40). Recent LLM teachable agents dropped the concept map for free dialogue. I found no rigorous accuracy study of LLMs grading learner concept maps.

### Cited Findings
- TeachYou / AlgoBo (Jin et al., CHI 2024; arXiv 2309.14534) [Post-sec/Lab]:
  - **Setup:** the learner teaches binary search to a GPT-4 tutee.
  - **Reflect-Respond pipeline:** a JSON knowledge state (facts plus code) is updated from the last 3 messages. Replies are composed *only* from the retrieved knowledge, which lets the tutee hold prescribed misconceptions.
  - **Mode-shifting:** every 3rd message the tutee becomes the questioner ("why/how") and keeps following up until the answer is satisfactory.
  - **Teaching Helper:** a classifier flags antipatterns (commanding, spoon-feeding, under-teaching) at 71.3% accuracy.
  - [arXiv 2309.14534](https://arxiv.org/html/2309.14534v3)
- TeachYou study: n = 40 (mean age 24), randomized. Knowledge-building density in problem solving was 8.4% vs. 3.5%, p = .03, **d = 0.71**. There was no significant gain in self-rated metacognition — [same](https://arxiv.org/html/2309.14534v3)
- Failure modes of LLM tutees:
  - The baseline GPT-4 tutee self-corrected too fast and made about 2x as many knowledge statements as learners ("talking to a TA, not a novice").
  - Formative dialogues were mostly knowledge-telling: 15 of 546 messages were knowledge-building.
  - The tutee rarely probed vague explanations.
  - Irrelevant chat sometimes altered retrieved knowledge.
  - [same](https://arxiv.org/html/2309.14534v3)
- Historical framing: early teachable agents were non-conversational. They exposed knowledge as concept maps that learners edited directly; LLM agents moved to free dialogue — [arXiv 2309.14534](https://arxiv.org/html/2309.14534v3); [arXiv 2504.00636](https://arxiv.org/html/2504.00636v1)
- [Post-sec] LLM teachable agent for music analysis: 28 university students, two groups. The TA group had significantly higher post-test scores and lower cognitive load than self-directed study. No effect sizes in the abstract — [arXiv 2504.00636](https://arxiv.org/abs/2504.00636)
- Chrysalis (2025) is a system for comparing learning by teaching against passive LLM tutoring across topics. It notes Betty's Brain and Hayashi et al. 2025 still require learners to draw concept maps to teach — [arXiv 2510.05271](https://arxiv.org/html/2510.05271v1)
- Hayashi, Shimojo & Kawamura, AIED 2025: an erroneous concept-map teachable agent built on ACT-R. Exocentric feedback was effective. An earlier ICCE system used ACT-R for the agent's concept-map knowledge and GPT-3.5 for feedback language — [Chrysalis citing it](https://arxiv.org/pdf/2510.05271); [ICCE paper](https://library.apsce.net/index.php/ICCE/article/download/4821/4755/5971); [Hayashi research report](https://rara.ritsumei.ac.jp/en/updates/11203-2)
- A 2026 preprint uses machine unlearning to make an LLM a genuine novice that relearns through teaching dialogue — [arXiv 2603.26142](https://arxiv.org/html/2603.26142v1)
- Matsuda's 2026 chapter reviews learning by teaching, teachable agents and the self–other effect — [Matsuda 2026 book chapter](https://public.intellimedia.ncsu.edu/pubmgr/pubdb/pdfs/_collaborator/engageAI/matsuda-bookchapter-2026.pdf)
- LLM concept-map assessment:
  - A RAG study (BM25/FAISS × small LLM/GPT) reports FAISS+GPT improved the accuracy and consistency of scoring map propositions. Numbers were not retrieved — [ResearchGate](https://www.researchgate.net/publication/401196236_Comparative_Evaluation_of_BM25-FAISS_and_Small-LLM-GPT_in_Retrieval-Augmented_Generation_Concept_Map_Assessment)
  - A 2025 systematic review covers LLM concept-map *generation*: 83.6% precision and 74.5% recall for concept extraction — [arXiv 2509.14554](https://arxiv.org/pdf/2509.14554)

### Inferences
- The strongest design for this learner combines Betty's Brain's "agent knows only your map" with TeachYou's Reflect-Respond and mode-shifting:
  - The SQLite map (nodes plus typed edges) is the tutee's knowledge state.
  - The Claude CLI prompt includes only the map subgraph relevant to the query.
  - The prompt forbids outside knowledge when in "student" role.
  - The tutee answers by chain and flags where the chain breaks ("I don't know how alignment relates to SIMD loads — you never told me").
  - A separate "critic/mentor" call, which is allowed full knowledge, grades probe answers and points at wrong edges without giving fixes. This mirrors Mr. Davis.
- Use inline runnable code cells as the "quiz" for programming topics. The tutee predicts output or performance from the map (e.g. "unaligned AVX load will fault?"), then the code runs and confirms or refutes it. This is the programming analogue of Betty's quiz.
- Guard against the LLM's tendency to be over-competent by enforcing the knowledge-state restriction in code, not only in the prompt.

### Gaps
- No published study combines an LLM teachable agent with a learner-edited concept map in adults, beyond Hayashi's ACT-R hybrid.
- No reliable accuracy or agreement figures for LLM scoring of learner concept maps.

---

## 6. CSCL and wikis

### Takeaway
Scripted CSCL gives small domain-learning gains (d of about 0.20 to 0.24) and large collaboration-skill gains. Its value is mostly social, so it transfers poorly to one learner. I found no wiki-specific meta-analysis.

### Cited Findings
- Vogel et al. 2016, CSCL scripts: domain knowledge d = 0.20; collaboration skills d = 0.95 — [Educ Psychol Rev](https://link.springer.com/article/10.1007/s10648-016-9361-7)
- Radkowitsch, Vogel & Fischer 2020 (53 studies): motivation g = 0.13 (n.s.); domain learning g = 0.24; collaboration skills g = 0.72 — [IJCSCL](https://link.springer.com/article/10.1007/s11412-020-09316-4)
- Mobile CSCL meta-analysis (48 studies): ES = 0.516 — [PMC5613807](https://pmc.ncbi.nlm.nih.gov/articles/PMC5613807)
- CSCL 2000–2016 synthesis (425 studies): knowledge gain ES = 0.42; skills 0.64 — [NTNU record](https://scholar.lib.ntnu.edu.tw/en/publications/the-role-of-collaboration-computer-use-learning-environments-and--2/)

### Inferences
- The obsidian vault is effectively a personal wiki. The evidence suggests the *scripting* (prompts that structure contributions) matters more than the wiki medium. That supports typed-note scaffolds over free-form pages.

### Gaps
- No meta-analysis of wiki-based learning found. Individual wiki studies were not retrieved.

---

## 7. Synthesis: interaction primitives for one adult learner and an LLM tutor

### Takeaway
The evidence supports replacing "one linear chat" with:
- (a) a typed note graph, as in KF;
- (b) learner-constructed, edge-labelled concept maps seeded with expert skeletons, as in CmapTools;
- (c) a map-bounded LLM tutee that answers by chain and fails visibly, as in Betty's Brain and TeachYou;
- (d) LLM-drafted, learner-edited rise-above notes.

Effect sizes come mostly from K-12 and engagement-driven comparisons. For adults, the defensible claims are: construction beats passive study, teaching or explaining beats re-studying, and map quality improves with metacognitive feedback.

### Cited Findings
- Constructing beats studying, and passive maps do little for high-ability learners — [Nesbit & Adesope 2006](https://zenodo.org/record/894664/files/article.pdf)
- Metacognitive feedback improved map quality: d = 0.81 to 1.05 — [Biswas et al. 2010](https://rptel.apsce.net/index.php/RPTEL/article/download/2010-05007/268)
- Learners rarely rise-above unprompted — [EJ1191486](https://files.eric.ed.gov/fulltext/EJ1191486.pdf)
- A constrained LLM tutee plus "why/how" mode-shifting raised knowledge-building dialogue, d = 0.71 — [TeachYou](https://arxiv.org/html/2309.14534v3)

### Inferences (concrete adaptations for this tutor)
1. **Note graph instead of thread.**
   - Every question or answer becomes a note with a type: `question`, `my_theory`, `need_to_understand`, `evidence` (a run code cell), `better_theory`, `rise_above`.
   - Typed edges: `builds_on`, `contradicts`, `example_of`, `prereq_of`.
   - Chat becomes a "focus lens" on one node plus its neighbours, with context = that subgraph.
2. **Views:** named canvases on the whiteboard, e.g. "Memory layout", "Vectorization". A note can appear in several views, as in KF.
3. **Map-bounded teach mode:**
   - The learner draws or edits labelled edges.
   - The LLM "student" answers probe questions using only those edges, showing its chain.
   - Code cells are the quiz.
   - A mentor call flags wrong or missing edges.
   - Detect guess-and-check loops.
4. **Expert skeletons:** for each new topic, the LLM seeds 5–8 nodes and a focus question, plus a parking lot of unplaced concepts. This reuses the question backlog.
5. **Rise-above ritual:**
   - Trigger when a cluster reaches N notes or at session end.
   - The LLM drafts a synthesis note citing the child notes; the learner must edit or accept it.
   - Write it to Obsidian with `[[links]]` to children, and make it the new parent node.
   - Anki cards are generated from rise-above claims, not raw turns.
6. **Avoid relying on auto-generated graph views.** The hyperlinked-map null result (ES .017) and the high-ability null suggest that just *looking* at an AI-made or Obsidian graph won't teach. Construction and querying must be the learner's.

### Gaps
- None of the cited systems has been evaluated with adult self-learners on systems-programming content. All adaptations above are extrapolations.
- Effect sizes from K-12 classrooms (Betty's Brain, KF) should not be assumed to transfer in magnitude.
