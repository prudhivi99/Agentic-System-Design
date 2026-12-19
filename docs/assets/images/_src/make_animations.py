"""
make_animations.py: builds animated GIFs for the docs, in the same sticky-note style as
make_diagrams.py.

How it works:
  1. Each frame is an SVG, drawn with the helpers from make_diagrams.py.
  2. Playwright (Node) screenshots every frame to PNG.
  3. Pillow joins the PNGs into a GIF, each frame with its own duration.

Needs: Node with the `playwright` package (and its Chromium), and Python with Pillow.
Run from the repo root:
    python3 docs/assets/images/_src/make_animations.py                 # all animations
    python3 docs/assets/images/_src/make_animations.py tool-calling    # just one

Outputs (see ANIMATIONS at the bottom):
    docs/assets/images/capstone/capstone-two-stages-animated.gif
    docs/assets/images/02-agentic-ai/tool-calling-animated.gif
    docs/assets/images/capstone/capstone-mcp-animated.gif
    docs/assets/images/capstone/capstone-flow-animated.gif   (the whole flow, steps 1-14)
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_diagrams import (  # noqa: E402  (drawing helpers shared with the static diagrams)
    ACCENT, BAD, BLUE, FONT, GOOD, GREEN, INK, MONO, ORANGE, PAPER, PINK, PURPLE, SOFT, YELLOW,
    arrow, badge, check, cross, i_brain, i_db, note, t,
)

OUT = Path(__file__).resolve().parents[1]
W, H = 1000, 640

# ---------------------------------------------------------------------------
# The "map of meaning": every chunk of sample_project as a point.
# Real embeddings have 1,536 numbers; this is a 2D picture of the idea, so the positions are
# illustrative (similar code is placed close together, as embeddings do).
# ---------------------------------------------------------------------------
DOTS = [  # name, x, y, group colour
    ("BillingService", 700, 250, ORANGE), ("BillingError", 760, 212, ORANGE), ("PlanTier", 640, 212, ORANGE),
    ("TaskService", 700, 318, ORANGE), ("PermissionPolicy", 588, 302, PURPLE),
    ("AuthService", 560, 420, PURPLE), ("AuthError", 520, 378, PURPLE), ("Role", 610, 465, PURPLE),
    ("NotificationService", 790, 420, BLUE), ("EmailClient", 850, 376, BLUE), ("SlackWebhook", 812, 478, BLUE),
    ("Database", 830, 190, GREEN), ("Task", 895, 248, GREEN), ("TaskScheduler", 800, 322, GREEN),
    ("ReportService", 700, 505, GREEN),
]
Q = (688, 268)            # where the question lands with the SAME model
Q_WRONG = (835, 452)      # where it lands with a DIFFERENT model
TOP5 = ["BillingService", "TaskService", "PlanTier", "BillingError", "PermissionPolicy"]
QUESTION = "How does the app stop a user from creating too many tasks?"
MODEL = (230, 330)        # centre of the embedding-model box
LEFT_LABELS = {"PermissionPolicy"}
STEPS = ["chunk", "embed", "point", "all", "store", "question", "embed q", "nearest 5", "LLM"]


def lerp(a, b, k):
    return a + (b - a) * k


def ease(k):
    return k * k * (3 - 2 * k)


def frame(st):
    """Draw one frame from a small dict of 'what is on screen'."""
    b = []
    stage = st.get("stage", 1)
    col = GREEN if stage == 1 else BLUE
    # header: stage pill + caption
    label = "STAGE 1 · INDEXING · once, at start-up" if stage == 1 else "STAGE 2 · /ask · every question"
    b.append(f'<rect x="30" y="22" width="{len(label) * 8.6 + 30:.0f}" height="30" rx="15" fill="{col}" stroke="{INK}" stroke-width="1.5"/>')
    b.append(t(45, 43, label, size=14, weight=800))
    b.append(t(30, 88, st["cap"], size=23, weight=800))
    if st.get("sub"):
        b.append(t(30, 115, st["sub"], size=15, color=SOFT))

    # right: the map of meaning
    if st.get("map", True):
        b.append(f'<rect x="460" y="140" width="510" height="400" rx="16" fill="#FFFFFF" stroke="#D6CCB8" stroke-width="2"/>')
        if not st.get("wrong"):
            b.append(t(475, 162, "the map of meaning: each point = one vector", size=12.5, weight=800, color=SOFT))
        b.append(t(955, 532, "2D picture of 1,536 numbers · positions illustrative", size=10.5, anchor="end", color=SOFT, italic=True))
        if st.get("wrong"):
            b.append(t(475, 162, "chunks placed by model A · question placed by model B", size=12.5, weight=800, color=BAD))
        shown = st.get("dots", 0)
        hi = st.get("hi", [])
        # nearest-5 circle
        if st.get("circle"):
            qx, qy = Q_WRONG if st.get("wrong") else Q
            b.append(f'<circle cx="{qx}" cy="{qy}" r="{st["circle"]:.0f}" fill="{YELLOW}" opacity="0.55" stroke="{ACCENT}" stroke-width="2" stroke-dasharray="6 5"/>')
        for i, (name, x, y, c) in enumerate(DOTS[:shown]):
            on = name in hi
            r = 9 if on else 7
            b.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{INK}" stroke-width="{2.4 if on else 1.4}"/>')
            left = name in LEFT_LABELS  # label on the left so it doesn't cover a neighbour
            b.append(t(x - 12 if left else x + 12, y + 4, name, size=12.5 if on else 11.5, weight=800 if on else 500,
                       anchor="end" if left else "start", color=INK if on or not hi else SOFT))
            if on and st.get("ranks"):
                b.append(badge(x + 14 if left else x - 16, y - 14, hi.index(name) + 1, r=9, fill=YELLOW))
        if st.get("qdot"):
            qx, qy = st["qdot"]
            b.append(star(qx, qy, BAD if st.get("wrong") else ACCENT))
            if st.get("qlabel"):
                lx, ly, anc = (qx - 20, qy + 5, "end") if st.get("wrong") else (qx - 14, qy - 16, "end")
                b.append(t(lx, ly, "your question", size=12.5, weight=800, anchor="end", color=BAD if st.get("wrong") else ACCENT))
        if st.get("maybe"):
            b.append(t(715, 360, "?", size=90, weight=800, anchor="middle", color=BAD))

    # left: the embedding model
    if st.get("model"):
        mx, my = MODEL
        b.append(f'<rect x="{mx - 150}" y="{my - 42}" width="300" height="84" rx="14" fill="{PURPLE}" stroke="{INK}" stroke-width="2"/>')
        b.append(i_brain(mx - 112, my, 0.9))
        b.append(t(mx + 18, my - 6, "embedding model", size=17, weight=800, anchor="middle"))
        b.append(t(mx + 18, my + 16, "text-embedding-3-small", size=12.5, anchor="middle", font=MONO, color=SOFT))
        if st.get("model_tag") and st.get("vec"):
            b.append(t(mx, my + 172, st["model_tag"], size=13, weight=800, anchor="middle", color=ACCENT))

    # a text card moving into the model
    if st.get("card"):
        text, k, fill = st["card"]
        y = lerp(160, MODEL[1] - 20, ease(k))
        w = 360
        alpha = 1 - max(0, (k - 0.75) * 4)
        b.append(f'<g opacity="{alpha:.2f}"><rect x="{MODEL[0] - w / 2}" y="{y}" width="{w}" height="62" rx="9" fill="{fill}" stroke="{INK}" stroke-width="1.6"/>')
        lines = text if isinstance(text, list) else [text]
        b.append(t(MODEL[0], y + (26 if len(lines) == 1 else 24), lines, size=14 if len(lines) == 1 else 13, weight=700, anchor="middle", font=MONO if len(lines) == 1 else FONT))
        b.append("</g>")
        if k < 0.75:
            b.append(arrow(MODEL[0], y + 66, MODEL[0], MODEL[1] - 46, width=2))

    # the numbers coming out of the model
    if st.get("vec"):
        vy = MODEL[1] + 90
        b.append(arrow(MODEL[0], MODEL[1] + 44, MODEL[0], vy - 4, width=2))
        b.append(f'<rect x="{MODEL[0] - 185}" y="{vy}" width="370" height="58" rx="9" fill="#FFFFFF" stroke="{INK}" stroke-width="1.6"/>')
        b.append(t(MODEL[0], vy + 25, "[0.012, -0.031, 0.044, 0.007, …]" if st["vec"] == "chunk" else "[0.015, -0.027, 0.041, 0.010, …]", size=14, anchor="middle", font=MONO, weight=700))
        b.append(t(MODEL[0], vy + 46, "1,536 numbers = where it sits on the map", size=12, anchor="middle", color=SOFT))

    # a point flying from the numbers to the map
    if st.get("fly"):
        (x1, y1), (x2, y2), k, kind = st["fly"]
        x, y = lerp(x1, x2, ease(k)), lerp(y1, y2, ease(k))
        if kind == "star":
            b.append(star(x, y, ACCENT))
        else:
            b.append(f'<circle cx="{x}" cy="{y}" r="9" fill="{ORANGE}" stroke="{INK}" stroke-width="2"/>')

    # list of chunks (stage 1, step 1)
    if st.get("chunks"):
        names = ["BillingService", "TaskService", "AuthService", "AuthError", "NotificationService", "Database", "… 28 chunks in total"]
        b.append(t(40, 170, "sample_project → code_parser.py →", size=14, weight=800, color=SOFT))
        for i, n in enumerate(names[:st["chunks"]]):
            y = 190 + i * 48
            last = n.startswith("…")
            b.append(f'<rect x="40" y="{y}" width="380" height="38" rx="8" fill="{"#FFFFFF" if last else GREEN}" stroke="{INK if not last else "#00000033"}" stroke-width="1.4"/>')
            b.append(t(56, y + 25, n if last else f"class {n}: …", size=14, font=MONO if not last else FONT, weight=700 if not last else 400, color=INK if not last else SOFT))

    # vector DB (stage 1, step 5)
    if st.get("db"):
        b.append(f'<rect x="60" y="180" width="350" height="250" rx="14" fill="#FFFFFF" stroke="{INK}" stroke-width="1.8"/>')
        b.append(i_db(110, 225, 1.1) + t(140, 232, "vector DB (Qdrant / Chroma)", size=15, weight=800))
        rows = [("text", "class BillingService: …"), ("vector", "[0.012, -0.031, …]"), ("file", "billing.py"), ("lines", "32–59")]
        for i, (k, v) in enumerate(rows):
            y = 280 + i * 34
            b.append(t(85, y, k, size=13, weight=800, color=SOFT) + t(160, y, v, size=13.5, font=MONO))
        b.append(t(235, 418, "× 28 chunks, saved once", size=13, weight=800, anchor="middle", color=GOOD))

    # the question card (stage 2)
    if st.get("qcard"):
        b.append(note(40, 165, 390, 110, PINK, rot=-1))
        b.append(t(60, 198, "/ask", size=15, weight=800, font=MONO, color=ACCENT))
        b.append(t(60, 226, ["How does the app stop a user", "from creating too many tasks?"], size=15, weight=700))
    if st.get("problem"):
        b.append(cross(70, 330, 1.1) + t(95, 336, "The DB can only compare", size=16, weight=800))
        b.append(t(95, 360, "numbers with numbers.", size=16, weight=800))
        b.append(t(95, 392, ["A sentence is not a point,", "so it can't find neighbours."], size=14, color=SOFT))

    # LLM answer (stage 2, step 9)
    if st.get("llm"):
        b.append(f'<rect x="40" y="165" width="400" height="360" rx="14" fill="{YELLOW}" stroke="{INK}" stroke-width="1.8"/>')
        b.append(t(60, 195, "LLM gets: question + 5 chunks", size=15, weight=800))
        for i, n in enumerate(TOP5):
            b.append(t(70, 225 + i * 24, f"{i + 1}. {n}", size=13.5, font=MONO))
        b.append(f'<line x1="60" y1="353" x2="420" y2="353" stroke="#00000033" stroke-width="1.5"/>')
        b.append(t(60, 380, "Answer:", size=14, weight=800, color=ACCENT))
        b.append(t(60, 406, ["BillingService.check_task_limit()", "in billing.py (lines 32–59) counts the", "user's tasks and raises BillingError", "when the plan's limit is reached."], size=14))

    # wrong-model note
    if st.get("wrongnote"):
        b.append(note(40, 165, 390, 300, "#FFFFFF", rot=0, tape=False))
        b.append(t(60, 200, "Chunks embedded with model A,", size=15, weight=800))
        b.append(t(60, 224, "question with model B:", size=15, weight=800))
        b.append(t(60, 262, ["Each model draws its OWN map.", "B's numbers mean nothing on A's map,", "so the question lands in a random", "place: here, near the email code."], size=14))
        b.append(cross(75, 395, 1.0) + t(98, 401, "wrong 5 chunks → wrong answer", size=14.5, weight=800, color=BAD))
        b.append(check(75, 437, 1.0) + t(98, 443, "my_claude: ONE get_embedder()", size=14.5, weight=800, color=GOOD))

    # summary frame
    if st.get("summary"):
        rows = [(GREEN, "STAGE 1 · once", "chunks → embedding model → points on the map → vector DB"),
                (BLUE, "STAGE 2 · every /ask", "question → SAME embedding model → a point → nearest 5 → LLM")]
        for i, (c, h, txt) in enumerate(rows):
            y = 175 + i * 150
            b.append(note(40, y, 920, 120, c, rot=(-0.4, 0.4)[i]))
            b.append(t(70, y + 45, h, size=20, weight=800))
            b.append(t(70, y + 85, txt, size=17))
        b.append(t(W / 2, 505, "Same model in both stages = the question and the chunks share one map.", size=17, weight=800, anchor="middle", color=ACCENT))

    # intro frame
    if st.get("intro"):
        rows = [(GREEN, "1", "STAGE 1 · once", ["Make a 'map of meaning' of your code:", "every chunk becomes a point."]),
                (BLUE, "2", "STAGE 2 · every /ask", ["Put the question on the SAME map,", "take the 5 nearest chunks."])]
        for i, (c, n, h, txt) in enumerate(rows):
            x = 40 + i * 475
            b.append(note(x, 175, 445, 300, c, rot=(-0.8, 0.8)[i]))
            b.append(badge(x + 45, 225, n, r=20))
            b.append(t(x + 80, 233, h, size=22, weight=800))
            b.append(t(x + 30, 300, txt, size=18))
        b.append(t(W / 2, 520, "Let's watch both, with sample_project.", size=17, weight=800, anchor="middle", color=ACCENT))

    # progress strip
    cur = st.get("step", 0)
    for i, s in enumerate(STEPS):
        x = 60 + i * 102
        active = i + 1 == cur
        done = i + 1 < cur
        fill = (GREEN if i < 5 else BLUE) if (active or done) else "#FFFFFF"
        b.append(badge(x, 590, i + 1, r=13 if active else 11, fill=fill))
        b.append(t(x + 18, 595, s, size=12, weight=800 if active else 400, color=INK if active else SOFT))
    return "".join(b)


def star(x, y, color):
    import math
    pts = []
    for i in range(10):
        r = 15 if i % 2 == 0 else 6.5
        a = -math.pi / 2 + i * math.pi / 5
        pts.append(f"{x + r * math.cos(a):.1f},{y + r * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{color}" stroke="{INK}" stroke-width="1.8"/>'


def wrap(body):
    defs = ('<defs><marker id="head" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" '
            f'markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/>'
            '</marker></defs>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{defs}'
            f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="20" fill="{PAPER}" stroke="#E7DFD0" stroke-width="2"/>'
            f'{body}</svg>')


def timeline():
    """List of (state, milliseconds)."""
    f = []
    vec_out = (MODEL[0], MODEL[1] + 120)
    s1 = dict(stage=1)
    f.append(({**s1, "cap": "Why indexing and embedding? Two stages", "sub": "A computer can't compare MEANINGS directly, but it can measure distances between numbers.", "map": False, "intro": True, "step": 0}, 4500))
    for n in range(1, 8):
        f.append(({**s1, "cap": "① Cut the code into chunks", "sub": "code_parser.py: one chunk = one whole class or function.", "chunks": n, "map": False, "step": 1}, 350 if n < 7 else 2600))
    base = {**s1, "cap": "② Embed: the model turns a chunk into 1,536 numbers", "sub": "Similar meaning → similar numbers. That is all an embedding is.", "model": True, "step": 2}
    for k in (0, 0.35, 0.7, 1.0):
        f.append(({**base, "card": ("class BillingService: …", k, GREEN)}, 280 if k < 1 else 400))
    f.append(({**base, "vec": "chunk"}, 3000))
    base = {**s1, "cap": "③ Those numbers are a point on a map", "sub": "The numbers are coordinates: they say WHERE the chunk sits.", "model": True, "vec": "chunk", "step": 3}
    for k in (0, 0.33, 0.66, 1.0):
        f.append(({**base, "fly": (vec_out, (700, 250), k, "dot")}, 250))
    f.append(({**base, "dots": 1}, 2400))
    base = {**s1, "cap": "④ Every chunk is embedded the same way", "sub": "Similar code lands close together: billing near billing, auth near auth.", "step": 4}
    for n in (1, 5, 8, 11, 15):
        f.append(({**base, "dots": n, "chunks": 0}, 400 if n < 15 else 3200))
    f.append(({**s1, "cap": "⑤ Store it all in the vector DB", "sub": "Text + numbers + file and lines, for all 28 chunks. Done once.", "db": True, "dots": 15, "step": 5}, 3600))
    s2 = dict(stage=2, dots=15)
    f.append(({**s2, "cap": "⑥ Now you ask a question", "sub": "my_claude must find the right chunks among the 28 points.", "qcard": True, "step": 6}, 3000))
    f.append(({**s2, "cap": "Problem: where does a SENTENCE go on this map?", "sub": "It shares almost no words with the code (\"too many\" vs. \"check_task_limit\").", "qcard": True, "problem": True, "maybe": True, "step": 6}, 4200))
    base = {**s2, "cap": "⑦ Embed the question with the SAME model", "sub": "Same model in stage 2 as in stage 1: get_embedder() in llm/factory.py.", "model": True, "model_tag": "the same model as in stage 1", "step": 7}
    for k in (0, 0.35, 0.7, 1.0):
        f.append(({**base, "card": (["How does the app stop a user", "from creating too many tasks?"], k, PINK)}, 280 if k < 1 else 400))
    f.append(({**base, "vec": "question"}, 3000))
    base = {**s2, "cap": "Now the question is a point on the SAME map", "sub": "Same model = same map, so its distance to every chunk means something.", "model": True, "vec": "question", "model_tag": "the same model as in stage 1", "step": 7}
    for k in (0, 0.33, 0.66, 1.0):
        f.append(({**base, "fly": (vec_out, Q, k, "star")}, 250))
    f.append(({**base, "qdot": Q, "qlabel": True}, 2600))
    base = {**s2, "cap": "⑧ Find the 5 nearest points (k = 5)", "sub": "Nearest points = most similar meaning. No shared words needed.", "qdot": Q, "step": 8}
    for r in (20, 45, 70, 96):
        f.append(({**base, "circle": r}, 260))
    f.append(({**base, "circle": 96, "hi": TOP5, "ranks": True}, 4200))
    f.append(({**s2, "cap": "⑨ The 5 chunks go to the LLM, which answers", "sub": "The LLM reads real code, so it can name the file and lines.", "qdot": Q, "circle": 96, "hi": TOP5, "ranks": True, "llm": True, "step": 9}, 5200))
    f.append(({**s2, "cap": "Why must it be the SAME model?", "sub": "What would happen with a different model for the question:", "wrong": True, "wrongnote": True, "qdot": Q_WRONG, "qlabel": True, "circle": 70, "hi": ["NotificationService", "EmailClient", "SlackWebhook"], "step": 0}, 5200))
    f.append(({"stage": 2, "cap": "In short", "sub": "Indexing makes the map once. Every question is placed on the same map.", "map": False, "summary": True, "step": 0}, 5500))
    return f


# ---------------------------------------------------------------------------
# Animation 2: the 8-step tool call (docs/concepts/02-agentic-ai/02-building-blocks.md)
# Uses the same example question as the capstone: the app calls search_codebase once.
# ---------------------------------------------------------------------------
TC_ARROWS = {  # step: (x1, y1, x2, y2, packet text)
    1: (175, 250, 325, 250, "question"),
    2: (565, 205, 785, 205, "question + tools"),
    3: (785, 255, 565, 255, "call search_codebase"),
    4: (420, 405, 420, 458, "run"),
    5: (480, 458, 480, 405, "5 chunks"),
    6: (565, 305, 785, 305, "tool result"),
    7: (785, 355, 565, 355, "final answer"),
    8: (325, 385, 175, 385, "answer"),
}
TC_TEXT = {
    0: ("The LLM never runs a tool. It asks; your app runs it.", "Watch one question go through all 8 steps (our capstone, my_claude)."),
    1: ("1 · The user asks the app", '"How does the app stop a user from creating too many tasks?"'),
    2: ("2 · App → LLM: the question + the list of tools", "The tool list = name, description and arguments of search_codebase."),
    3: ("3 · LLM → app: \"please call search_codebase\"", 'It only WRITES the request: search_codebase(query="task limit check").'),
    4: ("4 · The app runs the tool", "The LLM can't run code. Your app calls retrieve(query, k=5)."),
    5: ("5 · The tool returns its result", "5 code chunks come back from the vector DB."),
    6: ("6 · App → LLM: here is the tool result", "The LLM reads the chunks. Not enough? It goes back to step 3."),
    7: ("7 · LLM → app: the final answer", "No more tool calls asked for, so the loop stops."),
    8: ("8 · App → user: the answer", "Done: 2 LLM calls, 1 tool call, 4 messages."),
    9: ("ReAct = Reason (3) → Act (4, 5) → Observe (6)", "Steps 2–6 repeat when the LLM needs another tool call."),
}
TC_REACT = {3: ("REASON", PURPLE), 4: ("ACT", GREEN), 5: ("ACT", GREEN), 6: ("OBSERVE", BLUE)}
TC_MSGS = [  # (shown from step, text, colour)
    (1, "HumanMessage   the question", PINK),
    (3, "AIMessage      tool_calls=[search_codebase]", PURPLE),
    (5, "ToolMessage    5 chunks", GREEN),
    (7, "AIMessage      the final answer", PURPLE),
]


def tc_frame(st):
    step, k = st["step"], st.get("k")
    done = st.get("done", step)
    b = []
    head, sub = TC_TEXT[9 if done == 9 else step]
    b.append(t(30, 60, head, size=24, weight=800))
    b.append(t(30, 92, sub, size=15.5, color=SOFT, font=MONO if step in (1, 3) else FONT))
    if step in TC_REACT:
        lbl, col = TC_REACT[step]
        b.append(f'<rect x="{W - 200}" y="34" width="170" height="36" rx="18" fill="{col}" stroke="{INK}" stroke-width="1.6"/>')
        b.append(t(W - 115, 58, "ReAct: " + lbl, size=15, weight=800, anchor="middle"))
    # the actors
    b.append(note(30, 190, 140, 240, PINK, rot=0, tape=False))
    b.append(t(100, 320, "User", size=18, weight=800, anchor="middle"))
    b.append(note(330, 150, 230, 255, YELLOW, rot=0, tape=False))
    b.append(t(445, 180, "Your app", size=18, weight=800, anchor="middle"))
    b.append(t(445, 200, "(agent code)", size=12.5, anchor="middle", color=SOFT))
    b.append(t(445, 335, ["agent/orchestrator.py", "agent.invoke(...)"], size=12, anchor="middle", color=SOFT, font=MONO))
    b.append(note(790, 150, 180, 255, BLUE, rot=0, tape=False))
    b.append(i_brain(880, 210, 0.9, fill="#FFFFFF"))
    b.append(t(880, 262, "LLM", size=18, weight=800, anchor="middle"))
    b.append(t(880, 282, "gpt-4o", size=12.5, anchor="middle", color=SOFT, font=MONO))
    b.append(note(360, 460, 180, 70, GREEN, rot=0, tape=False))
    b.append(t(450, 490, "Tool", size=16, weight=800, anchor="middle"))
    b.append(t(450, 512, "search_codebase", size=12, anchor="middle", color=SOFT, font=MONO))
    # arrows: done = grey, current = orange, future = hidden
    for n, (x1, y1, x2, y2, _) in TC_ARROWS.items():
        if n < done or (n == step and k is None and st.get("arrived")):
            b.append(arrow(x1, y1, x2, y2, width=1.6, color="#B9AE98"))
            b.append(t(x1 - 12 if x1 == x2 and y2 > y1 else (x1 + 12 if x1 == x2 else (x1 + x2) / 2), (y1 + y2) / 2 + 4 if x1 == x2 else y1 - 7,
                       str(n), size=12, weight=800, anchor="end" if x1 == x2 and y2 > y1 else ("start" if x1 == x2 else "middle"), color="#B9AE98"))
        elif n == step and step:
            b.append(arrow(x1, y1, x2, y2, width=3, color=ACCENT))
    # the moving packet
    if step and step in TC_ARROWS:
        x1, y1, x2, y2, txt = TC_ARROWS[step]
        kk = 1.0 if st.get("arrived") else (0.0 if k is None else ease(k))
        if x1 == x2:  # short vertical arrows: stop the packet before it covers a label
            kk *= 0.55
        px, py = lerp(x1, x2, kk), lerp(y1, y2, kk)
        w = len(txt) * 7.6 + 24
        b.append(f'<rect x="{px - w / 2:.0f}" y="{py - 15:.0f}" width="{w:.0f}" height="30" rx="15" fill="#FFFFFF" stroke="{ACCENT}" stroke-width="2.4"/>')
        b.append(t(px, py + 5, txt, size=13, weight=800, anchor="middle"))
    # messages list (response["messages"])
    b.append(f'<rect x="600" y="440" width="370" height="170" rx="14" fill="#FFFFFF" stroke="#D6CCB8" stroke-width="2"/>')
    b.append(t(615, 465, 'response["messages"] so far', size=13, weight=800, color=SOFT, font=MONO))
    shown = 0
    for frm, txt, col in TC_MSGS:
        if done > frm or (done == frm and st.get("arrived")) or step == 0 and done == 9:
            y = 480 + shown * 31
            b.append(f'<rect x="615" y="{y}" width="340" height="25" rx="7" fill="{col}" stroke="{INK}" stroke-width="1"/>')
            b.append(t(625, y + 17, txt, size=12, font=MONO, weight=700))
            shown += 1
    # step dots
    b.append(t(30, 575, "step", size=12.5, weight=800, color=SOFT))
    for n in range(1, 9):
        cx = 90 + (n - 1) * 56
        on = n == step
        fill = ACCENT if on else ("#B9AE98" if n < done or done == 9 else "#FFFFFF")
        b.append(f'<circle cx="{cx}" cy="590" r="17" fill="{fill}" stroke="{INK}" stroke-width="1.5"/>')
        b.append(t(cx, 595, str(n), size=14, weight=800, anchor="middle", color="#FFFFFF" if on else INK))
    return "".join(b)


def tc_timeline():
    f = [({"step": 0, "done": 0}, 3500)]
    for n in range(1, 9):
        f.append(({"step": n}, 1300))
        for k in (0.25, 0.5, 0.75):
            f.append(({"step": n, "k": k}, 140))
        f.append(({"step": n, "arrived": True}, 3200 if n in (3, 4, 6) else 2400))
    f.append(({"step": 0, "done": 9}, 4500))
    return f


# ---------------------------------------------------------------------------
# Animation 3: MCP in my_claude (capstone_project/docs/mcp.md)
# Phase A = start-up (once), phase B = one /ask that uses a GitHub MCP tool.
# Tool counts are real (26 GitHub + 14 filesystem tools, listed with get_mcp_tools()).
# ---------------------------------------------------------------------------
MCP_TEXT = {
    0: ("MCP in my_claude: start-up, then one question", "Watch my_claude plug in 2 MCP servers, then use one of their tools."),
    1: ("1 · Read mcp_servers.json", "A list of servers to start. Secrets are only placeholders: ${GITHUB_TOKEN}, ${CWD}."),
    2: ("2 · Fill in the ${…} placeholders", "mcp_config.py: the token comes from .env, CWD = the folder you started in."),
    3: ("3 · Start each server with npx", "Each server is its own small program. my_claude talks to it through a pipe (stdio)."),
    4: ("4 · Say hello: initialize", "Client and server agree on the MCP version and what each can do."),
    5: ("5 · Ask: tools/list", "\"What tools do you have?\""),
    6: ("6 · The servers answer: 26 + 14 tools", "Each tool: a name, a description and its arguments."),
    7: ("7 · Add a prefix, merge with our 8 tools", "tool_name_prefix=True: list_issues → github_list_issues. The agent now has 48 tools."),
    8: ("8 · /ask: the LLM picks a tool", 'You: "List the open issues in prudhivi99/Agentic-System-Design"'),
    9: ("9 · tools/call, through the pipe", "The client sends the tool name and arguments to the GitHub server."),
    10: ("10 · The server calls GitHub", "It uses your GITHUB_TOKEN. my_claude itself has no GitHub code at all."),
    11: ("11 · The result comes back", "GitHub → server → client → the LLM, as a normal tool result."),
    12: ("12 · The LLM writes the answer", "To the LLM, an MCP tool is just a tool. Same 8-step loop as always."),
}
MCP_PACKETS = {  # step: list of (x1, y1, x2, y2, text)
    4: [(465, 325, 580, 325, "initialize"), (465, 495, 580, 495, "initialize")],
    5: [(465, 325, 580, 325, "tools/list"), (465, 495, 580, 495, "tools/list")],
    6: [(580, 325, 465, 325, "26 tools"), (580, 495, 465, 495, "14 tools")],
    9: [(465, 325, 580, 325, "tools/call")],
    10: [(800, 325, 845, 325, "")],
    11: [(845, 325, 465, 325, "3 issues (example)")],
}


def _packet(x1, y1, x2, y2, k, txt):
    px, py = lerp(x1, x2, ease(k)), lerp(y1, y2, ease(k))
    if not txt:
        return f'<circle cx="{px:.0f}" cy="{py:.0f}" r="10" fill="#FFFFFF" stroke="{ACCENT}" stroke-width="3"/>'
    w = len(txt) * 7.4 + 22
    return (f'<rect x="{px - w / 2:.0f}" y="{py - 14:.0f}" width="{w:.0f}" height="28" rx="14" fill="#FFFFFF" stroke="{ACCENT}" stroke-width="2.4"/>'
            + t(px, py + 5, txt, size=12.5, weight=800, anchor="middle"))


def mcp_frame(st):
    step, k = st["step"], st.get("k")
    b = []
    phase_a = step <= 7
    label = "START-UP · once" if phase_a else "/ask · every question"
    col = GREEN if phase_a else BLUE
    b.append(f'<rect x="30" y="18" width="{len(label) * 8.6 + 30:.0f}" height="28" rx="14" fill="{col}" stroke="{INK}" stroke-width="1.5"/>')
    b.append(t(45, 37, label, size=13.5, weight=800))
    head, sub = MCP_TEXT[step]
    b.append(t(30, 82, head, size=22, weight=800))
    b.append(t(30, 110, sub, size=14.5, color=SOFT))
    # host
    b.append(note(30, 135, 445, 480, YELLOW, rot=0, tape=False))
    b.append(t(45, 156, "my_claude (the host)", size=13, weight=800, color=SOFT))
    # top card: JSON (phase A) or LLM (phase B)
    b.append(f'<rect x="45" y="165" width="415" height="100" rx="10" fill="#FFFFFF" stroke="{INK}" stroke-width="1.4"/>')
    if phase_a:
        filled = step >= 2
        tok = '"ghp_…(from .env)"' if filled else '"${GITHUB_TOKEN}"'
        cwd = '"/home/…/sample_project"' if filled else '"${CWD}"'
        hl = ACCENT if step == 2 else INK
        b.append(t(58, 185, "mcp_servers.json", size=12, weight=800, color=SOFT, font=MONO))
        b.append(t(58, 204, '"github":     npx …/server-github', size=11.5, font=MONO))
        b.append(t(58, 221, "    TOKEN  = " + tok, size=11.5, font=MONO, color=hl, weight=800 if step == 2 else 400))
        b.append(t(58, 238, '"filesystem": npx …/server-filesystem', size=11.5, font=MONO))
        b.append(t(58, 255, "    FOLDER = " + cwd, size=11.5, font=MONO, color=hl, weight=800 if step == 2 else 400))
    else:
        b.append(i_brain(80, 212, 0.75, fill=PURPLE))
        b.append(t(110, 192, "LLM (gpt-4o)", size=14, weight=800))
        if step == 8 or step >= 12:
            line = "github_list_issues(owner=\"prudhivi99\"," if step == 8 else "\"There are 3 open issues: …\""
            line2 = "  repo=\"Agentic-System-Design\", state=\"open\")" if step == 8 else "(example answer)"
            b.append(t(110, 216, line, size=11.5, font=MONO, weight=800, color=ACCENT if step == 8 else INK))
            b.append(t(110, 236, line2, size=11.5, font=MONO, weight=800 if step == 8 else 400, color=ACCENT if step == 8 else SOFT))
        else:
            b.append(t(110, 220, "waiting for the tool result…", size=13, color=SOFT, italic=True))
    # tools list
    b.append(f'<rect x="45" y="275" width="275" height="325" rx="10" fill="#FFFFFF" stroke="{INK}" stroke-width="1.4"/>')
    count = "8 tools" if step < 6 else ("8 + 26 + 14" if step == 6 else "48 tools")
    b.append(t(58, 297, "the agent's tools", size=13, weight=800))
    b.append(t(307, 297, count, size=13, weight=800, anchor="end", color=ACCENT if step in (6, 7) else INK))
    b.append(f'<rect x="58" y="308" width="250" height="30" rx="7" fill="{GREEN}" stroke="{INK}" stroke-width="1"/>')
    b.append(t(68, 328, "ours: search_codebase, read_file…", size=11.5, font=MONO))
    if step >= 6:
        pre = step >= 7
        gh = ["list_issues", "create_issue", "create_pull_request", "merge_pull_request"]
        fs = ["read_text_file", "edit_file", "directory_tree"]
        y = 348
        for i, n in enumerate(gh):
            name = ("github_" if pre else "") + n
            hot = step >= 8 and n == "list_issues"
            b.append(f'<rect x="58" y="{y}" width="250" height="26" rx="7" fill="{BLUE}" stroke="{ACCENT if hot else INK}" stroke-width="{3 if hot else 1}"/>')
            b.append(t(68, y + 18, name, size=11.5, font=MONO, weight=800 if hot else 400))
            y += 30
        b.append(t(68, y + 12, "+ 22 more GitHub tools", size=11, color=SOFT, italic=True))
        y += 22
        for n in fs:
            b.append(f'<rect x="58" y="{y}" width="250" height="26" rx="7" fill="{ORANGE}" stroke="{INK}" stroke-width="1"/>')
            b.append(t(68, y + 18, ("filesystem_" if pre else "") + n, size=11.5, font=MONO))
            y += 30
        b.append(t(68, y + 12, "+ 11 more filesystem tools", size=11, color=SOFT, italic=True))
    # clients + servers + outside world (from step 3)
    if step >= 3:
        for y, name, srv, colr, outside in ((300, "client 1", "GitHub MCP server", BLUE, "github.com"), (470, "client 2", "Filesystem MCP server", ORANGE, "your project folder")):
            b.append(f'<rect x="335" y="{y}" width="130" height="50" rx="9" fill="#FFFFFF" stroke="{INK}" stroke-width="1.4"/>')
            b.append(t(400, y + 31, name, size=13, weight=800, anchor="middle", font=MONO))
            b.append(f'<line x1="465" y1="{y + 25}" x2="580" y2="{y + 25}" stroke="{SOFT}" stroke-width="3" stroke-dasharray="2 5" stroke-linecap="round"/>')
            b.append(t(522, y + 47, "stdio", size=11, anchor="middle", color=SOFT))
            b.append(f'<rect x="580" y="{y - 20}" width="220" height="90" rx="12" fill="{colr}" stroke="{INK}" stroke-width="1.8"/>')
            b.append(t(690, y + 18, srv, size=14, weight=800, anchor="middle"))
            b.append(t(690, y + 42, "started by npx", size=11.5, anchor="middle", color=SOFT))
            b.append(f'<line x1="800" y1="{y + 25}" x2="845" y2="{y + 25}" stroke="{SOFT}" stroke-width="2"/>')
            b.append(f'<rect x="845" y="{y - 10}" width="135" height="70" rx="10" fill="#FFFFFF" stroke="{INK}" stroke-width="1.3"/>')
            b.append(t(912, y + 22, outside, size=12.5 if len(outside) < 12 else 11, weight=800, anchor="middle"))
            b.append(t(912, y + 42, "HTTPS + token" if y == 300 else "only this folder", size=11, anchor="middle", color=SOFT))
        if step == 3:
            b.append(t(690, 255, "2 new programs are running", size=13, weight=800, anchor="middle", color=ACCENT))
    # packets
    for x1, y1, x2, y2, txt in MCP_PACKETS.get(step, []):
        kk = 1.0 if st.get("arrived") else (0.0 if k is None else k)
        b.append(_packet(x1, y1, x2, y2, kk, txt))
    return "".join(b)


def mcp_timeline():
    f = [({"step": 0}, 3500)]
    for n in range(1, 13):
        if n in MCP_PACKETS:
            f.append(({"step": n}, 1300))
            for k in (0.25, 0.5, 0.75):
                f.append(({"step": n, "k": k}, 150))
            f.append(({"step": n, "arrived": True}, 2400))
        else:
            f.append(({"step": n}, 3800 if n in (2, 7, 8) else 3200))
    f.append(({"step": 12}, 2500))
    return f


# ---------------------------------------------------------------------------
# The whole my_claude flow: start-up (steps 1-6, once) and one /ask (steps 7-14)
# ---------------------------------------------------------------------------
# component boxes: name -> (x, y, w, h)
FB = {
    "you": (30, 135, 175, 90), "app": (255, 135, 225, 90), "llm": (530, 135, 205, 90), "mem": (785, 135, 185, 90),
    "tools": (255, 262, 480, 112), "mcp": (785, 262, 185, 112),
    "files": (30, 410, 175, 108), "idx": (255, 410, 225, 108), "qd": (530, 410, 205, 108),
}
FLOW_TEXT = {
    0: ("The whole my_claude flow", "Steps 1–6 happen once at start-up. Steps 7–14 happen on every question."),
    1: ("1 · You type my_claude", "main.py starts the chat loop."),
    2: ("2 · Open the memory", "One SQLite connection to .memory/memory.db for the whole run."),
    3: ("3 · Cut the files into chunks", "One chunk per function or class (tree-sitter). Text files: a sliding window."),
    4: ("4 · Embed + BM25 → Qdrant", "Each chunk gets a meaning vector and keyword counts. Skipped if Qdrant has chunks."),
    5: ("5 · Start the MCP servers, build the agent", "2 servers start once (npx). Agent = LLM + 8 + 26 + 14 = 48 tools + memory."),
    6: ("6 · Pick the session → Ready", "Your session id from .memory/current_session. Now it waits for you."),
    7: ("7 · You ask a question", "The question is NOT searched yet, and never chunked."),
    8: ("8 · Question + history + 48 tools → LLM", "The chat history comes from memory. The tool list is sent on EVERY call."),
    9: ("9 · The LLM decides", "It can only write text, so it answers with a tool call: the brain picks."),
    10: ("10 · The app runs the tool", "search_codebase turns the query into a vector + BM25 counts (same model as step 4)."),
    11: ("11 · Hybrid search → top 5 chunks", "Meaning list + keyword list, merged with RRF. The 5 best chunks come back."),
    12: ("12 · Chunks → LLM: enough?", "Not enough? It calls another tool (back to step 9). Enough? It writes the answer."),
    13: ("13 · The answer", "The app prints it as Markdown in your terminal."),
    14: ("14 · Save to memory", "Question, tool calls and answer are saved. Over 4,000 tokens: old ones → 1 summary, last 6 kept."),
}
STRIP = ["start", "memory", "chunk", "embed", "MCP", "ready", "ask", "→ LLM", "decide", "tool", "search", "enough?", "answer", "save"]


# Each message: (x1, y1, x2, y2, sag, label[, stop]). It travels along a curved arrow through the gaps
# between boxes (sag = how far the middle bends down; negative = up) and stops in the middle,
# so the label never covers a box.
FLOW_PACKETS = {
    1: [(130, 225, 330, 225, 20, "my_claude")],
    2: [(455, 225, 820, 225, 26, "open memory.db", 0.65)],
    3: [(150, 410, 300, 410, -20, "auth.py, billing.py…")],
    4: [(420, 410, 580, 410, -20, "chunk + vector")],
    5: [(367, 225, 367, 262, 0, "8 + 40 tools"), (470, 225, 877, 262, 0, "npx …", 0.8)],
    6: [(820, 225, 455, 225, 26, "session id", 0.35)],
    7: [(130, 225, 330, 225, 20, "/ask what does…")],
    8: [(820, 225, 455, 225, 26, "history", 0.35), (400, 225, 620, 225, 18, "Q + history + tools")],
    9: [(620, 225, 400, 225, 18, "search_codebase(…)")],
    10: [(367, 225, 367, 262, 0, "run search_codebase"), (600, 374, 620, 410, 0, "\"AuthService login\"")],
    11: [(560, 410, 540, 374, 0, "top 5 chunks")],
    12: [(400, 225, 620, 225, 18, "5 chunks")],
    13: [(620, 225, 400, 225, 18, "the answer"), (330, 225, 130, 225, 20, "AuthService…")],
    14: [(455, 225, 820, 225, 26, "Q + tools + answer", 0.65)],
}


def _qpos(x1, y1, x2, y2, sag, k):
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2 + 2 * sag
    return ((1 - k) ** 2 * x1 + 2 * (1 - k) * k * cx + k * k * x2, (1 - k) ** 2 * y1 + 2 * (1 - k) * k * cy + k * k * y2)


def _qpath(x1, y1, x2, y2, sag, color, width, dashed=False):
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2 + 2 * sag
    dash = ' stroke-dasharray="5 5"' if dashed else ""
    return (f'<path d="M{x1},{y1} Q{cx},{cy} {x2},{y2}" fill="none" stroke="{color}" stroke-width="{width}" '
            f'stroke-linecap="round"{dash} marker-end="url(#head)"/>')


def _label(px, py, txt, stroke=ACCENT):
    w = len(txt) * 7.4 + 22
    return (f'<rect x="{px - w / 2:.0f}" y="{py - 14:.0f}" width="{w:.0f}" height="28" rx="14" fill="#FFFFFF" stroke="{stroke}" stroke-width="2.4"/>'
            + t(px, py + 5, txt, size=12.5, weight=800, anchor="middle"))


ACTIVE = {1: {"you", "app"}, 2: {"app", "mem"}, 3: {"files", "idx"}, 4: {"idx", "qd"}, 5: {"app", "tools", "mcp"},
          6: {"app", "mem"}, 7: {"you", "app"}, 8: {"app", "llm", "mem", "tools"}, 9: {"llm"}, 10: {"app", "tools", "qd"},
          11: {"qd"}, 12: {"app", "llm"}, 13: {"llm", "app", "you"}, 14: {"app", "mem"}}


def _fbox(name, col, title_, lines, active, dim):
    x, y, w, h = FB[name]
    stroke, sw = (ACCENT, 3.4) if active else (INK, 1.5)
    op = ' opacity="0.45"' if dim else ""
    out = f'<g{op}><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{col}" stroke="{stroke}" stroke-width="{sw}"/>'
    out += t(x + 14, y + 25, title_, size=14.5, weight=800)
    for i, (ln, mono) in enumerate(lines):
        out += t(x + 14, y + 47 + i * 19, ln, size=11.5 if mono else 12, font=MONO if mono else FONT, color=INK if mono else SOFT)
    return out + "</g>"


def flow_frame(st):
    step, k = st["step"], st.get("k")
    b = []
    start = step <= 6
    label = "START-UP · once" if start else "/ask · every question"
    col = GREEN if start else BLUE
    if step:
        b.append(f'<rect x="30" y="16" width="{len(label) * 8.6 + 30:.0f}" height="28" rx="14" fill="{col}" stroke="{INK}" stroke-width="1.5"/>')
        b.append(t(45, 35, label, size=13.5, weight=800))
    head, sub = FLOW_TEXT[step]
    b.append(t(30, 80, head, size=23, weight=800))
    b.append(t(30, 108, sub, size=14.5, color=SOFT))
    act = ACTIVE.get(step, set())
    built = step >= 5 or step == 0
    indexed = step >= 4 or step == 0
    # boxes
    you_lines = [("> my_claude", True)] if 1 <= step <= 6 else [("> /ask what does auth", True), ("  service do?", True)]
    if step == 13 or step == 14:
        you_lines = [("AuthService: register,", True), ("login, logout, …", True)]
    if step == 0:
        you_lines = [("types commands", False)]
    b.append(_fbox("you", "#FFFFFF", "YOU · terminal", you_lines, "you" in act, False))
    b.append(_fbox("app", YELLOW, "APP = the hands", [("main.py + agent loop", False), ("runs what the LLM asks", False)], "app" in act, False))
    llm_lines = [("gpt-4o", True), ("decides · writes answers", False)]
    if step == 9:
        llm_lines = [("→ search_codebase(", True), ('   "AuthService login")', True)]
    if step == 12:
        llm_lines = [("enough? yes → answer", True), ("no → another tool (9)", True)]
    b.append(_fbox("llm", PURPLE, "LLM = the brain", llm_lines, "llm" in act, step in range(1, 5)))
    b.append(_fbox("mem", PINK, "MEMORY", [(".memory/memory.db", True), ("chat history by thread_id", False)], "mem" in act, step == 1))
    # tools panel
    x, y, w, h = FB["tools"]
    dim = not built
    stroke, sw = (ACCENT, 3.4) if "tools" in act else (INK, 1.5)
    b.append(f'<g{" opacity=\"0.45\"" if dim else ""}><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#FFFFFF" stroke="{stroke}" stroke-width="{sw}"/>')
    b.append(t(x + 14, y + 24, "TOOLS the LLM can ask for" + ("  ·  48" if built else ""), size=14.5, weight=800))
    groups = [("ours (8)", "search_codebase, read_file, run_command…", GREEN), ("GitHub MCP (26)", "github_list_issues, github_create_issue…", BLUE),
              ("filesystem MCP (14)", "filesystem_read_text_file, …_edit_file…", ORANGE)]
    for i, (gname, ex, gc) in enumerate(groups):
        if i > 0 and not built:
            continue
        gy = y + 36 + i * 24
        hot = step == 10 and i == 0
        b.append(f'<rect x="{x + 14}" y="{gy}" width="{w - 28}" height="21" rx="6" fill="{gc}" stroke="{ACCENT if hot else INK}" stroke-width="{3 if hot else 0.8}"/>')
        b.append(t(x + 24, gy + 15, gname, size=11.5, weight=800) + t(x + 160, gy + 15, ex, size=10.8, font=MONO))
    b.append("</g>")
    b.append(_fbox("mcp", ORANGE, "MCP SERVERS", [("github  (npx, stdio)", True), ("filesystem", True), ("start once, stay on", False)], "mcp" in act, not built))
    b.append(_fbox("files", "#FFFFFF", "PROJECT FILES", [("auth.py", True), ("billing.py", True), ("task_service.py …", True)], "files" in act, step >= 7))
    idx_lines = [("1 chunk per function", False), ("or class (tree-sitter)", False), ("→ embed + BM25", False)]
    b.append(_fbox("idx", GREEN, "INDEXER", idx_lines, "idx" in act, step >= 7 or step in (1, 2)))
    qd_lines = [("vectors (meaning)", False), ("+ BM25 (exact words)", False), ("hybrid → RRF → top 5", False)] if indexed or step == 3 else [("empty", False)]
    b.append(_fbox("qd", BLUE, "QDRANT", qd_lines, "qd" in act, step in (1, 2, 3)))
    # loop arrow LLM <-> tools for /ask
    if step == 6:
        b.append(f'<rect x="530" y="160" width="205" height="40" rx="20" fill="{GREEN}" stroke="{GOOD}" stroke-width="2"/>' + t(632, 186, "✓ Ready", size=16, weight=800, anchor="middle", color=GOOD))
    if step == 14:
        b.append(t(877, 252, "summary + last 6", size=12, weight=800, anchor="middle", color=ACCENT))
    # messages: the arrow appears, the label slides to its middle
    for x1, y1, x2, y2, sag, txt, *at in FLOW_PACKETS.get(step, []):
        stop = at[0] if at else 0.5  # where the label stops on the arrow
        kk = stop if st.get("arrived") else stop * (0.0 if k is None else k)
        b.append(_qpath(x1, y1, x2, y2, sag, ACCENT, 2.6))
        b.append(_label(*_qpos(x1, y1, x2, y2, sag, kk), txt))
    if step == 0:  # overview: every arrow at once, with its step numbers
        groups = {}
        for n, msgs in FLOW_PACKETS.items():
            for x1, y1, x2, y2, sag, _, *at in msgs:
                b.append(_qpath(x1, y1, x2, y2, sag, SOFT, 1.6, dashed=True))
                mx, my = _qpos(x1, y1, x2, y2, sag, at[0] if at else 0.5)
                groups.setdefault((round(mx / 20), round(my / 20)), [mx, my, []])[2].append(n)
        for mx, my, ns in groups.values():
            b.append(_label(mx, my, ", ".join(str(n) for n in sorted(set(ns))), stroke=INK))
    # step strip
    b.append(f'<line x1="45" y1="580" x2="955" y2="580" stroke="#D6CCB8" stroke-width="3"/>')
    for i, word in enumerate(STRIP):
        n = i + 1
        cx = 45 + i * 70
        done = step == 0 or n <= step
        fill = (GREEN if n <= 6 else BLUE) if done else "#FFFFFF"
        r = 15 if n == step else 12
        b.append(f'<circle cx="{cx}" cy="580" r="{r}" fill="{fill}" stroke="{ACCENT if n == step else INK}" stroke-width="{3 if n == step else 1.3}"/>')
        b.append(t(cx, 584.5, str(n), size=11.5, weight=800, anchor="middle"))
        b.append(t(cx, 612, word, size=11.5, weight=800 if n == step else 400, anchor="middle", color=INK if n == step else SOFT))
    b.append(t(255, 552, "start-up · once", size=12, weight=800, anchor="middle", color=GOOD))
    b.append(t(675, 552, "/ask · every question (9 → 12 can repeat)", size=12, weight=800, anchor="middle", color="#1D4ED8"))
    b.append(f'<line x1="465" y1="545" x2="465" y2="625" stroke="#D6CCB8" stroke-width="2" stroke-dasharray="4 4"/>')
    return "".join(b)


def flow_timeline():
    f = [({"step": 0}, 4000)]
    for n in range(1, 15):
        f.append(({"step": n}, 1200))
        for k in (0.25, 0.5, 0.75):
            f.append(({"step": n, "k": k}, 140))
        f.append(({"step": n, "arrived": True}, 3200 if n in (5, 8, 9, 11, 12, 14) else 2500))
    f.append(({"step": 0}, 4000))
    return f


ANIMATIONS = {
    "two-stages": (timeline, frame, "capstone/capstone-two-stages-animated.gif"),
    "tool-calling": (tc_timeline, tc_frame, "02-agentic-ai/tool-calling-animated.gif"),
    "mcp": (mcp_timeline, mcp_frame, "capstone/capstone-mcp-animated.gif"),
    "flow": (flow_timeline, flow_frame, "capstone/capstone-flow-animated.gif"),
}


def render(name):
    timeline_fn, frame_fn, rel = ANIMATIONS[name]
    frames = timeline_fn()
    out = OUT / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        svgs = []
        for i, (st, _) in enumerate(frames):
            p = tmp / f"f{i:03d}.svg"
            p.write_text(wrap(frame_fn(st)), encoding="utf-8")
            svgs.append(str(p))
        js = """
const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ deviceScaleFactor: 1 });
  await p.setViewportSize({ width: %d, height: %d });
  for (const f of %s) { await p.setContent(`<html><body style="margin:0">${fs.readFileSync(f, 'utf8')}</body></html>`);
    await p.screenshot({ path: f.replace('.svg', '.png') }); }
  await b.close(); })();""" % (W, H, json.dumps(svgs))
        npm_root = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
        subprocess.run(["node", "-e", js], check=True, env={**__import__("os").environ, "NODE_PATH": npm_root})
        from PIL import Image
        imgs = [Image.open(s.replace(".svg", ".png")).convert("RGB") for s in svgs]
        pal = [im.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for im in imgs]
        pal[0].save(out, save_all=True, append_images=pal[1:], duration=[d for _, d in frames], loop=0, optimize=True)
    print("wrote", out.relative_to(OUT.parents[1]), f"({len(frames)} frames, {sum(d for _, d in frames) / 1000:.0f} s)")


def main():
    """Render every animation, or only the ones named on the command line."""
    for name in sys.argv[1:] or ANIMATIONS:
        render(name)


if __name__ == "__main__":
    main()
