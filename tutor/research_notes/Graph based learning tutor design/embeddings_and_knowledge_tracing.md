# Computational methods for a learner's question/concept graph: embeddings, concept-graph extraction, knowledge tracing, agent memory

Scope: practical options for a single-learner, self-hosted Socratic tutor (Python stdlib server + SQLite + Claude Code CLI + Obsidian vault), at a scale of hundreds to low thousands of questions. Research done 2026-12-16 with about 17 searches and fetches. Many sources are arXiv preprints; peer-review status is noted where known.

## Knowledge tracing: BKT, PFA, DKT, attention-based KT, LLM-based KT. Which is practical for one learner?

### Takeaway
For one learner with a small, sparse history, simple interpretable models (BKT-style per-skill probabilities, or PFA-style counts of successes and failures in a logistic model) are the right choice. Deep KT (DKT, SAKT, AKT) needs large multi-student datasets, and its edge over well-tuned shallow models is small. LLMs used alone as knowledge tracers do worse than DKT and make inconsistent mastery updates. The best-supported pattern is a hybrid: the LLM grades answers and maps them to skills, and a small explicit model keeps mastery numbers.

### Cited Findings
- **BKT (Corbett & Anderson).** BKT fits four parameters per knowledge component: initial learning, learning rate, guess and slip. These are easy to interpret. — [Pavlik, Cen & Koedinger 2009 (PFA), via Memphis Digital Commons](https://digitalcommons.memphis.edu/facpubs/8350); [PFA paper text (slideshare mirror)](https://www.slideshare.net/butest/text-3859607)
- **Guess and slip.** A student who knows a skill can still answer wrong (slip), and one who doesn't can guess right. — [Deep KT and Dynamic Student Classification, arXiv 1809.08713](https://arxiv.org/pdf/1809.08713)
- **Classic BKT has no forgetting.** It assumes that once a student learns a skill they stay in the "knowing" state, while DKT can model forgetting. — [How Deep is Knowledge Tracing? (ar5iv)](https://ar5iv.arxiv.org/html/1604.02416)
- **PFA.** PFA is a logistic-regression model in the AFM/LLTM family. These models differ only in how they weight prior practice (PFA counts successes and failures separately). It was built so a tutor can use it to choose practice adaptively. — [Pavlik et al. 2009](https://digitalcommons.memphis.edu/facpubs/8350); [Predicting Performance During Tutoring with Models of Recent Performance, arXiv 1501.02732](https://ar5iv.labs.arxiv.org/html/1501.02732)
- **BKT vs PFA accuracy.** Later work describes BKT and PFA as having "comparable (and mediocre) predictive accuracy". — [arXiv 1501.02732](https://ar5iv.labs.arxiv.org/html/1501.02732)
- **DKT (Piech et al. 2015).** DKT reported large prediction gains over BKT on ASSISTments, Khan Academy and synthetic data. It is a single RNN that covers all skills at once, instead of one BKT model per skill. — [How Deep is Knowledge Tracing? arXiv 1604.02416](https://arxiv.org/abs/1604.02416v2)
- **The critique (Khajah, Lindsey & Mozer 2016).** When BKT is extended (forgetting, skill discovery, student ability), it performs "indistinguishable from DKT". The authors conclude that KT "may be a domain that does not require depth" and that shallow models keep their interpretability. — [arXiv 1604.02416](https://arxiv.org/abs/1604.02416v2); [ar5iv HTML](https://ar5iv.arxiv.org/html/1604.02416)
- **Data size decides.** Logistic models are most accurate on small datasets and DKT is best on big ones (Ding & Larson 2019; Wang et al. 2020). BKT beat DKT at predicting post-test scores in Scruggs & Mao 2018. All three are reported secondhand. — [summary in arXiv 2511.02718](https://arxiv.org/pdf/2511.02718)
- **Attention-based KT (SAKT, AKT) on the pyKT benchmark.** AKT is usually the best of DKT/SAKT/AKT, but the margins are small. On NIPS34, AKT scores about 0.737 AUC vs 0.708 for DKT. The pyKT authors warn that wrong evaluation settings cause label leakage and inflated scores, and that "the improvement of many DLKT approaches is minimal compared to the very first DLKT model". — [pyKT, arXiv 2206.11460](https://arxiv.org/pdf/2206.11460)
- **Results vary across papers.** The simpleKT paper reports different DKT and AKT numbers from pyKT on the same data (ASSIST2009: DKT about 0.754, AKT about 0.785 AUC). A simple attention baseline is "tough to beat". — [simpleKT, arXiv 2302.06881](https://arxiv.org/pdf/2302.06881)
- **LLMs alone as knowledge tracers.** In a Dec 2025 preprint, DKT had the best AUC (0.83) and beat the LLM in every setting. Fine-tuning the LLM raised its AUC about 8% over zero-shot but it still trailed DKT by about 6%, and fine-tuning took about 198 hours of high-end compute. The LLM made more errors early in learner sequences and gave "inconsistent and wrong-direction" mastery updates. DKT's updates were stable and moved in the right direction. The authors call for hybrid frameworks with explicit learner models. — [Hooshyar et al., arXiv 2512.23036](https://arxiv.org/abs/2512.23036)
- **No explicit learner model.** A 2026 neural-symbolic KT paper argues that LLMs don't build an explicit model of each learner, and names this as a key reason they are unreliable at learner modelling. — [arXiv 2604.08263](https://arxiv.org/pdf/2604.08263)
- **KT as next-token prediction (NTKT).** NTKT fine-tunes decoder LLMs and adds the question text to the interaction history. The authors hypothesize this improves cold-start generalisation. — [arXiv 2511.02599](https://arxiv.org/html/2511.02599v1)
- **ConceptKT (Mar 2026).** This benchmark tests in-context LLM KT at the concept level. Choosing which past responses to put in the prompt by their conceptual relevance to the target question worked better than other selection strategies. — [arXiv 2603.24073](https://arxiv.org/html/2603.24073)

### Inferences
- One learner produces at most a few thousand interactions, spread over dozens of skills. That is far too little to train DKT, SAKT or AKT, which are fit across thousands of students. Prior-parameter BKT (guess about 0.2, slip about 0.1) or a PFA-style score per skill can run in about 20 lines of stdlib Python on SQLite rows.
- A practical design: Claude grades each answer and tags it with skill IDs from the skill map (a classification task LLMs do well). A deterministic BKT/PFA update then changes the mastery number. This gives the explicit, monotone, auditable learner model that the Hooshyar paper says LLM-only tracing lacks.
- BKT has no forgetting, so pair it with a spaced-repetition decay term (for example FSRS-style retrievability) instead of relying on BKT alone.
- ConceptKT's result suggests that when Claude estimates mastery or writes a question, the prompt should hold the learner's past answers on conceptually related nodes (graph neighbours), not just the most recent ones.

### Gaps
- I found no study of KT for a single adult self-learner asking open-ended questions in conversation. All the benchmarks are multi-student correct/incorrect logs (ASSISTments and similar).
- I did not get the exact PFA equation or the published default BKT parameter values from a primary source. The 0.2/0.1 defaults above are a common convention, not a cited figure.
- I didn't verify the Piech et al. 2015 numbers from the primary paper (they are cited here via Khajah et al.).

## Prerequisite and concept graph extraction (classical and LLM-based)

### Takeaway
LLMs can propose concepts and prerequisite edges at useful but imperfect quality. Few-shot relation extraction reaches an F1 of about 0.70 to 0.76 in recent work, and every paper says expert or human review is still needed. Constraining the relation types (depends-on, part-of) and grounding them in teaching order or source text helps. Full GraphRAG-style pipelines cost far too much to index for this use, though a "lazy" variant is cheap.

### Cited Findings
- **GPT models on educational concept maps.** Yang et al. tested GPT-3.5, GPT-4o-mini and GPT-4o on concept generation, concept extraction and prerequisite-relation identification with six prompt configurations. They found outputs "still require expert revision" and that performance depends on how complex the prompt is. — [arXiv 2504.08856](https://arxiv.org/html/2504.08856v1)
- **Zero-shot prerequisite prediction (ESCO-PrereqSkill).** The benchmark has 3,196 skills and tested 13 LLMs. BERTScore F1 clustered tightly between 0.81 and 0.83 (best: LLaMA 4 Maverick 0.835). On embedding similarity to expert prerequisite sets, Claude 3.7 Sonnet scored highest (0.714) and Gemini 2.0 Flash lowest (0.605), even though Flash scored high on BERTScore. That gap suggests lexical overlap without a conceptual match. Limits: one prompt only, no significance tests, and no exact-match precision or recall. — [arXiv 2507.18479](https://arxiv.org/html/2507.18479v1)
- **Few-shot vs zero-shot relations.** One knowledge-monitoring framework reports relation-extraction F1 of 70.2 zero-shot and 76.2 few-shot, and finds that prerequisite relations gain the most from examples. — [Capture-Calibrate-Coach, arXiv 2605.25419](https://arxiv.org/pdf/2605.25419)
- **Grounding in teaching order and restricting relation types.** A 2026 approach infers learning dependencies from lecture order and from the role each concept plays in a lecture segment. It allows only two directed edge types: depends-on (prerequisite) and part-of (composition). — [arXiv 2602.17111](https://www.arxiv.org/pdf/2602.17111)
- **Graphusion.** It builds a knowledge graph for NLP education by prompting an LLM for triplets and fusing them, with seven relation types including Is-a-Prerequisite-of. — [arXiv 2407.10794](https://arxiv.org/pdf/2407.10794)
- **Applied SQL-education knowledge graph.** A preliminary study maps student submissions to concepts with 92.85% Hit@k on only 56 submissions. — [ASEE WIP paper](https://peer.asee.org/wip-ai-powered-knowledge-graph-system-for-personalizedsql-learning-and-adaptive-feedback-in-database-systemseducation.pdf)
- **GraphRAG (Microsoft, "From Local to Global").** It builds an entity graph from the corpus with an LLM, runs community detection to split it into themes, and writes an LLM summary per community. — [arXiv 2404.16130](https://arxiv.org/pdf/2404.16130). Secondary sources say the clustering is hierarchical Leiden. — [datastudios overview](https://www.datastudios.org/post/microsoft-graphrag-indexing-community-summaries-global-search-and-token-costs)
- **GraphRAG cost.** Microsoft says LazyGraphRAG indexing costs the same as vector RAG and 0.1% of full GraphRAG. — [Microsoft Research blog](https://www.microsoft.com/en-us/research/blog/lazygraphrag/). Dynamic community selection cut global-search query cost by an average of 77%. — [Microsoft Research](https://www.microsoft.com/en-us/research/?p=1101987)

### Inferences
- At hundreds to thousands of short questions, run extraction incrementally on each turn, not as a GraphRAG batch over the whole corpus. After each exchange, ask Claude to name the 1 to 3 concepts touched and to propose typed edges to existing concept nodes, choosing from a small fixed set: prerequisite-of, part-of, example-of, contrasts-with, related. The research above favours a constrained relation vocabulary and few-shot examples.
- Since F1 is about 0.7, treat proposed edges as suggestions. Show them to the learner to confirm, or accept them only after they are corroborated (proposed twice, or backed by embedding similarity). Store a confidence and a source (llm / user / co-occurrence) on each edge.
- Obsidian [[wikilinks]] between concept notes can serve as the edge store that a person can read. SQLite holds the typed edges plus their metadata.

### Gaps
- I didn't retrieve the classical (pre-LLM) prerequisite-learning papers (Liang et al. RefD; Pan et al. 2017 MOOC prerequisite learning), so I have no accuracy numbers for them.
- I found no evaluation of LLM-extracted prerequisite graphs specifically for systems or low-level programming topics.
- I didn't verify GraphRAG's per-token cost figures from a primary source. A blog's figure of about $1,544 vs $1.45 per million tokens is unverified and left out.

## Embeddings for organizing questions: similarity, clustering, maps, local options, pitfalls

### Takeaway
At this scale (≤ a few thousand items), compute embeddings locally with a small model such as EmbeddingGemma (308M parameters) and do exact (brute-force) cosine search, either in sqlite-vec or in plain Python. Indexing or ANN isn't needed. Embeddings are good at proposing "nearby" questions, but they measure surface and semantic similarity, not prerequisite structure. Use them to suggest links and have the LLM or the learner type and confirm the edges. HDBSCAN/BERTopic-style clustering is unreliable on short texts (too many topics, many outliers). Prefer LLM-maintained concept nodes, with clustering as a helper.

### Cited Findings
- **EmbeddingGemma.** It has 308M parameters, a 2K-token context and 768-dimensional output. At release it was the highest-ranking text-only multilingual embedding model under 500M parameters on MTEB, and 8th overall on MTEB(Multilingual, v2). It keeps its lead when truncated to 128 dimensions (Matryoshka) or quantized to 4-bit. — [EmbeddingGemma paper, arXiv 2509.20354](https://arxiv.org/abs/2509.20354); [Hugging Face blog](https://huggingface.co/blog/embeddinggemma)
- **sqlite-vec.** It is a brute-force KNN extension. KNN queries use `WHERE embedding MATCH :q AND k = 10`, and metadata columns can filter inside the KNN query. It supports float, int8 and binary vectors in `vec0` virtual tables. Vectors can also sit in a plain BLOB column and be searched with its distance functions, also by brute force. — [sqlite-vec README (docsearch mirror)](https://docsearch.algolia.com/mcp/docs/repo/asg017/sqlite-vec); [npm README](https://cdn.jsdelivr.net/npm/@photostructure/sqlite-vec@2.1.1/README.md)
- **Alternatives.** Vectorlite (HNSW) claims to be 3x to 100x faster than sqlite-vec with lower recall (self-reported). SQLite has a vec1 ANN extension. — [vectorlite](https://github.com/1yefuwang1/vectorlite); [sqlite.org vec1](https://sqlite.org/vec1/doc/trunk/doc/vec1.md)
- **HDBSCAN on short texts.** On social-media data, HDBSCAN produced far too many overlapping topics. — [arXiv 2509.19365](https://arxiv.org/html/2509.19365v1). BERTopic with HDBSCAN lost coherence on shorter documents and labelled most documents as outliers. Swapping in k-means removed the outliers. — [arXiv 2212.08459](https://arxiv.org/abs/2212.08459v1)
- **min_cluster_size.** Raising it gives fewer, broader topics. — [arXiv 2601.06402](https://arxiv.org/pdf/2601.06402); [arXiv 2601.17658](https://arxiv.org/pdf/2601.17658). Setting it too high relative to the corpus size pulls unrelated documents into clusters. — [arXiv 2403.03819](https://arxiv.org/pdf/2403.03819)
- **Similarity is not conceptual equivalence.** In the ESCO prerequisite study, a model with high token-level BERTScore had the lowest embedding-level conceptual similarity. Surface overlap and conceptual match can come apart. — [arXiv 2507.18479](https://arxiv.org/html/2507.18479v1)

### Inferences
- **Cost at this scale.** 2,000 questions × 768 float32 values is about 6 MB, and a brute-force cosine pass over that takes milliseconds even in pure Python (no numpy needed). sqlite-vec is a convenience, not a requirement. Truncating EmbeddingGemma to 256 or 128 dimensions makes storage trivial.
- **Running it locally.** The server is stdlib-only. Options are (a) a sidecar process (sentence-transformers or Ollama) called over HTTP, or (b) letting Claude assign concepts with no embeddings at all. Embeddings are worth adding mainly for "find related past questions" recall, where LLM tagging misses neighbours it doesn't think to name.
- **Pitfalls specific to this domain.** "Why does my struct have padding?" and "Why does the compiler refuse to vectorize this loop?" share an underlying concept (alignment) but are worded very differently. Two "why is X slow" questions are worded alike but may be unrelated. Cross-cutting links like these should come from concept tags or typed edges, not raw cosine similarity. A hybrid works: take the top-k neighbours from embeddings, then have the LLM label each as {prerequisite-of, part-of, example-of, contrasts-with, unrelated}, and keep only the typed links.
- **Visual map.** Project the embeddings to 2D (UMAP or PCA) and overlay the explicit typed edges, colouring nodes by mastery. With a few hundred nodes, a force-directed layout of the concept graph is probably easier to read than an embedding projection.
- **Clustering.** Use clustering only to suggest groups. Agglomerative clustering or k-means with an LLM naming each cluster is simpler and has no outlier problem at this scale.

### Gaps
- I didn't retrieve MTEB numbers or the parameter count for nomic-embed-text v1.5, or how it is packaged in Ollama.
- I didn't retrieve primary docs for UMAP or sentence-transformers. The specific recommendations above (all-MiniLM-class models, UMAP parameters) are uncited and should be checked.
- I found no benchmark of embedding similarity vs human-judged "conceptual relatedness" for programming or systems questions specifically.

## Memory and agent architectures for an LLM tutor that remembers across sessions

### Takeaway
Four designs are relevant. The generative-agents memory stream gives a simple, proven retrieval score (recency + importance + relevance). MemGPT/Letta treats context as tiered memory that the LLM pages in and out with tool calls. Zep/Graphiti keeps a temporal knowledge graph in which facts have validity periods. A-MEM builds Zettelkasten-style notes that link to each other and update older notes. A-MEM's design maps almost directly onto an Obsidian vault.

### Cited Findings
- **Generative Agents (Park et al. 2023), memory stream.** It is a natural-language log of all experiences. Retrieval score = α_rec·recency + α_imp·importance + α_rel·relevance. Each term is min-max normalized to [0,1], and all α are 1 in the paper's implementation. Recency decays exponentially with a factor of 0.995 per game hour since the memory was last retrieved. Importance is an LLM-assigned integer from 1 to 10, set when the memory is written. Relevance is the cosine similarity between the memory's embedding and the query embedding. — [arXiv 2304.03442 (ar5iv)](https://ar5iv.labs.arxiv.org/html/2304.03442); [PDF](https://arxiv.org/pdf/2304.03442)
- **The importance term is static.** It is set when the memory is written and never revised later. — [MEMOIR, arXiv 2611.07631](https://arxiv.org/pdf/2611.07631)
- **MemGPT (Packer et al. 2023).** "Virtual context management" is modelled on OS memory tiers. The LLM pages information between its context window and external storage using function calls. It was evaluated on document analysis and multi-session chat. — [arXiv 2310.08560](https://arxiv.org/abs/2310.08560v2); [NSF PAR copy](https://par.nsf.gov//servlets/purl/10524107)
- **Zep / Graphiti.** A temporally aware knowledge graph updates without losing information and keeps a timeline of facts and relationships with their validity periods. It is bi-temporal: one timeline orders events and the other orders ingestion. It reportedly beats MemGPT on the DMR benchmark and on LongMemEval (self-reported). Graphiti is open source. — [arXiv 2501.13956](https://arxiv.org/html/2501.13956); [Graphiti GitHub](https://github.com/getzep/graphiti)
- **A-MEM (NeurIPS 2025).** It applies the Zettelkasten method. Each new memory becomes a structured note with a contextual description, keywords and tags, and is linked to related older memories. Adding a memory can update the context and attributes of older ones ("memory evolution"). It beat state-of-the-art baselines across six foundation models (self-reported). — [arXiv 2502.12110](https://arxiv.org/abs/2502.12110v7); [NeurIPS 2025 proceedings](https://proceedings.neurips.cc/paper_files/paper/2025/hash/19909c36f51abc4856b4560aff3d36d6-Abstract-Conference.html)

### Inferences
- **A-MEM maps onto the Obsidian vault.** Make one note per question or concept, with frontmatter (keywords, tags, mastery, last_seen) and [[links]] to related notes. When a new question arrives, Claude writes the note, proposes links, and may append "see also" or update the summaries of older notes. That last step is the "memory evolution".
- **Bi-temporal facts for beliefs.** Zep's validity periods fit misconception tracking well. A record like "learner believed X (valid from t1 to t2), corrected at t2" keeps the history without leaving stale beliefs in context.
- **Retrieval score.** Use Park et al.'s score to choose which past questions go into Claude's context each turn. Replace their static "importance" with something specific to learning, such as low mastery or high error count.
- **Weight on graph neighbours.** A MemGPT-style agentic paging layer is probably overkill, since Claude Code CLI can already read vault files on demand. The useful lesson is to give the model explicit tools such as "search past questions" and "open concept note" instead of stuffing everything into the prompt.

### Gaps
- I didn't verify Letta's current product state (MemGPT's successor) or its numbers on recent memory benchmarks.
- I didn't verify the Zep vs MemGPT benchmark margins from the paper body.

## Choosing what to resurface: combining spaced-repetition due-ness with graph proximity

### Takeaway
I found no off-the-shelf published method that combines due-ness with proximity to the current topic for conversational tutoring. A defensible design comes from combining parts that are each supported: Park et al.'s weighted, normalized score; ConceptKT's finding that conceptually relevant history beats recent history; and a decay or mastery estimate from BKT/PFA or SRS retrievability.

### Cited Findings
- **Additive retrieval score.** Several normalized signals can be added as a weighted sum to rank memories (recency, importance, relevance). — [Park et al. 2023](https://ar5iv.labs.arxiv.org/html/2304.03442)
- **Concept-relevant history helps.** Choosing past interactions by conceptual relevance to the target improved LLM knowledge-tracing predictions. — [ConceptKT, arXiv 2603.24073](https://arxiv.org/html/2603.24073)
- **PFA was designed for choosing practice.** It was designed so a tutor could use it to choose practice adaptively. — [Pavlik et al. 2009](https://digitalcommons.memphis.edu/facpubs/8350)

### Inferences
- **Proposed scoring function** (my synthesis, not from a paper). For each candidate concept or question c, given the current topic t:
  `score(c) = w1·due(c) + w2·proximity(c,t) + w3·(1 − mastery(c)) + w4·is_prereq_of(c,t)`
  where:
  - `due(c)` = 1 − retrievability, from an SRS model (FSRS or SM-2).
  - `proximity(c,t)` = max(cosine similarity of embeddings, 1/(1 + graph hop distance)).
  - `mastery(c)` comes from BKT/PFA.
  - `is_prereq_of(c,t)` boosts weak prerequisites of the current topic. This is the classic ITS move: remediate prerequisites before moving forward.
  - Min-max normalize each term, as Park et al. do, and start with all weights at 1.
- **Two use modes.**
  - "Interleaved resurfacing during the current thread" ranks by proximity + due.
  - "Daily review" ranks mostly by due-ness.
  - This addresses the user's complaint directly. Old questions come back when they are relevant to the current topic, not only on a fixed schedule.
- **Cost.** All of this is cheap: one SQL query plus an in-Python ranking over at most a few thousand rows.

### Gaps
- I found no empirical study that tests combined SRS plus concept-graph proximity scheduling for conversational tutors. The scoring function above is unvalidated.
- I didn't cite FSRS or SM-2 primary sources here (probably covered by a parallel researcher on spaced repetition).
