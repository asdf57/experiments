# Networked-note tools and non-linear (branching/tree/canvas/graph) LLM chat interfaces as models for a learning app

Researched 2026-12-16. Evidence labels: **[STUDY]** = evaluated in a user study; **[VENDOR]** = product or company claim; **[USER REPORT]** = forum or press anecdote; **[OPINION]** = commentary.

## Networked note tools: how ideas link vs stay separate, and whether graph views help

### Takeaway
Networked note tools link ideas through backlinks or block references, typed tags (Tana), and reusable cards placed on several whiteboards (Heptabase). Users report that the global graph view grows into a hairball that "you can't actually do anything with". What helps is local or neighborhood graphs, filtered and saved graph views, and user-arranged spatial boards. Heptabase's founder argues the whiteboard's value is preserving thinking context, not visualization itself. I found no controlled study showing graph views improve learning.

### Cited Findings
- **Obsidian graph view, user reports [USER REPORT].** In the forum thread "What's the point of the graph view?" (about 19 replies), sentiment splits roughly evenly between positive and negative.
  - Positive users rely on the local graph, filter searches, saved/bookmarked filtered graphs, color groups, and plugins (ExcaliBrain, Persistent Graph). One uses it to spot untagged notes, which form an "outer ring". Another uses it "to see where I am" in a topic.
  - Complaints:
    - "the position of each note changes on every load"
    - "You can't pin nodes on the default graph"
    - no directional flow
    - "you can't actually do anything with it" / it only says "hey look at this!"
    - "spending more time tweaking the graph criteria than optimizing my vault"
    - non-visual thinkers disabled it.

  [Obsidian forum](https://forum.obsidian.md/t/whats-the-point-of-the-graph-view-how-are-you-using-it/71316)
- **Global graph at scale [USER REPORT].** A user says they "only use the local graph view, because the full graph has become completely useless as the number of notes has grown", and that the graph cannot type or label relationships. — [Obsidian forum search results](https://forum.obsidian.md/t/how-do-you-use-the-graph-view/2785); a counter-post argues the criticism reflects lack of know-how, e.g. using `-path:` filters to exclude notes — [Obsidian forum: "You All Say the Graph Is Useless"](https://forum.obsidian.md/t/you-all-say-the-graph-is-useless-let-me-show-you-how-to-use-it/116738)
- **Graph performance [USER REPORT].** Graph rendering breaks down on very large vaults. One user could only display about 29k notes after deleting 100k. — [Obsidian forum](https://forum.obsidian.md/t/obsidian-graph-view-doesnt-work-for-a-large-vault/106287.md)
- **Heptabase [VENDOR/OPINION].**
  - A card can appear on multiple whiteboards at once, and whiteboards are one app layer over a shared card database. This is how an idea can be both linked into several contexts and kept as one unit. — [Heptabase wiki: The Knowledge Lifecycle](https://wiki.heptabase.com/the-knowledge-lifecycle)
  - Co-founder Alan Chan argues the whiteboard's purpose is preserving thinking context, with visualization only a means to that end. He also argues learners' biggest problem is lack of context connecting knowledge, not lack of knowledge. — [Heptabase wiki: The Roadmap](https://wiki.heptabase.com/the-roadmap)
  - Chan's own workflow: one whiteboard per large topic, with many cards only a couple of sentences long, later merged into an article as cards accumulate. — [Heptabase founder's demo](https://wiki.heptabase.com/how-Heptabases-founder-use-Heptabase-for-learning); [NessLabs interview](https://nesslabs.com/heptabase-featured-tool)
- **Roam, Logseq, Tana, RemNote [VENDOR / third-party comparison].** Treat these sources as directional.
  - Roam originated block references, i.e. transclusion of a single bullet elsewhere.
  - Logseq is the open-source Roam-like tool, with block references, daily notes, graph view, and built-in flashcards.
  - Tana replaces freeform backlinks with "supertags" that give nodes a schema, so tagged nodes inherit fields.
  - RemNote turns notes into spaced-repetition flashcards by default and targets students. Roam has no flashcards.

  [Fabric comparison](https://fabric.so/comparison/logseq-vs-roam-research); [Ponder: Tana vs Roam](https://ponder.ing/blog/tana-vs-roam-research); [RemNote vs Roam (vendor page)](https://www.remnote.com/roam-research)

### Inferences
- The tutor already has an Obsidian vault with wikilinks, so it already has Obsidian's linking model. The missing piece is an actionable, local view, not a global graph.
- The strongest user-reported pattern is to show the neighborhood of the current question or concept, with stable, pinnable positions.
- Heptabase's "same card on multiple boards" model maps well to questions that belong to several topics, e.g. one question card on both "cache lines" and "vectorization" boards.
- Typed relations (Tana supertags) could let the tutor distinguish edge types such as "prerequisite of", "example of", and "contrasts with". Untyped Obsidian edges cannot express this, which is a stated complaint.
- RemNote shows that links and spaced-repetition items can live in the same unit, which matches the existing 0-5 skill map plus review.

### Gaps
- I found no peer-reviewed study measuring learning outcomes from graph views or backlinks in PKM tools.
- I did not fetch primary Kosmik or Tana docs, or Zettelkasten sources (Luhmann, Ahrens), within budget, so no cited claims are given for them.
- I found no data on what fraction of Obsidian users use the graph view regularly.

## Branching and non-linear LLM chat UIs: designs and user-study findings

### Takeaway
Several user studies (UIST 2023 through arXiv 2026) consistently find that tree or canvas structures help people revisit earlier material, keep an overview, and explore more concepts:
- Sensecape: N=12, revisits 12.8 vs 0.7 and concepts explored 68.3 vs 22.8, both significant.
- CanvasConvo: 5-day field study, N=24, 96% said they could maintain an overview.

The same studies find costs: higher learning effort, users unsure "what the branch knows", the overhead of switching between chat and canvas, and getting lost in dense node networks. Chat remains the default input mode, and the canvas is used selectively for overview and revisiting.

### Cited Findings
- **Sensecape (Suh, Min, Palani, Xia; UIST '23) [STUDY].**
  - Design:
    - Canvas view plus a pseudo-3D hierarchy view of nested canvases representing levels of abstraction.
    - An "expand bar" on each node offers Prompt, Explain, Questions, and Subtopics, which use the node's own text as the prompt.
    - Semantic zoom re-renders each LLM response as All, Lines, Summary, or Keywords as the user zooms out. The LLM is re-prompted to produce each level.
    - "Semantic dive": double-click a node to carry it into a new lower-level canvas with suggested subtopics.
  - Study: within-subjects, N=12, against a baseline of chat plus canvas without the hierarchy view. Results with Sensecape:
    - more hierarchy levels (M=4.3 vs 2.6, p=0.02)
    - more revisits to earlier information (M=12.8 vs 0.7, p<0.01)
    - more concepts explored (68.3 vs 22.8, p=0.01)
    - similar numbers of prompts (7.3 vs 5.8, n.s.), nodes, and connections.
  - Ten of 12 participants actively used the hierarchy view, about 6.3 visits per session.
  - P9 noted a trade-off: diving "might also cost your cognitive load and attention."

  [arXiv 2305.11483](https://arxiv.org/abs/2305.11483v2); [PDF](https://hci.ucsd.edu/papers/sensecape.pdf)
- **Graphologue (Jiang, Rayan, Dow, Xia; UIST '23) [STUDY, small].** Converts LLM text responses into node-link diagrams in real time. Seven experienced LLM users said it helped them grasp key concepts and their connections while keeping diagram complexity under control. — [arXiv 2305.11473](https://arxiv.org/abs/2305.11473v2)
- **Mindalogue (arXiv 2410.10570, 2024) [STUDY].**
  - Formative study (N=11) found four problems with linear chat for learning:
    - finding information in long conversations requires repeated scrolling, and cross-topic questions are awkward
    - answers are broad but shallow
    - plain text hides multi-level structure
    - users want structuring and information management.
  - Design: responses become mind-map nodes. Exploring a node passes the parent node's content as context, so context is inherited along the path. Per-node Explain, Examples, and Explore actions.
  - Evaluation: within-subjects, N=16, against a linear ChatGPT-4o-based system.
    - Higher satisfaction (p=0.033), but learning effort significantly favored the linear baseline (p=0.008).
    - Tasks took longer (10.16 vs 7.78 min) with more actions.
  - Limitations: steeper learning curve, users got lost in dense node networks, the LLM sometimes generated incorrect relationships between nodes, and redundant content.

  [arXiv 2410.10570](https://arxiv.org/html/2410.10570v1)
- **CanvasConvo (arXiv 2605.15848, May 2026) [STUDY, field].**
  - Design: linear chat plus an auto-derived canvas (React Flow) kept in sync. Users branch from any message, and the branch copies the history up to that point. Branches appear in a sidebar, as chat badges, and as labeled canvas zones with auto-summaries. There is a timeline, four semantic zoom levels (Cluster, Minimal, Compact, Full), a minimap, search, and sticky notes.
  - The conversation is a tree, so it "supported divergence but not merging."
  - Study: 5-day field deployment, N=24.
    - SUS 78.9; NASA-TLX overall 2.79.
    - 96% could maintain an overview; 96% found it easy to revisit earlier parts; 91% could track ideas; 83% felt supported in managing multiple directions.
    - Logs: 79 branches (about 3.3 per participant), maximum depth 2. Event share was chat 47%, canvas 28%, sidebar 11%.
  - Qualitative findings:
    - Chat stayed the default for quick interaction, while the canvas was used for overview, revisiting, and alternatives.
    - Some users kept scrolling out of habit, and some found switching views confusing.
    - P23: "I didn't know what the branch knows and what it doesn't know."
    - Comparing and integrating outcomes across branches was hard, and a participant asked for merging.

  [arXiv 2605.15848](https://arxiv.org/html/2605.15848)
- **Contextify (arXiv 2604.07121, Apr 2026) [STUDY, exploratory N=6].**
  - Design: chat with a synced "Context Map" tree. Each message is a context unit that can be activated or deactivated.
    - A sub-thread inherits the mainline up to its branch anchor, and parallel paths are isolated from each other.
    - Users can Include/Exclude units manually.
    - Selected units can be extracted into reusable summaries ("capsules") shown above the input.
    - Background agents suggest branching or returning and write path-transition summaries.
  - Findings:
    - Three mental models emerged: mainline curation, parallel exploration, and delegating structure to the AI.
    - Users forgot to branch unless prompted.
    - Users valued seeing which information is inside the context window.
    - Branching from a whole response was too coarse.
    - Constant AI suggestions were disruptive, and an overly proactive AI risks leaving users with an "empty head".
    - Users wanted states beyond include/exclude, such as "freeze" or "set aside".
    - SUS 72.

  [arXiv 2604.07121](https://arxiv.org/html/2604.07121)
- **Node-tree vs chatbot (arXiv 2510.06457, 2025) [STUDY, abstract-level only].** Between-subjects, N=20 business users. Linear chat supported step-by-step queries better, while the node-tree interface supported brainstorming better. — [arXiv 2510.06457](https://arxiv.org/html/2510.06457v1)
- **ContextBranch (arXiv 2512.13914, Dec 2025) [EVAL, not a human study].** Version-control-style branching for LLM conversations. Across 30 scenarios, branching improved response quality by 2.5% overall, with large effects on focus and context awareness, and cut context size by 58.1%. — [arXiv 2512.13914](https://arxiv.org/html/2512.13914v1)
- **ChatGPT "Branch in new chat" [VENDOR/PRESS].** Launched around September 2025. From any message, More actions → "Branch in new chat" forks a new chat with all prior context, leaving the original intact. Users on the OpenAI forum still request a navigable conversation tree within one chat. — [TechRadar](https://www.techradar.com/ai-platforms-assistants/chatgpt/chatgpt-has-added-a-great-new-feature-and-its-one-i-know-ill-be-using-a-lot); [OpenAI community request](https://community.openai.com/t/feature-request-a-navigable-conversation-tree-within-the-same-chat/1393926)
- **Loom (Reynolds and McDonell, 2021) [OPINION/tool].** A "multiversal tree writing interface" that generates N completions per node so the user can choose which branches to continue, with a "block multiverse" view. It is aimed at base-model text generation rather than Q&A. — [socketteer/loom GitHub](https://github.com/socketteer/loom); [OpenLoom standardization effort](https://rocketbro.github.io/projects/openloom)
- **RabbitHoles AI, now Slashspace [VENDOR].** A desktop infinite canvas where each node is a conversation that can branch. PDFs, websites, and images can be linked as source nodes, and chats export to Markdown or JSON. A Product Hunt commenter contrasted it with ChatGPT branching being "only up and down or a new chat". — [Peerlist](https://peerlist.io/praneethpike/project/rabbitholes-ai--infinite-canvas-for-ai-chat); [AlternativeTo](https://alternativeto.net/software/rabbitholes-ai/about)

### Inferences
- The evidence favors a hybrid of chat input plus a synced map, not a canvas-only UI. In CanvasConvo, users kept chat as the main mode and used the map for overview and revisiting, and the measured benefit in Sensecape was revisiting.
- Branch context must be legible. CanvasConvo's "what does the branch know" confusion and Contextify's "see what's in context" finding suggest the tutor should show, per question node, which ancestor notes and skills are loaded.
- Mindalogue's significantly higher learning effort warns that structure adds work. The tutor should build the graph automatically (the learner just asks) and let the learner correct it, rather than requiring manual node management.
- LLM-generated edges can be wrong (Mindalogue), so auto-links between questions should be shown as suggestions with a confidence level or as editable.

### Gaps
- No public primary source found for Claude.ai's edit-branching behavior (editing a prior message creates sibling versions with < > navigation). This is from general knowledge, not verified here.
- Not researched within budget: tldraw "make real"/computer, Flowith, Branchat (Li et al. 2026), Luminate, Memolet.
- None of these studies measured learning retention, e.g. delayed tests. They measured exploration, structure, and usability.

## Mechanisms for keeping open questions and tangents

### Takeaway
I found no research specifically on "parking lot" question queues in LLM tutoring. However, many OpenAI community feature requests ask for the same thing: temporary side threads or a side-question panel whose content stays out of the main context unless merged back, ideally with a one-line summary returned to the main thread. Contextify's "capsules" and transition summaries, and CanvasConvo's auto-summarized branch zones, are the closest evaluated implementations.

### Cited Findings
- **Side-thread requests [USER REPORT].** Users ask for side threads for exploratory learning so they don't derail the main thread or lose their place. They want a side-question panel for study sessions whose answers stay out of main context, with options to close, save separately, or "add to main chat". — [OpenAI community: threaded/nested conversations for exploratory learning](https://community.openai.com/t/feature-request-threaded-nested-conversations-for-exploratory-learning/1240803); [Temporary side questions without affecting main context](https://community.openai.com/t/feature-request-temporary-side-questions-without-affecting-main-chat-context/1395865); [Sidebar for clarifications and tangents](https://community.openai.com/t/sidebar-for-clarifications-and-tangents-to-main-conversation/1003058)
- **Summary-back proposal [USER REPORT].** One proposal has the side thread produce a one-sentence summary that joins the main context, while the full clarification stays collapsed. — [OpenAI community: inline side threads](https://community.openai.com/t/feature-request-inline-side-threads-nested-conversations/1398389)
- **Evaluated precedents [STUDY].**
  - Contextify extracts selected units into "capsules" above the input and writes path-transition summaries. Users wanted a "set aside" state. — [arXiv 2604.07121](https://arxiv.org/html/2604.07121)
  - CanvasConvo users "resumed abandoned paths" via the sidebar and timeline. — [arXiv 2605.15848](https://arxiv.org/html/2605.15848)
- **Generated questions as navigation [STUDY].** Sensecape's "Questions" expand action was used rarely (0.41 times per session). Even so, P3 said the generated questions gave "an overview on the topic." — [Sensecape PDF](https://hci.ucsd.edu/papers/sensecape.pdf)

### Inferences
- A tutor design could keep an explicit open-question queue per topic node. Each tangent becomes a child node holding a status (open, answered, or parked), and its summary returns to the parent when resolved.

### Gaps
- No tutoring-specific research on question tracking (e.g. AutoTutor or ITS literature on learner-question logs) was found in this pass.

## Concrete patterns: context sharing and isolation, merge and summarize, keeping the map navigable

### Takeaway
Most systems inherit context down a path and isolate siblings:
- **Inheritance down the path:** CanvasConvo copies history to the branch point, Mindalogue passes the parent node, and Contextify uses the mainline to the anchor.
- **Merging is mostly absent and requested:** CanvasConvo explicitly lacks it.
- **Navigability as the map grows** comes from semantic zoom (LLM-generated multi-resolution summaries), nested canvases or hierarchy, clustering, minimap, search, timeline, and local rather than global graphs.

### Cited Findings
- **Context inheritance.**
  - CanvasConvo: a branch copies history up to the branch point, with no merging. — [arXiv 2605.15848](https://arxiv.org/html/2605.15848)
  - Mindalogue: the parent node's content is passed when exploring a child. — [arXiv 2410.10570](https://arxiv.org/html/2410.10570v1)
  - Contextify: a sub-thread inherits the mainline to its anchor, parallel paths are isolated, there is a manual include/exclude override, and continuing from a mid-sequence node truncates later content. — [arXiv 2604.07121](https://arxiv.org/html/2604.07121)
  - Sensecape: each node's text becomes the prompt via the expand bar. — [Sensecape PDF](https://hci.ucsd.edu/papers/sensecape.pdf)
- **Isolation pays off in model quality.** Branching cut context size by 58.1% and improved focus and context-awareness scores. — [ContextBranch arXiv 2512.13914](https://arxiv.org/html/2512.13914v1)
- **Merge and summarize.**
  - Contextify has extraction into summary "capsules" and a Memory agent that writes path-transition summaries. — [arXiv 2604.07121](https://arxiv.org/html/2604.07121)
  - CanvasConvo has auto-generated branch summaries and tags, but participants struggled to integrate results across branches. — [arXiv 2605.15848](https://arxiv.org/html/2605.15848)
  - Heptabase's founder merges accumulated small cards into an article. — [Heptabase founder demo](https://wiki.heptabase.com/how-Heptabases-founder-use-Heptabase-for-learning)
- **Navigability.**
  - Semantic zoom and semantic dive into nested canvases: 12.6 and 6.6 uses per session, rated helpful. — [Sensecape PDF](https://hci.ucsd.edu/papers/sensecape.pdf)
  - Cluster, Minimal, Compact, and Full zoom levels, plus minimap, search, and timeline (881 zoom events across 24 users). — [CanvasConvo](https://arxiv.org/html/2605.15848)
  - Local graph, saved filters, and pinning requests. — [Obsidian forum](https://forum.obsidian.md/t/whats-the-point-of-the-graph-view-how-are-you-using-it/71316)

### Inferences
- A pattern set for the tutor:
  1. Each question is a node. By default it inherits its ancestor path plus the linked topic-note summaries, and siblings stay isolated.
  2. A visible "context chips" list per node shows what the model sees.
  3. Resolving a tangent writes a one-line summary back to the parent and to the topic note in the vault.
  4. Cross-links between questions come from shared skills or concepts and are shown as suggestions.
  5. The map view defaults to the current node's neighborhood, with semantic zoom (keywords → summary → full) and a hierarchy of topic → subtopic → questions.

### Gaps
- No study compares merge strategies (summary vs full transcript vs selective units) for learning.
- No study covers long-term (months) navigability of an LLM question graph. The longest was CanvasConvo's 5 days.
