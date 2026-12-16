# Multi-thread / multi-agent AI interaction and map/zoom navigation as alternatives to a single linear tutor chat

Scope note: about 20 search/fetch calls. Most claims come from search-result snippets or abstracts, not full papers. Where I read the paper or page itself, I say so. Vendor features change quickly, so check the help pages before building on any vendor detail.

## (A1) Persistent topic spaces in commercial assistants: how context and memory are shared across chats

### Takeaway
The main vendors have all settled on the same pattern: a container (Project/Space/Gem) holding instructions, files and a set of chats, with optional cross-chat recall scoped to that container. None of them shows chats as a graph, and none links chats to each other explicitly. Cross-chat recall is retrieval or summarised memory, not a merge of full context, and users say it is unreliable for exact recall.

### Cited Findings
- ChatGPT Projects: with project-only memory, chats can reference other conversations in the same project. They cannot reference chats outside it, and outside chats cannot reference into it. This needs "Reference saved memories" and "Reference chat history" turned on. — [OpenAI Help: Projects in ChatGPT](https://help-lb.openai.com/en/articles/10169521-projects-in-chatgpt); [OpenAI Academy: Projects](https://openai.com/academy/projects); [TechRadar on project-only memory](https://www.techradar.com/ai-platforms-assistants/chatgpt/chatgpt-project-only-memory-is-live-and-it-might-change-how-you-work-with-ai)
- ChatGPT has two separate memory types: "saved memories" and "reference chat history". Deleting a chat does not delete a saved memory taken from it. If chat-history reference is turned off, what was remembered from past chats is deleted within 30 days. — [OpenAI Memory FAQ](https://help.openai.com/en/articles/8590148-memory-faq); [OpenAI blog: memory and new controls](https://openai.com/blog/memory-and-new-controls-for-chatgpt)
- "Reference all past conversations" launched on April 10, 2025. — [OpenAI community thread](https://community.openai.com/t/chatgpt-can-now-reference-all-past-conversations-april-10-2025/1229453?page=4)
- User reports (opinion, not official): ChatGPT cannot reliably search the full text of project chats, quote passages or cite which chat something came from. "Projects are containers, not archives. Large projects need retrieval." — [OpenAI community](https://community.openai.com/t/projects-are-containers-not-archives-large-projects-need-retrieval-not-just-memory/1383739); [community: cross-reference chats](https://community.openai.com/t/what-s-the-point-of-projects-if-they-can-t-cross-reference-chats-big-untapped-potential/1073347?page=2); [feature request: transparent project memory](https://community.openai.com/t/feature-request-make-project-memory-transparent-searchable-and-user-controlled/1385159)
- A user feature request asks for branching conversations for long-term learning, which is the same need this learner has. — [OpenAI community: Branching conversations for long-term learning](https://community.openai.com/t/branching-conversations-for-long-term-learning-and-projects/1385388)
- Claude: chat search covers chats outside projects. Inside a project, search is limited to that project. A project uses its own memory plus account memory, never memory from other projects, and "Use account memory" can be switched off per project to isolate it. Incognito chats are excluded. Help-centre versions disagree about which plans have it. — [Claude Help: chat search and memory](https://support.claude.com/en/articles/11817273-use-claudes-chat-search-and-memory-to-build-on-previous-context)
- Perplexity Spaces (reported renamed "Projects" in July 2026, per a secondary source) have per-space instructions, files and threads. The instructions apply to every new thread in the space. — [Perplexity Help: What are Spaces](https://intercom.help/perplexity-ai/en/articles/10352961-what-are-spaces); [UF library FAQ](https://answers.businesslibrary.uflib.ufl.edu/genai/faq/427782)
- Gemini Gems hold custom instructions and "Knowledge" files. They have no per-Gem thread container like Spaces. — [Google: Use Gems](https://support.google.com/gemini/answer/15146780); [Workspace Updates, Nov 2024](https://workspaceupdates.googleblog.com/2024/11/upload-google-docs-and-other-file-types-to-gems.html)

### Inferences
- The tutor already has the pieces of this pattern: a session corresponds to a chat, the Obsidian vault to project knowledge, and Anki to saved memories. What none of the vendors offers, and what the learner is asking for, is explicit typed links between threads plus a visual overview of them.
- The vendors' scoping choice (memory isolated per project, opt-in account memory) is a sensible default for "interconnect or stay separate": a topic area has shared memory, and links across areas are deliberate.

### Gaps
- No vendor has published how cross-chat recall works internally (embedding retrieval or summaries), or how well it performs.
- I could not confirm the Perplexity rename from an official source.

## (A2) Multi-agent tutoring: role agents, AI classrooms, background memory agents

### Takeaway
There is early preprint evidence that adding peer or challenger agents alongside a tutor helps with some outcomes: learning accuracy in maths, diversity of ideas in writing, and self-efficacy. These are short-term studies with no delayed post-tests. Background "sleep-time" agents that rewrite shared memory between turns are a mature engineering pattern (Letta) that fits the cross-linking need directly.

### Cited Findings
- SimClass (arXiv 2406.19226): a multi-agent classroom with Teacher, Assistant and Classmate agents. It shows emergent group behaviours, evaluated with the Flanders Interaction Analysis System. — [arXiv](https://arxiv.org/html/2406.19226v2); role description in [review arXiv 2511.06078](https://arxiv.org/pdf/2511.06078)
- "Beyond the AI Tutor" (arXiv 2604.02677):
  - Maths, N=315: LLM peers that make errors added learning value even when an expert tutor was present, and the highest test accuracy came from a condition with peers.
  - Writing, N=247: a single LLM made ideas more uniform. A two-agent setup kept idea diversity at baseline while giving the same quality gains.
  - Peer setups raised self-efficacy more than a single authoritative agent.
  - Preprint. — [arXiv](https://arxiv.org/html/2604.02677v1); [Stanford SCALE summary](https://scale.stanford.edu/ai/repository/beyond-ai-tutor-social-learning-llm-agents)
- Tutee/Peer/Challenger roles (arXiv 2601.16583, N=96): the Peer agent produced absorption and interest. The Challenger agent encouraged critical and metacognitive thinking under moderate pressure. — [arXiv](https://arxiv.org/html/2601.16583v1)
- Other multi-agent peer frameworks (Copa, SAGE/PRISM) report mostly engagement and alignment results from simulations or small studies, not measured learning gains. — [arXiv 2602.01415](https://arxiv.org/html/2602.01415v2); [AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/42120/46081)
- Letta sleep-time agents:
  - A background agent shares memory blocks with the primary agent and edits them asynchronously, outside the conversational loop. The two agents can use different models and run at different frequencies. — [Letta blog](https://letta.com/blog/sleep-time-compute); [Letta docs](https://docs.letta.com/guides/agents/architectures/sleeptime/index.md)
  - The docs label the feature experimental. — [Letta docs](https://docs.letta.com/guides/agents/architectures/sleeptime/index.md)
  - A secondary source says Letta moved sleep-time work to client-side subagents in March 2026. — [Latent Space wiki](https://latent.space/wiki/letta-ai-558a42a5/)
- Sleep-time compute paper (Letta and UC Berkeley): precomputing over context while the system is idle cut the test-time compute needed for the same accuracy by about 5x on Stateful GSM-Symbolic and Stateful AIME. — [arXiv 2504.13171](https://arxiv.org/html/2504.13171v1)
- Anthropic's own data: agents use about 4x the tokens of chat, and multi-agent systems about 15x. Its multi-agent research setup (Opus 4 lead, Sonnet 4 subagents) beat single-agent Opus 4 by 90.2% on an internal eval. Anthropic says this is worth it only for high-value tasks. — [Anthropic Engineering](https://www.anthropic.com/engineering/multi-agent-research-system)

### Inferences
- The cheapest high-value agent to add is a background "librarian/linker". After each turn, or when idle, it would:
  - summarise the thread into its node note,
  - propose typed edges to other nodes ("prerequisite of", "same mechanism as", for example strict aliasing linked to vectorization through restrict),
  - update Anki candidates.
  
  This follows the Letta sleep-time pattern and never blocks the learner.
- A visible peer or challenger agent fits the evidence best as an optional mode, for example a "devil's advocate" pass on a claim. It should not run all the time, because of the 15x token cost and because the evidence is short-term.

### Gaps
- I found no study of multi-agent tutoring for adult programmers or systems topics, and none with delayed retention measures.
- I found no published evaluation of the quality of LLM-proposed concept links in a tutoring setting.

## (A3) Context engineering for multiple threads: isolate, branch, merge back; cost with `claude -p --resume`

### Takeaway
Branching with selective injection, rather than one ever-growing thread, measurably reduces context size and slightly improves response focus (ContextBranch). Claude Code supports forking natively with `--resume <id> --fork-session`. The main field study of a branching canvas found that chat stayed central, the canvas was used for overview, and users struggled to understand what context a branch carries.

### Cited Findings
- ContextBranch (arXiv 2512.13914, paper read):
  - Primitives: checkpoint, branch, switch, and inject (selectively copy messages between branches).
  - Setup: 30 synthetic software-engineering scenarios, GPT-4 as both generator and judge.
  - Results: quality 8.67 vs 8.46 (+2.5%, p=0.010, d=0.73); focus +4.6%; context awareness +6.8%; context 31.0 to 13.0 messages (-58.1%).
  - Limitations: GPT-4 judged GPT-4; scenarios are synthetic; no user study; the context reduction partly follows from the design itself. — [arXiv](https://arxiv.org/html/2512.13914v1)
- CanvasConvo, "Conversations in Space" (arXiv 2605.15848, abstract read): synchronized linear chat and spatial canvas views of one branching conversation, tested in a 5-day field study with 24 participants.
  - Chat stayed central.
  - The canvas supported overview, revisiting and exploring alternatives.
  - Adoption was uneven, with problems around chat habits, switching between the two views, and understanding branch context.
  - No quantitative results reported. — [arXiv](https://arxiv.org/abs/2605.15848)
- Other systems:
  - Contextify, a node-based tree view of context, compared with linear chat in a within-subjects study. — [arXiv 2603.21278](https://arxiv.org/html/2603.21278v1)
  - "Conversation Tree Architecture", a framework paper arguing that flat chronological chat is the limiting default. — [arXiv 2604.07121](https://arxiv.org/html/2604.07121)
- Claude Code: `--resume <id> --fork-session` resumes a copy of the conversation with a new session ID. The Agent SDK equivalents are `forkSession` / `fork_session`. — [Claude Code sessions docs](https://code.claude.com/docs/en/sessions); [Agent SDK sessions](https://code.claude.com/docs/en/agent-sdk/sessions)
- Known caveats:
  - Resume lookup is scoped to the current working directory. — [GH issue 58591](https://github.com/anthropics/claude-code/issues/58591)
  - Older versions had bugs where fork was ignored from the picker or the printed resume command did not parse. Fixed status unknown. — [issue 15694](https://claudeissues.com/issue/15694-bug-fork-session-flag-ignored-when-using-resume-with-tui-session-picker); [issue 36588](https://claudeissues.com/issue/36588-forked-session-resume-command-doesnt-work-r-flag-parsed-incorrectly)

### Inferences
- Implementation mapping for the tutor:
  - Each graph node is its own `claude` session.
  - "Branch a question from here" means `--resume <parent> --fork-session`. The child inherits the parent's history, so continuity is free, but every turn re-sends the whole prefix.
  - "New, separate question" means a fresh session seeded with a short brief: the node's Obsidian note plus the summaries of linked nodes, instead of the full parent transcript. This follows ContextBranch's "inject", which is selective, rather than a full merge.
  - "Merge back" means the librarian writes the child's summary into the parent's node note and an edge. The parent session picks it up through the note, not through a transcript merge.
- Cost: a forked session keeps the parent's full prefix, so long parents make every child turn expensive. A fresh session seeded with a summary scales better. Prompt caching may offset some of the shared-prefix cost (not verified for `claude -p` here).
- CanvasConvo's finding that users could not tell what context a branch had implies the UI must show it: for example a "this node knows: parent X up to turn N + notes A, B" chip.

### Gaps
- No published cost measurements for `--fork-session` versus a fresh session with a summary.
- No learner-focused (as opposed to knowledge-worker) study of branching chat found.

## (A4) Do parallel threads help or hurt learners? Task switching and interruption evidence

### Takeaway
Switching between tasks has robust costs: milliseconds for simple tasks, and for real interrupted work, resumption delays plus higher stress. Cues available at the point of suspension reduce resumption cost. So multiple threads should be learner-initiated, few at a time, and each should carry a visible resumption cue. Self-initiated branching is a different case from external interruption, and the research addresses that case only indirectly.

### Cited Findings
- Rogers and Monsell (1995): even fully predictable switches every 2 or 4 trials were slower than task repeats. — [Altmann/Trafton, via eScholarship](https://escholarship.org/content/qt18b4r661/qt18b4r661.pdf)
- Interruption research measures "resumption lag", the time from the end of an interruption to the first action back on the primary task. Cues available during the interruption lag reduce it. — [eScholarship (Altmann & Trafton)](https://escholarship.org/content/qt18b4r661/qt18b4r661.pdf)
- Interruptions increase errors on resumption. n-2 switch costs suggest that suspended goals are inhibited. — [Memory & Cognition 2023, PMC10896823](https://pmc.ncbi.nlm.nih.gov/articles/PMC10896823/)
- Mark, Gudith and Klocke, CHI 2008:
  - Interrupted participants finished email tasks faster, but reported more stress, frustration, effort and time pressure, with no difference in errors. — [paper PDF](https://interruptions.net/literature/Mark-CHI08.pdf); [ISR summary](https://isr.uci.edu/events/Research-Forum-2008/speakers/Mark.html)
  - A companion field figure of about 23 min 15 s to resume interrupted work, with 82% resumed the same day, is from secondary press. — [Fast Company](https://www.fastcompany.com/944128/worker-interrupted-cost-task-switching)
- APA summary of multitasking costs. — [APA](https://www.apa.org/topics/research/multitasking)

### Inferences
- Design rules that follow:
  - Never auto-open threads.
  - Park a tangent with one action ("branch this question").
  - On return, show a resumption cue: the last tutor question, the learner's last answer, and an open-question marker.
  - Cap the number of active threads shown, for example 3, and treat the rest as parked nodes on the map.
- Learner-initiated branching moves the tangent out of the main line instead of interrupting it. That may lower cost compared with today's linear thread, where tangents push the original question out of view. This is my inference and has not been tested.

### Gaps
- I found no study of branching versus linear AI chat that measures learning outcomes.

## (B1) Fisheye, focus+context, overview+detail, semantic zoom: evidence on navigation and comprehension

### Takeaway
The classical HCI evidence is mixed. Users strongly prefer an overview, but it does not reliably improve accuracy. Semantic zoom with multiple levels of detail can make a separate overview unnecessary and improve recall. Furnas's degree-of-interest function is the right model for deciding which neighbouring topics to show around the focused node.

### Cited Findings
- Furnas (CHI '86), "Generalized Fisheye Views":
  - Degree of interest: DOI(x|y) = API(x) - D(x,y), the a priori importance of x minus its distance from the focus y. Only items above a threshold are shown.
  - Motivated by natural "fisheye" mental maps, in which important places and places close to home dominate. — [Furnas PDF](https://www.ifs.tuwien.ac.at/~mlanzenberger/teaching/ps/ws06/stuff/p16-furnas.pdf); [Jakobsen & Hornbaek chapter](https://rd.springer.com/content/pdf/10.1007/978-3-642-19641-6_6.pdf)
- Cockburn, Karlson and Bederson (ACM Computing Surveys 41(1), 2008/09) classify the techniques by how they separate focus and context:
  - overview+detail separates them spatially,
  - zooming separates them in time,
  - focus+context merges them in one view,
  - cue-based techniques highlight or suppress items.
  
  The review includes design guidelines. — [MSR PDF](https://www.microsoft.com/en-us/research/wp-content/uploads/2008/01/cockburn-ComputingSurveys09.pdf)
- A lecture summary of that review: spatial separation costs screen space and mental integration; zooming costs cognitive load; animated transitions help but do not remove it. Secondary source. — [UBC slides (Munzner)](https://www.cs.ubc.ca/~tmm/courses/533/slides/chap7.pdf)
- Hornbaek, Bederson and Plaisant (TOCHI 2002), 32 participants:
  - No difference in correctness with or without an overview.
  - 80% preferred having an overview.
  - On one map, participants were faster without it.
  - A map with semantic zoom (multiple levels of detail) made the overview unnecessary and improved recall of map objects. — [PDF](https://courses.ischool.berkeley.edu/i247/s04/resources/p362-hornbaek.pdf); [UMD record](https://lccd.umiacs.umd.edu/node/16152)
- Concept maps:
  - Meta-analysis (2018): overall g = 0.58; creating maps g = 0.72 versus studying them g = 0.43. Nesbit and Adesope (2006) found low-prior-knowledge learners benefit most. — cited in [PMC8788906](https://pmc.ncbi.nlm.nih.gov/articles/PMC8788906) (secondary citation of the meta-analysis)
  - Low-prior-knowledge learners were more disoriented in network-structured maps than in hierarchical ones. High-prior-knowledge learners were unaffected. — [Amadieu et al. 2009](https://research.ou.nl/ws/files/1022307/Amadieu-etal_LI_2009.pdf)
  - A graphical overview reduced disorientation somewhat, especially for high-prior-knowledge learners. — [Stanton et al.](https://bura.brunel.ac.uk/bitstream/2438/2065/1/Efficacy%20of%20a%20map%20on%20search%2c%20orientation%20and%20access%20behaviour%20in%20a%20hypermedia%20system%20-%20Stanton%20et%20al.pdf)
  - Disorientation can change without any change in learning outcomes. — [Springer 2022](https://link.springer.com/article/10.1007/s11423-022-10083-2)

### Inferences
- A zoomable topic map is justified mainly by orientation and preference, not by proven learning gains. The learning benefit in concept-map research comes from the learner building the map (g 0.72), so the map should be learner-editable. The AI should propose links, and the learner should accept or edit them, rather than receive a finished generated map.
- Use semantic zoom, not just geometric zoom:
  - far out: topic clusters (memory layout, SIMD, aliasing),
  - middle: nodes with mastery level and open-question counts,
  - close: the node's dialogue, code cells and whiteboard.
  
  Hornbaek et al. suggest good semantic levels can stand in for a separate minimap, though a small overview costs little and users like it.
- Use Furnas's DOI to choose which neighbours appear around the focused node. API could be centrality or prerequisite importance. D is graph distance, or embedding distance for the "vectors in high-dimensional space" idea.
- This learner has high prior knowledge in programming and lower knowledge in specific systems topics. Use a hierarchical or clustered layout by default rather than a free network, to limit disorientation.

### Gaps
- I read none of these papers in full. Effect sizes for overview+detail versus zoom in the Cockburn review were not retrieved.
- I found no study of zoomable maps used as the navigation shell for AI dialogues, which is the exact proposed design.

## (B2) Existing tools: AI mind maps, explorable explanations, and code+concept canvases

### Takeaway
Commercial AI mind-map tools mostly generate maps and expand nodes. Few attach a persistent dialogue to each node. Programmer canvases (Code Bubbles, Glamorous Toolkit) show that working-set and canvas views of code can cut navigation, and Debugger Canvas found they work best as a mode within the existing workflow, not as a replacement.

### Cited Findings
- AI mind maps:
  - Mapify: AI idea expansion per node and AI chat. — [Mapify comparison](https://mapify.so/blog/mapify-vs-mindmap-ai-comparison); [EdrawMind review](https://edrawmind.wondershare.com/drawing-tools/mapify-review.html)
  - Whimsical: reported to expand branches and edit a selected node using the surrounding branches as context. — [Boardmix (JP)](https://boardmix.com/jp/articles/ai-mind-map-tool-2024/)
  - Xmind and MindMeister: generate maps from prompts and documents. Node-level dialogue not confirmed. — [Xmind blog](https://xmind.com/blog/10-ai-powered-mind-map-generators-in-2025); [Digital PM review](https://thedigitalprojectmanager.com/tools/best-ai-mind-mapping-tools/)
  - Mostly vendor or review sources.
- Explorable explanations:
  - Bret Victor's 2011 essay coined the popular use of the term: active reading, with interactivity aimed at specific phenomena. — [worrydream](https://worrydream.com/ExplorableExplanations/); [Wikipedia](https://en.wikipedia.org/wiki/Explorable_explanation)
  - Nicky Case's practice and process essays. — [blog.ncase.me](https://blog.ncase.me/explorable-explanations); [how I make one](https://blog.ncase.me/how-i-make-an-explorable-explanation/)
- Code Bubbles (Bragdon et al.):
  - CHI 2010: significantly reduced code-understanding time and navigation interactions. — [CHI PDF](https://www.eecs.ucf.edu/~jjl/pubs/p2503-bragdon.pdf)
  - ICSE 2010: developers could see many functions at once with few UI operations; 23 professional developers responded positively. Cites a claim that about 35% of IDE time is spent navigating the working set. — [ICSE PDF](https://www.eecs.ucf.edu/~jjl/pubs/ICSE0289.pdf)
  - Microsoft Debugger Canvas: scales to real codebases and is best as a mode inside the existing IDE. — [MSR](https://www.microsoft.com/en-us/research/publication/debugger-canvas-industrial-experience-with-the-code-bubbles-paradigm/)
- Glamorous Toolkit (feenk, MIT licence, Pharo):
  - "Moldable development": custom per-object views, actions and searches in the inspector, plus live notebooks. — [gtoolkit.com](https://www.gtoolkit.com); [design principles](https://gtoolkit.com/docs/principles/); [Custom View](https://book.gtoolkit.com/custom-view-9jkob0898tctthh5o3m23fv4e)
  - Nierstrasz's moldable development patterns paper. — [PDF](https://scg.unibe.ch/archive/papers/Nier24a-MoldableDevelopmentPatterns.pdf)

### Inferences
- Debugger Canvas and CanvasConvo point the same way: keep the linear chat as the primary surface for each node, and add the map as a parallel overview or navigation mode. The map should not replace the chat.
- From Glamorous Toolkit / moldable development: each node type could have custom views. A "cache line" node would show a live alignment diagram plus a code cell; an "aliasing" node would show a compiler-output diff. This matches the app's existing code cells and whiteboard.
- Proposed design: an always-visible overview (minimap or clustered map), with semantic zoom to a node. Opening a node shows its dialogue (its own session), its Obsidian note, code cells, and Furnas-DOI-selected neighbours at the edges. "Branch" creates a child node (forked or fresh session). A background librarian proposes links and summaries for the learner to approve.

### Gaps
- Natto.dev, Observable canvases and Jupyter-canvas hybrids were not covered: no results surfaced within budget.
- I found no evidence-based evaluation of AI mind-map products.
- Prezi and Pad++ outcome studies were not retrieved beyond the Cockburn review.
