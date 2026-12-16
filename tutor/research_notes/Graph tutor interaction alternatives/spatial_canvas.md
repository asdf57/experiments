# Spatial / infinite-canvas interfaces for LLM-assisted thinking and learning, and spatial hypertext and sensemaking research, as alternatives to linear chat

Researched 2026-12-16. This file adds to `../Graph based learning tutor design/notes_tools_and_branching_chat.md` and does not repeat Sensecape, CanvasConvo, Mindalogue, Contextify, or ContextBranch.

Evidence labels:
- **[STUDY]**: evaluated with users, with N and design stated.
- **[AUTHOR-INQUIRY]**: design inquiry by the paper's own authors, no external participants.
- **[VENDOR]**: product docs or blog.
- **[USER REPORT]**: forum or review anecdote.
- **[THEORY/OBS]**: classic observational or theoretical HCI.

## Research prototypes that turn LLM answers into diagrams or node-link structures (Graphologue and 2024–2026 canvas-LLM papers)

### Takeaway
Graphologue's full paper shows that streaming LLM text can be reliably turned into a node-link diagram:
- Inline entity and relationship annotation plus a self-correction pass raised relationship F-score from 84.77% to 92.39%.
- Learners valued being able to explore by clicking without writing prompts.
- But full diagrams felt "intimidating", and the evaluation was qualitative only (N=7).

Two newer papers add evidence:
- **VisCanvas (TVCG 2026, N=20, within-subjects against a matched chat baseline).** Canvas and chat had equal workload, with no significant NASA-TLX difference. The canvas was significantly better only for "pursuing multiple directions in parallel". Preference split by task: 14/20 preferred canvas for open-ended work, but 10/20 preferred chat for targeted questions.
- **ChatGraPhT (2025).** Shows multi-root graphs with true merging, but its evidence is author-only.

### Cited Findings

**Graphologue (Jiang, Rayan, Dow, Xia; UIST '23)**

How it builds diagrams:
- GPT-4 (gpt-4-0314) is prompted to answer in fewer than 4 short paragraphs, one diagram each.
- Entities and relations are annotated inline while the text streams, and the client parses the annotations in real time.
- Entity IDs merge co-references into one node.
- Relations are tagged high or low saliency, and only high-saliency relations are shown by default.
- Placeholder nodes stand in for entities that are referenced before they appear.

[arXiv HTML](https://arxiv.org/html/2305.11473v2)

Correction pass:
- After each paragraph the system detects dead-end relations and orphan entities and asks GPT-4 to self-correct.
- Technical evaluation over 50 topics (4,360 words):
  - entity F-score rose from 95.82% to 97.24%
  - relation F-score rose from 84.77% to 92.39%

[arXiv HTML](https://arxiv.org/html/2305.11473v2)

Interactions:
- Hovering a node highlights its source text, and hovering text highlights the matching nodes.
- Per-node "Explain" and "Examples" expansions.
- Collapsing leaves greys out the corresponding text.
- Users drag one node onto another to merge duplicates, or trim wrong nodes.
- Original, Outline, and Summary text views.
- A saliency filter.

[arXiv HTML](https://arxiv.org/html/2305.11473v2)

Studies **[STUDY, qualitative]**:
- Formative study: N=10 ChatGPT users. Evaluation: N=7 experienced users, a 20-minute lecture-preparation task, Likert plus interviews.
- There was **no controlled comparison against chat**.
- Quotes:
  - Text responses were "wordy", and diagrams made it "faster to get the information" (P1).
  - The whole diagram can be "a little intimidating" (P5).
  - Clicking "Examples" means you "don't have to think of another prompt" (P5).
  - The outline view was likened to a "lecture slide" (P2).

[arXiv HTML](https://arxiv.org/html/2305.11473v2)

Graphologue limitations:
- Wrong or missing relations produce misleading diagrams, so users must check the source text.
- Splitting answers into paragraphs causes scrolling.
- Dense diagrams hurt comprehension.
- Diagrams can mismatch the user's mental model.
- GPT-4 latency and some animations were distracting.
- Participants chose topics they already knew.

[arXiv HTML](https://arxiv.org/html/2305.11473v2)

**VisCanvas (Ueno, Danzy, Jiang, Bryan; IEEE TVCG 2026, arXiv 2607.21886)**

Design:
- A node-based LLM canvas for exploratory visualization authoring, with branching, merging, a "Fill Blank" operation between two charts, on-demand suggestions, semantic zoom, and auto-layout.
- Context scoping: there is **no persistent chat session**. "Each operation issues a new LLM call with the relevant graph context explicitly supplied in the prompt", meaning the instruction plus specs from **upstream nodes**.
- The authors note this suits requests to produce or revise a spec, not open-ended multi-turn dialogue.

[arXiv PDF](https://arxiv.org/pdf/2607.21886)

Study **[STUDY]**:
- N=20 computer science graduate students, within-subjects against VisChat, a controlled chat baseline.
- Neither NASA-TLX nor ease ratings differed significantly. Ease: 6.0 for the canvas vs 6.05 for chat, p=0.89.
- The only significant feature rating was "pursue multiple analysis directions simultaneously" (p=0.01).
- "Merging/comparing gave new insights" leaned toward the canvas but was not significant (p=0.07).
- Log counts did not differ significantly:
  - visualization nodes: 8.95 vs 7.95
  - unique variable sets: 7.9 vs 8.4
- Preferences:
  - Open-ended work: mean 5.35/7 toward the canvas, with 14/20 above the midpoint and 11/20 choosing the strongest preference.
  - Targeted tasks: mean 3.8, with 8 preferring the canvas, 10 preferring chat, and 2 neutral.
- Quotes:
  - P9: "VisChat's interface is set up better to explore a single chain of thought."
  - P3: "a better view of where I have been and where I am going. In VisChat I had to scroll."

[arXiv PDF](https://arxiv.org/pdf/2607.21886)

**ChatGraPhT (Kimm & Tan, Swinburne; arXiv 2512.22790)** **[AUTHOR-INQUIRY, preliminary]**

The paper describes three iterations:
1. **ChatGPTree.** A tree in which each branch is a distinct context: "the LLM receives only the dialogue history from a new user prompt back to the original."
2. **ChatBraid.** The tree drawn as a node-link diagram on a pannable, zoomable canvas, where nodes or subgraphs can be moved.
3. **ChatGraPhT.**
   - Supports multiple roots and true merging of branches and separate graphs. Selecting several nodes offers build-from, merge, or edit.
   - Editing an earlier message regenerates everything downstream.
   - A "Graph Agent" converses with the user, and a "Meta Agent" watches the whole canvas and suggests syntheses.

[arXiv PDF](https://arxiv.org/pdf/2512.22790)

ChatGraPhT observations:
- A linear-but-branched tree still felt "procedural".
- Keeping the first prompt visible on the canvas countered the effect where earlier prompts scroll away, "making us, in effect, forget what we discussed".
- Limitations: "large graphs could become unwieldy", and frequent Meta Agent advice caused "cognitive crowding". The node-link diagram "yields diminishing clarity as conversational complexity increases". Chronology was not shown in the graph.
- Proposed fixes: temporal markers and visual grouping of related branches.

[arXiv PDF](https://arxiv.org/pdf/2512.22790)

**"Do Conversational Interfaces Limit Creativity?" (arXiv 2507.08260)** **[STUDY, small; details not verified]**
A node-based system with predefined LLM steps for creative writing, compared against a conversational baseline in a small study. The authors report that the graph-based system supports ideation. I did not read the full text, so N and effect sizes are unverified. — [arXiv PDF](https://arxiv.org/pdf/2507.08260)

### Inferences
- Across VisCanvas and the earlier-noted studies (CanvasConvo, the node-tree study), the pattern is consistent: **a canvas wins for breadth and parallel threads, and chat wins for a single focused chain**. A tutor that mixes Socratic drilling (a focused chain) with wide exploration (a graph) should offer both views over the same data, not replace chat.
- VisCanvas's "no implicit history, explicit upstream context per call" model maps directly onto this app. Each Claude Code CLI call could be built from the node's upstream chain plus explicitly linked nodes, so context is always inspectable.
- Graphologue's technique (inline annotation plus a self-correction pass) is a cheap way to auto-extract concept nodes from tutor answers into the graph. Even so, about 8% relation error remains, so extracted edges should be shown as tentative.
- ChatGraPhT's merge-several-nodes operation is the missing piece CanvasConvo users asked for. For a learner it means "how does alignment relate to vectorization?" taking both nodes as context.

### Gaps
- No 2024–2026 study I found measured **learning outcomes** (retention or transfer tests) for canvas-LLM interfaces. All measured exploration, usability, or preference.
- I did not verify N or results for 2507.08260. I did not search the CHI 2025/2026 proceedings exhaustively, for example for Luminate, Memolet, or Branchat.

## Products: what a node is, how LLM context is scoped, how links are created

### Takeaway
Products use four context-scoping models:
1. **Ancestor chain along edges:** Flowith "chat-first" mode and Obsidian Augmented Canvas.
2. **Explicit selection:** Miro Sidekicks and Heptabase "+"/@ or right-click → New Chat.
3. **Whole board:** Heptabase whole-whiteboard context, and Miro's "in view" claims.
4. **Dataflow along arrows:** tldraw computer.

Links are almost always created by the system when you ask from a node: the response appears as a child joined by an edge. Manual linking is secondary. Almost none of this is backed by published user research; it is vendor documentation.

### Cited Findings

**Obsidian Augmented Canvas plugin [VENDOR/README]**
- Nodes are Obsidian Canvas notes: text, .md files, or PDFs.
- "Ask GPT": the note content is the prompt, and the reply becomes a new note underneath.
- "Ask question": the question text is placed **on the edge label** between the source note and the answer note.
- "The links between notes are used to create the chat history sent to GPT."
- Other actions: "Generate questions", "Create flashcards" for the Spaced Repetition plugin, "Insert relevant questions" from the last X modified files, run a system prompt over a folder, and regenerate the response from the edge menu.
- A debug setting shows the exact messages sent to the model.

[GitHub README](https://github.com/MetaCorp/obsidian-augmented-canvas)

**Flowith [VENDOR + reviews]**
- Every prompt and every reply is a node on an infinite canvas.
- "Chat-first" mode: clicking a node makes it the active context, and all previous nodes in that thread are included automatically.
- "Quote-first" mode: combines outputs from different branches or nodes.
- Hovering an edge reveals a "scissors" action that merges the selected nodes' context into one input.
- Uploaded and generated material accumulates in a "Knowledge Garden" that later nodes can draw on.
- A reviewer notes "a learning curve that pure ChatGPT users underestimate".

[Flowith docs (node interaction)](https://flowith.io/docs/en/canvas/node-interaction); [Flowith blog: Context Playground](https://flowith.io/blog/context-playground); [eesel review](https://www.eesel.ai/blog/en/flowith-review.md). The docs page redirected when fetched, so these details come from search excerpts.

**Heptabase AI chat [VENDOR]**
- Context is added explicitly:
  - "+" beside the chat input, or "@", adds cards, whiteboards, sections, or PDFs
  - selecting a card on the whiteboard and right-clicking gives New Chat
  - selected text can be added with "Add to Chat"
  - a whole whiteboard can be added as context
- Mid-2025 limits: chat initially accepted only note cards. Later updates added chats, messages, images, and PDF cards. AI could not read images or embedded cards inside a card.

[Heptabase: Work with AI](https://wiki.heptabase.com/work-with-ai); [Chat with your whiteboards (2025-07-23)](https://wiki.heptabase.com/newsletters/2025-07-23); [Images/PDF/Chats as context (2025-08-13)](https://wiki.heptabase.com/newsletters/2025-08-13)

**Miro AI / Sidekicks [VENDOR, USER REPORT]**
- Context is whatever board objects you **select** before prompting (stickies, images, frames, and so on).
- Miro claims Sidekicks understand "spatial relationships" between items.
- A 2026 community request says frame membership (child objects of a selected frame) is not visible to Sidekick. This is a user report that the spatial-containment claim is incomplete.
- Clustering stickies by sentiment or keywords is a built-in feature.

[Miro help](https://help.miro.com/hc/articles/30139627329042); [Miro AI](https://miro.com/ai/); [Miro community request](https://community.miro.com/ideas/missing-metadata-for-sidekick-ai-structural-context-required-28340)

**tldraw computer [press/talks]**
- An experimental canvas of "components" (text, image, audio) joined by arrows. Each block's output flows to the next, allowing branching and loops.
- Built with Google on Gemini 2.0 Flash. Sources disagree on 1.5 vs 2.0 at launch.
- A Hacker News commenter: not that different from other graph representations of LLM workflows.

[The Decoder](https://the-decoder.com/tldraw-unveils-experimental-natural-language-computer-powered-by-gemini-2-0/); [AI Engineer talk](https://www.ai.engineer/talks/1C2TdPkj6aQ-tldraw-computer); [HN](https://hn.svelte.dev/item/42469074); [tldraw AI docs](https://tldraw.dev/docs/ai)

### Inferences
- For a learner, the Augmented Canvas model (question as the **edge label**, answer as the child node, history equal to the edge path) is the closest fit to "questions interconnect". Each question literally becomes a link.
- Two scoping modes are worth copying, because the CanvasConvo and Contextify findings show users need to know what the model sees:
  - **ancestor path by default**, as in Flowith chat-first
  - **explicit multi-select or merge** for cross-topic questions, as in Flowith quote-first, Heptabase "+"/@, and ChatGraPhT merge
- Whole-board context (Heptabase, Miro) is convenient, but it blurs "what does it know". The vault already holds topic notes, so whole-topic context should be a summary, not raw nodes.

### Gaps
- No independent user research was found on any of these products' context models. Everything above is vendor documentation or reviews.
- I did not research Kosmik, Scrintal, Napkin, FigJam AI, Smart Connections, ChatGPT canvas, or Claude artifacts within budget, and I make no claims about them.
- The tldraw "make real" and computer pages were not fetched (the blog URL returned 404), so the details are from press only.

## Classic spatial hypertext and sensemaking: what spatial layout does for thinking, and the cost of premature structure

### Takeaway
Thirty years of spatial hypertext and sensemaking work shows:
- People prefer to express relationships **implicitly through position and visual attributes** rather than through explicit typed links.
- Structure should **emerge incrementally**.
- Systems that demand formal structure up front fail because of cognitive overhead, tacit knowledge, premature commitment, and situation-specific schemas.

Andrews et al. found that analysts used large display space as external memory and organized it incrementally. That supports a learner-arranged canvas, where AI *suggests* structure that the learner can see and override.

### Cited Findings

**Spatial hypertext (Marshall & Shipman; VIKI) [THEORY/OBS]**
- Spatial hypertext arose because users of NoteCards, gIBIS, and Aquanet kept relating items by placement and styling instead of the explicit links the tools offered.
- "Users avoided the explicit linking mechanisms in favor of the more implicit expression of relationships."
- Proximity carries meaning and ambiguity: "placement of a node close but not quite with others can imply some indecision". This is "constructive ambiguity", which the authors say helps analysis.
- Visual languages co-evolve with understanding. For example, color first marks usefulness, then later encodes domain content.
- Predefined-type systems like Aquanet "make the overhead for making such changes in mid-task overwhelming".
- VIKI's **spatial parser** recognizes lists, stacks, and composites, so implicit layout can be turned into explicit structure.
- In shared spaces, larger groups produced more visual structure and followed it more strictly.
- Limitations: scarce screen space (VIKI used a fisheye view), and implicit layouts are hard to map to and from explicit link models.

[Shipman: Spatial Hypertext, an Alternative to Navigational and Semantic Links](https://people.engr.tamu.edu/shipman/spatialhypertext.html); [VIKI ECHT'94 abstract](https://people.engr.tamu.edu/shipman/abstracts/echt94-abstract.html)

**"Formality Considered Harmful" (Shipman & Marshall, CSCW journal 1999) [THEORY/OBS]**

Four problems with demanding formal structure:
1. **Cognitive overhead.** "formalisms are difficult for people to use often because of the many extra steps required to specify anything." A Xerox interest-profile service was discontinued because defining interests took more effort than the service was worth.
2. **Tacit knowledge.** Users cannot articulate what they know. Design students struggled to produce IBIS argumentation even though their natural talk followed that structure.
3. **Premature structure.** Users defer filing: "You don't want to put it away because that way you'll never come across it again."
4. **Situational structure.** IBIS users disagreed on whether an item was an issue or an argument.

Systems evidence:
- NoteCards users struggled with chunk size, naming, and filing.
- Typed link semantics were used inconsistently.

Design directions:
- Require only essential formality.
- Let systems **infer structure from informal patterns in text or space**. Occasional wrong inferences are acceptable if they are visible.
- Use **incremental formalization**.
- Treat suggested formalizations as prompts that surface tacit knowledge.

[Formality Considered Harmful (HTML)](https://people.engr.tamu.edu/shipman/formality-paper/harmful.html)

**"Space to Think" (Andrews, Endert, North; CHI 2010) [STUDY, observational]**
- Analysts were observed solving an analytic problem on a prototype large, high-resolution display, and the paper proposes design criteria for sensemaking tools. The abstract states "Space supports human cognitive abilities in a myriad of ways."
- Secondary sources summarize the findings:
  - analysts used the space as externalized memory
  - they structured information incrementally as their understanding grew
  - the display became a "cognitive partner"

[PNNL abstract](https://www.pnnl.gov/publications/space-think-large-high-resolution-displays-sensemaking); [DOI](https://dx.doi.org/10.1145/1753326.1753336); [VT handle (Andrews dissertation/paper)](https://vtechworks.lib.vt.edu/handle/10919/28776). The full text was too large to fetch, so N and the specific design criteria are unverified.

**Pirolli & Card sensemaking model (2005) [THEORY]**
- Two loops:
  - a **foraging loop**, which moves from external data to a "shoebox", then to an "evidence file"
  - a **sensemaking loop**, which moves from schema to hypotheses and then to a presentation or story
- Movement runs both bottom-up and top-down. Analysts re-organize foraged information into structured forms (schematization) to reason.
- Stage labels come from secondary sources, since the original was not fetched.

[UNH VTDP summary](https://vislab-ccom.unh.edu/VTDP_web_pages/VTDP_Sensemaking.html); [Stony Brook course reading](https://www3.cs.stonybrook.edu/~mueller/teaching/cse591_visAnalytics/sensemaking.pdf); [Stasko et al. IEEE Computer 2013](https://faculty.cc.gatech.edu/~stasko/papers/computer13-intell.pdf)

### Inferences
- For a learner, the "shoebox, evidence file, schema" progression maps to three stages:
  - raw Q&A nodes (the shoebox)
  - questions pinned to a topic area (the evidence file)
  - a learner-drawn or AI-suggested concept map with typed relations (the schema)
- The tutor's existing session notes and 0–5 skill map are the "story" stage.
- "Formality considered harmful" argues **against** requiring the learner to type edges ("prerequisite of", "contrasts with") at question time. Instead, let proximity and clustering on the canvas be the default signal, and have the LLM *propose* typed edges (VIKI-parser style) for the learner to accept. This matches the earlier inference that auto-links should be suggestions.
- Constructive ambiguity matters for learners. "I think strict aliasing is related to alignment but I'm not sure" is exactly a node placed "close but not quite". Proximity-based context lets the tutor exploit that without forcing commitment.

### Gaps
- No modern controlled study compares implicit spatial relations with explicit links for **learning** with an LLM.
- The specific Space to Think design criteria and N were not verified from full text.

## Failure modes: layout burden, hairballs, losing the reasoning, effort cost, pen-tablet use

### Takeaway
Failure modes recur across new and old work:
- **Scale.** Graphs become "unwieldy" and lose clarity as they grow (ChatGraPhT). Full diagrams are "intimidating" (Graphologue). Screen space runs short (VIKI).
- **Effort and learning curve.** Chat is preferred for single-chain work (VisCanvas). Mindalogue measured higher effort.
- **Chronology and reasoning loss.** A graph hides the order of moves (ChatGraPhT).
- **Over-eager AI.** "Cognitive crowding" (ChatGraPhT).
- **Wrong auto-extracted relations.** Graphologue; Mindalogue.

I found no direct evidence on pen-tablet use of LLM canvases.

### Cited Findings
- **Scale and clutter.**
  - "large graphs could become unwieldy"; the node-link diagram "yields diminishing clarity as conversational complexity increases". — [ChatGraPhT](https://arxiv.org/pdf/2512.22790)
  - The full diagram is "a little intimidating", and denser diagrams hurt comprehension. — [Graphologue](https://arxiv.org/html/2305.11473v2)
  - Scarce screen space. — [Shipman spatial hypertext](https://people.engr.tamu.edu/shipman/spatialhypertext.html)
- **Losing the conversation's reasoning and chronology.**
  - In ChatGraPhT, chronology appeared only in the Meta Agent dialogue, "not explicitly detailed elsewhere in the interface". Temporal markers are proposed. — [ChatGraPhT](https://arxiv.org/pdf/2512.22790)
  - Graphologue keeps text and diagram bidirectionally linked, so the prose reasoning is never discarded. — [Graphologue](https://arxiv.org/html/2305.11473v2)
- **Effort and familiarity costs.**
  - VisCanvas participants preferred chat for "lower interaction overhead, more familiar interaction style, and lower learning curve". — [VisCanvas](https://arxiv.org/pdf/2607.21886)
  - Flowith reviewers note an underestimated learning curve. — [eesel review](https://www.eesel.ai/blog/en/flowith-review.md)
  - Formal structure carries a cognitive overhead. — [Formality Considered Harmful](https://people.engr.tamu.edu/shipman/formality-paper/harmful.html)
- **Layout maintenance.**
  - VisCanvas uses automatic layout on every node add. Users wanted lockable, manually toggled zoom levels. — [VisCanvas](https://arxiv.org/pdf/2607.21886)
  - Changing visual schemes mid-task is costly in typed systems. — [Shipman](https://people.engr.tamu.edu/shipman/spatialhypertext.html)
- **AI over-intervention.** Frequent Meta Agent advice caused "cognitive crowding" and "a sense of interruption". — [ChatGraPhT](https://arxiv.org/pdf/2512.22790)
- **Wrong relations.** Even after correction, relation F-score was 92.39%, and wrong links mislead users. — [Graphologue](https://arxiv.org/html/2305.11473v2)

### Inferences
- Mitigations implied by the sources:
  - default to a **local neighborhood** with semantic zoom
  - auto-layout new AI nodes near their parent, but **never move learner-placed nodes**
  - keep a **timeline/chronology strip** alongside the graph
  - keep the full prose answer attached to every node
  - AI suggestions on demand, not continuous
- Pen-tablet: the learner already inks on the whiteboard, which uses perfect-freehand and pointer prediction. Handwriting a question next to an existing node is a natural "implicit relation by proximity" gesture, in VIKI's sense. This is an inference, not evidence.

### Gaps
- I found **no study of LLM canvas or node interfaces on pen tablets or mobile**. Every study I reviewed used desktop and mouse. Not searched within budget: pen-specific HCI work on sketch-based concept mapping, and tablet ergonomics for pan/zoom.

## Application to this app: could the existing whiteboard become the canvas, and context scoping by proximity or links

### Takeaway
The existing whiteboard is a plausible substrate, with three caveats:
- It is per-session and stores shapes in `whiteboard.json`.
- Its own code comment says it is "never sent to the tutor".
- It is a pen-ink scratch pad with no node or edge model.

The evidence-backed design is a hybrid of four pieces:
1. Keep chat for the focused Socratic chain.
2. Add question and answer "cards" as canvas objects.
3. Scope context by **ancestor path by default, plus explicit selection or merge**.
4. Use **spatial proximity and clusters only as AI-suggested links** (incremental formalization), never as silent context.

### Cited Findings (about the app, from local code)
- `index.html` line 586: "whiteboard: the learner's scratch pad, never sent to the tutor". It is saved as `<workspace>/whiteboard.json` (shapes) plus `whiteboard.png`. Ink uses perfect-freehand with pressure and pointer prediction. The server's `save_board` writes both files, and the session note embeds the PNG. — local files `/home/archusr/dev/experiments/tutor/index.html`, `/home/archusr/dev/experiments/tutor/server.py`
- External patterns that apply:
  - Ancestor-path context. — [Flowith](https://flowith.io/blog/context-playground); [Augmented Canvas](https://github.com/MetaCorp/obsidian-augmented-canvas)
  - Explicit upstream context per call with no hidden history. — [VisCanvas](https://arxiv.org/pdf/2607.21886)
  - Multi-node merge. — [ChatGraPhT](https://arxiv.org/pdf/2512.22790)
  - The question stored as the edge label. — [Augmented Canvas](https://github.com/MetaCorp/obsidian-augmented-canvas)
  - Flashcards generated from canvas nodes. — [Augmented Canvas](https://github.com/MetaCorp/obsidian-augmented-canvas)
  - Implicit spatial structure, inferred by a parser. — [Shipman](https://people.engr.tamu.edu/shipman/spatialhypertext.html)

### Inferences (design proposals, not evidence)
1. **Board scope.** Promote the whiteboard from per-session to a per-topic or global board stored beside the vault. Obsidian Canvas's `.canvas` JSON is a candidate format, so Augmented Canvas-style tools and Obsidian can open it.
2. **New object types alongside ink strokes.**
   - `card` objects: question, answer summary, link to the full turn in SQLite.
   - `edge` objects: label = the question or relation, with status `suggested` or `accepted`.
   - Ink strays near cards stay as annotations.
3. **Context assembly per question**, sent to the Claude Code CLI:
   - **Default:** the ancestor path of the card being asked from, plus the linked topic-note summary.
   - **Explicit:** lasso or multi-select several cards, then "ask across", which is a merge.
   - **Proximity:** cards within a radius or the same cluster are *offered* as context chips the learner toggles. They are never included silently, since the earlier "what does the branch know" findings apply.
4. **Chat stays primary.**
   - Each chat turn auto-creates a card placed near its parent (auto-layout only for AI-created cards).
   - The canvas is opened for overview, revisiting, and cross-linking.
   - This follows the VisCanvas and CanvasConvo split.
5. **Incremental formalization loop.** Periodically, and on demand, the LLM proposes typed edges and clusters (prerequisite, contrasts-with, example-of) from proximity and content, VIKI-parser style. Accepted edges become wikilinks in the vault and can feed the spaced-review items.
6. **Guardrails against known failures:**
   - neighborhood view by default
   - semantic zoom: keywords, then summary, then full answer
   - a chronology strip
   - AI suggestions only on request
   - auto-extracted concept nodes (Graphologue-style) marked tentative

### Gaps
- It is untested whether the learner would actually arrange cards by hand. The VIKI and Space to Think evidence comes from analysts and researchers, not learners using LLMs.
- No evidence was found on whether proximity-based context improves LLM answer quality compared with explicit links.
- The effort and performance cost of mixing many cards with pressure-ink rendering in the current single-canvas renderer has not been assessed.
