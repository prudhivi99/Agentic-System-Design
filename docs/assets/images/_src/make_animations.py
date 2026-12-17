"""
make_animations.py: builds animated GIFs for the docs, in the same sticky-note style as
make_diagrams.py.

How it works:
  1. Each frame is an SVG, drawn with the helpers from make_diagrams.py.
  2. Playwright (Node) screenshots every frame to PNG.
  3. Pillow joins the PNGs into a GIF, each frame with its own duration.

Needs: Node with the `playwright` package (and its Chromium), and Python with Pillow.
Run from the repo root:
    python3 docs/assets/images/_src/make_animations.py

Output: docs/assets/images/capstone/capstone-two-stages-animated.gif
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


def main():
    frames = timeline()
    out = OUT / "capstone" / "capstone-two-stages-animated.gif"
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        svgs = []
        for i, (st, _) in enumerate(frames):
            p = tmp / f"f{i:03d}.svg"
            p.write_text(wrap(frame(st)), encoding="utf-8")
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


if __name__ == "__main__":
    main()
