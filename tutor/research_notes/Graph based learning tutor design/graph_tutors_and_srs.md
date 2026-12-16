# Graph-based tutors, knowledge-space systems, and spaced repetition: how they model knowledge structure

Scope: how ALEKS/KST, Math Academy, Khan Academy/Khanmigo, spaced-repetition systems (Anki/FSRS, RemNote, Duolingo HLR), Squirrel AI and LLM concept-graph research structure learning, plus the evidence that this helps. Researched Dec 2026 using about 16 search and fetch calls. Evidence labels: **[EVAL]** means independent or peer-reviewed evaluation, **[VENDOR]** means a vendor or author's own description or self-reported data, and **[DOC]** means design documentation.

## 1. ALEKS / Knowledge Space Theory (Doignon & Falmagne)

### Takeaway
KST models a learner as a *set* of mastered items in a constrained family of feasible sets (the "knowledge structure"). The **outer fringe**, the items you could add and still be in a feasible state, is the "ready to learn" frontier, and it drives both assessment and what ALEKS offers next. ALEKS's outer-fringe idea has evidence behind it: students really are much more likely to succeed on items just inside the fringe than just outside it. Meta-analyses put ALEKS as a whole roughly level with traditional instruction, and better when it supplements it.

### Cited Findings
- **[DOC]** A knowledge state is a set of items a student could complete correctly. A knowledge structure (Q, K) is the family of feasible states, always including ∅ and Q. Prerequisite relations make |K| far smaller than 2^|Q|: the ALEKS College Placement course has 314 items and about 10^23 states, versus 2^314 ≈ 10^94 possible subsets — [Cosyn, Uzun, Doble et al., "A practical perspective on knowledge space theory: ALEKS and its data" (ALEKS Corp. preprint, 2021)](https://www.mheducation.com/content/dam/mhe/research/prek-12/essa-tier-4/aleks-practical-perspective-knowledge-space-theory.pdf)
- **[DOC]** The **outer fringe** of state K is {q ∉ K : K ∪ {q} ∈ K}, the items the student is "ready to learn". The **inner fringe** is {q ∈ K : K \ {q} ∈ K}, the "high points" of competence. In a *learning space* (as in ALEKS), the state is fully determined by its inner and outer fringes — [same preprint](https://www.mheducation.com/content/dam/mhe/research/prek-12/essa-tier-4/aleks-practical-perspective-knowledge-space-theory.pdf)
- **[DOC]** The ALEKS loop works like this. An initial adaptive assessment estimates the state. The student **chooses** any item from their outer fringe, shown as a graphical list, and practices instances. On success the item is "temporarily" added, and the fringe is recomputed. Periodic **progress assessments** confirm learning and can remove items, which the authors frame as retrieval practice — [same preprint](https://www.mheducation.com/content/dam/mhe/research/prek-12/essa-tier-4/aleks-practical-perspective-knowledge-space-theory.pdf)
- **[DOC]** Assessment is probabilistic over states. It would need up to 77 questions to converge to a single state in the worst case, so it is capped at 30 (29 plus a random "extra problem" used for validation). Items are classified as known above about 80% likelihood and unknown below about 20%. Across 2,688,472 College Placement assessments, the accuracy metrics plateau after about 10 questions — [same preprint](https://www.mheducation.com/content/dam/mhe/research/prek-12/essa-tier-4/aleks-practical-perspective-knowledge-space-theory.pdf)
- **[VENDOR data]** Validation with the extra problem works by layer. The correct rate on items in outer layer 1 (the outer fringe) is about 0.27, jumping to about 0.7 for inner layer 1, and it is near zero for items 8 or more layers outside the state. This means the graph-distance from the current state predicts success — [same preprint](https://www.mheducation.com/content/dam/mhe/research/prek-12/essa-tier-4/aleks-practical-perspective-knowledge-space-theory.pdf)
- **[VENDOR data, secondary]** Cosyn et al. (2013) reported a median probability of about 0.93 of successfully learning an outer-fringe item in elementary math, over about 1.9M learning occasions. I saw this only via search snippet and did not read the original — [search pointer: arXiv "Knowledge Spaces and Learning Spaces"](https://arxiv.org/pdf/1511.06757)
- **[EVAL]** Fang et al. (2019, *Educational Psychology*) ran a meta-analysis of 15 studies (24 samples, 2005–2015). ALEKS was as effective as, but not better than, traditional classroom teaching, and effects were larger for shorter use durations — [Univ. of Memphis record](https://digitalcommons.memphis.edu/facpubs/7254); [MHE summary](https://www.mheducation.com/prek-12/resources/research/library/math/a-meta-analysis-of-the-effectiveness-of-aleks-on-learning.html)
- **[EVAL]** Sun et al. (2021, *Investigations in Mathematics Learning* 13(3), 182–196, DOI 10.1080/19477503.2021.1926194) covered 33 studies, 56 effect sizes and 9,238 students. Overall Hedges' g was 0.05, which was not significant. When ALEKS *supplemented* traditional instruction, g was 0.43 — [MHE summary](https://www.mheducation.com/prek-12/resources/research/library/math/the-effects-of-aleks-on-mathematics-learning-in-k-12-and-higher-education.html); [record](https://docs.opendeved.net/lib/VRV8U8L2)

### Inferences
- The most portable idea is "frontier = nodes whose prerequisites are all in the learner's state". You can compute it on a small, on-the-fly prerequisite graph without the full KST combinatorics.
- ALEKS lets the learner *choose* among frontier items rather than forcing one path. This maps directly to a "pick any open thread" UI for a learner who wants a graph rather than a single linear chat thread.
- The layer data suggests a cheap heuristic: don't open a topic more than one prerequisite hop beyond what the learner has shown.
- Product-level evidence is modest. The value seems to come as a *supplement* to other instruction, which fits an LLM tutor plus outside reading.

### Gaps
- I did not read the full Sun 2021 text, so the moderators and the CI for g = 0.43 (a snippet suggests [0.02, 0.83]) are unverified.
- I did not verify the Cosyn 2013 figure of 0.93 against the primary source.
- I found no study isolating the outer fringe *as a design feature* against a non-fringe sequencing baseline.

## 2. Math Academy: knowledge graph, encompassings, FIRe, task selection

### Takeaway
Math Academy keeps two graphs over topics: a **prerequisite** graph, which decides what you're ready for, and a weighted **encompassing** graph, which records how much practicing an advanced topic implicitly practices a simpler one. Spaced-repetition credit flows *down* encompassing edges and failure penalties flow *up* ("Fractional Implicit Repetition", FIRe). The scheduler then picks tasks that "knock out" as many due reviews as possible. All of this is author-documented. The author says it is proprietary and has no formal academic evaluation.

### Cited Findings
- **[DOC]** There are two graphs. The **prerequisite graph** shows what a student is ready to learn. The **encompassing graph** shows when practicing topic A also exercises topic B. It must be authored with domain expertise because "a prerequisite is not always encompassed": some prerequisites need only conceptual familiarity and get weight 0 — [Skycak, "Individualized Spaced Repetition in Hierarchical Knowledge Structures"](https://www.justinmath.com/individualized-spaced-repetition-in-hierarchical-knowledge-structures/)
- **[DOC]** Encompassing weights are in [0,1], the fraction of the simpler topic practiced. Weights are set only for nontrivial, nearby pairs that flow can't infer, which keeps the number of explicit weights roughly linear in the number of topics — [same](https://www.justinmath.com/individualized-spaced-repetition-in-hierarchical-knowledge-structures/)
- **[DOC]** In **FIRe**, credit from a passed review flows downward, scaled by the weights, through second- and third-order topics. Full encompassings form a "trunk" where credit travels unhindered, while partial ones make credit fade. Penalties from a failed review flow *upward* to topics that encompass the failed one. Credit is discounted if the implicit rep comes too early — [same](https://www.justinmath.com/individualized-spaced-repetition-in-hierarchical-knowledge-structures/)
- **[DOC]** The memory model is `repNum ← max(0, repNum + speed·decay^failed·rawDelta)` and `memory ← max(0, memory + rawDelta)·0.5^(days/interval)`. Here `speed` is the student-topic learning speed (ability over difficulty). Topics with speed below 1 ignore implicit credit and need explicit reviews — [same](https://www.justinmath.com/individualized-spaced-repetition-in-hierarchical-knowledge-structures/)
- **[DOC]** Task selection works as follows:
  - Due reviews are compressed into fewer tasks whose implicit reps knock out other due reviews ("repetition compression").
  - When nothing is due, the scheduler preempts upcoming reviews and climbs the graph evenly to keep options open.
  - A new topic is unlocked only after its prerequisites are mastered, and it starts with a lesson.
  - An at-risk prerequisite is reviewed immediately, either explicitly or via a more advanced task.
  - Two failed lessons trigger remediation on the specific prerequisites where the learner got stuck.

  Source: [same](https://www.justinmath.com/individualized-spaced-repetition-in-hierarchical-knowledge-structures/)
- **[DOC]** Scale: AP Calculus BC has more than 300 topics and takes about 6,000 minutes, roughly 20 minutes per topic. Lessons have about 10 questions and reviews 3–5. By the author's estimate, without compression, learning 3 new topics a day would produce about 60 review questions a day within months, swamping sessions — [same](https://www.justinmath.com/individualized-spaced-repetition-in-hierarchical-knowledge-structures/)
- **[VENDOR caveat]** The author states the implementation is proprietary and the results are not backed by formal academic studies — [same](https://www.justinmath.com/individualized-spaced-repetition-in-hierarchical-knowledge-structures/)

### Inferences
- The distinction between "prerequisite" and "encompasses (weight w)" edges is directly reusable for systems topics. For example, *vectorization* encompasses *data alignment* (weight about 0.5), and *cache lines* is a prerequisite of *false sharing*.
- In a single-learner LLM tutor, an LLM could propose edge weights when a new node is created. A question answered well on vectorization would then refresh alignment's review clock, and a failure on alignment would flag vectorization as suspect.
- "Knock out due reviews with one integrative question" is a strong design for a chat tutor. Rather than drilling each stale node, the tutor can ask one question that touches several due nodes.

### Gaps
- I found no independent outcome evaluation of Math Academy.
- I did not find how Math Academy calibrates the encompassing weights empirically, if it does at all.

## 3. Khan Academy mastery system and Khanmigo

### Takeaway
Khan Academy tracks per-skill mastery levels that roll up into course mastery. Its old prerequisite "knowledge map" is not the current interface, and I didn't verify when or why it was retired. The best independent Khanmigo evidence, a 2-year cluster RCT, shows small gains (about 0.06–0.08 SD), no larger than plain Khan practice, with engagement as the binding constraint. Khan's own tests say the tutor improves when it gets structured learner-model signals: skill gaps and recent performance.

### Cited Findings
- **[DOC]** The skill levels are Not started, Attempted, Familiar, Proficient and Mastered. Course mastery % counts only Proficient and Mastered skills. Proficient requires all questions correct in an exercise, quiz or test starting from Familiar. Mastered requires all correct on a Unit Test or Course Challenge — [Khan support: how mastery % is calculated](https://support.khanacademy.org/hc/en-us/articles/48411237993357-How-is-my-mastery-percentage-calculated); [mastery levels](https://support.khanacademy.org/hc/tr/articles/5548760867853)
- **[DOC]** An older 2018 scheme used Levels 1–6 and a "Struggling" state, now outdated — [2018 Unit Mastery beta post](https://support.khanacademy.org/hc/es/community/posts/115001845151/comments/115001099151)
- **[VENDOR]** Khan uses "skills to proficient" as its outcome metric — [Khan blog](https://blog.khanacademy.org/?p=13201)
- **[EVAL]** Oreopoulos & Low, NBER WP 35620, "One Click Away", was a 2-year cluster RCT in 18 Tennessee middle schools with Khanmigo used in remedial math. The effect was about 0.06–0.08 SD per year, similar to Khan practice without AI. 96% tried it, but the median student messaged it on only about a third of practice days. The authors call engagement the binding constraint, and the trial used the 2023 Khanmigo — [NBER](https://www.nber.org/papers/w35620); [Hechinger](https://hechingerreport.org/proof-points-khanmigo-math-ai-tutor/); [KQED MindShift](https://www.kqed.org/mindshift/66662/students-didnt-get-answers-from-khanmigo-they-didnt-want-its-questions-either)
- **[VENDOR]** In Khan's Oct 2025–Apr 2026 internal tests, giving Khanmigo structured signals from the learner record (recent performance patterns, skill gaps) produced better tutoring, with +2.7% to +3.4% next-item correctness. Khan says only about 15% of students with access engage with Khanmigo — [Khan blog: "How Khan Academy is building a better AI tutor"](https://blog.khanacademy.org/?p=21314)

### Inferences
- The Khanmigo result is directly relevant. An LLM tutor gets better when fed an explicit learner model, such as a skill map or graph state, rather than relying on chat history alone. This supports persisting the graph outside the thread and injecting the relevant subgraph into each prompt.
- The low engagement in a K-12 setting matters less for a self-motivated adult. Still, a Socratic tutor that withholds answers caused friction there (KQED headline), so it's worth noting.

### Gaps
- I did not find documentation of the original Khan "knowledge map" (the prerequisite-graph UI) or the reasons for its retirement.
- The Khan internal results are not yet peer-reviewed.

## 4. Spaced repetition: FSRS/Anki, SuperMemo, RemNote, Duolingo HLR — and item relationships

### Takeaway
Mainstream SRS schedulers (FSRS, SM-2, HLR) model each card **independently**. Relationships show up only as scheduling hygiene: bury or disperse siblings, load balancing, and RemNote showing hierarchy ancestors as context. None propagates memory credit along concept edges the way Math Academy's FIRe does.

### Cited Findings
- **[DOC]** FSRS uses the DSR model: Difficulty D (1–10), Stability S, and Retrievability R (probability of recall). **FSRS-7**, the latest on the wiki, splits stability into S_long and S_short. R is a weighted mix of two power-law forgetting curves, with a difficulty factor on the long-term curve. After a success, S is multiplied by S_Inc ≥ 1, which is smaller for high D and high S and larger when R was low at review. After a lapse, new S is capped at the pre-lapse value. The model has 34 parameters, 11 of them for the forgetting curve. Intervals now come from an iterative solver targeting the desired retention. The wiki page does not mention sibling or related cards, and each card's state is independent — [awesome-fsrs wiki: The Algorithm](https://github.com/open-spaced-repetition/awesome-fsrs/wiki/The-Algorithm)
- **[DOC]** Anki added a native **load balancer**, merged in PR #3230 in Aug 2024 and shipped around 24.11. It balances *card count*, not time. It reportedly tries to avoid placing siblings on the same day. **Easy Days** is built on it — [ankitects/anki PR #3230](https://github.com/ankitects/anki/pull/3230); [Anki forum: native load balance](https://forums.ankiweb.net/t/native-implementation-of-load-balance/46007?page=3); [FSRS helper README](https://github.com/open-spaced-repetition/fsrs4anki-helper)
- **[DOC]** "Bury siblings" (cards from the same note) only defers them to the next day. The community add-on "Disperse Siblings" spreads them further, and there is a debate about bringing this into core Anki — [Anki forum: Native Disperse Siblings](https://forums.ankiweb.net/t/native-disperse-siblings/44683); [On review sibling burying](https://forums.ankiweb.net/t/on-review-sibling-burying/55782)
- **[DOC]** In RemNote's **Concept/Descriptor framework**, Concepts (bold) are things and generate bidirectional cards. Descriptors (italic) are attributes of their parent concept and generate forward-only cards. During review, RemNote shows **all ancestor bullets** as context by default, hiding an ancestor whose text appears in the answer — [RemNote: creating Concept/Descriptor flashcards](https://help.remnote.com/en/articles/6751778-creating-concept-descriptor-flashcards); [structuring knowledge with CDF](https://help.remnote.com/en/articles/6026154-structuring-knowledge-with-the-concept-descriptor-framework); [hiding ancestors](https://help.remnote.com/en/articles/9631727-hiding-ancestors-on-flashcards)
- **[DOC]** RemNote's SM-2 implementation adds random interval noise so cards introduced the same day don't get "stuck together". This is the only related-card handling on that page — [RemNote help (SM-2 scheduler article)](https://help.remnote.com/en/articles/6026144-concept-descriptor-framework)
- **[EVAL, peer-reviewed by vendor authors]** Duolingo's Half-Life Regression (Settles & Meeder, ACL 2016) estimates per-word half-life as h = 2^(Θ·x) from learner-history features and the word itself. Duolingo reports roughly half the error of Leitner. A 2026 mixed-effects HLR extension exists — [ACL P16-1174](https://preview.aclanthology.org/fix_video/P16-1174.pdf); [Duolingo blog](https://blog.duolingo.com/how-we-learn-how-you-learn); [Ilídio et al. 2026, PMLR](https://proceedings.mlr.press/v339/ilidio26a.html)
- **[VENDOR/secondary]** Duolingo's "Birdbrain" is its broader personalization model. Its relationship to HLR is not documented in the sources I found — [IEEE Spectrum](https://spectrum.ieee.org/duolingo)

### Inferences
- FSRS is a good *per-node* memory model to reuse (open source, well documented). You could run one FSRS state per graph node, or per "question card" attached to a node, and add a FIRe-like layer on top for graph propagation.
- RemNote's "show ancestors as context" is a cheap way to re-surface the broader context of an old question when it comes up for review.
- Sibling dispersal and load balancing matter when one conversation spawns many cards on one concept.

### Gaps
- I did not research SuperMemo's knowledge-tree and incremental-reading handling of related items. The SuperMemo docs were not fetched.
- The FSRS benchmark numbers against SM-2 and HLR were not gathered.

## 5. Other graph/concept-map tutors and LLM-era concept-graph construction

### Takeaway
Squirrel AI uses a very fine-grained authored knowledge graph (more than 10k "knowledge points" for middle-school math), but there is no independent outcome evidence. Research on LLM-built concept graphs is active (zero-shot concept-graph recovery, LLM-built graphs for cognitive diagnosis, prerequisite-aware graphs from question banks). I found no mature product or paper that builds a learner's concept graph *from tutoring dialogue* and evaluates its effect on learning.

### Cited Findings
- **[VENDOR/secondary]** Squirrel AI splits middle-school math into more than 10,000 knowledge points linked into a knowledge graph, each with videos, examples and problems. A third-party page claims about 30,000, which is unverified — [Wikipedia: Squirrel AI](https://en.wikipedia.org/wiki/Squirrel_AI); [third-party analysis](https://deepaksood619.github.io/education/competitors/squirrel-ai-analysis)
- **[VENDOR]** Squirrel AI's 2019 paper describes a diagnostic pretest per lesson, with knowledge points counted as mastered above 0.85 and skipped. The authors are company employees — [arXiv 1901.10268](https://arxiv.org/pdf/1901.10268)
- **[EVAL gap]** I found no independent peer-reviewed RCT of Squirrel AI, and a 2020 position paper calls for more research — [SCITEPRESS 2020](https://www.scitepress.org/Papers/2020/95907/95907.pdf)
- **[VENDOR]** Squirrel AI claims 10B learning-behavior data points from 24M students — [PR Newswire, KDD 2024](https://prnewswire.com/news-releases/ai-pioneers-gather-at-kdd-2024-china-emerges-as-a-key-player-in-large-scale-educational-model-research-302272762.html)
- **[Research]** Yang et al. tested whether LLMs can zero-shot build domain concept graphs (NLP education). They introduced the TutorQA benchmark and a CGLLM pipeline that answers questions over the graph — [arXiv 2402.14293](https://arxiv.org/pdf/2402.14293)
- **[Research]** Graphusion fuses LLM-extracted triples into a global knowledge graph for education — [arXiv 2407.10794](https://arxiv.org/html/2407.10794v1)
- **[Research]** LLM-built heterogeneous concept graphs combined with GNNs improve cognitive diagnosis, according to the press release — [EurekAlert](https://www.eurekalert.org/news-releases/1141087)
- **[Research]** Further work includes automated Domain Question Mapping from course materials ([arXiv 2601.07062](https://arxiv.org/html/2601.07062v1)) and Auto-HKG, which builds prerequisite-aware graphs from question banks for adaptive question generation ([arXiv 2602.00020](https://arxiv.org/pdf/2602.00020)). A diagnostic tutoring-dialogue dataset grounded in an educational KG appears in [ACL Findings 2026.639](https://aclanthology.org/2026.findings-acl.639.pdf). A systematic review of LLM concept-map generation is at [arXiv 2509.14554](https://web3.arxiv.org/abs/2509.14554?context=cs)

### Inferences
- LLMs can plausibly propose nodes and prerequisite edges well enough for a single learner. The research mostly targets building graphs from *materials*, though, not from a learner's questions, so this tutor would be in mildly novel territory.

### Gaps
- I did not research Synthesis Tutor, Brilliant or Coursera Coach in this pass (tool budget), and found no sources on their internal knowledge-structure models.
- Corbett & Anderson's Bayesian Knowledge Tracing (1994/1995) was not fetched. It is the canonical per-skill mastery model (P(L0), P(T), P(G), P(S)) used by Cognitive Tutors, and its specifics should be verified from the primary paper (User Modeling and User-Adapted Interaction 4, 253–278, DOI 10.1007/BF01099821) before citing.

## 6. What to borrow for a single-learner LLM tutor whose graph is built on the fly

### Takeaway
Combine these four:
1. A small **prerequisite graph** with an ALEKS-style frontier, letting the learner choose which open node to pursue.
2. Weighted **encompassing edges** with Math Academy-style credit and penalty propagation.
3. **Per-node FSRS** memory state.
4. A persisted learner model injected into the LLM prompt. Khan's data suggests this improves the tutoring.

Questions become nodes or cards attached to concept nodes rather than turns lost in a thread.

### Cited Findings
These are the evidence bases for the borrowings, all summarized above:
- Frontier and choice: [ALEKS preprint](https://www.mheducation.com/content/dam/mhe/research/prek-12/essa-tier-4/aleks-practical-perspective-knowledge-space-theory.pdf)
- Encompassing, FIRe and compression: [Skycak](https://www.justinmath.com/individualized-spaced-repetition-in-hierarchical-knowledge-structures/)
- Per-item memory: [FSRS wiki](https://github.com/open-spaced-repetition/awesome-fsrs/wiki/The-Algorithm)
- Learner-model signals improving LLM tutoring: [Khan blog](https://blog.khanacademy.org/?p=21314)
- Context via hierarchy: [RemNote ancestors](https://help.remnote.com/en/articles/9631727-hiding-ancestors-on-flashcards)

### Inferences (design suggestions, not evidence)
- **Node types:** concept nodes (e.g. "data alignment", "cache line", "strict aliasing", "SIMD vectorization") and question/insight nodes (the learner's actual questions, with the tutor's resolution). Each question links to one or more concepts, so a question can connect several areas or stay on its own.
- **Edge types:**
  - `prereq` (A before B), from KST and Math Academy
  - `encompasses(w)`, so practicing B exercises A by w, from Math Academy
  - `related` (similarity only, no scheduling effect); embedding similarity can propose these
  - `contrasts-with`, useful for confusions like alignment vs. padding
- **Building the graph on the fly:** after each turn, an LLM pass extracts or creates concept nodes, attaches the question, and proposes edges with weights. The learner can accept or edit them, since no domain expert has authored this graph.
- **State per concept:** skill level 0–5, which the app already has, plus FSRS (D, S, R) per concept or per review card.
- **Propagation:**
  - A correct answer on node B adds w × credit to the nodes it encompasses.
  - A failure on A marks nodes that encompass A as suspect, so they get re-check questions.
- **Next-step suggestion:**
  - The frontier is the nodes whose prereqs are at level ≥ 3.
  - Surface the due nodes too, and prefer integrative questions that cover several due nodes at once (repetition compression).
  - Let the learner pick, as in ALEKS's outer-fringe list.
- **Threading:** each chat turn is tagged to nodes. "Re-open" a node to see all past questions on it across sessions, the graph analogue of RemNote's ancestor context. Inject the relevant subgraph and its states into the system prompt on every turn.
- **Calibration caveat:** Math Academy relies on expert-authored encompassing weights. LLM-proposed weights will be noisy, so keep the propagation conservative (small w, credit discounted when the review is early).

### Gaps
- There is no direct evidence that on-the-fly, LLM-built learner graphs improve outcomes over a linear chat. This is an untested design extrapolation.
