# Learning strategies: evidence for organizing learning as a connected graph of concepts and questions

Scope: what the research says, with effect sizes, about strategies relevant to a chat-based Socratic tutor that should treat learning as a graph of linked concepts and questions instead of one linear thread. The learner is an adult programmer working on systems topics (alignment, cache lines, vectorization, strict aliasing). Effect sizes are Hedges' g or Cohen's d against the stated comparison. Rough guide: 0.2 is small, 0.5 medium, 0.8 large. Educational field studies usually show smaller effects than lab studies.

Verification legend: "(abstract/full text)" means I checked the number against the paper's own abstract or text in this session. "(secondary)" means the number came from a citing source or summary and should be checked before it is quoted as definitive.

---

## 1. Concept mapping and mind mapping (constructing vs studying; vs retrieval practice)

### Takeaway
Node-link maps have a reliable, moderate benefit (about g = 0.4 to 0.7). Building a map helps more than studying a ready-made one. Much of the benefit may come from active, generative processing rather than from the graph format itself. When active recall is compared head-to-head with map construction, recall did better in at least one high-profile study, though that study has been contested. Evidence for "mind maps" (radial, Buzan-style) is thin: mostly small single studies.

### Cited Findings
- **Nesbit & Adesope 2006 (Review of Educational Research 76(3):413-448):** 55 studies, 67 effect sizes, 5,818 participants from Grade 4 to postsecondary, in science, psychology, statistics and nursing. Concept-map use was associated with better knowledge retention across conditions, settings and methodological features. Effect sizes ranged from small to large depending on how maps were used and what they were compared against (abstract) — [Nesbit & Adesope 2006 (SFU)](https://www.sfu.ca/~jcnesbit/articles/nesbitadesope2006.htm); [Zenodo record](https://zenodo.org/record/894664)
- Nesbit & Adesope 2006, as summarized by others: constructing your own map gives the best results, and completing maps was only slightly better than other summary-making strategies such as lists or outlines (secondary) — [Harvard ABL Connect summary](https://ablconnect.harvard.edu/concept-map-research)
- **Schroeder, Nesbit, Anguiano & Adesope 2018 (Educational Psychology Review 30:431-455, doi 10.1007/s10648-017-9403-9):** 142 independent effect sizes, n = 11,814. Overall g = 0.58 (p < .001). Creating concept maps g = 0.72; studying concept maps g = 0.43. Heterogeneity was significant in most subsets (abstract) — [Springer](https://link.springer.com/doi/10.1007/s10648-017-9403-9); [SFU Summit](https://summit.sfu.ca/item/17789); [TUM Clearinghouse summary](https://www.clearinghouse.edu.tum.de/wp-content/uploads/2023/10/CHU_KR-19_ENG_Schroeder-2_2017.pdf)
- A separate 2024 meta-analysis of concept maps in science education reports g = 0.776 overall. It is a different study and is mentioned only as corroboration — [Springer 2024](https://link.springer.com/article/10.1007/s10648-024-09877-y)
- **Karpicke & Blunt 2011 (Science 331:772-775):** practicing retrieval produced more meaningful learning (verbatim and inference questions) than elaborative study by building concept maps. The advantage held even when the final test was to build a concept map (abstract) — [PubMed 21252317](https://pubmed.ncbi.nlm.nih.gov/21252317/); [Full text PDF](https://www.bates.edu/research/files/2018/07/science.1199327.full_.pdf)
  - Raw means as summarized by the What Works Clearinghouse: retrieval practice 67% correct, concept mapping 45%, repeated study 49%, study once 27% — [WWC Quick Review](https://ies.ed.gov/ncee/wwc/Docs/QuickReview/rp_062811.pdf)
  - WWC caveat: the retrieval and concept-mapping groups had more total study time than the study-once and repeated-study groups. It did not criticize the retrieval vs mapping comparison on these grounds — [WWC Study 67306](https://ies.ed.gov/ncee/wwc/Study/67306)
  - Contested: Mintzes et al. argued that the concept-mapping students were under-trained. Karpicke & Blunt replied that a brief amount of instruction is enough — [Karpicke & Blunt response](https://learninglab.psych.purdue.edu/downloads/2011/2011_Karpicke_Blunt_ScienceResponse.pdf)
  - A later replication-style study reported that the retrieval advantage over concept mapping went away once the extra memorization (re-exposure) in the retrieval condition was controlled for — [PMC article (pmid 38213612)](https://pmc.ncbi.nlm.nih.gov/articles/pmid/38213612)
- **Mind maps, Farrand, Hussain & Hennessy 2002 (Medical Education 36(5):426-431):** 50 second- and third-year medical students, randomized to mind-map vs self-selected study technique on a 600-word text. Both groups improved immediately, but the improvement held at one week only for the mind-map group. Motivation was lower in the mind-map group. If motivation had been equal, the authors estimated a 15% improvement (95% CI 3% to 27%) (abstract) — [PubMed 12028392](https://pubmed.ncbi.nlm.nih.gov/12028392/); [PDF](https://www.Gwern.net/doc/psychology/spaced-repetition/2002-farrand.pdf)
  - Secondary sources disagree on the size of the effect (a "10%" figure vs a "24% proportional increase"). Treat the size as uncertain — [Psychology Today](https://www.psychologytoday.com/us/blog/psychology-masala/201201/beyond-brainstorming)

### Inferences
- For a tutor, a concept graph is most useful as something the **learner builds or edits** ("how does strict aliasing connect to vectorization?"), not just as a visualization the system shows. Studying a pre-made map still has a modest benefit (g of about 0.43), so an auto-generated graph view is worth having, but it is secondary.
- The format alone is not the active ingredient. Retrieval and generation are. A graph UI should drive **retrieval prompts** ("before I show the node, what do you remember about false sharing?") rather than replace them. Karpicke & Blunt suggest that a "map-only" design could underperform a "quiz-only" design.
- Combining both is reasonable: ask the learner to recall and then draw or verify the links, which is retrieval plus map construction. This combination was not directly tested in the sources I found.
- Low motivation for unfamiliar mapping techniques (Farrand) suggests the map should be a light byproduct of the conversation (auto-linked notes the learner can correct), not a chore.

### Gaps
- I found no meta-analysis isolating radial "mind maps" from hierarchical concept maps. Evidence for mind maps specifically remains weak.
- No study found on concept-map construction by adult programmers or for systems/CS topics specifically.
- I could not retrieve per-comparison effect sizes from Nesbit & Adesope 2006 (for example, maps vs text vs lists). Only the abstract was checked.

---

## 2. Retrieval practice / testing effect, and transfer

### Takeaway
Retrieval practice is one of the two best-supported techniques: medium effects of g ≈ 0.5 vs restudy, with larger effects in some analyses. It transfers to new questions and formats, but only moderately (d ≈ 0.4) and only under some conditions. Recall-style (generative) tests beat recognition tests.

### Cited Findings
- **Rowland 2014 (Psychological Bulletin 140(6):1432-63, doi 10.1037/a0037559):** testing vs restudy, g = 0.50 (secondary). Initial recall tests gave larger benefits than recognition tests, consistent with effortful processing driving the effect (abstract) — [PubMed 25150680](https://pubmed.ncbi.nlm.nih.gov/25150680/); [PDF](https://courseware.epfl.ch/assets/courseware/v1/fdde2f0aa590bf3b1324077a6bf1540c/asset-v1%3AEPFL%2BDEMO%2B2020%2Btype%40asset%2Bblock/Rowland2014-meta-analysis.pdf); g value per [PMC review](https://pmc.ncbi.nlm.nih.gov/articles/PMC10409703)
- **Adesope, Trevisan & Sundararajan 2017 (Review of Educational Research 87(3):659-701, doi 10.3102/0034654316689306):** 118 articles, 272 effect sizes, about 15,000 participants. Practice tests beat restudy and all other comparison conditions. Effects varied with test format, participant and study characteristics, and outcome type — [WSU record](https://rex.libraries.wsu.edu/esploro/outputs/journalArticle/Rethinking-the-Use-of-Tests-A/99900601154801842); [Learning Scientists summary](https://www.learningscientists.org/blog/2017/2/9-1)
  - The overall g is cited as 0.61 to 0.70 depending on the source (secondary). I could not confirm which comparison each number refers to — [PMC review](https://pmc.ncbi.nlm.nih.gov/articles/PMC10409703)
  - Feedback results were inconsistent across studies. Some summaries report multiple-choice as the most effective single format (secondary) — [Edmentum summary](https://edmentum.com/articles/5-proven-ways-to-get-the-most-out-of-practice-testing). Note the tension with Rowland's finding that recall beats recognition.
- **Pan & Rickard 2018 (Psychological Bulletin 144(7):710-756, doi 10.1037/bul0000151):** 192 effect sizes on *transfer* of test-enhanced learning. The weighted mean is d ≈ 0.40 (secondary). Transfer is larger when specific moderators are present (for example, elaborated feedback during retrieval and high initial test performance). There is no positive transfer when none of the moderators are present. The authors propose a three-factor framework — [Pan & Rickard 2018 PDF](https://sc-pan.github.io/pdf/PR_2018.pdf); d value per [Matuschak notes](https://notes.andymatuschak.org/zC1oBp6yE72b7YHzaJZmjXf)
- Dunlosky et al. 2013 rated practice testing "high utility", one of only two techniques with that rating — [AFT summary by Dunlosky](https://www.aft.org/ae/fall2013/dunlosky); [Kent State release](https://www.kent.edu/kent/news/success/all-study-strategies-not-created-equal-according-kent-state-researchers)

### Inferences
- Every earlier question the learner asked is a candidate **retrieval prompt** later. The "lost questions" problem doubles as a missed retrieval-practice opportunity. A question graph should store each question with its answer and resurface it as a short free-recall prompt.
- Prefer free recall or explanation ("explain why `-fno-strict-aliasing` changes codegen here") over multiple choice. Pair it with elaborated feedback, because Pan & Rickard tie transfer to that.
- Transfer to new problems (for example from alignment to cache-line splitting) is not automatic. The tutor should use varied retrieval questions that require applying a concept in a new context, not only verbatim recall.

### Gaps
- Exact Adesope 2017 subgroup numbers (vs restudy, vs filler, by retention interval) were not verified. The WSU PDF returned 403.
- The moderator list for Pan & Rickard comes from memory and the summary note. It was not verified against the full text in this session.

---

## 3. Spacing and interleaving (when interleaving helps vs hurts)

### Takeaway
Spacing is robust and rated high utility. The best gap between reviews grows with how long you need to remember, but as a shrinking fraction of that period. Interleaving has a moderate average effect (g = 0.42) with large heterogeneity. It helps when categories are similar and easily confused, which is the "discrimination" case. It can *hurt* with word lists, and results are ambiguous for expository text.

### Cited Findings
- **Cepeda, Vul, Rohrer, Wixted & Pashler 2008 (Psychological Science 19(11):1095-1102):** more than 1,350 people. Gaps between study sessions were up to 3.5 months, and final tests were up to one year later. Lengthening the gap first improved, then slowly reduced, final performance. The optimal gap grew with the test delay, but as a share of it fell from about 20-40% at a one-week delay to about 5-10% at a one-year delay (abstract) — [PubMed 19076480](https://pubmed.ncbi.nlm.nih.gov/19076480/); [eScholarship PDF](https://escholarship.org/uc/item/0kp5q19x)
- Dunlosky et al. 2013 rated distributed practice "high utility" — [AFT summary](https://www.aft.org/ae/fall2013/dunlosky)
- **Brunmair & Richter 2019 (Psychological Bulletin 145(11):1029-1052, doi 10.1037/bul0000209):** 59 studies, 238 effect sizes, 158 samples. Overall g = 0.42. Paintings g = 0.67 (best, along with other visual material). Mathematical tasks g = 0.34 (95% CI 0.11 to 0.57). Expository texts and tastes were nonsignificant/ambiguous. **Words: g = -0.39, meaning blocking was better.** Meta-regression: effects are stronger when material is *more similar between categories*, *less similar within categories*, and *more complex*. The authors say to use interleaving "with caution" for expository texts and words (abstract and text) — [Author preprint PDF](https://www.psychologie.uni-wuerzburg.de/fileadmin/06020400/2019/Brunmair_Richter_in_press__2019_META-ANALYSIS_OF_INTERLEAVED_LEARNING.pdf); [PubMed 31556629](https://pubmed.ncbi.nlm.nih.gov/31556629/)
  - Heterogeneity was high (I² ≈ 77%) as reported by a later review — [PMC review](https://pmc.ncbi.nlm.nih.gov/articles/PMC10950551)
  - The theoretical account favoured is discriminative contrast / attentional bias: interleaving draws attention to *differences between* categories — [Author preprint](https://www.psychologie.uni-wuerzburg.de/fileadmin/06020400/2019/Brunmair_Richter_in_press__2019_META-ANALYSIS_OF_INTERLEAVED_LEARNING.pdf)
- A systematic review of interleaving in classroom settings (Firth et al. 2021) is available for school-setting caveats — [Strathprints PDF](https://strathprints.strath.ac.uk/75711/7/Firth_etal_RE_2021_A_systematic_review_of_interleaving.pdf)

### Inferences
- Spacing: the review scheduler should scale gaps with the target retention horizon. For a learner who wants knowledge to last months, review gaps of days to weeks are appropriate, not minutes. FSRS/SM-2-style schedulers implement this.
- Interleaving fits the graph design best for **confusable sibling nodes**: alignment vs padding vs cache-line false sharing, or `restrict` vs strict aliasing vs `-fno-strict-aliasing`. A graph can find such pairs (nodes with high similarity / shared parents) and interleave or contrast them. Mixing unrelated topics at random has much weaker support.
- Avoid interleaving the *first* exposure to new expository explanations. Block first, then interleave in practice. This is consistent with the null result for expository text.

### Gaps
- Cepeda et al. 2006 (Psychological Bulletin distributed-practice meta-analysis) was not fetched in this session, so its specific numbers are not included.
- No interleaving studies were found with adult programmers or CS concepts specifically.

---

## 4. Elaborative interrogation and self-explanation

### Takeaway
Prompting learners to explain why something is true, or to explain each step, gives medium effects (self-explanation g = 0.55). Dunlosky et al. rate these "moderate utility": the evidence is solid, but the effects depend on prior knowledge and are less tested over long delays and in real courses.

### Cited Findings
- **Dunlosky, Rawson, Marsh, Nathan & Willingham 2013 (Psychological Science in the Public Interest 14(1):4-58):** 10 techniques reviewed. High utility: practice testing and distributed practice. Moderate: elaborative interrogation (and, per the monograph, self-explanation and interleaved practice). Low: summarization, highlighting, keyword mnemonic, imagery for text, rereading — [Duke Scholars record](https://scholars.duke.edu/publication/954654); [AFT summary](https://www.aft.org/ae/fall2013/dunlosky); [UNB summary](https://www.unb.ca/fredericton/cetl/services/teaching-tips/instructional-methods/effective-learning-techniques.html)
  - Note: my search summaries explicitly confirmed the "moderate" rating for elaborative interrogation. The moderate ratings for self-explanation and interleaving are standard in the monograph but were not re-confirmed by a fetched page in this session.
- **Bisra, Liu, Nesbit, Salimi & Winne 2018 (Educational Psychology Review 30:703-725, doi 10.1007/s10648-018-9434-x):** 64 reports, 69 effect sizes. Random-effects g = 0.55 for inducing self-explanation — [Paper PDF](https://www.Gwern.net/doc/psychology/spaced-repetition/2018-bisra.pdf); [BPS Research Digest](https://www.bps.org.uk/research-digest/self-explanation-powerful-learning-technique-according-meta-analysis-64-studies)
  - Moderator values from a secondary table: interrogative prompts g = 0.56 (36 studies), imperative g = 0.40 (12), "predirected" prompts g = 0.70 (8) — [TUM Clearinghouse summary](https://www.clearinghouse.edu.tum.de/wp-content/uploads/2023/09/CHU-KR-25_ENG_Bisra_2018_Selbsterklaerungen.pdf); [table](https://www.clearinghouse.edu.tum.de/wp-content/uploads/2023/09/KR_25_ENG_Table.pdf)
  - The authors call for computer-generated self-explanation prompts as future work. This is directly relevant to an LLM tutor — [TUM Clearinghouse summary](https://www.clearinghouse.edu.tum.de/wp-content/uploads/2023/09/CHU-KR-25_ENG_Bisra_2018_Selbsterklaerungen.pdf)

### Inferences
- A Socratic tutor already uses interrogative prompts ("why would the compiler assume these pointers don't alias?"), which is the well-supported prompt type (g ≈ 0.56).
- **Link-explanation prompts** are a natural graph-building move: "explain how X relates to Y" (for example, "why does misalignment matter more for SIMD loads than for scalar loads?"). This combines self-explanation with concept-map construction, and the learner's answer can become the edge label in the graph.
- Elaborative interrogation works best when the learner has some prior knowledge (Dunlosky). Use it on topics the learner has at least partly met, not on cold-start topics.

### Gaps
- Chi et al.'s original self-explanation studies (1989, 1994) were not fetched in this session, so no numbers are given for them.
- Long-term retention data for self-explanation in Bisra et al. were not extracted.

---

## 5. Mastery learning, prerequisites, tutoring effect sizes, and LLM tutoring RCTs

### Takeaway
Bloom's "2 sigma" is an overestimate based on two dissertation studies. Realistic numbers are about 0.4-0.5 SD for mastery learning, about 0.8 SD for human tutoring and about 0.76 for step-based ITS (VanLehn). Recent LLM-tutor RCTs show sizable short-term gains when the tutor is scaffolded and guarded against handing out answers. An unguarded ChatGPT-style assistant raised practice scores but *lowered* exam scores.

### Cited Findings
- **Bloom 1984 (2 sigma):** the claim rested on two studies by Bloom's graduate students (Anania 1981; Burke 1980) — [VanLehn 2011 via ERIC](https://eric.ed.gov/?id=EJ946764); [Nintil analysis](https://nintil.com/bloom-sigma/)
- **Kulik, Kulik & Bangert-Drowns 1990 (Review of Educational Research):** 108 controlled evaluations. Mastery learning programs had positive effects on exam performance in college, high school and upper elementary grades (abstract). The widely cited ES of 0.52 was **not verified** against the paper — [Paper PDF](https://typeset.io/pdf/effectiveness-of-mastery-learning-programs-a-meta-analysis-45bgwh1byb.pdf)
  - Slavin 1987 argued that effects were much smaller, especially on standardized tests rather than locally written tests. In their reply, Kulik et al. cite about 0.36-0.45 for locally prepared tests (secondary). The disagreement mostly comes down to the kind of test used — [Slavin 1987 PDF](https://Www.Gwern.net/doc/psychology/1987-slavin.pdf); [koji.so table (secondary, weak)](https://www.koji.so/visuals/mastery-learning-effect-sizes-by-source-table)
- **VanLehn 2011 (Educational Psychologist 46(4)):** human tutoring d = 0.79. Step-based ITS 0.76, substep-based 0.40, answer-based 0.31 (all vs no tutoring). Human tutoring ≈ step-based ≈ substep-based tutoring, and all beat answer-based tutoring. Without Anania's study, the median human-tutoring effect drops to about 0.68 — [ERIC EJ946764](https://eric.ed.gov/?id=EJ946764); [VanLehn slides](https://quality.mit.edu/files/2012/01/Quality-Symposium-Kurt-VanLehn.pdf); [IDA ITS report](https://www.ida.org/-/media/feature/publications/e/ef/effectiveness-of-intelligent-tutoring-systems/d-4664.ashx)
  - Kulik & Fletcher's ITS meta-analysis: median of 0.66 SD across 50 evaluations — [IDA report](https://www.ida.org/-/media/feature/publications/e/ef/effectiveness-of-intelligent-tutoring-systems/d-4664.ashx)
- **Kestin et al. 2025 (Scientific Reports 15:17458), Harvard physics AI tutor:** randomized crossover. 194 students were analyzed, in two consecutive weeks of an intro physics course. The comparison was an in-class active-learning lesson (a strong control). Learning gains: linear regression ES = 0.63 (biased low by a ceiling effect); quantile regression 0.73-1.3 SD. Median AI time-on-task was 49 min vs about 60 min in class. Engagement and motivation were higher — [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC12179260/)
  - Design: sequential scaffolding through each part of a problem (the system prompt alone could not keep multi-part problems in order); expert-written step-by-step solutions inside the prompt to improve accuracy; prompts that addressed cognitive load and growth mindset; self-pacing.
  - Limitations: two lessons in one course; learning measured immediately, so **retention was not assessed**; depended on pre-written answers; tests were low-stakes; the authors are also the course instructors. The authors do not expect the result to carry over to higher-order synthesis — [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC12179260/)
- **De Simone et al. 2025, World Bank Policy Research WP 11125 ("From Chalkboards to Chatbots"), Nigeria:** six-week after-school program using Microsoft Copilot (GPT-4) for first-year senior secondary students in Benin City. About 800 students, twice a week, June-July 2024. Results: about 0.31 SD on a composite of English, AI knowledge and digital skills; English about 0.23-0.24 SD; the term's English exam +0.21 SD. The authors describe this as equal to 1.5-2 years of business-as-usual schooling. Working paper, not peer-reviewed — [World Bank OKR](https://openknowledge.worldbank.org/entities/publication/15e1ff08-15ae-4f7a-b2a8-d146e6c113ee/full); [World Bank blog](https://blogs.worldbank.org/en/education/From-chalkboards-to-chatbots-Transforming-learning-in-Nigeria); [IZA DP](https://docs.iza.org/dp19025.pdf)
- **Bastani et al. 2025 (PNAS 122(26) e2422633122, "Generative AI without guardrails can harm learning"):** field experiment with about 1,000 high school math students (Turkey). With GPT-4 access during practice, grades rose 48% for GPT Base (a ChatGPT-like interface) and 127% for GPT Tutor (prompts with safeguards such as teacher-written hints and no direct answers). On the unassisted exam, GPT Base students did about 17% worse than controls, and GPT Tutor students scored about the same as controls. Chat logs show that most GPT Base users simply asked for answers — [PNAS via IDEAS](https://ideas.repec.org/a/nas/journl/v122y2025pe2422633122.html); [SSRN](https://papers.ssrn.com/abstract=4895486); [Wharton Knowledge](https://knowledge.wharton.upenn.edu/article/without-guardrails-generative-ai-can-harm-education/)

### Inferences
- A realistic target for a well-built AI tutor is about 0.4-0.8 SD over business-as-usual, not 2 SD.
- **Step-level interaction matters**: VanLehn's answer-based (0.31) vs step-based (0.76) gap and Kestin's sequential scaffolding both point to tutoring at the step level, not just answering questions. A free-form Q&A chat is closer to "answer-based".
- Bastani shows that an answer-giving assistant can produce **negative** learning even while practice performance goes up. The tutor should require learner attempts and retrieval before it explains, especially for questions the learner could reason out. This conflicts somewhat with "answer the question while curiosity is high" (section 7). One option is to ask for a prediction or guess first, then answer.
- Mastery learning and prerequisites support using the skill map as a prerequisite DAG. Gate advanced nodes such as vectorization on prerequisite nodes such as alignment and cache lines, and run corrective loops when mastery checks fail. Expect effects of roughly 0.4-0.5 SD, not 1-2.
- None of the LLM RCTs measured long-term retention or transfer across topics. Spacing and retrieval (sections 2-3) have to come from the system design. Current LLM-tutor evidence does not show them.

### Gaps
- Kulik et al. 1990's 0.52 headline was not verified against the full text.
- I found no RCT of an LLM tutor for adult or self-directed learners, or for programming/systems topics, with delayed retention tests.
- Nickow et al. 2020 (meta-analysis of PreK-12 tutoring) and Kraft's effect-size benchmarks were not fetched.

---

## 6. Desirable difficulties and the generation effect

### Takeaway
Making learning effortful in the right ways (retrieval, spacing, interleaving, generation) improves long-term retention even though it feels slower and less fluent. Generating an answer beats reading it (d ≈ 0.40). Difficulty has to be one the learner can overcome, or it is not "desirable".

### Cited Findings
- Bjork coined "desirable difficulties" (1994). These are conditions that slow apparent learning but help long-term retention and transfer, because they trigger encoding and retrieval processes. Many difficulties are *undesirable*. The 2011 chapter title "Making things hard on yourself, but in a good way" stresses that the level of difficulty matters — [Bjork & Bjork 2011 PDF](https://bjorklab.psych.ucla.edu/wp-content/uploads/sites/13/2016/04/EBjork_RBjork_2011.pdf); [Bjork & Bjork 2020 JARMAC](https://bjorklab.psych.ucla.edu/wp-content/uploads/sites/13/2021/01/RABjorkELBjorkJARMAC2020ForPostingSingleSpaced.pdf)
- **Bertsch, Pesta, Wiscott & McDaniel 2007 (Memory & Cognition 35(2):201-210):** 445 effect sizes from 86 studies, 11 moderators. Mean generation advantage about 9%, d ≈ 0.40 (secondary). By task: free recall d = 0.32, recognition 0.46, cued recall 0.55 (secondary, via Schindler & Richter 2023) — [PubMed 17645161](https://pubmed.ncbi.nlm.nih.gov/17645161/); [Paper PDF](https://mcdaniel97.github.io/Publications/Bertsch%20et%20al.%202007.pdf); [Schindler & Richter 2023](https://link.springer.com/article/10.1007/s10648-023-09758-w)
- McCurdy et al. 2020 updated meta-analysis: 126 articles, 310 experiments, 1,653 estimates. It reports larger effects and examines generation constraint (secondary) — [Springer PBR](https://link.springer.com/10.3758/s13423-020-01762-3)

### Inferences
- The tutor should make the learner **generate** first (predict the struct's `sizeof`, guess whether the loop vectorizes) before revealing answers. This supports both learning and Bastani's guardrail finding.
- Because learners misjudge fluent rereading as learning, the UI should show retrieval success over time rather than "topics viewed", so the learner experiences the benefit.
- Calibrate difficulty: failure without useful feedback is an undesirable difficulty. Combine generation with immediate elaborated feedback.

### Gaps
- No direct effect sizes for "desirable difficulties" as a whole category; it is a framework, not one manipulation.
- The McCurdy 2020 pooled effect size was not extracted.

---

## 7. Curiosity and learner questions (information gap; answering at the moment of curiosity)

### Takeaway
Curiosity states boost memory for the answer and even for unrelated material seen during the curious state, and they engage dopaminergic reward circuitry. Curiosity peaks at intermediate confidence. Learners ask very few questions in classrooms but far more in one-on-one tutoring. A tutor that captures and answers a learner's own questions is drawing on a real memory advantage. Most evidence comes from trivia-question lab paradigms with delays of a day to two weeks.

### Cited Findings
- **Kang, Hsu, Krajbich, Loewenstein, McClure, Wang & Camerer 2009 (Psychological Science 20(8):963-973):** fMRI with trivia questions. Curiosity was an inverted-U function of confidence (highest at intermediate confidence). It activated the caudate (anticipated reward). People spent scarce tokens or waiting time to learn answers they were curious about. After wrong guesses, curiosity raised activity in memory areas. Higher curiosity predicted better recall of surprising answers 1-2 weeks later — [PubMed 19619181](https://pubmed.ncbi.nlm.nih.gov/19619181/); [Full text PDF (CMU)](https://www.cmu.edu/dietrich/sds/docs/loewenstein/WickCandleLearning.pdf); [Berkeley page](https://neuroecon.berkeley.edu/papers/papers_files/Kang_PsychSci_2009.html)
  - Note: one secondary summary described the curve as "U-shaped". The paper reports an inverted U (curiosity is low when confidence is very low or very high).
  - The study draws on Loewenstein's information-gap theory (Loewenstein is a co-author) — [Full text PDF](https://www.cmu.edu/dietrich/sds/docs/loewenstein/WickCandleLearning.pdf)
- **Gruber, Gelman & Ranganath 2014 (Neuron 84(2):486-496):** memory was better for answers to questions people were curious about, and for **incidental, unrelated faces** shown during the high-curiosity anticipation period. This held on immediate and one-day-delayed tests. Midbrain and nucleus accumbens activity rose under high curiosity. Individual differences in the incidental memory benefit tracked anticipatory midbrain/hippocampal activity and the connectivity between them — [PMC4252494](https://pmc.ncbi.nlm.nih.gov/articles/PMC4252494); [ScienceDaily](https://www.sciencedaily.com/releases/2014/10/141002123631.htm)
  - Later framework (PACE; Gruber & Ranganath 2019) — [PMC6891259](https://pmc.ncbi.nlm.nih.gov/articles/PMC6891259)
- **Graesser & Person 1994 (AERJ 31(1):104-137, doi 10.3102/00028312031001104):** in classrooms, students asked about 1.3-4.0 questions per hour per class (median 3.0), about 0.11 per student per hour. Teachers asked 30-120 per hour (mean 69). Student questions were about **240 times** more frequent per student in tutoring than in classrooms (abstract and intro) — [Paper PDF (TalkBank)](https://talkbank.org/class/access/0docs/graesser1994.pdf); [SAGE](https://journals.sagepub.com/doi/10.3102/00028312031001104)
  - A secondary document gives "1 question in 7 hours"; that conflicts with the figures derived from the paper — [Harding doc](https://harding.edu/arts-sciences/behavioral/assets/docs/questiongenerationtraining.pdf)

### Inferences
- The learner's own questions mark moments of high curiosity, which come with a measurable memory boost. Each one is worth **capturing as a first-class graph node**: the question, a timestamp, and the concepts it touches. This is the core fix for "losing earlier questions".
- Because curiosity also helps memory for nearby *incidental* material (Gruber), the moment a question is asked is a good time to attach a short related link ("this is also why `alignas(64)` prevents false sharing").
- Curiosity peaks at intermediate confidence (Kang). A tutor can provoke it by asking the learner to guess or rate confidence first, which also creates the generation and prediction-error benefit.
- Tension with section 5 (Bastani): answering immediately rewards curiosity, while making the learner generate first protects learning. Suggested resolution, not directly tested: quick predict-then-reveal for factual curiosity questions, and Socratic scaffolding for procedural or problem-solving questions.

### Gaps
- Loewenstein 1994 (Psychological Bulletin information-gap paper) was not fetched; its claims are only referenced indirectly via Kang et al.
- I found no RCT that directly tests "answer the learner's self-generated question immediately vs later" for retention in an educational (non-trivia) setting.
- No meta-analysis of curiosity-memory effect sizes was retrieved.
- Evidence on training learners to ask better questions (question-generation training) was not reviewed in depth.

---

## 8. Variation theory / analogical comparison / contrasting cases (linking related concepts)

### Takeaway
Comparing two or more related cases side by side gives medium learning gains (d ≈ 0.50) and markedly better transfer than studying the same cases one at a time. This is the strongest evidence that *explicitly linking* related concepts, the core of a graph approach, improves learning.

### Cited Findings
- **Alfieri, Nokes-Malach & Schunn 2013 (Educational Psychologist 48(2):87-113, doi 10.1080/00461520.2013.775712):** 336 tests from 57 experiments. Case comparison vs other learning conditions, d = 0.50 (95% CI 0.44-0.56), with significant heterogeneity. Effects were larger when learners looked for similarities (rather than similarities and differences), when the principle was given *after* the comparison, and for perceptual rather than procedural content. Benefits held across levels of prior knowledge — [Paper PDF (Pitt)](https://www.lrdc.pitt.edu/Schunn/papers/ContrastingCasesMeta-AlfieriEtAl2013.pdf); [ERIC version](https://files.eric.ed.gov/fulltext/ED528947.pdf)
  - An AI-generated summary on Academia.edu gives d = 0.60. This conflicts with the paper text; use 0.50 — [Academia.edu](https://www.academia.edu/3708913/Learning_through_Case_Comparisons_A_Meta_Analytic_Review)
- **Gentner, Loewenstein & Thompson 2003 (Journal of Educational Psychology 95(2):393-408):** in three studies of novices learning negotiation strategies, comparing two cases beat studying them separately, and more comparison support increased transfer to a face-to-face negotiation — [Kellogg listing](https://www.kellogg.northwestern.edu/academics-research/research/detail/2003/learning-and-transfer-a-general-role-for-analogical-encoding/?p=1); [Full text](https://typeset.io/pdf/learning-and-transfer-a-general-role-for-analogical-encoding-1j5d5qfzya.pdf)
- **Loewenstein, Thompson & Gentner 1999 (Psychonomic Bulletin & Review):** students who compared two cases were nearly three times as likely to use the trained strategy as students given the same cases separately — [Kellogg listing](https://kellogg.northwestern.edu/faculty/research/detail/1999/analogical-encoding-facilitates-knowledge-transfer-in-negotiation?p=1)
- **Loewenstein, Thompson & Gentner 2003 (AMLE):** teams that compared cases transferred the strategy more often. Analyzing the cases separately was no better than no training — [Kellogg listing](https://www.kellogg.northwestern.edu/academics-research/research/detail/2003/analogical-learning-in-negotiation-teams-comparing-cases-promotes-learning/?p=1); [PDF](https://business.illinois.edu/loewenstein/papers/Loewensteinetal%20AMLE03.pdf)
- Related: the interleaving meta-analysis attributes its benefit to discrimination between similar categories, which is the same mechanism as contrasting cases — [Brunmair & Richter preprint](https://www.psychologie.uni-wuerzburg.de/fileadmin/06020400/2019/Brunmair_Richter_in_press__2019_META-ANALYSIS_OF_INTERLEAVED_LEARNING.pdf)

### Inferences
- The strongest design implication of this whole review: **edges between concepts should be actively used for side-by-side comparison**, not just stored. When a learner asks about strict aliasing, surface the related earlier question about `restrict` and ask "what do these two have in common?". Present the general principle afterwards (Alfieri's moderator).
- Embedding similarity (the "vectors in high-dimensional space" idea) is a reasonable way to *find* comparison candidates. The benefit comes from the learner doing the comparison, not from the system knowing the similarity.
- Separate study of related cases gave almost no transfer (Loewenstein 2003). This supports the user's sense that a strictly linear thread, which deals with each question on its own, wastes learning opportunities.

### Gaps
- Variation theory (Marton's phenomenographic tradition) was not specifically searched. Its claims about patterns of variation (contrast, generalization, separation, fusion) are not covered by cited evidence here.
- No studies found on analogical comparison for programming or systems concepts specifically.
