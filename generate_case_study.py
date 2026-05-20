"""
Case study slide-deck generator — AI Co-Worker Engine
Produces a PDF in landscape format that mimics a 12-slide presentation.
Run:  python generate_case_study.py
Output: ai_coworker_case_study.pdf
"""

from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT

PAGE_W, PAGE_H = landscape(A4)
MARGIN = 1.6 * cm

# ── Palette ────────────────────────────────────────────────────────────────
NAVY    = colors.HexColor("#1a2f4e")
TEAL    = colors.HexColor("#0d7b8a")
LIME    = colors.HexColor("#7bc67e")
LIGHT   = colors.HexColor("#f4f8fb")
MUTED   = colors.HexColor("#6b7280")
WHITE   = colors.white
BLACK   = colors.HexColor("#1a1a1a")

BASE_STYLES = getSampleStyleSheet()


def style(name, **kwargs) -> ParagraphStyle:
    base = BASE_STYLES["Normal"]
    return ParagraphStyle(name, parent=base, **kwargs)


# Shared paragraph styles
SLIDE_TITLE = style("SlideTitle", fontSize=22, textColor=WHITE, leading=28,
                    fontName="Helvetica-Bold", spaceAfter=4)
SECTION_TITLE = style("SectionTitle", fontSize=16, textColor=NAVY, leading=22,
                      fontName="Helvetica-Bold", spaceAfter=6)
BODY = style("Body", fontSize=10, textColor=BLACK, leading=15, spaceAfter=4)
BODY_WHITE = style("BodyWhite", fontSize=10, textColor=WHITE, leading=15, spaceAfter=4)
BULLET = style("Bullet", fontSize=10, textColor=BLACK, leading=15,
               leftIndent=12, spaceAfter=3, bulletIndent=0,
               bulletText="•")
SMALL  = style("Small", fontSize=8.5, textColor=MUTED, leading=12)
CODE   = style("Code", fontSize=8, fontName="Courier", textColor=NAVY,
               leading=12, leftIndent=10, spaceAfter=2)
LABEL  = style("Label", fontSize=8, textColor=WHITE, fontName="Helvetica-Bold",
               backColor=TEAL)
FOOTER = style("Footer", fontSize=7, textColor=MUTED, alignment=TA_RIGHT)


def page_frame(canvas, doc):
    """Slide background + footer rule."""
    canvas.saveState()
    # white background
    canvas.setFillColor(WHITE)
    canvas.rect(0, 0, PAGE_W, PAGE_H, fill=True, stroke=False)
    # thin bottom rule
    canvas.setStrokeColor(TEAL)
    canvas.setLineWidth(1)
    canvas.line(MARGIN, 1.0 * cm, PAGE_W - MARGIN, 1.0 * cm)
    # page number
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 7)
    canvas.drawRightString(PAGE_W - MARGIN, 0.55 * cm,
                           f"AI Co-Worker Engine  ·  Slide {doc.page}")
    canvas.restoreState()


def header_band(title: str, subtitle: str = "") -> list:
    """Dark navy header band (full-width table trick)."""
    text = f"<b>{title}</b>"
    if subtitle:
        text += f"<br/><font size='10' color='#a8c4d4'>{subtitle}</font>"
    cell = Paragraph(text, SLIDE_TITLE)
    tbl = Table([[cell]], colWidths=[PAGE_W - 2 * MARGIN],
                rowHeights=[1.5 * cm if not subtitle else 2.0 * cm])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("LEFTPADDING",  (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14),
        ("TOPPADDING",   (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 8),
        ("BOX", (0, 0), (-1, -1), 2, TEAL),
    ]))
    return [tbl, Spacer(1, 0.4 * cm)]


def two_col(left_items: list, right_items: list, col_ratio=(1, 1)) -> Table:
    """Side-by-side layout."""
    total = PAGE_W - 2 * MARGIN - 0.4 * cm
    r = col_ratio
    w = [total * r[0] / sum(r), total * r[1] / sum(r)]
    tbl = Table([[left_items, right_items]], colWidths=w)
    tbl.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING",  (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    return tbl


def card(title: str, items: list, bg=LIGHT, title_color=NAVY) -> Table:
    """Shaded card with bold heading."""
    content = [Paragraph(f"<b>{title}</b>",
                         style("CardTitle", fontSize=10, textColor=title_color,
                               fontName="Helvetica-Bold", leading=14))]
    content += items
    tbl = Table([[content]], colWidths=[(PAGE_W - 2 * MARGIN) / 2 - 0.3 * cm])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("BOX", (0, 0), (-1, -1), 1, TEAL),
        ("LEFTPADDING",  (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING",   (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 8),
    ]))
    return tbl


def kv_table(rows: list[tuple], col_widths=None) -> Table:
    """Two-column key-value table."""
    w = col_widths or [(PAGE_W - 2 * MARGIN) * 0.35,
                       (PAGE_W - 2 * MARGIN) * 0.65]
    data = [[Paragraph(f"<b>{k}</b>", BODY), Paragraph(v, BODY)]
            for k, v in rows]
    tbl = Table(data, colWidths=w)
    tbl.setStyle(TableStyle([
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [LIGHT, WHITE]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d1d5db")),
        ("LEFTPADDING",  (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING",   (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 5),
    ]))
    return tbl


# ── Slide builders ─────────────────────────────────────────────────────────

def slide_01_title() -> list:
    """Cover slide."""
    return [
        Spacer(1, 1.8 * cm),
        # Big title box
        *_title_cover_box(),
        Spacer(1, 0.6 * cm),
        Paragraph("Case Study — AI/Engineering Role Application", SMALL),
        Paragraph("Candidate: Thu Huynh Tran Anh  ·  Date: May 2026", SMALL),
    ]


def _title_cover_box() -> list:
    cell = Paragraph(
        "<b>AI Co-Worker Engine</b><br/>"
        "<font size='13' color='#a8c4d4'>An Intelligent Workplace Assistant powered by "
        "Claude + RAG + Tool Use</font>",
        style("CoverTitle", fontSize=26, textColor=WHITE, leading=34,
              fontName="Helvetica-Bold", alignment=TA_CENTER)
    )
    tbl = Table([[cell]], colWidths=[PAGE_W - 2 * MARGIN], rowHeights=[4.5 * cm])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("BOX", (0, 0), (-1, -1), 3, TEAL),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING",  (0, 0), (-1, -1), 20),
        ("RIGHTPADDING", (0, 0), (-1, -1), 20),
    ]))
    return [tbl]


def slide_02_problem() -> list:
    return [
        *header_band("The Problem", "Why do knowledge workers lose so much time?"),
        two_col(
            [
                Paragraph(
                    "Modern knowledge workers are overwhelmed by context-switching — "
                    "searching documents, running calculations, tracking tasks, and "
                    "looking up information — all while trying to stay productive.",
                    BODY),
                Spacer(1, 0.3 * cm),
                Paragraph("<b>Key pain points:</b>", BODY),
                Paragraph("Time lost re-finding previously known information", BULLET),
                Paragraph("No single interface for search + action + memory", BULLET),
                Paragraph("AI tools that lack context of the team's knowledge base", BULLET),
                Paragraph("Manual task management disconnected from conversation", BULLET),
            ],
            [
                kv_table([
                    ("Context switches", "~23 min to re-focus after each interruption"),
                    ("Info retrieval",   "~20% of a work week spent searching"),
                    ("Tool fragmentation","Avg. knowledge worker uses 9+ apps daily"),
                    ("AI adoption gap",  "LLMs lack org-specific institutional knowledge"),
                ])
            ],
            col_ratio=(5, 4)
        ),
    ]


def slide_03_solution() -> list:
    return [
        *header_band("The Solution", "One conversational interface — search, act, remember"),
        Paragraph(
            "The <b>AI Co-Worker Engine</b> is a REST-API service that wraps Claude (Anthropic) "
            "with a persistent knowledge base (RAG) and a suite of action tools. "
            "Teams can chat with it, upload documents, and let it manage tasks — "
            "all through a single endpoint.",
            BODY),
        Spacer(1, 0.3 * cm),
        two_col(
            [
                Paragraph("<b>What it does:</b>", BODY),
                Paragraph("Answers questions from uploaded team documents (RAG)", BULLET),
                Paragraph("Executes tools: web search, calculator, task creation", BULLET),
                Paragraph("Remembers conversation across a session (20-exchange window)", BULLET),
                Paragraph("Exposes clean REST API — drop into any frontend", BULLET),
            ],
            [
                Paragraph("<b>Design goals:</b>", BODY),
                Paragraph("Zero external SaaS dependency (FAISS runs locally)", BULLET),
                Paragraph("Sub-second retrieval for documents up to millions of chunks", BULLET),
                Paragraph("Transparent tool calls — every action is logged in the response", BULLET),
                Paragraph("Stateless server (session memory is in-process; Redis-ready)", BULLET),
            ],
        ),
    ]


def slide_04_architecture() -> list:
    arch = """\
Client (HTTP / REST)
        │
        ▼
┌──────────────────────────────────────────┐
│           FastAPI Application            │
│   /chat      /documents      /tasks      │
└──────────────┬───────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────┐
│            AICoWorker Agent              │
│  ┌────────────┐  ┌────────┐  ┌────────┐ │
│  │ Conv Memory│  │ Claude │  │ Tools  │ │
│  │ (per sess) │◄─│ Sonnet │─►│ 4 ops  │ │
│  └────────────┘  └───┬────┘  └────────┘ │
│      RAG context injection ▲            │
│                            │            │
│  ┌─────────────────────────┘            │
│  │   FAISS Vector Store                 │
│  │   (all-MiniLM-L6-v2 embeddings)      │
│  └──────────────────────────────────────┘
└──────────────────────────────────────────┘"""
    return [
        *header_band("Architecture", "Five layers, clearly separated"),
        two_col(
            [Paragraph(arch, CODE)],
            [
                Paragraph("<b>Layer responsibilities:</b>", BODY),
                Paragraph("<b>FastAPI</b> — routing, validation, OpenAPI docs, CORS", BULLET),
                Paragraph("<b>AICoWorker Agent</b> — orchestrates Claude + tools + memory", BULLET),
                Paragraph("<b>Claude Sonnet</b> — reasoning, language, tool-call decisions", BULLET),
                Paragraph("<b>FAISS</b> — fast cosine-similarity retrieval at scale", BULLET),
                Paragraph("<b>Tools</b> — web search, calculator, tasks, doc summariser", BULLET),
            ],
            col_ratio=(5, 4)
        ),
    ]


def slide_05_agent_core() -> list:
    loop = """\
for iteration in range(5):
    resp = claude.messages.create(
        model, system, messages, tools
    )
    if resp.stop_reason == "end_turn":
        return extract_text(resp)
    if resp.stop_reason == "tool_use":
        results = execute_all_tools(resp)
        messages += [assistant_turn, results]
return "Max steps reached." """
    return [
        *header_band("Agent Core", "Agentic loop — handles multi-step tool use"),
        two_col(
            [
                Paragraph("<b>Agentic Loop</b> (agent.py)", BODY),
                Paragraph(loop, CODE),
                Spacer(1, 0.2 * cm),
                Paragraph(
                    "The loop drives Claude to completion: after each tool use it appends "
                    "tool results to the message history and calls Claude again — up to 5 "
                    "iterations, preventing runaway chains.",
                    SMALL),
            ],
            [
                Paragraph("<b>RAG Injection</b>", BODY),
                Paragraph(
                    "Before the agentic loop starts, the user query is embedded and the top-k "
                    "most similar document chunks are retrieved from FAISS. They are prepended "
                    "to Claude's system prompt as a <i>Knowledge Base Context</i> block.",
                    BODY),
                Spacer(1, 0.3 * cm),
                Paragraph("<b>Why inject into system prompt?</b>", BODY),
                Paragraph("System tokens are processed once and cached by Anthropic's prompt cache, "
                           "reducing latency and cost on repeated queries about the same documents.", BODY),
            ],
        ),
    ]


def slide_06_rag() -> list:
    return [
        *header_band("RAG Pipeline", "Retrieval-Augmented Generation — end to end"),
        kv_table([
            ("Step 1 — Ingest",
             "Document (text / PDF / Markdown) → split into 1 000-char chunks "
             "with 200-char overlap (LangChain splitter) → embed with "
             "all-MiniLM-L6-v2 → normalize L2 → add to FAISS IndexFlatIP → "
             "persist index + metadata JSON to disk."),
            ("Step 2 — Retrieve",
             "User query → embed (same model, same normalisation) → "
             "FAISS inner-product search (= cosine similarity after L2 norm) → "
             "top-k chunks + scores returned."),
            ("Step 3 — Augment",
             "Top-k chunks are concatenated and injected into Claude's system "
             "prompt. Claude is instructed to <i>prioritise information from the "
             "provided context</i>, grounding its answer in team knowledge."),
            ("Embedding model",
             "sentence-transformers/all-MiniLM-L6-v2 — 384-dim vectors, "
             "runs locally (~80 MB), no API cost. Fast: ~2 ms per query on CPU."),
            ("Why FAISS?",
             "Zero infrastructure. IndexFlatIP gives exact cosine search. "
             "For production at scale, swap to Pinecone / Milvus without "
             "touching the retrieval interface."),
        ]),
    ]


def slide_07_tools() -> list:
    return [
        *header_band("Tool Integration", "Four built-in tools — Claude decides when to use them"),
        kv_table([
            ("web_search",
             "Calls DuckDuckGo Instant Answer API (no key required). Returns "
             "abstract or top-3 related snippets. Used for real-time info Claude "
             "may not know."),
            ("calculate",
             "Safe eval() with math module only — no builtins, no imports. "
             "Evaluates expressions like '2**10 + sqrt(9)' and returns the "
             "numeric result."),
            ("create_task",
             "Appends a Task object (UUID, title, description, priority, "
             "status=pending) to the in-memory task store. Immediately visible "
             "via GET /api/v1/tasks/."),
            ("summarize_document",
             "Runs a semantic search for a keyword, retrieves top-3 chunks, and "
             "returns up to 2 000 characters. Lets Claude reference specific "
             "documents without ingesting them into the system prompt."),
        ]),
        Spacer(1, 0.3 * cm),
        Paragraph(
            "Tools are declared as JSON schema objects and passed to Claude's <code>tools</code> "
            "parameter. Claude autonomously decides when and in what order to call them. "
            "Every tool call is captured in <code>ChatResponse.tool_calls</code> for full "
            "transparency.",
            SMALL),
    ]


def slide_08_memory_api() -> list:
    return [
        *header_band("Memory & API Design"),
        two_col(
            [
                Paragraph("<b>Conversation Memory</b>", BODY),
                Paragraph(
                    "A per-session sliding window stores the last 20 exchanges (40 messages). "
                    "Older turns are trimmed to keep the context window manageable. "
                    "The store is in-process — suitable for demo/single-node; extend with "
                    "Redis Streams for multi-node production.",
                    BODY),
                Spacer(1, 0.2 * cm),
                Paragraph("<b>Session lifecycle:</b>", BODY),
                Paragraph("POST /chat/ — creates session implicitly on first use", BULLET),
                Paragraph("GET /chat/sessions — list active session IDs", BULLET),
                Paragraph("DELETE /chat/sessions/{id} — wipe history", BULLET),
            ],
            [
                Paragraph("<b>REST API surface</b>", BODY),
                kv_table([
                    ("POST /api/v1/chat/",            "Send message; returns response + sources + tool_calls"),
                    ("POST /api/v1/documents/ingest", "Ingest JSON document into FAISS"),
                    ("POST /api/v1/documents/upload", "Upload .pdf / .txt / .md file"),
                    ("GET  /api/v1/documents/search", "Semantic search over knowledge base"),
                    ("GET  /api/v1/documents/stats",  "Index size, document count"),
                    ("GET  /api/v1/tasks/",           "List all tracked tasks"),
                    ("POST /api/v1/tasks/",           "Create task manually"),
                    ("PATCH /api/v1/tasks/{id}",      "Update status / result"),
                ], col_widths=[5.5 * cm, 9 * cm]),
            ],
        ),
    ]


def slide_09_decisions() -> list:
    return [
        *header_band("Technical Decisions & Trade-offs"),
        kv_table([
            ("Claude Sonnet over GPT-4o",
             "Best cost/performance ratio for agentic tasks; native tool-use "
             "support; Anthropic prompt caching amortises repeated RAG context cost."),
            ("FAISS over Pinecone / Milvus",
             "Zero infrastructure, portable binary. Exact search at internship "
             "scale. Swap is one-line — interface is hidden behind VectorStoreService."),
            ("sentence-transformers (local) over text-embedding-ada",
             "No API cost per embedded chunk; 80 MB model loads once at startup; "
             "384-dim vectors are fast on CPU. Trade-off: lower recall than ada-002 on "
             "some domains."),
            ("Agentic loop over LangGraph / ReAct",
             "Simpler code, fewer dependencies, sufficient for internship scope. "
             "LangGraph adds a state machine that brings overhead without clear gain "
             "when Claude natively handles tool orchestration."),
            ("In-memory task store over SQLite",
             "Stateless restart is acceptable for demo. Swap to SQLite (or Postgres) "
             "by replacing the dict with a proper ORM — the API layer doesn't change."),
        ]),
    ]


def slide_10_testing() -> list:
    return [
        *header_band("Testing Strategy"),
        two_col(
            [
                Paragraph("<b>Unit tests (pytest + mocks)</b>", BODY),
                Paragraph("ConversationMemory — add, clear, sliding-window trim", BULLET),
                Paragraph("Tool executor — calculate, web_search (mocked HTTP)", BULLET),
                Paragraph("RAG pipeline — ingestion, retrieval, score ordering", BULLET),
                Paragraph("Agent.chat — mocked Claude response, tool-use loop", BULLET),
                Spacer(1, 0.2 * cm),
                Paragraph("<b>Integration path</b>", BODY),
                Paragraph("FastAPI TestClient — end-to-end HTTP for all routes", BULLET),
                Paragraph("Real FAISS index on a temp directory per test run", BULLET),
            ],
            [
                Paragraph("<b>Example test</b>", BODY),
                Paragraph(
                    "@pytest.mark.asyncio\n"
                    "async def test_chat_returns_response(agent):\n"
                    "    mock_resp = MagicMock()\n"
                    "    mock_resp.stop_reason = 'end_turn'\n"
                    "    mock_resp.content = [\n"
                    "        MagicMock(type='text',\n"
                    "                  text='Hello!')\n"
                    "    ]\n"
                    "    with patch.object(\n"
                    "        agent.client.messages,\n"
                    "        'create', return_value=mock_resp\n"
                    "    ):\n"
                    "        result = await agent.chat(\n"
                    "            'sess', 'Hi', use_rag=False\n"
                    "        )\n"
                    "    assert 'Hello' in result.response",
                    CODE),
            ],
        ),
    ]


def slide_11_demo() -> list:
    return [
        *header_band("Demo Walkthrough", "A complete conversation showing all capabilities"),
        kv_table([
            ("1. Ingest doc",
             "POST /documents/upload → upload 'Product Spec v2.pdf'. "
             "Response: {chunks_indexed: 12, doc_count: 12}"),
            ("2. RAG query",
             "POST /chat/ {message: 'What API endpoints does the spec describe?', use_rag: true} "
             "→ Claude answers from the ingested spec, response.sources lists the matched chunks."),
            ("3. Tool: calculate",
             "POST /chat/ {message: 'What is 2^10 + sqrt(9)?'} "
             "→ Claude calls calculate('2**10 + sqrt(9)'), returns '1027.0'. "
             "tool_calls: [{tool_name: calculate, output: '1027.0'}]"),
            ("4. Tool: create task",
             "POST /chat/ {message: 'Create a high-priority task: review PR #42 by Friday'} "
             "→ Claude calls create_task, returns Task ID. Visible in GET /tasks/."),
            ("5. Multi-turn memory",
             "POST /chat/ {message: 'Can you summarise what we discussed about the spec?'} "
             "→ Claude references earlier turns from session history and the RAG sources."),
        ]),
    ]


def slide_12_challenges() -> list:
    return [
        *header_band("Challenges & Solutions"),
        kv_table([
            ("Tool result size blowup",
             "Long web search or summarise_document results could overflow the context. "
             "Solution: truncate tool output to 2 000 chars before appending to messages."),
            ("FAISS not thread-safe for concurrent writes",
             "Concurrent /documents/upload calls could corrupt the index. "
             "Solution: serialise writes via FastAPI dependency injection (single shared service "
             "instance); production fix would use a write lock or queue."),
            ("No streaming response",
             "Claude streams tokens, but the current API returns the full response. "
             "Next step: SSE endpoint with client.messages.stream() for real-time UX."),
            ("Embedding model cold-start",
             "sentence-transformers loads ~80 MB at startup, adding ~4 s cold-start. "
             "Solution: pre-load in the FastAPI lifespan event, not per-request."),
        ]),
    ]


def slide_13_roadmap() -> list:
    return [
        *header_band("Future Roadmap", "What comes next"),
        two_col(
            [
                Paragraph("<b>Near-term (1–2 sprints)</b>", BODY),
                Paragraph("Streaming SSE endpoint (client.messages.stream)", BULLET),
                Paragraph("Persistent task store (SQLite via SQLModel)", BULLET),
                Paragraph("Redis-backed session memory for multi-node deploy", BULLET),
                Paragraph("Role-based access: admin vs read-only tokens", BULLET),
                Paragraph("Webhook on task status change", BULLET),
            ],
            [
                Paragraph("<b>Strategic enhancements</b>", BODY),
                Paragraph("Multi-modal: image + diagram ingestion (Claude vision)", BULLET),
                Paragraph("Hybrid search: BM25 + dense retrieval for better recall", BULLET),
                Paragraph("Agent scheduling: cron-triggered background tasks", BULLET),
                Paragraph("Eval harness: RAG faithfulness + answer relevance metrics", BULLET),
                Paragraph("EdTech adapter: quiz generation, curriculum Q&A, student progress RAG", BULLET),
            ],
        ),
    ]


def slide_14_summary() -> list:
    return [
        *header_band("Summary"),
        Paragraph(
            "The <b>AI Co-Worker Engine</b> demonstrates how a lean, well-structured Python "
            "service can deliver enterprise-grade AI capabilities without heavyweight frameworks "
            "or expensive infrastructure.",
            BODY),
        Spacer(1, 0.3 * cm),
        kv_table([
            ("Core capability",  "Multi-turn conversational AI with tool use and RAG"),
            ("LLM",             "Claude Sonnet (Anthropic) — cost-efficient, native tool use"),
            ("Retrieval",       "FAISS + sentence-transformers — fully local, zero API cost"),
            ("API",             "FastAPI — async, type-safe, auto-documented"),
            ("Test coverage",   "Pytest unit + async tests for agent, memory, and RAG"),
            ("Production path", "Redis sessions · SQLite tasks · streaming · hybrid search"),
        ]),
        Spacer(1, 0.4 * cm),
        Paragraph(
            "<i>Built end-to-end as a case study demonstrating AI system design, "
            "prompt engineering, RAG architecture, and clean software engineering "
            "practices.</i>",
            style("Italic", fontSize=10, textColor=MUTED, leading=14,
                  fontName="Helvetica-Oblique")),
    ]


# ── Main ───────────────────────────────────────────────────────────────────

SLIDES = [
    slide_01_title,
    slide_02_problem,
    slide_03_solution,
    slide_04_architecture,
    slide_05_agent_core,
    slide_06_rag,
    slide_07_tools,
    slide_08_memory_api,
    slide_09_decisions,
    slide_10_testing,
    slide_11_demo,
    slide_12_challenges,
    slide_13_roadmap,
    slide_14_summary,
]


def build_pdf(output_path: str = "ai_coworker_case_study.pdf"):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=landscape(A4),
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=1.6 * cm,
    )

    story = []
    for i, slide_fn in enumerate(SLIDES):
        story.extend(slide_fn())
        if i < len(SLIDES) - 1:
            story.append(HRFlowable(width="100%", thickness=0.5,
                                    color=colors.HexColor("#e5e7eb"),
                                    spaceAfter=0.4 * cm, spaceBefore=0.4 * cm))
            # Force page break between slides
            from reportlab.platypus import PageBreak
            story.append(PageBreak())

    doc.build(story, onFirstPage=page_frame, onLaterPages=page_frame)
    print(f"PDF written to {output_path}  ({len(SLIDES)} slides)")


if __name__ == "__main__":
    build_pdf()
