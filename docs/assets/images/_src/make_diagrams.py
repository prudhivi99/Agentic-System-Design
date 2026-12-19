"""
make_diagrams.py: builds the illustrated "sticky note" diagrams used in docs/concepts/.

Why a script instead of drawing by hand?
  - Every diagram shares one style (colors, notes, icons, arrows), so they look like a set.
  - To fix a typo or change a number, edit the text below and re-run. No design tool needed.
  - Output is SVG: small files, sharp at any zoom, rendered by GitHub like any image.

Run from the repo root (no extra packages needed):
    python3 docs/assets/images/_src/make_diagrams.py

Output: docs/assets/images/01-rag/*.svg and docs/assets/images/02-agentic-ai/*.svg
"""

from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------------------
# Style
# ---------------------------------------------------------------------------
FONT = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
INK = "#1F2937"        # main text and outlines
SOFT = "#4B5563"       # secondary text
PAPER = "#FBF7EF"      # background
ACCENT = "#EA580C"     # orange underline / highlights
GOOD = "#15803D"       # check marks
BAD = "#DC2626"        # crosses

YELLOW, GREEN, BLUE = "#FEF3A0", "#C6F0D2", "#C9E0FB"
PINK, PURPLE, ORANGE = "#FAD2E6", "#E0D9FB", "#FED9B4"


def t(x, y, text, size=16, weight=400, anchor="start", color=INK, font=FONT, italic=False):
    """One or more lines of text. Pass a list for several lines."""
    lines = text if isinstance(text, list) else [text]
    style = ' font-style="italic"' if italic else ""
    if font == MONO:
        style += ' xml:space="preserve"'  # keep code indentation (SVG collapses spaces otherwise)
    out = [f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
           f'fill="{color}" text-anchor="{anchor}"{style}>']
    for i, line in enumerate(lines):
        dy = 0 if i == 0 else round(size * 1.3, 1)
        out.append(f'<tspan x="{x}" dy="{dy}">{escape(line)}</tspan>')
    out.append("</text>")
    return "".join(out)


def note(x, y, w, h, color, rot=0, tape=True):
    """A sticky note with a soft shadow and a strip of tape on top."""
    cx, cy = x + w / 2, y + h / 2
    g = [f'<g transform="rotate({rot} {cx} {cy})">',
         f'<rect x="{x + 3}" y="{y + 5}" width="{w}" height="{h}" rx="6" fill="#000" opacity="0.08"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{color}" stroke="#00000014"/>']
    if tape:
        g.append(f'<rect x="{cx - 28}" y="{y - 9}" width="56" height="18" rx="2" fill="#E9DFC4" opacity="0.85"/>')
    g.append("</g>")
    return "".join(g)


def badge(x, y, n, r=15, fill="#FFFFFF"):
    """A numbered circle: ① ② ③ ..."""
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{INK}" stroke-width="2"/>'
            + t(x, y + r * 0.38, str(n), size=r * 1.05, weight=700, anchor="middle"))


def arrow(x1, y1, x2, y2, bend=0, color=INK, dashed=False, width=2.4):
    """Arrow from (x1,y1) to (x2,y2). bend > 0 curves it."""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1
    cx, cy = mx - dy * bend, my + dx * bend
    dash = ' stroke-dasharray="6 6"' if dashed else ""
    return (f'<path d="M{x1},{y1} Q{cx},{cy} {x2},{y2}" fill="none" stroke="{color}" '
            f'stroke-width="{width}" stroke-linecap="round"{dash} marker-end="url(#head)"/>')


def check(x, y, s=1.0, color=GOOD):
    return (f'<circle cx="{x}" cy="{y}" r="{13 * s}" fill="{color}"/>'
            f'<path d="M{x - 6 * s},{y} l{4.5 * s},{5 * s} l{8 * s},{-10 * s}" fill="none" '
            f'stroke="#fff" stroke-width="{3 * s}" stroke-linecap="round" stroke-linejoin="round"/>')


def cross(x, y, s=1.0, color=BAD):
    return (f'<circle cx="{x}" cy="{y}" r="{13 * s}" fill="{color}"/>'
            f'<path d="M{x - 5 * s},{y - 5 * s} l{10 * s},{10 * s} M{x + 5 * s},{y - 5 * s} l{-10 * s},{10 * s}" '
            f'stroke="#fff" stroke-width="{3 * s}" stroke-linecap="round"/>')


def warn(x, y, s=1.0):
    return (f'<circle cx="{x}" cy="{y}" r="{13 * s}" fill="#D97706"/>'
            + t(x, y + 6 * s, "!", size=18 * s, weight=800, anchor="middle", color="#fff"))


def pill(x, y, text, fill="#FFFFFF", size=14, color=INK, font=FONT, pad=10, stroke=INK):
    """A rounded label. Width is estimated from the text length."""
    w = len(text) * size * (0.62 if font == MONO else 0.56) + pad * 2
    return (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{size + 12}" rx="{(size + 12) / 2}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            + t(x + w / 2, y + size + 3, text, size=size, anchor="middle", color=color, font=font)), w


def underline(x, y, w):
    """Hand-drawn style orange underline."""
    return (f'<path d="M{x},{y} C{x + w * 0.3},{y - 4} {x + w * 0.7},{y + 4} {x + w},{y - 1}" '
            f'fill="none" stroke="{ACCENT}" stroke-width="4" stroke-linecap="round"/>')


def title(w, text, sub=None):
    out = t(w / 2, 52, text, size=30, weight=800, anchor="middle")
    tw = len(text) * 30 * 0.56
    out += underline(w / 2 - tw / 2, 64, tw)
    if sub:
        out += t(w / 2, 94, sub, size=16, anchor="middle", color=SOFT)
    return out


def svg(w, h, body, name, folder, alt):
    defs = ('<defs><marker id="head" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" '
            f'markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/>'
            '</marker></defs>')
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
           f'role="img" aria-label="{escape(alt)}"><title>{escape(alt)}</title>{defs}'
           f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="20" fill="{PAPER}" stroke="#E7DFD0" stroke-width="2"/>'
           f'{body}</svg>\n')
    path = OUT / folder / f"{name}.svg"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(doc, encoding="utf-8")
    print("wrote", path.relative_to(OUT.parents[1]))


# ---------------------------------------------------------------------------
# Icons (simple line drawings; (x, y) = center, s = scale)
# ---------------------------------------------------------------------------
def _stroke(extra=""):
    return f'fill="none" stroke="{INK}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" {extra}'


def i_doc(x, y, s=1.0, fill="#FFFFFF"):
    w, h = 30 * s, 38 * s
    l, tp = x - w / 2, y - h / 2
    return (f'<path d="M{l},{tp} h{w * 0.65} l{w * 0.35},{w * 0.35} v{h - w * 0.35} h{-w} z" fill="{fill}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
            f'<path d="M{l + 6 * s},{tp + 16 * s} h{w - 12 * s} M{l + 6 * s},{tp + 23 * s} h{w - 12 * s} M{l + 6 * s},{tp + 30 * s} h{w - 18 * s}" {_stroke()}/>')


def i_scissors(x, y, s=1.0):
    return (f'<circle cx="{x - 9 * s}" cy="{y + 10 * s}" r="{6 * s}" {_stroke()}/>'
            f'<circle cx="{x + 9 * s}" cy="{y + 10 * s}" r="{6 * s}" {_stroke()}/>'
            f'<path d="M{x - 5 * s},{y + 5 * s} L{x + 10 * s},{y - 16 * s} M{x + 5 * s},{y + 5 * s} L{x - 10 * s},{y - 16 * s}" {_stroke()}/>')


def i_numbers(x, y, s=1.0):
    return t(x, y + 5 * s, "[0.12, -0.4, …]", size=13 * s, anchor="middle", font=MONO, weight=600)


def i_db(x, y, s=1.0, fill="#FFFFFF"):
    w, h = 34 * s, 36 * s
    l, tp = x - w / 2, y - h / 2
    ry = 6 * s
    return (f'<path d="M{l},{tp + ry} v{h - 2 * ry} a{w / 2},{ry} 0 0 0 {w},0 v{-(h - 2 * ry)}" fill="{fill}" stroke="{INK}" stroke-width="2.2"/>'
            f'<ellipse cx="{x}" cy="{tp + ry}" rx="{w / 2}" ry="{ry}" fill="{fill}" stroke="{INK}" stroke-width="2.2"/>'
            f'<path d="M{l},{y + 1 * s} a{w / 2},{ry} 0 0 0 {w},0" {_stroke()}/>')


def i_search(x, y, s=1.0):
    return (f'<circle cx="{x - 4 * s}" cy="{y - 4 * s}" r="{11 * s}" fill="#FFFFFF" stroke="{INK}" stroke-width="2.4"/>'
            f'<path d="M{x + 4 * s},{y + 4 * s} l{11 * s},{11 * s}" {_stroke("stroke-width=\"4\"")}/>')


def i_chat(x, y, s=1.0, fill="#FFFFFF"):
    return (f'<path d="M{x - 18 * s},{y - 14 * s} h{36 * s} a4,4 0 0 1 4,4 v{18 * s} a4,4 0 0 1 -4,4 h{-24 * s} l{-8 * s},{8 * s} v{-8 * s} h{-4 * s} a4,4 0 0 1 -4,-4 v{-18 * s} a4,4 0 0 1 4,-4 z" fill="{fill}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
            + t(x, y + 3 * s, "?", size=16 * s, weight=800, anchor="middle"))


def i_spark(x, y, s=1.0, fill="#FDE047"):
    p = []
    for cx, cy, r in ((x, y, 14 * s), (x + 15 * s, y - 12 * s, 6 * s)):
        p.append(f'<path d="M{cx},{cy - r} Q{cx},{cy} {cx + r},{cy} Q{cx},{cy} {cx},{cy + r} Q{cx},{cy} {cx - r},{cy} Q{cx},{cy} {cx},{cy - r} z" fill="{fill}" stroke="{INK}" stroke-width="2"/>')
    return "".join(p)


def i_plus_doc(x, y, s=1.0):
    return i_doc(x - 8 * s, y, s * 0.85) + (f'<circle cx="{x + 12 * s}" cy="{y + 10 * s}" r="{9 * s}" fill="{ACCENT}"/>'
                                           f'<path d="M{x + 12 * s},{y + 5 * s} v{10 * s} M{x + 7 * s},{y + 10 * s} h{10 * s}" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/>')


def i_bulb(x, y, s=1.0):
    return (f'<path d="M{x - 7 * s},{y + 8 * s} C{x - 18 * s},{y - 2 * s} {x - 12 * s},{y - 20 * s} {x},{y - 20 * s} C{x + 12 * s},{y - 20 * s} {x + 18 * s},{y - 2 * s} {x + 7 * s},{y + 8 * s} z" fill="#FDE047" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
            f'<path d="M{x - 6 * s},{y + 13 * s} h{12 * s} M{x - 4 * s},{y + 18 * s} h{8 * s}" {_stroke()}/>')


def i_wrench(x, y, s=1.0):
    """A gear: the 'tools' icon."""
    import math
    teeth = "".join(
        f'<rect x="{x - 4 * s}" y="{y - 19 * s}" width="{8 * s}" height="{9 * s}" rx="1.5" fill="#FFFFFF" '
        f'stroke="{INK}" stroke-width="2" transform="rotate({a} {x} {y})"/>' for a in range(0, 360, 45))
    del math
    return (teeth + f'<circle cx="{x}" cy="{y}" r="{12 * s}" fill="#FFFFFF" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="{x}" cy="{y}" r="{4.5 * s}" fill="none" stroke="{INK}" stroke-width="2.2"/>')


def i_eye(x, y, s=1.0):
    return (f'<path d="M{x - 20 * s},{y} Q{x},{y - 18 * s} {x + 20 * s},{y} Q{x},{y + 18 * s} {x - 20 * s},{y} z" fill="#FFFFFF" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="{x}" cy="{y}" r="{6 * s}" fill="{INK}"/>')


def i_brain(x, y, s=1.0, fill="#FBCFE8"):
    return (f'<path d="M{x},{y - 16 * s} C{x - 10 * s},{y - 22 * s} {x - 24 * s},{y - 12 * s} {x - 18 * s},{y - 2 * s} C{x - 26 * s},{y + 6 * s} {x - 14 * s},{y + 20 * s} {x},{y + 14 * s} '
            f'C{x + 14 * s},{y + 20 * s} {x + 26 * s},{y + 6 * s} {x + 18 * s},{y - 2 * s} C{x + 24 * s},{y - 12 * s} {x + 10 * s},{y - 22 * s} {x},{y - 16 * s} z" fill="{fill}" stroke="{INK}" stroke-width="2.2"/>'
            f'<path d="M{x},{y - 16 * s} V{y + 14 * s} M{x - 10 * s},{y - 4 * s} q5,4 10,0 M{x + 10 * s},{y + 4 * s} q-5,-4 -10,0" {_stroke()}/>')


def i_scroll(x, y, s=1.0):
    return (f'<rect x="{x - 15 * s}" y="{y - 18 * s}" width="{30 * s}" height="{36 * s}" rx="3" fill="#FFFFFF" stroke="{INK}" stroke-width="2.2"/>'
            f'<path d="M{x - 9 * s},{y - 9 * s} h{18 * s} M{x - 9 * s},{y - 2 * s} h{18 * s} M{x - 9 * s},{y + 5 * s} h{12 * s}" {_stroke()}/>'
            f'<path d="M{x + 5 * s},{y + 13 * s} l{3 * s},{3 * s} l{6 * s},{-7 * s}" {_stroke(f"stroke=\"{GOOD}\"")}/>')


def i_box(x, y, s=1.0):
    return (f'<rect x="{x - 18 * s}" y="{y - 12 * s}" width="{36 * s}" height="{26 * s}" rx="3" fill="#FFFFFF" stroke="{INK}" stroke-width="2.2"/>'
            f'<path d="M{x - 18 * s},{y - 4 * s} h{36 * s} M{x - 4 * s},{y - 12 * s} v{8 * s} M{x + 4 * s},{y - 12 * s} v{8 * s}" {_stroke()}/>')


def i_map(x, y, s=1.0):
    return (f'<path d="M{x - 18 * s},{y - 12 * s} l{12 * s},{-4 * s} l{12 * s},{4 * s} l{12 * s},{-4 * s} v{28 * s} l{-12 * s},{4 * s} l{-12 * s},{-4 * s} l{-12 * s},{4 * s} z" fill="#FFFFFF" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
            f'<path d="M{x - 6 * s},{y - 16 * s} v{28 * s} M{x + 6 * s},{y - 12 * s} v{28 * s}" {_stroke()}/>')


def i_shield(x, y, s=1.0):
    return (f'<path d="M{x},{y - 18 * s} l{15 * s},{6 * s} v{9 * s} c0,{10 * s} {-7 * s},{16 * s} {-15 * s},{19 * s} c{-8 * s},{-3 * s} {-15 * s},{-9 * s} {-15 * s},{-19 * s} v{-9 * s} z" fill="#FFFFFF" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
            f'<path d="M{x - 6 * s},{y} l{4 * s},{5 * s} l{8 * s},{-9 * s}" {_stroke(f"stroke=\"{GOOD}\"")}/>')


def i_book(x, y, s=1.0):
    return (f'<path d="M{x},{y - 12 * s} C{x - 8 * s},{y - 18 * s} {x - 18 * s},{y - 16 * s} {x - 20 * s},{y - 14 * s} v{26 * s} c{4 * s},{-3 * s} {13 * s},{-3 * s} {20 * s},{3 * s} '
            f'c{7 * s},{-6 * s} {16 * s},{-6 * s} {20 * s},{-3 * s} v{-26 * s} C{x + 18 * s},{y - 16 * s} {x + 8 * s},{y - 18 * s} {x},{y - 12 * s} z M{x},{y - 12 * s} v{27 * s}" fill="#FFFFFF" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>')


def i_code(x, y, s=1.0):
    return (f'<rect x="{x - 20 * s}" y="{y - 15 * s}" width="{40 * s}" height="{30 * s}" rx="4" fill="#FFFFFF" stroke="{INK}" stroke-width="2.2"/>'
            + t(x, y + 5 * s, "</>", size=14 * s, weight=800, anchor="middle", font=MONO))


def i_table(x, y, s=1.0):
    return (f'<rect x="{x - 18 * s}" y="{y - 14 * s}" width="{36 * s}" height="{28 * s}" rx="3" fill="#FFFFFF" stroke="{INK}" stroke-width="2.2"/>'
            f'<path d="M{x - 18 * s},{y - 5 * s} h{36 * s} M{x - 18 * s},{y + 4 * s} h{36 * s} M{x - 6 * s},{y - 14 * s} v{28 * s} M{x + 6 * s},{y - 14 * s} v{28 * s}" {_stroke("stroke-width=\"1.6\"")}/>')


def i_plug(x, y, s=1.0):
    return (f'<path d="M{x - 6 * s},{y - 18 * s} v{8 * s} M{x + 6 * s},{y - 18 * s} v{8 * s}" {_stroke("stroke-width=\"3\"")}/>'
            f'<path d="M{x - 13 * s},{y - 10 * s} h{26 * s} v{8 * s} a{13 * s},{12 * s} 0 0 1 {-26 * s},0 z" fill="#FFFFFF" stroke="{INK}" stroke-width="2.2"/>'
            f'<path d="M{x},{y + 10 * s} v{8 * s}" {_stroke("stroke-width=\"3\"")}/>')


def i_stack(x, y, s=1.0):
    p = ""
    for i in range(3):
        p += i_doc(x - 8 * s + i * 8 * s, y - 6 * s + i * 6 * s, s * 0.8)
    return p


# ---------------------------------------------------------------------------
# Diagrams: RAG
# ---------------------------------------------------------------------------
def with_without_rag():
    W, H = 1100, 560
    b = title(W, "Without RAG vs. With RAG", 'Question: "How many tasks can a free user create?"')

    # left: closed book
    b += note(50, 130, 470, 390, PINK, rot=-0.8)
    b += cross(90, 168)
    b += t(115, 175, "Without RAG  ·  closed-book exam", size=19, weight=800)
    b += i_chat(130, 255) + arrow(165, 255, 225, 255) + i_brain(270, 255) + t(270, 300, "LLM", size=14, weight=700, anchor="middle")
    b += arrow(305, 255, 365, 255)
    b += note(370, 210, 130, 95, "#FFFFFF", rot=1.5, tape=False)
    b += t(435, 240, ['"Usually', 'around 5–10,', 'depends on…"'], size=14, anchor="middle", italic=True)
    b += t(80, 365, ["• Only knows its training data", "• Never saw YOUR code", "• So it guesses, confidently"], size=16)
    b += t(80, 470, "Result: a hallucination", size=17, weight=800, color=BAD)

    # right: open book
    b += note(580, 130, 470, 390, GREEN, rot=0.8)
    b += check(620, 168)
    b += t(645, 175, "With RAG  ·  open-book exam", size=19, weight=800)
    b += i_chat(630, 255) + arrow(663, 255, 690, 255)
    b += i_search(715, 255) + t(715, 300, "search", size=14, weight=700, anchor="middle")
    b += arrow(742, 255, 770, 255)
    b += i_doc(795, 255, fill=YELLOW) + t(795, 300, "billing.py", size=13, weight=700, anchor="middle", font=MONO)
    b += arrow(818, 255, 846, 255)
    b += i_brain(880, 255) + t(880, 300, "LLM", size=14, weight=700, anchor="middle")
    b += arrow(912, 255, 935, 255)
    b += note(940, 210, 98, 95, "#FFFFFF", rot=-1.5, tape=False)
    b += t(989, 240, ['"10 tasks', '(TASK_LIMITS,', 'billing.py)"'], size=12.5, anchor="middle", italic=True)
    b += t(610, 365, ["• Looks up the code first", "• Answers from what it found", "• Can show where it came from"], size=16)
    b += t(610, 470, "Result: grounded and cited", size=17, weight=800, color=GOOD)
    svg(W, H, b, "with-without-rag", "01-rag", "Without RAG the LLM guesses the free plan limit; with RAG it searches billing.py first and answers 10 tasks with a citation.")


def chunking():
    W, H = 1100, 640
    b = title(W, "Chunking: cut documents into pieces", "So search can return just the part that answers the question.")

    # big file
    b += note(60, 140, 230, 300, "#FFFFFF", rot=-1)
    b += t(175, 172, "billing.py", size=17, weight=800, anchor="middle", font=MONO)
    for i, (lbl, col) in enumerate([("imports", "#E5E7EB"), ("class PlanTier", "#E5E7EB"), ("TASK_LIMITS", YELLOW),
                                    ("get_plan()", "#E5E7EB"), ("check_task_limit()", ORANGE), ("usage_summary()", "#E5E7EB")]):
        b += f'<rect x="85" y="{190 + i * 40}" width="180" height="30" rx="4" fill="{col}"/>'
        b += t(175, 210 + i * 40, lbl, size=13, anchor="middle", font=MONO)
    b += t(175, 470, ["1 file = many topics", "(59 lines)"], size=14, anchor="middle", color=SOFT)

    # scissors
    b += i_scissors(345, 285, 1.3) + arrow(310, 330, 385, 330)
    b += t(345, 365, "chunk_size", size=14, weight=700, anchor="middle", font=MONO)

    # chunks
    chunks = [("imports", "#F3F4F6"), ("class PlanTier", "#F3F4F6"), ("def get_plan(…)", "#F3F4F6"),
              ("TASK_LIMITS = {FREE: 10…", YELLOW), ("def check_task_limit(…)", ORANGE), ("if current_count >= limit", ORANGE)]
    for i, (lbl, col) in enumerate(chunks):
        x, y = 420 + (i % 2) * 230, 150 + (i // 2) * 95
        b += note(x, y, 210, 70, col, rot=(-1.5, 1.2, 0.8, -1, 1.4, -0.7)[i], tape=False)
        b += t(x + 105, y + 42, lbl, size=13, anchor="middle", font=MONO)
    b += t(650, 455, "6 small pieces, each about ONE thing", size=15, weight=700, anchor="middle")

    # question
    b += note(900, 180, 170, 170, PINK, rot=1.5)
    b += i_chat(985, 230)
    b += t(985, 285, ['"What is the', 'free plan limit?"'], size=14, anchor="middle", italic=True)
    b += arrow(898, 290, 868, 282)
    b += t(985, 395, ["this piece is", "the best match ✓"], size=14, weight=700, anchor="middle", color=GOOD)

    # why strip
    whys = [("Precise", "1 piece = 1 topic, so it matches well"), ("Fits the model", "embedders read ~256 tokens max"),
            ("Cheaper", "send pieces, not whole files"), ("Citable", '"found in check_task_limit"')]
    for i, (h, d) in enumerate(whys):
        x = 60 + i * 255
        b += note(x, 510, 235, 100, (GREEN, BLUE, YELLOW, PURPLE)[i], rot=(-0.8, 0.6, -0.5, 0.9)[i], tape=False)
        b += badge(x + 24, 538, i + 1, r=13)
        b += t(x + 45, 544, h, size=16, weight=800)
        b += t(x + 18, 585, d, size=13, color=SOFT)
    svg(W, H, b, "chunking", "01-rag", "Chunking cuts billing.py into small pieces, each about one topic; a question about the free plan limit returns only the TASK_LIMITS piece. Four reasons: precise, fits the model, cheaper, citable.")


def overlap():
    W, H = 1100, 450
    b = title(W, "Why overlap?", "Neighbouring chunks share a little text, so an idea on the border isn't cut in half.")
    # no overlap
    b += t(60, 160, "No overlap", size=18, weight=800)
    b += cross(200, 154, 0.8)
    b += f'<rect x="60" y="180" width="480" height="60" rx="6" fill="{BLUE}"/><rect x="540" y="180" width="500" height="60" rx="6" fill="{GREEN}"/>'
    b += f'<path d="M540,170 v80" stroke="{BAD}" stroke-width="3" stroke-dasharray="5 4"/>'
    b += t(300, 216, "chunk A: …limit = TASK_LIMITS.get(plan)", size=14, anchor="middle", font=MONO)
    b += t(790, 216, "chunk B: current_count = … if >= limit", size=14, anchor="middle", font=MONO)
    b += t(550, 270, '"limit" is set in A but used in B: neither chunk has the whole check', size=14, anchor="middle", color=BAD, weight=600)
    # with overlap
    b += t(60, 345, "With overlap", size=18, weight=800)
    b += check(215, 339, 0.8)
    b += f'<rect x="250" y="335" width="440" height="34" rx="6" fill="{BLUE}" opacity="0.9"/><rect x="560" y="375" width="480" height="34" rx="6" fill="{GREEN}" opacity="0.9"/>'
    b += f'<rect x="560" y="335" width="130" height="74" rx="6" fill="none" stroke="{ACCENT}" stroke-width="3"/>'
    b += t(405, 357, "chunk A", size=14, anchor="middle", font=MONO) + t(870, 397, "chunk B", size=14, anchor="middle", font=MONO)
    b += t(625, 326, "shared text: the whole check is in one chunk", size=13, weight=700, anchor="middle", color=ACCENT)
    svg(W, H, b, "overlap", "01-rag", "Without overlap a check is split between two chunks; with overlap the border text appears in both chunks.")


def embeddings():
    W, H = 1100, 620
    b = title(W, "Embeddings: text → numbers → a map of meaning", "Similar meaning ends up close together.")

    # left: text -> model -> numbers
    rows = [('"puppy"', "[0.81, 0.10, …]", PINK), ('"car"', "[-0.20, 0.92, …]", BLUE), ('"free plan limit"', "[0.05, -0.33, …]", YELLOW)]
    for i, (txt, vec, col) in enumerate(rows):
        y = 160 + i * 110
        b += note(50, y, 170, 60, col, rot=(-1, 1, -0.6)[i], tape=False)
        b += t(135, y + 37, txt, size=15, weight=700, anchor="middle")
        b += arrow(225, y + 30, 290, y + 30)
        b += note(400, y, 190, 60, "#FFFFFF", rot=(0.8, -0.8, 0.6)[i], tape=False)
        b += t(495, y + 37, vec, size=13, anchor="middle", font=MONO)
    b += note(290, 170, 100, 270, PURPLE, rot=0)
    b += t(340, 280, ["embedding", "model"], size=14, weight=800, anchor="middle")
    b += t(340, 360, ["MiniLM", "384", "numbers"], size=12.5, anchor="middle", color=SOFT)
    for i in range(3):
        y = 160 + i * 110 + 30
        b += arrow(390, y, 398, y)
    b += t(320, 520, ["The SAME model must embed both", "the chunks and the question."], size=15, weight=700, anchor="middle", color=ACCENT)

    # right: the map
    mx, my, mw, mh = 640, 130, 420, 440
    b += f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" rx="14" fill="#FFFFFF" stroke="#D6CFC0" stroke-width="2"/>'
    for gx in range(1, 6):
        b += f'<path d="M{mx + gx * mw / 6},{my + 10} v{mh - 20}" stroke="#F1ECE2"/>'
    for gy in range(1, 6):
        b += f'<path d="M{mx + 10},{my + gy * mh / 6} h{mw - 20}" stroke="#F1ECE2"/>'
    b += t(mx + mw / 2, my + 28, "the meaning map", size=15, weight=700, anchor="middle", color=SOFT)

    def dot(x, y, lbl, col):
        return f'<circle cx="{x}" cy="{y}" r="8" fill="{col}" stroke="{INK}" stroke-width="1.6"/>' + t(x + 14, y + 5, lbl, size=13.5)

    b += f'<ellipse cx="{mx + 105}" cy="{my + 110}" rx="90" ry="55" fill="{PINK}" opacity="0.55"/>'
    b += dot(mx + 60, my + 90, "dog", PINK) + dot(mx + 85, my + 125, "puppy", PINK) + dot(mx + 55, my + 145, "pet", PINK)
    b += f'<ellipse cx="{mx + 320}" cy="{my + 115}" rx="80" ry="50" fill="{BLUE}" opacity="0.55"/>'
    b += dot(mx + 280, my + 100, "car", BLUE) + dot(mx + 300, my + 140, "vehicle", BLUE)
    b += f'<ellipse cx="{mx + 230}" cy="{my + 320}" rx="150" ry="80" fill="{YELLOW}" opacity="0.7"/>'
    b += dot(mx + 120, my + 290, "TASK_LIMITS chunk", YELLOW) + dot(mx + 150, my + 345, "check_task_limit chunk", YELLOW)
    b += dot(mx + 260, my + 300, "billing plan", YELLOW)
    # question star
    qx, qy = mx + 200, my + 250
    b += i_spark(qx, qy, 0.9, fill=ACCENT)
    b += t(qx + 22, qy - 14, "your question", size=13.5, weight=800, color=ACCENT)
    b += f'<circle cx="{qx - 30}" cy="{qy + 65}" r="95" fill="none" stroke="{ACCENT}" stroke-width="2.5" stroke-dasharray="7 6"/>'
    b += t(mx + mw / 2, my + mh - 16, "search = take the k dots closest to the question", size=14, weight=700, anchor="middle")
    svg(W, H, b, "embeddings", "01-rag", "An embedding model turns each text into a list of numbers; on the resulting meaning map, similar texts sit close together and the question lands near the billing chunks.")


def chunk_k_grid():
    W, H = 1100, 760
    b = title(W, "Chunk size × k: the 4 combinations", "k = how many pieces come back   ·   chunk size = how big each piece is")

    b += t(445, 140, "SMALL k  (e.g. 2)", size=17, weight=800, anchor="middle")
    b += t(835, 140, "BIG k  (e.g. 10)", size=17, weight=800, anchor="middle")
    b += t(120, 260, ["SMALL", "chunks", "(256)"], size=17, weight=800, anchor="middle")
    b += t(120, 500, ["BIG", "chunks", "(1024)"], size=17, weight=800, anchor="middle")

    def blocks(x, y, n, w, h, col, gap=6, per_row=10):
        out = ""
        for i in range(n):
            r, c = divmod(i, per_row)
            out += f'<rect x="{x + c * (w + gap)}" y="{y + r * (h + gap)}" width="{w}" height="{h}" rx="3" fill="{col}" stroke="{INK}" stroke-width="1.4"/>'
        return out

    def missing(x, y, n):
        return "".join(f'<rect x="{x + i * 32}" y="{y}" width="26" height="26" rx="3" fill="none" '
                       f'stroke="#9CA3AF" stroke-width="1.6" stroke-dasharray="4 3"/>' for i in range(n))

    cells = [
        (250, 160, PINK, cross, "Too little", ["Answer comes back in fragments.", "Parts are missing → incomplete,", "or the LLM guesses the rest."],
         blocks(290, 225, 2, 26, 26, "#FFFFFF") + missing(354, 225, 2) + t(420, 244, "missing pieces", size=12.5, color=SOFT, italic=True),
         "≈ 2 × 80 tokens"),
        (640, 160, GREEN, check, "Many precise pieces", ["Small focused pieces that together", "cover the answer.", "A few unrelated pieces too."],
         blocks(680, 225, 10, 26, 26, "#FFFFFF"), "≈ 10 × 80 tokens"),
        (250, 400, GREEN, check, "Whole units", ["Full functions, nothing cut in half.", "But a 3rd file is never seen,", "and matching gets blurrier."],
         blocks(290, 465, 2, 140, 26, "#FFFFFF", per_row=2), "≈ 2 × 280 tokens"),
        (640, 400, PINK, cross, "Too much", ["The answer is in there, buried", "in noise. Slow, costly, and the", "LLM may quote the wrong code."],
         blocks(680, 461, 10, 52, 13, "#FFFFFF", gap=4, per_row=5), "≈ 10 × 280 tokens"),
    ]
    for i, (x, y, col, mark, head, lines, vis, cost) in enumerate(cells):
        b += note(x, y, 370, 215, col, rot=(-0.8, 0.7, 0.6, -0.7)[i])
        b += mark(x + 30, y + 34)
        b += t(x + 54, y + 41, head, size=19, weight=800)
        b += vis
        b += t(x + 345, y + 200, cost, size=12.5, anchor="end", color=SOFT, italic=True)
        b += t(x + 22, y + 125, lines, size=14.5)

    b += note(150, 650, 800, 80, YELLOW, rot=-0.4)
    b += t(550, 683, "Rule of thumb:  small chunks → need a bigger k   ·   big chunks → can use a smaller k", size=17, weight=800, anchor="middle")
    b += t(550, 711, "Then measure: pick the SMALLEST settings that still find the answer.", size=15, anchor="middle", color=SOFT)
    svg(W, H, b, "chunk-size-and-k", "01-rag", "Four combinations: small chunks and small k gives fragments; small chunks and big k gives many precise pieces; big chunks and small k gives whole units; big chunks and big k is too much. Rule: small chunks need a bigger k.")


def k_vs_tokens():
    W, H = 1100, 560
    b = title(W, "k, chunk size and tokens are NOT the same", "Three different things, measured in three different units.")
    cards = [
        (BLUE, "k", "HOW MANY chunks come back", "unit: chunks", "k = 3", "you choose it in code"),
        (YELLOW, "chunk_size", "HOW BIG each chunk is", "unit: characters (in our code)", "256 characters", "you choose it in code"),
        (PINK, "tokens", "pieces of text the LLM reads", "unit: tokens (~4 chars each)", "[free] [ user] [ limit]", "the tokenizer decides"),
    ]
    for i, (col, name, what, unit, ex, who) in enumerate(cards):
        x = 60 + i * 340
        b += note(x, 130, 300, 250, col, rot=(-1, 0.6, -0.5)[i])
        b += badge(x + 30, 162, i + 1)
        b += t(x + 150, 210, name, size=26, weight=800, anchor="middle", font=MONO)
        b += t(x + 150, 245, what, size=15, weight=700, anchor="middle")
        b += t(x + 150, 272, unit, size=13.5, anchor="middle", color=SOFT)
        b += f'<rect x="{x + 30}" y="{290}" width="240" height="40" rx="8" fill="#FFFFFF" stroke="#00000020"/>'
        b += t(x + 150, 316, ex, size=15, weight=700, anchor="middle", font=MONO)
        b += t(x + 150, 358, who, size=13.5, anchor="middle", color=SOFT, italic=True)

    b += note(110, 420, 880, 110, "#FFFFFF", rot=0.3)
    b += t(550, 458, "tokens sent to the LLM  ≈  k  ×  tokens per chunk", size=21, weight=800, anchor="middle", font=MONO)
    b += t(550, 492, "example:  k = 5 chunks  ×  ~80 tokens each (256 chars of code)  =  ~400 tokens", size=15, anchor="middle")
    b += t(550, 516, "Library analogy: k = how many BOOKS you take · tokens = how many WORDS are inside them", size=14, anchor="middle", color=SOFT, italic=True)
    svg(W, H, b, "k-chunk-size-tokens", "01-rag", "k is how many chunks come back, chunk size is how big each chunk is in characters, tokens are the text pieces the LLM reads. Tokens sent is roughly k times tokens per chunk.")


def where_answer_lives():
    W, H = 1100, 640
    b = title(W, "Where does the answer live?", "Pick the tool by where the knowledge is, not by habit.")
    cards = [
        (i_brain, "General knowledge", '"What is a REST API?"', "Plain LLM", BLUE, False),
        (i_doc, "One small document", '"Summarize this PDF"', "Paste it in", GREEN, False),
        (i_code, "Code on disk", '"Fix the login bug"', "grep + read files", PURPLE, False),
        (i_table, "Database / numbers", '"Sales by region in Q3?"', "SQL / a tool", ORANGE, False),
        (i_plug, "A live system", '"Is order #123 shipped?"', "API call", PINK, False),
        (i_stack, "Huge pile of text", '"Our refund policy for…"', "RAG", YELLOW, True),
    ]
    for i, (icon, where, ex, tool, col, star) in enumerate(cards):
        r, c = divmod(i, 3)
        x, y = 60 + c * 340, 130 + r * 245
        b += note(x, y, 300, 215, col, rot=((-0.8, 0.6, -0.4), (0.7, -0.6, 0.5))[r][c])
        b += badge(x + 28, y + 30, i + 1, r=14)
        b += icon(x + 150, y + 55)
        b += t(x + 150, y + 112, where, size=18, weight=800, anchor="middle")
        b += t(x + 150, y + 138, ex, size=13.5, anchor="middle", color=SOFT, italic=True)
        bw = len(tool) * 16 * 0.6 + 50
        b += f'<rect x="{x + 150 - bw / 2}" y="{y + 156}" width="{bw}" height="36" rx="18" fill="{ACCENT if star else "#FFFFFF"}" stroke="{INK}" stroke-width="1.6"/>'
        b += t(x + 150, y + 180, "→ " + tool, size=16, weight=800, anchor="middle", color="#FFFFFF" if star else INK)
        if star:
            b += i_spark(x + 275, y + 30, 0.8, fill=ACCENT)
    svg(W, H, b, "where-does-the-answer-live", "01-rag", "Six places an answer can live and the tool for each: general knowledge, plain LLM; one small document, paste it in; code on disk, grep; database, SQL; live system, API; huge pile of text, RAG.")


def two_failures():
    W, H = 1100, 470
    b = title(W, "A RAG system can fail in 2 places", "So every test checks both: was the right chunk found? Is the answer right?")
    xs = [70, 330, 590, 850]
    steps = [("Question", i_chat, PINK), ("Retriever", i_search, YELLOW), ("Chunks", i_stack, GREEN), ("LLM → Answer", i_spark, BLUE)]
    for i, (lbl, icon, col) in enumerate(steps):
        b += note(xs[i], 130, 180, 120, col, rot=(-1, 0.8, -0.6, 0.9)[i], tape=False)
        b += icon(xs[i] + 90, 175)
        b += t(xs[i] + 90, 230, lbl, size=16, weight=800, anchor="middle")
        if i < 3:
            b += arrow(xs[i] + 186, 190, xs[i + 1] - 6, 190)
    for x, n, head, lines, fix in [
        (220, 1, "Right chunk NOT found", ["Checked by: file hit, chunk hit"], "Fix: chunk size, k, embedding model"),
        (700, 2, "Chunk found, answer wrong", ["Ignored it, misread it, or invented"], 'Fix: prompt, "say not found" rule'),
    ]:
        b += f'<path d="M{x + 180},{262} v30" stroke="{BAD}" stroke-width="3" stroke-dasharray="5 4"/>'
        b += note(x, 300, 360, 140, "#FFFFFF", rot=0.5 if n == 1 else -0.5)
        b += cross(x + 30, 330, 0.9)
        b += t(x + 52, 336, f"Failure {n}: {head}", size=15.5, weight=800)
        b += t(x + 22, 372, lines, size=14, color=SOFT)
        b += t(x + 22, 410, fix, size=14, weight=700, color=GOOD)
    svg(W, H, b, "two-failures", "01-rag", "A RAG pipeline goes question, retriever, chunks, LLM. Failure 1: the retriever misses the right chunk. Failure 2: the chunk is found but the LLM ignores it or invents.")


# ---------------------------------------------------------------------------
# Diagrams: Agentic AI
# ---------------------------------------------------------------------------
def agent_loop():
    W, H = 1100, 600
    b = title(W, "The agent loop: Think → Act → Observe", "The LLM repeats this until the goal is reached.")

    b += note(50, 250, 170, 120, PINK, rot=-1.5)
    b += t(135, 290, "GOAL", size=17, weight=800, anchor="middle")
    b += t(135, 318, ['"Do scheduled', 'tasks notify?"'], size=13.5, anchor="middle", italic=True)

    pos = [(470, 115, YELLOW, i_bulb, "THINK", ["What do I know?", "What next?"]),
           (650, 345, GREEN, i_wrench, "ACT", ["Call a tool", "search_codebase(…)"]),
           (290, 345, BLUE, i_eye, "OBSERVE", ["Read the result", "scheduler.py: no notify"])]
    for i, (x, y, col, icon, head, lines) in enumerate(pos):
        b += note(x, y, 200, 170, col, rot=(0.8, -1, 1)[i])
        b += badge(x + 26, y + 28, i + 1)
        b += icon(x + 100, y + 60)
        b += t(x + 100, y + 112, head, size=19, weight=800, anchor="middle")
        b += t(x + 100, y + 136, lines, size=13, anchor="middle", color=SOFT, font=MONO if i else FONT)
    b += arrow(675, 210, 760, 335, bend=-0.18)
    b += arrow(640, 445, 500, 445, bend=-0.18)
    b += arrow(380, 335, 465, 210, bend=-0.18)
    b += arrow(225, 305, 462, 195, bend=0.15)
    b += t(560, 330, "repeat", size=16, weight=800, anchor="middle", color=ACCENT)

    b += note(880, 140, 180, 140, GREEN, rot=1.2)
    b += check(970, 180)
    b += t(970, 225, "Done?", size=18, weight=800, anchor="middle")
    b += t(970, 250, "→ final answer", size=14, anchor="middle")
    b += arrow(675, 160, 872, 190, bend=-0.08, dashed=True)
    b += t(780, 150, "when done", size=13.5, anchor="middle", color=SOFT, italic=True)
    b += t(W / 2, 572, "The LLM only ASKS for a tool call. Your code runs the tool and gives the result back.", size=15, weight=700, anchor="middle")
    svg(W, H, b, "agent-loop", "02-agentic-ai", "The agent loop: from a goal, the agent thinks, acts by calling a tool, observes the result, and repeats until done, then gives the final answer.")


def building_blocks():
    W, H = 1100, 660
    b = title(W, "The 6 building blocks of an agent", "Same LLM inside. The blocks around it make it an agent.")
    b += note(445, 255, 210, 170, PINK, rot=0)
    b += i_brain(550, 315, 1.3)
    b += t(550, 385, "AGENT", size=22, weight=800, anchor="middle")
    blocks = [
        (60, 130, YELLOW, i_brain, "1  Model", ["the LLM that thinks", "gpt-4o-mini"]),
        (60, 300, GREEN, i_scroll, "2  Instructions", ["system prompt: role,", "rules, format"]),
        (60, 470, BLUE, i_wrench, "3  Tools", ["functions it may call:", "search, APIs, files"]),
        (790, 130, PURPLE, i_box, "4  Memory", ["short: this chat", "long: saved facts"]),
        (790, 300, ORANGE, i_map, "5  Planning", ["break the goal", "into steps"]),
        (790, 470, "#D7F0F5", i_shield, "6  Guardrails", ["max steps, approvals,", "allowed tools"]),
    ]
    for i, (x, y, col, icon, head, lines) in enumerate(blocks):
        b += note(x, y, 250, 140, col, rot=(-0.8, 0.6, -0.5, 0.7, -0.6, 0.8)[i])
        b += (icon(x + 45, y + 70, 0.9) if icon is not i_brain else icon(x + 45, y + 70, 0.8, fill="#FFFFFF"))
        b += t(x + 85, y + 50, head, size=18, weight=800)
        b += t(x + 85, y + 80, lines, size=14, color=SOFT)
        if x < 400:
            b += arrow(x + 256, y + 70, 438, 340 + (y - 300) * 0.25, color=SOFT)
        else:
            b += arrow(x - 6, y + 70, 662, 340 + (y - 300) * 0.25, color=SOFT)
    svg(W, H, b, "agent-building-blocks", "02-agentic-ai", "Six building blocks around the agent: model, instructions, tools, memory, planning, guardrails.")


def classic_vs_agentic_rag():
    W, H = 1100, 520
    b = title(W, "Classic RAG vs. Agentic RAG", "Who decides what to search?")
    b += note(50, 130, 480, 350, BLUE, rot=-0.7)
    b += t(80, 172, "Classic RAG  ·  a fixed pipeline", size=19, weight=800)
    b += i_chat(110, 245) + arrow(140, 245, 190, 245)
    b += i_search(225, 245) + arrow(255, 245, 305, 245)
    b += i_spark(340, 245) + t(340, 285, "answer", size=13, anchor="middle", weight=700)
    b += t(225, 285, "1 search", size=13, anchor="middle", weight=700)
    b += t(80, 362, ["• Always searches exactly once", "• Uses your exact question as the search", "• Cheap and predictable"], size=15.5)
    b += t(80, 455, "In our code: --retrieval-only", size=14, weight=700, font=MONO, color=SOFT)

    b += note(570, 130, 480, 350, GREEN, rot=0.7)
    b += t(600, 172, "Agentic RAG  ·  the LLM drives", size=19, weight=800)
    b += i_chat(630, 245) + arrow(660, 245, 700, 245)
    b += i_brain(735, 245, 0.9) + t(735, 285, "agent", size=13, anchor="middle", weight=700)
    b += arrow(765, 232, 820, 205) + arrow(765, 258, 820, 285)
    b += pill(828, 192, "1st search", size=13)[0] + pill(828, 272, "2nd search", size=13)[0]
    b += arrow(932, 205, 975, 236) + arrow(932, 285, 975, 256)
    b += i_spark(998, 245) + t(998, 285, "answer", size=13, anchor="middle", weight=700)
    b += t(880, 325, "its own search words", size=12.5, anchor="middle", color=SOFT, italic=True)
    b += t(600, 362, ["• Decides IF and how often to search", "• Rewrites the question into better searches", "• Can also call APIs, SQL, grep"], size=15.5)
    b += t(600, 455, "In our code: create_agent + search_codebase", size=14, weight=700, font=MONO, color=SOFT)
    svg(W, H, b, "classic-vs-agentic-rag", "02-agentic-ai", "Classic RAG searches once with the exact question; agentic RAG lets the LLM decide whether to search, rewrite the query and search several times.")


# ---------------------------------------------------------------------------
# Diagrams: AST chunking (RAG page 7)
# ---------------------------------------------------------------------------
def ast_tree():
    W, H = 1100, 600
    b = title(W, "AST: code becomes a tree", "Python's ast module reads the structure, not just the characters.")

    # left: the code
    b += note(50, 140, 430, 300, "#FFFFFF", rot=-0.8)
    b += t(80, 178, "billing.py (simplified)", size=15, weight=800, color=SOFT)
    code = [("class BillingService:", PURPLE), ("    def check_task_limit(self, user):", BLUE),
            ("        if current_count >= limit:", GREEN), ('            raise BillingError("…")', ORANGE)]
    for i, (line, col) in enumerate(code):
        y = 205 + i * 52
        b += f'<rect x="72" y="{y}" width="388" height="36" rx="6" fill="{col}"/>'
        b += t(84, y + 24, line, size=14, font=MONO, weight=600)
    b += t(265, 425, "4 lines of text", size=14, anchor="middle", color=SOFT, italic=True)

    b += arrow(495, 290, 575, 290)
    b += t(535, 275, "ast.parse()", size=14, weight=800, anchor="middle", font=MONO)

    # right: the tree
    nodes = [(810, 150, "Module", "the whole file", "#F3F4F6"),
             (810, 245, "ClassDef", "BillingService", PURPLE),
             (810, 340, "FunctionDef", "check_task_limit", BLUE),
             (700, 440, "If", "current_count >= limit", GREEN),
             (920, 440, "arguments", "self, user", "#F3F4F6")]
    for x, y, kind, name, col in nodes:
        b += note(x - 95, y, 190, 62, col, rot=0, tape=False)
        b += t(x, y + 26, kind, size=16, weight=800, anchor="middle", font=MONO)
        b += t(x, y + 48, name, size=12.5, anchor="middle", color=SOFT, font=MONO)
    b += note(605, 530, 190, 52, ORANGE, rot=0, tape=False)
    b += t(700, 554, "Raise", size=16, weight=800, anchor="middle", font=MONO)
    b += t(700, 573, "BillingError", size=12.5, anchor="middle", color=SOFT, font=MONO)
    for x1, y1, x2, y2 in [(810, 212, 810, 243), (810, 307, 810, 338), (790, 402, 720, 438), (830, 402, 900, 438), (700, 502, 700, 528)]:
        b += f'<path d="M{x1},{y1} L{x2},{y2}" stroke="{INK}" stroke-width="2.2"/>'
    b += t(1050, 278, ["each box", "= a node"], size=13.5, anchor="end", color=SOFT, italic=True)
    b += t(265, 480, ["Same colour = same piece of code.", "The tree knows where each", "class and function starts and ends."],
           size=14.5, weight=700, anchor="middle")
    svg(W, H, b, "ast-tree", "01-rag", "ast.parse turns four lines of billing.py into a tree: Module, ClassDef BillingService, FunctionDef check_task_limit, If, Raise.")


def ast_vs_characters():
    W, H = 1100, 600
    b = title(W, "Chunking code: by characters vs. by AST", "Same function, check_task_limit (531 characters).")

    b += note(50, 130, 480, 420, PINK, rot=-0.6)
    b += cross(90, 168)
    b += t(115, 175, "By characters  (module 01, size 256)", size=18, weight=800)
    pieces = [("def check_task_limit(self, user):", "  plan = self.get_plan(user)", "  limit = TASK_LIMITS.get(…)"),
              ("current_count = len(…)", "  if current_count >= limit:", "    raise BillingError("),
              ('"Upgrade your plan_tier…"', "", "")]
    for i, lines in enumerate(pieces):
        y = 205 + i * 92
        b += note(85, y, 300, 78, "#FFFFFF", rot=(-1.2, 1, -0.8)[i], tape=False)
        b += t(100, y + 24, [l for l in lines if l], size=12.5, font=MONO)
        b += t(400, y + 44, f"piece {i + 1}", size=13, weight=700, color=SOFT)
    b += f'<path d="M80,{290} h330 M80,{382} h330" stroke="{BAD}" stroke-width="2.5" stroke-dasharray="7 5"/>'
    b += t(80, 510, ["Cut wherever the size runs out.", "Piece 2 has the check but not the name."], size=14.5, weight=700, color=BAD)

    b += note(570, 130, 480, 420, GREEN, rot=0.6)
    b += check(610, 168)
    b += t(635, 175, "By AST  (module 02)", size=18, weight=800)
    b += note(605, 205, 410, 150, "#FFFFFF", rot=0.6, tape=False)
    b += t(622, 232, ["class BillingService:", "  def check_task_limit(self, user):", "    plan = self.get_plan(user)",
                      "    if current_count >= limit:", "      raise BillingError(…)", "  def usage_summary(self, user): …"],
           size=12.5, font=MONO)
    b += t(1005, 232, "1 chunk", size=13, weight=700, anchor="end", color=GOOD)
    b += pill(605, 372, "type: class", size=13)[0] + pill(730, 372, "name: BillingService", size=13)[0]
    b += t(600, 440, ["Cut where the code says a unit ends:", "a whole class or a whole function.", "Each chunk also gets its type and name."],
           size=14.5, weight=700, color=GOOD)
    svg(W, H, b, "ast-vs-character-chunking", "01-rag", "By characters, check_task_limit is cut into three pieces; by AST, the whole BillingService class is one chunk with its type and name.")


def ast_uses():
    W, H = 1100, 400
    b = title(W, "Where else are ASTs used?", "Any tool that needs to UNDERSTAND code, not just read text.")
    cards = [(i_spark, "Compilers and interpreters", "turn code into something", "the computer runs", BLUE),
             (i_shield, "Linters and checkers", "spot bugs and style", "problems (e.g. Ruff)", GREEN),
             (i_wrench, "IDEs", "autocomplete, rename,", "go to definition", PURPLE),
             (i_search, "Code RAG (us!)", "cut code into whole", "classes and functions", YELLOW)]
    for i, (icon, head, l1, l2, col) in enumerate(cards):
        x = 50 + i * 255
        b += note(x, 130, 235, 230, col, rot=(-0.8, 0.6, -0.5, 0.8)[i])
        b += badge(x + 26, 158, i + 1, r=14)
        b += icon(x + 117, 205)
        b += t(x + 117, 265, head, size=16, weight=800, anchor="middle")
        b += t(x + 117, 295, [l1, l2], size=13.5, anchor="middle", color=SOFT)
    svg(W, H, b, "ast-uses", "01-rag", "ASTs are used by compilers and interpreters, linters, IDEs, and code RAG.")


def k_cut_ranked_list():
    W, H = 1100, 560
    b = title(W, "k = where you cut the ranked list", "Real run, module 02 (AST chunks): \"what is AuthService for?\"")

    # question
    b += note(50, 180, 200, 150, PINK, rot=-1.2)
    b += i_chat(150, 225)
    b += t(150, 285, ['"what is', 'AuthService for?"'], size=14, anchor="middle", italic=True)
    b += arrow(258, 255, 318, 255)
    b += t(288, 240, "search", size=13, anchor="middle", color=SOFT)

    # ranked list
    rows = [("1", "auth.py · AuthError", "97 chars, all about \"auth\"", "#FFFFFF"),
            ("2", "auth.py · AuthService", "1,884 chars: the real answer", YELLOW),
            ("3", "another chunk", "", "#FFFFFF"),
            ("4", "another chunk", "", "#FFFFFF")]
    for i, (n, name, sub, col) in enumerate(rows):
        y = 140 + i * 78
        b += note(330, y, 380, 60, col, rot=0, tape=False)
        b += badge(358, y + 30, n, r=14)
        b += t(385, y + (27 if sub else 36), name, size=15, weight=800, font=MONO)
        if sub:
            b += t(385, y + 48, sub, size=12.5, color=SOFT)
    # cut lines
    b += f'<path d="M320,{210} h400" stroke="{BAD}" stroke-width="3" stroke-dasharray="8 6"/>'
    b += t(730, 215, "k = 1 cut", size=14, weight=800, color=BAD)
    b += f'<path d="M320,{444} h400" stroke="{GOOD}" stroke-width="3" stroke-dasharray="8 6"/>'
    b += t(730, 449, "k = 4 cut", size=14, weight=800, color=GOOD)

    # outcomes
    b += note(830, 135, 230, 120, "#FFFFFF", rot=1, tape=False)
    b += cross(860, 165)
    b += t(882, 171, "k = 1", size=16, weight=800)
    b += t(848, 205, ["sees only AuthError", '→ "I could not find that"'], size=13.5)
    b += note(830, 330, 230, 120, "#FFFFFF", rot=-1, tape=False)
    b += check(860, 360)
    b += t(882, 366, "k = 4", size=16, weight=800)
    b += t(848, 400, ["sees AuthService too", "→ correct answer"], size=13.5)

    b += note(150, 478, 800, 58, YELLOW, rot=-0.3, tape=False)
    b += t(550, 513, "k is a safety margin: the right chunk is often #2 or #3, not #1.", size=17, weight=800, anchor="middle")
    svg(W, H, b, "k-cut-ranked-list", "01-rag", "Search ranks every chunk. For 'what is AuthService for?' the small AuthError chunk ranked first. k=1 cuts after rank 1 and misses AuthService; k=4 includes it and the agent answers correctly.")


def course_roadmap():
    W, H = 1100, 470
    b = title(W, "Course roadmap: 5 sections", "From retrieval basics to a production AI coding agent.")
    sections = [("Foundation +", "Knowledge Systems", "RAG, embeddings,", "vector search, evals", YELLOW),
                ("Context", "Engineering", "memory, token budget,", "compression", GREEN),
                ("Agent Systems +", "Harness Engineering", "tools, MCP,", "multi-agent", BLUE),
                ("Production AI /", "LLMOps", "tracing, evals, cost,", "caching, guardrails", PURPLE),
                ("Capstone", "AI coding agent", "design it, then", "build it", ORANGE)]
    for i, (h1, h2, d1, d2, col) in enumerate(sections):
        x = 40 + i * 210
        b += note(x, 150, 190, 210, col, rot=(-1, 0.8, -0.6, 0.9, -0.8)[i])
        b += badge(x + 28, 180, i + 1)
        b += t(x + 95, 232, [h1, h2], size=15.5, weight=800, anchor="middle")
        b += t(x + 95, 300, [d1, d2], size=13, anchor="middle", color=SOFT)
        if i < 4:
            b += arrow(x + 192, 255, x + 208, 255)
    # you are here
    b += f'<path d="M555,395 v-28" stroke="{ACCENT}" stroke-width="3" marker-end="url(#head)"/>'
    b += note(460, 398, 190, 50, "#FFFFFF", rot=0, tape=False)
    b += t(555, 429, "you are here: week 4", size=14, weight=800, anchor="middle", color=ACCENT)
    b += i_spark(1035, 140, 0.9, fill=ACCENT)
    svg(W, H, b, "course-roadmap", "course", "The course has 5 sections: Foundation and Knowledge Systems, Context Engineering, Agent Systems and Harness Engineering, Production AI and LLMOps, and the AI coding agent capstone. Week 4 is section 3.")


# ---------------------------------------------------------------------------
# Diagrams: lexical search, BM25 and hybrid RAG (RAG pages 8 and 9)
# ---------------------------------------------------------------------------
def inverted_index():
    W, H = 1100, 540
    b = title(W, "The inverted index: word → documents", "3 of the 5 docs from 1_bm25_visualization.py. Built once, then lookups are instant.")
    docs = [("D0", "create_invoice  generate invoice", "for order  calculate invoice total"),
            ("D1", "create_payment  process payment", "validate payment method  charge card"),
            ("D3", "send_invoice  email invoice", "to customer  attach invoice pdf")]
    b += t(60, 140, "Documents (forward: doc → words)", size=15, weight=800, color=SOFT)
    for i, (d, l1, l2) in enumerate(docs):
        y = 160 + i * 100
        b += note(55, y, 400, 80, "#FFFFFF", rot=(-0.8, 0.6, -0.5)[i], tape=False)
        b += t(78, y + 32, d, size=16, weight=800, font=MONO, color=ACCENT)
        b += t(125, y + 32, [l1, l2], size=13, font=MONO)
    b += arrow(470, 300, 545, 300)
    b += t(508, 285, "flip it", size=13, weight=700, anchor="middle", color=SOFT)

    b += t(570, 140, "Inverted index (word → docs)", size=15, weight=800, color=SOFT)
    rows = [("invoice", "D0 (×2) · D3 (×2)", YELLOW), ("payment", "D1 (×2)", "#FFFFFF"),
            ("customer", "D3", "#FFFFFF"), ("generate", "D0", "#FFFFFF"), ("card", "D1", "#FFFFFF")]
    for i, (w, ds, col) in enumerate(rows):
        y = 160 + i * 58
        b += f'<rect x="570" y="{y}" width="170" height="44" rx="6" fill="{col}" stroke="#00000022"/>'
        b += t(655, y + 28, w, size=15, weight=800, anchor="middle", font=MONO)
        b += f'<path d="M745,{y + 22} h30" stroke="{INK}" stroke-width="2" marker-end="url(#head)"/>'
        b += f'<rect x="782" y="{y}" width="200" height="44" rx="6" fill="{col}" stroke="#00000022"/>'
        b += t(882, y + 28, ds, size=14, anchor="middle", font=MONO)
    b += note(560, 462, 470, 56, PINK, rot=-0.4, tape=False)
    b += t(795, 496, 'query "invoice"  →  look up 1 row  →  D0, D3', size=15, weight=800, anchor="middle", font=MONO)
    b += t(255, 492, ["Like the index at the back of a book:", "word → pages, so you never read every page."],
           size=14, anchor="middle", color=SOFT, italic=True)
    svg(W, H, b, "inverted-index", "01-rag", "Documents are flipped into an inverted index that maps each word to the documents containing it; the query word invoice looks up one row and gets D0 and D3.")


def bm25_factors():
    W, H = 1100, 560
    b = title(W, "BM25 scores a match with 3 ideas", "For each query word found in a document, then added up over all query words.")
    cards = [
        (YELLOW, "Term frequency", "the word appears MORE often", "→ higher score", "…but with diminishing returns:", "the 10th mention adds little"),
        (GREEN, "Word rarity (IDF)", "the word is RARE across docs", "→ counts more", '"invoice" in 2 of 5 docs: 0.88', '"customer" in 3 of 5 docs: 0.54'),
        (BLUE, "Length penalty", "the document is LONGER than", "average → score goes down", "long docs contain more words", "by size, not by relevance"),
    ]
    for i, (col, head, l1, l2, l3, l4) in enumerate(cards):
        x = 55 + i * 340
        b += note(x, 135, 310, 290, col, rot=(-0.8, 0.6, -0.5)[i])
        b += badge(x + 28, 165, i + 1)
        b += t(x + 155, 215, head, size=19, weight=800, anchor="middle")
        b += t(x + 155, 250, [l1, l2], size=14.5, anchor="middle", weight=600)
        b += f'<path d="M{x + 30},{300} h250" stroke="#00000022"/>'
        b += t(x + 155, 335, [l3, l4], size=13.5, anchor="middle", color=SOFT, italic=(i != 1), font=MONO if i == 1 else FONT)
    # small saturation curve on card 1
    b += f'<path d="M95,{415} Q150,{372} 210,{370} T330,{366}" fill="none" stroke="{ACCENT}" stroke-width="3"/>'
    b += note(140, 455, 820, 75, "#FFFFFF", rot=0.3, tape=False)
    b += t(550, 487, "score(doc)  =  Σ over query words:  rarity  ×  frequency (adjusted for length)", size=17, weight=800, anchor="middle", font=MONO)
    b += t(550, 514, "A word that is not in the document adds 0. No word in common → score 0.", size=14, anchor="middle", color=SOFT)
    svg(W, H, b, "bm25-three-factors", "01-rag", "BM25 uses term frequency with diminishing returns, word rarity (IDF), and a document length penalty; the score is the sum over query words of rarity times length-adjusted frequency.")


def semantic_vs_lexical():
    W, H = 1100, 600
    b = title(W, "Semantic vs. lexical search", "Real results from modules 02 and 03: each one wins different questions.")
    b += note(50, 130, 480, 380, BLUE, rot=-0.6)
    b += t(80, 172, "Semantic (embeddings)", size=20, weight=800)
    b += t(80, 198, "matches MEANING", size=14, weight=700, color=SOFT)
    b += t(80, 236, ["✓  different words, same idea", "✓  synonyms, everyday language", "✗  exact names, IDs, error codes"], size=15)
    b += note(75, 340, 430, 145, "#FFFFFF", rot=0.5, tape=False)
    b += t(95, 370, "Example", size=13, weight=800, color=SOFT)
    b += t(95, 398, ['"generate bill" ≈ "create invoice"', "(same meaning, no shared word)", " ", '"AuthService" with k=1 (module 02)', "→ returned AuthError ✗"], size=13.5, font=MONO)

    b += note(570, 130, 480, 380, YELLOW, rot=0.6)
    b += t(600, 172, "Lexical (BM25)", size=20, weight=800)
    b += t(600, 198, "matches exact WORDS", size=14, weight=700, color=SOFT)
    b += t(600, 236, ["✓  class names, functions, APIs", "✓  error messages, IDs", "✗  synonyms, other wordings"], size=15)
    b += note(595, 340, 430, 145, "#FFFFFF", rot=-0.5, tape=False)
    b += t(615, 370, "Example", size=13, weight=800, color=SOFT)
    b += t(615, 398, ['"AuthService"  →  class AuthService #1 ✓', "(module 03, sample_project)", " ", '"generate bill"  →  send_invoice', "scores 0 (BM25 demo) ✗"], size=13.5, font=MONO)

    b += note(250, 530, 600, 50, GREEN, rot=-0.3, tape=False)
    b += t(550, 562, "Neither always wins  →  use both: Hybrid RAG", size=18, weight=800, anchor="middle")
    svg(W, H, b, "semantic-vs-lexical", "01-rag", "Semantic search matches meaning and handles synonyms but misses exact names; lexical BM25 matches exact words like AuthService but misses synonyms. Using both is hybrid RAG.")


def hybrid_rag():
    W, H = 1100, 600
    b = title(W, "Lexical + semantic hybrid (module 04)", "Run both searches, then merge the two ranked lists.")
    b += note(40, 250, 170, 120, PINK, rot=-1)
    b += i_chat(125, 290)
    b += t(125, 345, "question", size=15, weight=800, anchor="middle")
    b += arrow(215, 290, 290, 210) + arrow(215, 330, 290, 410)

    b += note(300, 140, 230, 140, BLUE, rot=0.6)
    b += i_db(345, 195, 0.9)
    b += t(445, 190, ["Semantic", "search"], size=15, weight=800, anchor="middle")
    b += t(415, 255, "vector DB", size=13, anchor="middle", color=SOFT)
    b += note(300, 340, 230, 140, YELLOW, rot=-0.6)
    b += i_search(345, 395, 0.9)
    b += t(445, 390, ["Lexical", "search"], size=15, weight=800, anchor="middle")
    b += t(415, 455, "BM25 index", size=13, anchor="middle", color=SOFT)

    lists = [(165, ["1  A", "2  B", "3  C"]), (365, ["1  C", "2  A", "3  D"])]
    for y, items in lists:
        b += arrow(535, y + 45, 580, y + 45)
        b += f'<rect x="585" y="{y}" width="110" height="96" rx="8" fill="#FFFFFF" stroke="#00000022"/>'
        b += t(605, y + 28, items, size=14, font=MONO, weight=700)
    b += arrow(700, 213, 760, 280) + arrow(700, 413, 760, 340)

    b += note(765, 220, 160, 180, GREEN, rot=0.8)
    b += t(845, 262, "Merge", size=18, weight=800, anchor="middle")
    b += t(845, 290, "(weighted RRF)", size=13, anchor="middle", color=SOFT)
    b += t(845, 330, ["1  A", "2  C", "3  B", "4  D"], size=14, font=MONO, weight=700, anchor="middle")
    b += arrow(930, 310, 980, 310)
    b += i_spark(1020, 300)
    b += t(1020, 345, "LLM", size=14, weight=800, anchor="middle")

    b += note(140, 512, 820, 66, "#FFFFFF", rot=-0.3, tape=False)
    b += t(550, 540, "A and C appear in BOTH lists, so they rise to the top.", size=16, weight=800, anchor="middle")
    b += t(550, 564, "Each list gives a chunk  weight / (60 + rank)  points; add them up. Equal weights shown.", size=13.5, anchor="middle", color=SOFT)
    svg(W, H, b, "hybrid-rag", "01-rag", "Hybrid RAG sends the question to semantic search and BM25 lexical search, then merges the two ranked lists with reciprocal rank fusion; chunks found by both rise to the top before going to the LLM.")


def hybrid_vs_agentic():
    W, H = 1100, 500
    b = title(W, "Two ways to use both searches", "Fixed hybrid pipeline, or let an agent choose.")
    b += note(50, 130, 480, 330, GREEN, rot=-0.6)
    b += t(80, 172, "Hybrid RAG  ·  always both", size=19, weight=800)
    b += i_chat(110, 245) + arrow(140, 235, 200, 205) + arrow(140, 255, 200, 285)
    b += pill(205, 190, "semantic", size=13)[0] + pill(205, 270, "BM25", size=13)[0]
    b += arrow(300, 205, 345, 235) + arrow(275, 285, 345, 255)
    b += pill(350, 230, "merge", size=13, fill=YELLOW)[0]
    b += t(80, 350, ["• Your code runs both on every question", "• Simple, predictable, one LLM call", "• Pays for both searches every time"], size=15)

    b += note(570, 130, 480, 330, BLUE, rot=0.6)
    b += t(600, 172, "Agentic RAG  ·  the LLM picks", size=19, weight=800)
    b += i_chat(630, 245) + arrow(660, 245, 700, 245)
    b += i_brain(735, 245, 0.9) + t(735, 285, "agent", size=13, weight=700, anchor="middle")
    b += arrow(765, 228, 815, 200) + arrow(767, 245, 815, 245) + arrow(765, 262, 815, 290)
    b += pill(820, 186, "semantic_search", size=12.5)[0] + pill(820, 232, "keyword_search", size=12.5)[0] + pill(820, 278, "sql / api …", size=12.5)[0]
    b += t(600, 350, ['• "AuthService" → keyword_search', '• "why can\'t free users…" → semantic_search', "• Can retry if a result isn't good enough"], size=15)
    svg(W, H, b, "hybrid-vs-agentic", "01-rag", "Hybrid RAG always runs semantic and BM25 search and merges them; agentic RAG lets the LLM choose which search tool to call for each question.")


def hybrid_architecture():
    W, H = 1100, 560
    b = title(W, "Hybrid RAG is an architecture, not one technique", "Several retrievers, each with a different strength, merged into one final context.")
    b += note(40, 215, 160, 120, PINK, rot=-1)
    b += i_chat(120, 255)
    b += t(120, 310, "question", size=15, weight=800, anchor="middle")
    rets = [(140, YELLOW, "Retriever 1", "e.g. lexical: exact words"),
            (255, BLUE, "Retriever 2", "e.g. semantic: meaning"),
            (370, GREEN, "Retriever N", "graph, SQL, another model…")]
    for y, col, name, strength in rets:
        b += arrow(205, 275, 285, y + 40, bend=0)
        b += note(290, y, 290, 82, col, rot=0, tape=False)
        b += t(312, y + 33, name, size=16, weight=800)
        b += t(312, y + 60, strength, size=13.5, color=SOFT)
        b += arrow(585, y + 40, 665, 275)
    b += note(670, 205, 170, 140, ORANGE, rot=0.8)
    b += t(755, 262, ["Merge", "+ rank"], size=17, weight=800, anchor="middle")
    b += t(755, 318, "e.g. RRF", size=13, anchor="middle", color=SOFT)
    b += arrow(845, 275, 895, 275)
    b += note(900, 215, 160, 120, "#FFFFFF", rot=-0.8)
    b += i_stack(960, 258, 0.8)
    b += t(980, 310, "final context", size=14, weight=800, anchor="middle")
    b += t(980, 365, "→ LLM", size=15, weight=800, anchor="middle")
    b += note(150, 485, 800, 48, YELLOW, rot=-0.3, tape=False)
    b += t(550, 516, "Each retriever covers what the others miss.", size=17, weight=800, anchor="middle")
    svg(W, H, b, "hybrid-architecture", "01-rag", "Hybrid RAG sends the question to several retrievers with different strengths, then merges and ranks their results into one final context for the LLM.")


def hybrid_combinations():
    W, H = 1100, 470
    b = title(W, "Hybrid retrieval can combine any approaches", "Pick retrievers whose strengths cover each other's gaps.")
    cards = [(YELLOW, i_search, "Lexical + Semantic", "exact names + meaning", "most common · module 04", True),
             (GREEN, i_map, "Semantic + Graph", "meaning + relationships", '"who calls what?"', False),
             (BLUE, i_table, "Semantic + SQL", "meaning + exact numbers", '"tasks per plan tier"', False),
             (PURPLE, i_stack, "Several vector retrievers", "different embedding models", "e.g. text model + code model", False)]
    for i, (col, icon, head, l1, l2, star) in enumerate(cards):
        x = 45 + i * 260
        b += note(x, 130, 240, 290, col, rot=(-0.8, 0.6, -0.5, 0.8)[i])
        b += badge(x + 26, 158, i + 1, r=14)
        b += icon(x + 120, 210)
        b += t(x + 120, 280, head, size=16.5, weight=800, anchor="middle")
        b += t(x + 120, 310, l1, size=14, anchor="middle", weight=600)
        b += t(x + 120, 350, l2, size=13, anchor="middle", color=ACCENT if star else SOFT, italic=not star, weight=700 if star else 400)
        if star:
            b += i_spark(x + 210, 158, 0.75, fill=ACCENT)
    svg(W, H, b, "hybrid-combinations", "01-rag", "Four example hybrid combinations: lexical plus semantic (most common, module 04), semantic plus graph, semantic plus SQL, and several vector retrievers with different embedding models.")


# ---------------------------------------------------------------------------
# Diagrams: advanced RAG patterns (RAG page 11)
# ---------------------------------------------------------------------------
def advanced_rag_map():
    W, H = 1100, 600
    b = title(W, "Add one extra step → a new kind of RAG", "Basic RAG is ingest → retrieve → generate. Each advanced pattern plugs into one step.")
    stages = [("Ingest", "chunk · embed · store", YELLOW),
              ("Query", "the user's question", PINK),
              ("Retrieve", "find chunks", BLUE),
              ("Check chunks", "keep the good ones", GREEN),
              ("Generate", "LLM answers", PURPLE),
              ("Check answer", "is it supported?", ORANGE)]
    for i, (name, sub, col) in enumerate(stages):
        x = 30 + i * 178
        b += note(x, 130, 160, 92, col, rot=0, tape=False)
        b += badge(x + 22, 152, i + 1, r=13)
        b += t(x + 80, 180, name, size=16, weight=800, anchor="middle")
        b += t(x + 80, 204, sub, size=12.5, anchor="middle", color=SOFT)
        if i < 5:
            b += arrow(x + 162, 176, x + 176, 176, width=2)
    b += t(W / 2, 252, "steps 1, 3 and 5 = basic RAG     ·     steps 2, 4 and 6 = optional extra steps", size=13.5, anchor="middle", color=SOFT, italic=True)
    patterns = [
        ["Agentic chunking", "Table-aware chunks", "RAPTOR (summary tree)"],
        ["Query rewriting", "Multi-query", "HyDE"],
        ["Hybrid (BM25 + vector)", "Agentic routing", "Other sources: web, SQL"],
        ["Reranking", "Corrective RAG", "(grade the chunks)"],
        ["Repeat the question", "in the prompt", "(research idea)"],
        ["Self-RAG", "Fact-check / judge", "Citations"],
    ]
    for i, items in enumerate(patterns):
        x = 30 + i * 178
        b += f'<path d="M{x + 80},228 v{-0}" />'
        b += arrow(x + 80, 270, x + 80, 294, color=SOFT, width=2)
        for j, item in enumerate(items):
            y = 300 + j * 52
            muted = item.startswith("(") or item == "in the prompt"
            b += f'<rect x="{x + 5}" y="{y}" width="150" height="40" rx="8" fill="#FFFFFF" stroke="{"#00000010" if muted else "#00000025"}"/>'
            b += t(x + 80, y + 25, item, size=12.5, weight=400 if muted else 700, anchor="middle", color=SOFT if muted else INK, italic=muted)
    b += note(150, 480, 800, 90, YELLOW, rot=-0.3, tape=False)
    b += t(550, 515, "Every extra step = better answers, but more LLM calls, cost and latency.", size=17, weight=800, anchor="middle")
    b += t(550, 545, "Add a step only when your test cases show the problem it fixes.", size=14.5, anchor="middle", color=SOFT)
    svg(W, H, b, "advanced-rag-map", "01-rag", "A map of advanced RAG: ingest, query, retrieve, check chunks, generate, check answer, with the patterns that plug into each step, such as RAPTOR, HyDE, hybrid, reranking, Corrective RAG and Self-RAG.")


def hyde():
    W, H = 1100, 500
    b = title(W, "HyDE: search with a made-up answer", "Hypothetical Document Embeddings: questions and answers look different. Answers look like answers.")
    b += note(40, 150, 200, 130, PINK, rot=-1)
    b += i_chat(140, 192)
    b += t(140, 245, ['"how are free users', 'stopped?"'], size=13, anchor="middle", italic=True)
    b += arrow(245, 215, 300, 215)
    b += note(305, 150, 170, 130, PURPLE, rot=0.8)
    b += i_brain(390, 195, 0.9, fill="#FFFFFF")
    b += t(390, 250, "LLM writes a", size=13.5, anchor="middle", weight=700)
    b += t(390, 268, "fake answer", size=13.5, anchor="middle", weight=700)
    b += arrow(480, 215, 535, 215)
    b += note(540, 140, 250, 150, "#FFFFFF", rot=-0.8, tape=False)
    b += t(560, 168, "hypothetical document", size=12.5, weight=800, color=SOFT)
    b += t(560, 194, ["def check_limit(user):", "  if count >= limit:", "    raise LimitError(...)"], size=12.5, font=MONO)
    b += t(560, 270, "may be wrong: that's OK", size=12.5, color=BAD, italic=True)
    b += arrow(795, 215, 850, 215)
    b += t(822, 200, "embed", size=12.5, anchor="middle", color=SOFT)
    b += note(855, 150, 200, 130, BLUE, rot=1)
    b += i_db(955, 195, 0.9)
    b += t(955, 248, ["vector search", "→ REAL chunks"], size=13.5, weight=700, anchor="middle")
    b += note(110, 345, 880, 120, YELLOW, rot=-0.3, tape=False)
    b += t(550, 380, "The fake answer is used only to SEARCH, never shown to the user.", size=17, weight=800, anchor="middle")
    b += t(550, 410, "It sounds like real code, so it lands close to real code on the meaning map.", size=14.5, anchor="middle")
    b += t(550, 438, "The LLM then answers from the REAL chunks it found.", size=14.5, anchor="middle")
    svg(W, H, b, "hyde", "01-rag", "HyDE: the LLM writes a hypothetical answer to the question, that answer is embedded and used for vector search, and the real chunks found are used to answer.")


def corrective_vs_self_rag():
    W, H = 1100, 560
    b = title(W, "Corrective RAG vs. Self-RAG", "Two ways to add a check step. They check different things.")
    b += note(50, 130, 480, 390, GREEN, rot=-0.6)
    b += t(80, 172, "Corrective RAG (CRAG)", size=20, weight=800)
    b += t(80, 198, "checks the CHUNKS, before answering", size=14, weight=700, color=SOFT)
    b += pill(80, 222, "retrieve", size=13)[0] + arrow(168, 235, 195, 235, width=2)
    b += pill(200, 222, "grade each chunk", size=13, fill=YELLOW)[0]
    b += t(80, 290, "an evaluator (often a small, separate model)", size=13, color=SOFT, italic=True)
    rows = [(check, "good", "→ use them (cleaned up)"), (warn, "unsure", "→ use them + web search"), (cross, "bad", "→ throw away, web search")]
    for i, (mark, lab, act) in enumerate(rows):
        y = 330 + i * 46
        b += mark(95, y, 0.8)
        b += t(118, y + 5, lab, size=15, weight=800)
        b += t(190, y + 5, act, size=14.5)
    b += t(80, 485, "Then generate the answer as usual.", size=14, weight=700)

    b += note(570, 130, 480, 390, BLUE, rot=0.6)
    b += t(600, 172, "Self-RAG", size=20, weight=800)
    b += t(600, 198, "the model checks ITSELF, step by step", size=14, weight=700, color=SOFT)
    qs = [("1", "Do I need to retrieve at all?"), ("2", "Is this chunk relevant?"),
          ("3", "Is my answer supported by it?"), ("4", "Is my answer useful?")]
    for i, (n, q) in enumerate(qs):
        y = 240 + i * 52
        b += badge(615, y, n, r=13)
        b += t(640, y + 5, q, size=15)
    b += t(600, 465, ["The same model answers and critiques,", "trained to emit these checks itself."], size=13.5, color=SOFT, italic=True)
    svg(W, H, b, "corrective-vs-self-rag", "01-rag", "Corrective RAG grades retrieved chunks with an evaluator and falls back to web search when they are bad; Self-RAG has the same model decide when to retrieve and critique relevance, support and usefulness of its own answer.")


def raptor_tree():
    W, H = 1100, 560
    b = title(W, "RAPTOR: a tree of summaries", "Build summaries of summaries, then search every level at once.")
    # level 0 chunks
    xs = [60 + i * 112 for i in range(8)]
    for x in xs:
        b += note(x, 420, 95, 46, YELLOW, rot=0, tape=False)
        b += t(x + 47, 449, "chunk", size=12.5, anchor="middle")
    # level 1 summaries
    groups = [xs[0:3], xs[3:6], xs[6:8]]
    l1 = [(sum(g) / len(g) + 47 - 50, g) for g in groups]
    for cx, kids in l1:
        b += note(cx - 70 + 50, 295, 140, 50, GREEN, rot=0, tape=False)
        b += t(cx + 50, 325, "summary", size=13, weight=700, anchor="middle")
        for k in kids:
            b += f'<path d="M{k + 47},418 L{cx + 50},347" stroke="{SOFT}" stroke-width="1.6"/>'
    # level 2
    b += note(430, 170, 240, 56, BLUE, rot=0, tape=False)
    b += t(550, 204, "summary of summaries", size=14, weight=800, anchor="middle")
    for cx, _ in l1:
        b += f'<path d="M{cx + 50},293 L550,228" stroke="{SOFT}" stroke-width="1.6"/>'
    # labels
    b += t(1050, 204, "big picture", size=13.5, weight=700, anchor="end", color=SOFT)
    b += t(1050, 325, "topic level", size=13.5, weight=700, anchor="end", color=SOFT)
    b += t(1050, 449, "details", size=13.5, weight=700, anchor="end", color=SOFT)
    b += t(80, 160, "built bottom-up:", size=13.5, weight=700, color=SOFT)
    b += t(80, 180, "group similar chunks,", size=13, color=SOFT)
    b += t(80, 198, "summarize, repeat", size=13, color=SOFT)
    b += note(150, 490, 800, 52, PINK, rot=-0.3, tape=False)
    b += t(550, 522, '"What is this codebase about?" → top level   ·   "What is the free limit?" → a chunk', size=14.5, weight=800, anchor="middle")
    svg(W, H, b, "raptor-tree", "01-rag", "RAPTOR groups similar chunks, summarizes each group, then summarizes the summaries, building a tree; big-picture questions match the top summaries and detail questions match chunks.")


# ---------------------------------------------------------------------------
# Diagrams: RAG evaluation metrics (RAG pages 12-15)
# ---------------------------------------------------------------------------
def eval_why_metrics():
    W, H = 1100, 470
    b = title(W, "Why metrics? Opinions vs. numbers", "You changed the chunk size. Did the system get better?")
    b += note(60, 130, 450, 280, PINK, rot=-0.8)
    b += cross(100, 168)
    b += t(125, 175, "Without metrics", size=20, weight=800)
    for i, s in enumerate(['"looks better…"', '"feels better…"', '"maybe better?"']):
        b += t(100, 230 + i * 42, s, size=19, italic=True, color=SOFT)
    b += t(100, 385, "You can't tell, and you can't argue.", size=15, weight=700, color=BAD)
    b += note(590, 130, 450, 280, GREEN, rot=0.8)
    b += check(630, 168)
    b += t(655, 175, "With metrics", size=20, weight=800)
    rows = [("Recall@5", "0.62 → 0.80"), ("Faithfulness", "0.85 → 0.91"), ("Correctness", "0.70 → 0.78")]
    for i, (m, v) in enumerate(rows):
        y = 220 + i * 46
        b += f'<rect x="625" y="{y}" width="380" height="36" rx="8" fill="#FFFFFF" stroke="#00000020"/>'
        b += t(642, y + 24, m, size=16, weight=800)
        b += t(990, y + 24, v + "  ↑", size=16, weight=800, anchor="end", font=MONO, color=GOOD)
    b += t(630, 385, "Measurable, comparable, repeatable.", size=15, weight=700, color=GOOD)
    b += t(W / 2, 448, "Metrics turn opinions into numbers.  (example numbers)", size=15, weight=800, anchor="middle")
    svg(W, H, b, "eval-why-metrics", "01-rag", "Without metrics a change only looks or feels better; with metrics you can see Recall@5, faithfulness and correctness go up.")


def eval_three_levels():
    W, H = 1100, 560
    b = title(W, "Measure each part, so you know WHERE it broke", "Three levels of evaluation, one for each part of the pipeline.")
    steps = [("Question", i_chat, PINK), ("Retriever", i_search, YELLOW), ("Chunks", i_stack, YELLOW), ("LLM", i_brain, BLUE), ("Answer", i_spark, BLUE)]
    for i, (lbl, icon, col) in enumerate(steps):
        x = 50 + i * 210
        b += note(x, 130, 160, 110, col, rot=(-0.8, 0.6, -0.5, 0.7, -0.6)[i], tape=False)
        b += (icon(x + 80, 170, 0.9, fill="#FFFFFF") if icon is i_brain else icon(x + 80, 170))
        b += t(x + 80, 222, lbl, size=16, weight=800, anchor="middle")
        if i < 4:
            b += arrow(x + 165, 185, x + 205, 185)
    brackets = [(260, 580, GREEN, "1  Retrieval metrics", "Did we retrieve the right chunks?", "Recall@K · Precision@K · Hit · MRR · NDCG"),
                (680, 1010, PURPLE, "2  Generation metrics", "Did the LLM write a good answer?", "Faithfulness · Answer relevancy")]
    for x1, x2, col, head, q, ms in brackets:
        b += f'<path d="M{x1},258 v12 h{x2 - x1} v-12" fill="none" stroke="{INK}" stroke-width="2"/>'
        b += note(x1, 285, x2 - x1, 105, col, rot=0, tape=False)
        b += t((x1 + x2) / 2, 315, head, size=16, weight=800, anchor="middle")
        b += t((x1 + x2) / 2, 340, q, size=14, anchor="middle")
        b += t((x1 + x2) / 2, 370, ms, size=13, anchor="middle", color=SOFT, font=MONO)
    b += f'<path d="M50,412 v10 h1010 v-10" fill="none" stroke="{INK}" stroke-width="2"/>'
    b += note(50, 432, 1010, 100, ORANGE, rot=0, tape=False)
    b += t(555, 462, "3  End-to-end metrics", size=16, weight=800, anchor="middle")
    b += t(555, 487, "Did the user get the correct result?", size=14, anchor="middle")
    b += t(555, 514, "Factual correctness (compare with the known right answer)", size=13, anchor="middle", color=SOFT, font=MONO)
    svg(W, H, b, "eval-three-levels", "01-rag", "Three levels of RAG evaluation: retrieval metrics check the retriever and chunks, generation metrics check the LLM's answer, end-to-end metrics check the final result.")


def golden_dataset_levels():
    W, H = 1100, 560
    b = title(W, "The golden dataset: questions with known right answers", "Like an exam answer key. More fields = more you can measure.")
    levels = [(YELLOW, "Minimum", ["question", "ground_truth"], "→ generation metrics only", "can't check retrieval"),
              (GREEN, "Better", ["question", "ground_truth", "relevant_docs"], "→ + retrieval metrics", "Recall@K, Precision@K, MRR"),
              (BLUE, "Best", ["question", "ground_truth", "relevant_docs", "type, difficulty"], "→ + see WHERE it fails", "scores per question type")]
    for i, (col, name, fields, can, sub) in enumerate(levels):
        x = 50 + i * 345
        b += note(x, 130, 310, 300, col, rot=(-0.8, 0.6, -0.5)[i])
        b += badge(x + 28, 160, i + 1)
        b += t(x + 155, 175, name, size=21, weight=800, anchor="middle")
        for j, f in enumerate(fields):
            y = 200 + j * 40
            b += f'<rect x="{x + 30}" y="{y}" width="250" height="32" rx="6" fill="#FFFFFF" stroke="#00000020"/>'
            b += t(x + 155, y + 22, f, size=14, anchor="middle", font=MONO, weight=600)
        b += t(x + 155, 380, can, size=15, weight=800, anchor="middle")
        b += t(x + 155, 405, sub, size=13, anchor="middle", color=SOFT)
    b += note(110, 465, 880, 70, "#FFFFFF", rot=-0.3, tape=False)
    b += t(550, 495, "Our module 01 test cases (T1–T10) are a golden dataset, close to \"Best\":", size=15, weight=800, anchor="middle")
    b += t(550, 520, "question · facts · must_retrieve / must_contain · group (no difficulty yet)", size=14, anchor="middle", font=MONO, color=SOFT)
    svg(W, H, b, "golden-dataset-levels", "01-rag", "Three levels of golden dataset: question and ground truth for generation metrics; plus relevant docs for retrieval metrics; plus type and difficulty to see where the system fails. Our T1 to T10 test cases are one.")


def precision_recall():
    W, H = 1100, 560
    b = title(W, "Precision and recall", "5 chunks are relevant (green). The retriever returned 4 (inside the box).")
    # 24 docs grid
    rel = {0, 1, 2, 9, 17}
    retrieved = {0, 1, 2, 3}
    for i in range(24):
        r, c = divmod(i, 8)
        x, y = 80 + c * 70, 160 + r * 80
        col = GREEN if i in rel else "#FFFFFF"
        b += f'<rect x="{x}" y="{y}" width="46" height="56" rx="5" fill="{col}" stroke="{INK}" stroke-width="1.6"/>'
        b += t(x + 23, y + 34, "✓" if i in rel else "·", size=18, weight=800, anchor="middle", color=GOOD if i in rel else SOFT)
    b += f'<rect x="66" y="146" width="284" height="84" rx="10" fill="none" stroke="{ACCENT}" stroke-width="3.5" stroke-dasharray="9 6"/>'
    b += t(208, 140, "retrieved (4)", size=14, weight=800, anchor="middle", color=ACCENT)
    b += t(380, 425, "all chunks in the index", size=13.5, anchor="middle", color=SOFT, italic=True)

    b += note(680, 140, 370, 145, YELLOW, rot=0.6)
    b += t(700, 175, "Precision", size=20, weight=800)
    b += t(700, 200, "of what I returned, how much is useful?", size=13.5, color=SOFT)
    b += t(700, 240, "useful returned / all returned", size=14, font=MONO)
    b += t(700, 268, "= 3 / 4 = 0.75", size=18, weight=800, font=MONO)
    b += note(680, 305, 370, 145, BLUE, rot=-0.6)
    b += t(700, 340, "Recall", size=20, weight=800)
    b += t(700, 365, "of all useful chunks, how many did I find?", size=13.5, color=SOFT)
    b += t(700, 405, "useful returned / all useful", size=14, font=MONO)
    b += t(700, 433, "= 3 / 5 = 0.60", size=18, weight=800, font=MONO)
    b += note(150, 478, 800, 58, "#FFFFFF", rot=-0.3, tape=False)
    b += t(550, 503, "Precision = how CLEAN the results are.   Recall = how COMPLETE they are.", size=16, weight=800, anchor="middle")
    b += t(550, 525, "Fishing analogy: precision = how much of your catch is fish; recall = how many of the fish you caught.", size=12.5, anchor="middle", color=SOFT)
    svg(W, H, b, "precision-recall", "01-rag", "Out of 24 chunks, 5 are relevant; the retriever returns 4, of which 3 are relevant. Precision is 3 out of 4 equals 0.75; recall is 3 out of 5 equals 0.60.")


def ranked_list_metrics():
    W, H = 1100, 560
    b = title(W, "One ranked list, four retrieval metrics", "The right answer needs D1, D2 and D3. The retriever returned its top 5 (k = 5).")
    rows = [("1", "D42", False), ("2", "D7", False), ("3", "D1", True), ("4", "D2", True), ("5", "D99", False)]
    b += t(150, 140, "rank", size=13, weight=700, color=SOFT)
    for i, (r, d, ok) in enumerate(rows):
        y = 155 + i * 62
        b += note(110, y, 300, 50, GREEN if ok else "#FFFFFF", rot=0, tape=False)
        b += badge(140, y + 25, r, r=14)
        b += t(175, y + 32, d, size=18, weight=800, font=MONO)
        b += (check(380, y + 25, 0.8) if ok else cross(380, y + 25, 0.8, color="#9CA3AF"))
    b += t(260, 488, "D3 was never found ✗", size=15, weight=800, anchor="middle", color=BAD)
    cards = [(YELLOW, "Hit@5", "any useful chunk in top 5?", "yes → 1"),
             (BLUE, "Recall@5", "useful found / useful needed", "2 / 3 = 0.67"),
             (PINK, "Precision@5", "useful found / k", "2 / 5 = 0.40"),
             (GREEN, "Reciprocal rank", "1 / rank of FIRST useful", "1 / 3 = 0.33")]
    for i, (col, name, how, val) in enumerate(cards):
        r, c = divmod(i, 2)
        x, y = 470 + c * 300, 140 + r * 175
        b += note(x, y, 280, 155, col, rot=(-0.6, 0.6, 0.5, -0.5)[i])
        b += t(x + 140, y + 40, name, size=19, weight=800, anchor="middle")
        b += t(x + 140, y + 70, how, size=13.5, anchor="middle", color=SOFT)
        b += t(x + 140, y + 118, val, size=22, weight=800, anchor="middle", font=MONO)
    b += t(770, 515, "MRR = the average reciprocal rank over all your questions", size=14, weight=700, anchor="middle")
    svg(W, H, b, "ranked-list-metrics", "01-rag", "A ranked list of five results where D1 is at rank 3 and D2 at rank 4: Hit at 5 is 1, Recall at 5 is 2 of 3 equals 0.67, Precision at 5 is 2 of 5 equals 0.40, reciprocal rank is 1 over 3 equals 0.33.")


def ndcg_example():
    W, H = 1100, 560
    b = title(W, "NDCG: are the BEST chunks at the top?", "Same 3 chunks, two orders. Usefulness: D1 = 3 (the answer), D2 = 2, D3 = 1.")
    import math
    disc = [math.log2(r + 1) for r in (1, 2, 3)]  # 1.0, 1.585, 2.0
    for col_i, (name, order, color, total, nd) in enumerate([
            ("Bad order", [("D3", 1), ("D2", 2), ("D1", 3)], PINK, "3.76", "0.79"),
            ("Good order", [("D1", 3), ("D2", 2), ("D3", 1)], GREEN, "4.76", "1.00")]):
        x0 = 60 + col_i * 520
        b += note(x0, 130, 460, 340, color, rot=(-0.6, 0.6)[col_i])
        b += t(x0 + 30, 170, name, size=20, weight=800)
        b += t(x0 + 30, 200, "rank   chunk   usefulness ÷ discount", size=13, color=SOFT, font=MONO)
        for i, (d, g) in enumerate(order):
            y = 220 + i * 62
            b += badge(x0 + 45, y + 22, i + 1, r=14)
            b += t(x0 + 85, y + 29, d, size=17, weight=800, font=MONO)
            b += f'<rect x="{x0 + 140}" y="{y + 6}" width="{g * 55}" height="32" rx="5" fill="#FFFFFF" stroke="{INK}" stroke-width="1.5"/>'
            b += t(x0 + 148 + g * 55, y + 29, f"{g} ÷ {disc[i]:.2f} = {g / disc[i]:.2f}".replace("÷ 1.00", "÷ 1.0").replace("÷ 2.00", "÷ 2.0").replace("÷ 1.58", "÷ 1.585"), size=14, font=MONO)
        b += f'<path d="M{x0 + 30},410 h400" stroke="#00000030"/>'
        b += t(x0 + 30, 445, f"DCG = {total}", size=18, weight=800, font=MONO)
        b += t(x0 + 430, 445, f"NDCG = {nd}", size=18, weight=800, font=MONO, anchor="end", color=GOOD if nd == "1.00" else BAD)
    b += note(110, 490, 880, 52, "#FFFFFF", rot=-0.3, tape=False)
    b += t(550, 522, "Lower ranks count less (÷ discount).  NDCG = DCG ÷ DCG of the perfect order (4.76).", size=15, weight=800, anchor="middle")
    svg(W, H, b, "ndcg-example", "01-rag", "NDCG example: the same three chunks in a bad order give DCG 3.76 and NDCG 0.79; in the best order DCG 4.76 and NDCG 1.00, because lower ranks are divided by a bigger discount.")


def faithfulness_vs_relevancy():
    W, H = 1100, 580
    b = title(W, "Faithfulness vs. answer relevancy", "Two ways a good-looking answer can still be wrong.")
    b += note(50, 130, 480, 410, YELLOW, rot=-0.6)
    b += t(80, 170, "Faithfulness", size=20, weight=800)
    b += t(80, 195, "Did the LLM stick to the chunks?", size=14, weight=700, color=SOFT)
    b += t(80, 228, "Q: What happens when a free user", size=13.5, font=MONO)
    b += t(80, 246, "   hits the task limit?", size=13.5, font=MONO)
    b += t(80, 278, "Chunk: check_task_limit raises", size=13.5, font=MONO, color=SOFT)
    b += t(80, 296, "       BillingError(\"Upgrade your plan\")", size=13.5, font=MONO, color=SOFT)
    b += t(80, 330, "Answer split into claims:", size=14, weight=800)
    b += check(95, 360, 0.75) + t(115, 365, '"A BillingError is raised"', size=14)
    b += cross(95, 395, 0.75) + t(115, 400, '"…and an email warning is sent"', size=14)
    b += t(115, 420, "not in the chunk: invented", size=12.5, color=BAD, italic=True)
    b += t(80, 470, "Faithfulness = 1 / 2 = 0.5", size=19, weight=800, font=MONO)
    b += t(80, 500, "catches: hallucination", size=14, weight=700, color=BAD)

    b += note(570, 130, 480, 410, BLUE, rot=0.6)
    b += t(600, 170, "Answer relevancy", size=20, weight=800)
    b += t(600, 195, "Did it answer THE question asked?", size=14, weight=700, color=SOFT)
    b += t(600, 228, "Q: What is the task limit", size=13.5, font=MONO)
    b += t(600, 246, "   for a free user?", size=13.5, font=MONO)
    b += t(600, 290, "Answer:", size=14, weight=800)
    b += t(600, 315, ['"Plans are stored per user, and', 'users can upgrade their plan tier."'], size=14, italic=True)
    b += check(615, 380, 0.75) + t(635, 385, "true, and supported by the code", size=14)
    b += cross(615, 415, 0.75) + t(635, 420, 'but never says "10"', size=14)
    b += t(600, 470, "Answer relevancy: LOW", size=19, weight=800, font=MONO)
    b += t(600, 500, "catches: answering the wrong thing", size=14, weight=700, color=BAD)
    svg(W, H, b, "faithfulness-vs-relevancy", "01-rag", "Faithfulness checks each claim of the answer against the chunks: one of two claims is invented, so 0.5. Answer relevancy checks whether the answer addresses the question: a true answer that never states the limit scores low.")


def eval_stack():
    W, H = 1100, 520
    b = title(W, "Which metric points to which layer?", "A low score tells you where to look.")
    layers = [(YELLOW, "1  Chunking", "how documents are split", "Recall@K, Precision@K"),
              (GREEN, "2  Retrieval", "what gets fetched", "Recall@K, Hit rate, MRR, context recall"),
              (BLUE, "3  Reranking", "the order of the top k", "Precision@K, NDCG"),
              (PURPLE, "4  Generation", "the LLM's answer", "Faithfulness, answer relevancy")]
    for i, (col, name, what, ms) in enumerate(layers):
        y = 130 + i * 82
        b += note(80, y, 940, 66, col, rot=0, tape=False)
        b += t(110, y + 30, name, size=18, weight=800)
        b += t(110, y + 53, what, size=13.5, color=SOFT)
        b += t(990, y + 42, "→  " + ms, size=15, weight=700, anchor="end", font=MONO)
    b += note(80, 460, 940, 46, ORANGE, rot=0, tape=False)
    b += t(550, 490, "End-to-end, across all layers:  factual correctness", size=16, weight=800, anchor="middle")
    svg(W, H, b, "eval-stack", "01-rag", "Four layers and their metrics: chunking with recall and precision at K; retrieval with recall, hit rate, MRR and context recall; reranking with precision at K and NDCG; generation with faithfulness and answer relevancy; plus factual correctness end to end.")


def modules_compared():
    W, H = 1100, 695
    b = title(W, "5 kinds of RAG, 1 pipeline", "Same steps everywhere. Each module changes only the coloured box.")
    cols = [("1 Load", 175), ("2 Chunk", 340), ("3–4 Index", 515), ("6 Search", 695), ("7 Top k", 860), ("8–9 LLM", 1000)]
    for name, x in cols:
        b += t(x, 140, name, size=15, weight=800, anchor="middle")
    rows = [
        ("01", "Semantic", [None, "256 chars", "embed →\nChroma", "nearest\nvectors", "5", None], {}),
        ("02", "AST", [None, "AST: whole classes\n/ functions", "embed →\nChroma", "nearest\nvectors", "1 (now)", None], {1: GREEN}),
        ("03", "Lexical", [None, "256 chars", "words →\nBM25 index", "keyword\nscore", "4", None], {2: YELLOW, 3: YELLOW}),
        ("04", "Hybrid", [None, "256 chars", "both\nindexes", "both +\nmerge (RRF)", "up to 8", None], {2: ORANGE, 3: ORANGE}),
        ("05", "Graph", [None, "whole files\n(no chunks)", "LLM extracts\nfacts → graph", "names →\nwalk hops", "≤ 150 facts", None], {1: PURPLE, 2: PURPLE, 3: PURPLE}),
    ]
    for r, (num, name, cells, changed) in enumerate(rows):
        y = 160 + r * 95
        b += note(25, y, 85, 80, BLUE if r == 0 else "#FFFFFF", rot=0, tape=False)
        b += t(67, y + 35, num, size=18, weight=800, anchor="middle", font=MONO)
        b += t(67, y + 58, name, size=12.5, anchor="middle", color=SOFT, weight=700)
        for c, ((cname, x), cell) in enumerate(zip(cols, cells)):
            w = 150 if c in (1, 2, 3) else 110
            fill = changed.get(c, "#FFFFFF")
            b += f'<rect x="{x - w / 2}" y="{y}" width="{w}" height="80" rx="8" fill="{fill}" stroke="{"#00000040" if c in changed else "#00000018"}" stroke-width="{2 if c in changed else 1}"/>'
            text = cell if cell else "same"
            lines = text.split("\n")
            y0 = y + 45 - (len(lines) - 1) * 9
            b += t(x, y0, lines, size=13.5, weight=800 if c in changed else 400, anchor="middle",
                   color=INK if (cell and (c in changed or r == 0 or c in (1, 4))) else SOFT, italic=not cell)
    b += note(150, 640, 800, 40, YELLOW, rot=0, tape=False)
    b += t(550, 666, "Module 01 is the base. Coloured = what that module changes.", size=15, weight=800, anchor="middle")
    svg(W, H, b, "modules-compared", "01-rag", "A grid of modules 01 to 04 against the pipeline steps load, chunk, index, search, top k and LLM: module 02 changes chunking to AST, module 03 changes index and search to BM25, module 04 runs both searches and merges them.")


def three_searches_example():
    W, H = 1100, 690
    b = title(W, "Same 4 chunks, 3 searches, 3 questions", "Each search wins a different kind of question.")
    chunks = [("C1", "class AuthError", "authentication fails"), ("C2", "class AuthService", "login(), logout()"),
              ("C3", "def check_task_limit", "if count >= limit: raise"), ("C4", "TASK_LIMITS", "FREE: 10, PRO: 200")]
    for i, (cid, l1, l2) in enumerate(chunks):
        x = 55 + i * 255
        b += note(x, 118, 235, 66, "#FFFFFF", rot=0, tape=False)
        b += t(x + 14, 146, cid, size=15, weight=800, font=MONO, color=ACCENT)
        b += t(x + 50, 146, l1, size=13.5, weight=700, font=MONO)
        b += t(x + 50, 168, l2, size=12.5, font=MONO, color=SOFT)
    panels = [
        (BLUE, "1  Semantic", '"How do I sign in?"', "by MEANING",
         [("C2 AuthService", True), ("C1 AuthError", False), ("…", None)],
         ["✓ \"sign in\" ≈ login()", "no shared word needed"], GOOD),
        (YELLOW, "2  Lexical (BM25)", '"What does AuthService do?"', "by EXACT WORDS",
         [("C2 AuthService", True), ("others: score 0", None), ("", None)],
         ["✓ exact word \"authservice\"", "(\"sign in\" → score 0 everywhere ✗)"], GOOD),
        (GREEN, "3  Hybrid (RRF)", '"Why can\'t free users', "create more tasks?\"",
         [("C4 TASK_LIMITS  0.0325", True), ("C3 check_task_limit  0.0164", True), ("C1 AuthError  0.0159", False)],
         ["✓ the rule (C3) AND", "the number (C4) on top"], GOOD),
    ]
    for i, (col, head, q1, q2, ranks, verdict, vcol) in enumerate(panels):
        x = 40 + i * 345
        b += note(x, 220, 325, 385, col, rot=(-0.5, 0.5, -0.4)[i])
        b += t(x + 22, 258, head, size=19, weight=800)
        b += f'<rect x="{x + 18}" y="275" width="290" height="58" rx="8" fill="#FFFFFF" stroke="#00000020"/>'
        b += t(x + 163, 299, q1, size=13.5, anchor="middle", italic=True)
        b += t(x + 163, 320, q2, size=13.5 if i == 2 else 12.5, anchor="middle", italic=i == 2, color=INK if i == 2 else SOFT, weight=400 if i == 2 else 700)
        b += t(x + 22, 365, "results, best first:", size=13, weight=700, color=SOFT)
        for j, (label, ok) in enumerate(ranks):
            if not label:
                continue
            y = 380 + j * 52
            b += f'<rect x="{x + 18}" y="{y}" width="290" height="42" rx="7" fill="#FFFFFF" stroke="#00000018"/>'
            if ok is not None:
                b += badge(x + 40, y + 21, j + 1, r=12)
            b += t(x + 60, y + 27, label, size=12.5 if i == 2 else 13.5, weight=800 if ok else 400, font=MONO, color=INK if ok is not False else SOFT)
        b += t(x + 22, 560, verdict, size=14, weight=800, color=vcol)
    b += t(W / 2, 650, "Hybrid scores = RRF points: each list gives 1 / (60 + rank); C4 was found by both lists, C3 only by semantic search.", size=13, anchor="middle", color=SOFT)
    svg(W, H, b, "three-searches-example", "01-rag", "Four chunks and three questions: semantic search finds login for 'sign in'; BM25 finds AuthService by its exact name; hybrid search merges both lists with RRF and puts TASK_LIMITS and check_task_limit on top for the free-users question.")


def rrf_steps():
    W, H = 1100, 540
    b = title(W, "RRF in 3 steps", "Reciprocal Rank Fusion: merge ranked lists using only the POSITIONS.")
    # step 1: two lists with points
    b += badge(60, 140, 1)
    b += t(85, 146, "Give points by position", size=16, weight=800)
    b += t(85, 168, "points = 1 / (60 + rank)", size=13.5, font=MONO, color=SOFT)
    lists = [(BLUE, "Semantic", ["A", "B", "C"], 190), (YELLOW, "Lexical", ["C", "A", "D"], 345)]
    pts = ["1/61 = 0.0164", "1/62 = 0.0161", "1/63 = 0.0159"]
    for col, name, items, y in lists:
        b += note(50, y, 330, 140, col, rot=0, tape=False)
        b += t(70, y + 26, name, size=15, weight=800)
        for j, it in enumerate(items):
            yy = y + 40 + j * 31
            b += t(75, yy + 18, f"#{j + 1}", size=13.5, color=SOFT, font=MONO)
            b += f'<rect x="108" y="{yy}" width="44" height="26" rx="5" fill="#FFFFFF" stroke="{INK}" stroke-width="1.4"/>'
            b += t(130, yy + 18, it, size=14, weight=800, anchor="middle", font=MONO)
            b += t(165, yy + 18, "→ " + pts[j], size=13.5, font=MONO)
    b += arrow(390, 330, 440, 330)
    # step 2: add up
    b += badge(470, 140, 2)
    b += t(495, 146, "Add each chunk's points", size=16, weight=800)
    rows = [("A", "0.0164 + 0.0161", "0.0325", True), ("C", "0.0159 + 0.0164", "0.0323", True),
            ("B", "0.0161 + 0", "0.0161", False), ("D", "0 + 0.0159", "0.0159", False)]
    b += note(455, 190, 330, 295, GREEN, rot=0, tape=False)
    for j, (c, calc, tot, both) in enumerate(rows):
        yy = 210 + j * 66
        b += f'<rect x="475" y="{yy}" width="44" height="30" rx="5" fill="#FFFFFF" stroke="{INK}" stroke-width="1.4"/>'
        b += t(497, yy + 21, c, size=15, weight=800, anchor="middle", font=MONO)
        b += t(530, yy + 21, calc, size=13, font=MONO)
        b += t(765, yy + 21, "= " + tot, size=14, weight=800, anchor="end", font=MONO)
        b += t(530, yy + 45, "in both lists ✓" if both else "in one list only", size=12, color=GOOD if both else SOFT, italic=True)
    b += arrow(795, 330, 845, 330)
    # step 3: merged
    b += badge(880, 140, 3)
    b += t(905, 146, "Sort by total", size=16, weight=800)
    b += note(860, 190, 200, 295, ORANGE, rot=0.6)
    for j, (c, _, tot, both) in enumerate(rows):
        yy = 215 + j * 62
        b += badge(895, yy + 18, j + 1, r=13)
        b += t(925, yy + 25, c, size=18, weight=800, font=MONO)
        b += t(1040, yy + 25, tot, size=13, anchor="end", font=MONO, color=SOFT)
    b += t(960, 470, "→ LLM", size=15, weight=800, anchor="middle")
    b += t(W / 2, 520, "Found by BOTH searches → near the top.  Scores like 4.73 or 0.62 are never used: only the ranks.", size=14, weight=700, anchor="middle")
    svg(W, H, b, "rrf-steps", "01-rag", "RRF in three steps: each list gives a chunk 1 over 60 plus rank points; each chunk's points are added; chunks are sorted by total, so A and C, found by both searches, come first.")


# ---------------------------------------------------------------------------
# Diagrams: Graph RAG (docs/concepts/03-graph-rag) and more agentic / RAG-types diagrams
# ---------------------------------------------------------------------------
def graph_node(x, y, label, col, w=None):
    w = w or max(110, len(label) * 8.2 + 26)
    return (f'<rect x="{x - w / 2}" y="{y - 20}" width="{w}" height="40" rx="20" fill="{col}" stroke="{INK}" stroke-width="1.8"/>'
            + t(x, y + 5, label, size=13, weight=700, anchor="middle", font=MONO))


def edge(x1, y1, x2, y2, label, color=INK, dy=-6):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (f'<path d="M{x1},{y1} L{x2},{y2}" stroke="{color}" stroke-width="2" marker-end="url(#head)"/>'
            + f'<rect x="{mx - len(label) * 3.8 - 6}" y="{my + dy - 13}" width="{len(label) * 7.6 + 12}" height="18" rx="4" fill="{PAPER}"/>'
            + t(mx, my + dy, label, size=11.5, weight=800, anchor="middle", color=ACCENT, font=MONO))


def code_graph_example():
    W, H = 1100, 600
    b = title(W, "Our code as a graph", "Nodes = classes and methods. Arrows = relationships. (Facts checked against sample_project.)")
    cx, cy = 550, 330
    b += graph_node(cx, cy, "TaskService.complete_task", ORANGE, w=250)
    targets = [(200, 170, "AuthService.get_current_user"), (550, 150, "PermissionPolicy.require"),
               (900, 170, "Database.get_task"), (930, 330, "Database.update_task_status"),
               (900, 490, "AuditLogger.record"), (550, 520, "NotificationService.on_task_completed")]
    for tx, ty, lbl in targets:
        sx = cx + (tx - cx) * 0.38
        sy = cy + (ty - cy) * 0.38
        ex = tx - (tx - cx) * 0.18
        ey = ty - (ty - cy) * 0.18
        b += edge(sx, sy, ex, ey, "CALLS")
        b += graph_node(tx, ty, lbl, BLUE if "get_current_user" not in lbl else YELLOW)
    b += graph_node(150, 330, "AuthError", PINK)
    b += edge(170, 195, 150, 305, "RAISES", dy=4)
    b += graph_node(150, 470, "TaskService", GREEN)
    b += edge(150, 450, 410, 345, "DEFINES", dy=-4)
    b += t(W / 2, 580, 'Question "What happens in complete_task?" → start at the orange node → walk 1 hop → 6 calls across 5 classes', size=13.5, weight=700, anchor="middle")
    svg(W, H, b, "code-graph-example", "03-graph-rag", "A knowledge graph of our code around TaskService.complete_task: it calls get_current_user, require, get_task, update_task_status, record and on_task_completed; get_current_user raises AuthError.")


def graph_rag_overview():
    W, H = 1100, 520
    b = title(W, "Graph RAG in 3 steps", "Store the CONNECTIONS between things, then follow them to answer.")
    steps = [(YELLOW, "1  Extract", "an LLM reads each file", ["→ (subject, relation, object)", "TaskService CALLS", "AuthService.get_current_user"], "structured output"),
             (GREEN, "2  Store", "facts become a graph", ["nodes = things", "edges = relations", "NetworkX or Neo4j"], "once, at startup"),
             (BLUE, "3  Query", "for each question", ["a. find code names", "b. walk N hops", "c. facts → QnA agent"], "every question")]
    for i, (col, head, sub, lines, foot) in enumerate(steps):
        x = 50 + i * 345
        b += note(x, 135, 310, 290, col, rot=(-0.7, 0.6, -0.5)[i])
        b += t(x + 155, 180, head, size=21, weight=800, anchor="middle")
        b += t(x + 155, 210, sub, size=14, anchor="middle", color=SOFT)
        b += t(x + 30, 260, lines, size=14, font=MONO)
        b += t(x + 155, 395, foot, size=13, anchor="middle", italic=True, color=SOFT)
        if i < 2:
            b += arrow(x + 315, 280, x + 340, 280)
    b += note(150, 450, 800, 52, "#FFFFFF", rot=-0.3, tape=False)
    b += t(550, 482, "Vector search finds text that LOOKS LIKE the question. A graph follows CONNECTIONS.", size=15, weight=800, anchor="middle")
    svg(W, H, b, "graph-rag-overview", "03-graph-rag", "Graph RAG: an LLM extracts subject-relation-object facts from each file, they are stored as a graph, and each question is answered by finding code names, walking a few hops and giving the facts to a QnA agent.")


def structured_output():
    W, H = 1100, 500
    b = title(W, "Structured output: ask the LLM to fill in a form", "Free text is hard for code to use. A schema gives typed, checked data.")
    b += note(50, 130, 470, 300, PINK, rot=-0.6)
    b += cross(90, 168)
    b += t(115, 175, "Free text", size=19, weight=800)
    b += t(80, 225, ['"Sure! TaskService seems to call', 'get_current_user, and it also', 'uses the billing service, I think…"'], size=14.5, italic=True)
    b += t(80, 330, ["• different wording every time", "• your code has to guess and parse it", "• missing fields aren't noticed"], size=14)
    b += note(580, 130, 470, 300, GREEN, rot=0.6)
    b += check(620, 168)
    b += t(645, 175, "Structured output (Pydantic)", size=19, weight=800)
    b += t(610, 215, ["class Relationship(BaseModel):", "    subject: str", "    predicate: str", "    obj: str"], size=13.5, font=MONO)
    b += t(610, 315, ['{"subject": "TaskService",', ' "predicate": "CALLS",', ' "obj": "AuthService.get_current_user"}'], size=13, font=MONO, weight=700)
    b += t(610, 405, "same shape every time, types checked", size=13.5, weight=700, color=GOOD)
    b += t(W / 2, 470, 'Same idea as asking for an email as {"subject": …, "body": …} instead of one blob of text.', size=14, anchor="middle", color=SOFT)
    svg(W, H, b, "structured-output", "03-graph-rag", "Free text from an LLM varies and must be parsed; structured output fills a Pydantic schema such as subject, predicate, object, giving the same checked shape every time.")


def vector_vs_graph():
    W, H = 1100, 500
    b = title(W, "Vector search vs. graph search", 'Test T7: "Do tasks created by the scheduler send notifications?"')
    b += note(50, 130, 470, 310, BLUE, rot=-0.6)
    b += t(80, 172, "Vector / keyword search", size=19, weight=800)
    b += t(80, 198, "finds chunks that LOOK LIKE the question", size=13.5, color=SOFT)
    b += t(80, 245, ["→ a chunk of scheduler.py", "→ a chunk mentioning notifications"], size=14.5)
    b += t(80, 310, ["Two separate pieces. The LLM must", "notice that tick() never calls", "NotificationService. Easy to miss."], size=14.5)
    b += warn(90, 410, 0.8) + t(112, 415, "the connection is not stored anywhere", size=14, weight=700)
    b += note(580, 130, 470, 310, GREEN, rot=0.6)
    b += t(610, 172, "Graph search", size=19, weight=800)
    b += t(610, 198, "follows the stored CONNECTIONS", size=13.5, color=SOFT)
    b += t(610, 240, ["TaskScheduler.tick", "  -[CALLS]-> Database.create_task", "  -[CALLS]-> BillingService.check_task_limit", " ", "TaskService.create_task", "  -[CALLS]-> NotificationService", "            .on_task_created"], size=12.5, font=MONO)
    b += check(620, 410, 0.8) + t(642, 415, "tick() has no CALLS edge to notifications", size=14, weight=700)
    b += t(W / 2, 478, "Use a graph when the question is about HOW things connect: calls, dependencies, who uses what.", size=14.5, weight=700, anchor="middle")
    svg(W, H, b, "vector-vs-graph", "03-graph-rag", "For test T7, vector search returns separate chunks and the missing connection is easy to miss; graph search shows that TaskScheduler.tick calls Database.create_task but has no edge to NotificationService.")


def types_of_rag():
    W, H = 1100, 560
    b = title(W, "Types of RAG at a glance", "Most names describe WHERE the knowledge is stored, or an EXTRA STEP added to the pipeline.")
    groups = [
        (BLUE, "By storage / search", ["Semantic (dense): vectors", "Lexical (sparse): BM25", "Graph: nodes + edges", "SQL: tables", "Web: live search"], "page 9 · Graph RAG"),
        (GREEN, "Combining them", ["Hybrid: several retrievers,", "  merged (RRF)", "Agentic: an LLM picks the", "  retriever, rewrites the query,", "  checks the answer"], "page 10 · agentic AI pages"),
        (YELLOW, "By an extra step", ["HyDE / query transformation", "RAPTOR: summary tree", "Reranking", "Corrective RAG / Self-RAG", "Validation / fact-check"], "page 11"),
    ]
    for i, (col, head, items, where) in enumerate(groups):
        x = 50 + i * 345
        b += note(x, 130, 310, 330, col, rot=(-0.7, 0.6, -0.5)[i])
        b += badge(x + 28, 160, i + 1)
        b += t(x + 155, 168, head, size=18, weight=800, anchor="middle")
        b += t(x + 30, 215, items, size=14.5)
        b += t(x + 155, 435, "→ " + where, size=13, anchor="middle", italic=True, color=SOFT)
    b += note(150, 485, 800, 52, "#FFFFFF", rot=-0.3, tape=False)
    b += t(550, 517, "Same core pipeline every time: load → chunk → index → search → LLM.", size=15.5, weight=800, anchor="middle")
    svg(W, H, b, "types-of-rag", "01-rag", "Types of RAG grouped three ways: by storage and search (semantic, lexical, graph, SQL, web), by combining them (hybrid, agentic), and by an extra step (HyDE, RAPTOR, reranking, Corrective and Self-RAG, validation).")


def tool_calling_flow():
    W, H = 1100, 560
    b = title(W, "How a tool call really works: 8 steps", "The LLM never runs a tool. It asks; your app runs it and reports back.")
    # columns
    b += note(40, 180, 130, 300, PINK, rot=0, tape=False) + i_chat(105, 300) + t(105, 360, "User", size=16, weight=800, anchor="middle")
    b += note(330, 140, 200, 380, YELLOW, rot=0, tape=False) + t(430, 175, "Your app", size=17, weight=800, anchor="middle")
    b += t(430, 200, "(agent code)", size=12.5, anchor="middle", color=SOFT)
    b += note(820, 140, 230, 380, BLUE, rot=0, tape=False) + i_brain(935, 200, 1.0, fill="#FFFFFF") + t(935, 250, "LLM", size=17, weight=800, anchor="middle")
    b += note(380, 430, 110, 70, GREEN, rot=0, tape=False) + t(435, 460, "Tool", size=15, weight=800, anchor="middle") + t(435, 482, "(retriever)", size=11.5, anchor="middle", color=SOFT)
    steps = [(175, 230, 325, 230, "1 question", 0), (535, 210, 815, 210, "2 question + list of tools", 0),
             (815, 260, 535, 260, "3 'call search_codebase(…)'", 0), (535, 310, 815, 310, "6 tool result", 0),
             (815, 360, 535, 360, "7 final answer", 0), (325, 400, 175, 400, "8 answer", 0)]
    for x1, y1, x2, y2, lbl, _ in steps:
        b += arrow(x1, y1, x2, y2, width=2.2)
        b += t((x1 + x2) / 2, y1 - 8, lbl, size=13, weight=800, anchor="middle", color=ACCENT)
    b += arrow(410, 380, 410, 425, width=2.2) + t(395, 410, "4", size=13, weight=800, anchor="end", color=ACCENT)
    b += arrow(460, 425, 460, 380, width=2.2) + t(475, 410, "5", size=13, weight=800, color=ACCENT)
    b += t(560, 465, ["4 app runs the tool", "5 tool returns chunks"], size=12.5, color=SOFT)
    b += t(W / 2, 545, "Steps 2–6 can repeat: if the result isn't good enough, the LLM asks for another tool call.", size=14, weight=700, anchor="middle")
    svg(W, H, b, "tool-calling-flow", "02-agentic-ai", "Eight steps of a tool call: the user asks the app; the app sends the question and tool list to the LLM; the LLM asks for a tool call; the app runs the tool and gets the result; the app sends the result to the LLM; the LLM writes the answer; the app returns it to the user.")


def agent_as_tool():
    W, H = 1100, 520
    b = title(W, "An agent can be a tool of another agent", "Agent = LLM + tools. Tools are just code, and that code can call another agent.")
    b += note(50, 200, 180, 120, PINK, rot=-1) + i_chat(140, 240) + t(140, 295, "question", size=15, weight=800, anchor="middle")
    b += arrow(235, 260, 290, 260)
    b += note(295, 170, 220, 180, YELLOW, rot=0.6)
    b += i_brain(405, 225, 0.9, fill="#FFFFFF")
    b += t(405, 280, "Outer agent", size=16, weight=800, anchor="middle")
    b += t(405, 305, "plans, talks to user", size=12.5, anchor="middle", color=SOFT)
    b += arrow(520, 260, 580, 260)
    b += t(550, 248, "tool", size=12, anchor="middle", color=SOFT)
    b += note(585, 170, 220, 180, GREEN, rot=-0.6)
    b += i_brain(695, 225, 0.9, fill="#FFFFFF")
    b += t(695, 280, "QnA agent", size=16, weight=800, anchor="middle")
    b += t(695, 305, "picks retrievers", size=12.5, anchor="middle", color=SOFT)
    for i, (lbl, col) in enumerate([("semantic", BLUE), ("BM25", YELLOW), ("graph", PURPLE)]):
        y = 175 + i * 70
        b += arrow(810, 260, 875, y + 20, width=2)
        b += f'<rect x="880" y="{y}" width="150" height="42" rx="21" fill="{col}" stroke="{INK}" stroke-width="1.6"/>'
        b += t(955, y + 27, lbl, size=14.5, weight=800, anchor="middle", font=MONO)
    b += t(955, 405, ["→ several result lists", "→ RRF → reranking"], size=13, anchor="middle", color=SOFT)
    b += note(150, 445, 800, 52, "#FFFFFF", rot=-0.3, tape=False)
    b += t(550, 477, "Each agent stays simple: one job, a few tools. Together they handle complex questions.", size=15, weight=800, anchor="middle")
    svg(W, H, b, "agent-as-tool", "02-agentic-ai", "An outer agent calls a QnA agent as a tool; the QnA agent chooses among semantic, BM25 and graph retrievers, whose results are merged with RRF and reranked.")


def what_is_a_fact():
    W, H = 1100, 500
    b = title(W, "What is a fact?", "One piece of knowledge: subject → predicate → object. One fact = one arrow in the graph.")
    rows = [("Everyday sentence", '"Alice works at Acme."', ("Alice", "WORKS_AT", "Acme")),
            ("Our code (task_service.py, line 66)", ["def complete_task(self, token, …):", "    self.auth.get_current_user(token)"],
             ("TaskService.complete_task", "CALLS", "AuthService.get_current_user"))]
    for i, (lbl, src, (s, p, o)) in enumerate(rows):
        y = 140 + i * 165
        b += t(60, y, lbl, size=14, weight=800, color=SOFT)
        b += note(55, y + 14, 330, 70, "#FFFFFF", rot=0, tape=False)
        b += t(70, y + (44 if i else 55), src, size=12.5 if i else 15, font=MONO if i else FONT, italic=not i)
        b += arrow(392, y + 49, 425, y + 49)
        # the triple: three boxes
        parts = [(s, YELLOW, "subject"), (p, ORANGE, "predicate"), (o, BLUE, "object")]
        widths = [205, 80, 225] if i else [110, 110, 110]
        x = 432
        for (txt, col, cap), w in zip(parts, widths):
            b += f'<rect x="{x}" y="{y + 25}" width="{w}" height="46" rx="8" fill="{col}" stroke="{INK}" stroke-width="1.6"/>'
            b += t(x + w / 2, y + 53, txt, size=12 if i else 14, weight=800, anchor="middle", font=MONO)
            b += t(x + w / 2, y + 90, cap, size=12, anchor="middle", color=SOFT, italic=True)
            x += w + 8
    b += note(150, 435, 800, 48, YELLOW, rot=-0.3, tape=False)
    b += t(550, 465, "subject and object become NODES, the predicate becomes the labelled ARROW between them.", size=15, weight=800, anchor="middle")
    svg(W, H, b, "what-is-a-fact", "03-graph-rag", "A fact has three parts: subject, predicate, object. 'Alice works at Acme' becomes Alice WORKS_AT Acme; a line of our code becomes TaskService.complete_task CALLS AuthService.get_current_user.")


# ---------------------------------------------------------------------------
# Diagrams: context engineering (docs/concepts/04-context-engineering)
# ---------------------------------------------------------------------------
CE = "04-context-engineering"


def context_window():
    W, H = 1100, 480
    b = title(W, "The context window: everything the LLM sees in one call", "A fixed-size box. Everything below must fit, and every piece costs tokens.")
    parts = [("System prompt", 150, PURPLE, "role + rules"), ("Tools", 140, ORANGE, "definitions"),
             ("Memory / history", 220, PINK, "earlier messages"), ("Retrieved docs", 210, BLUE, "RAG chunks"),
             ("User query", 130, YELLOW, "this question")]
    x = 60
    b += f'<rect x="50" y="160" width="1000" height="110" rx="12" fill="none" stroke="{INK}" stroke-width="3"/>'
    for name, w, col, sub in parts:
        b += f'<rect x="{x}" y="170" width="{w - 8}" height="90" rx="8" fill="{col}" stroke="{INK}" stroke-width="1.4"/>'
        b += t(x + (w - 8) / 2, 212, name, size=14.5, weight=800, anchor="middle")
        b += t(x + (w - 8) / 2, 236, sub, size=12, anchor="middle", color=SOFT)
        x += w
    b += f'<rect x="{x}" y="170" width="{1040 - x}" height="90" rx="8" fill="#FFFFFF" stroke="#00000030" stroke-dasharray="6 5"/>'
    b += t((x + 1040) / 2, 220, "space left", size=13, anchor="middle", color=SOFT, italic=True)
    b += t(550, 150, "← context window (e.g. 128,000 tokens) →", size=13.5, weight=700, anchor="middle", color=SOFT)
    probs = [(cross, "Too big", "doesn't fit"), (warn, "Too long", "the middle gets lost"), (warn, "Too much", "more cost + latency")]
    for i, (mark, h, s) in enumerate(probs):
        cx = 200 + i * 350
        b += mark(cx - 70, 330, 0.85)
        b += t(cx - 45, 336, h, size=16, weight=800)
        b += t(cx - 45, 360, s, size=13.5, color=SOFT)
    b += note(150, 400, 800, 52, YELLOW, rot=-0.3, tape=False)
    b += t(550, 432, "Context engineering = choosing WHAT goes in this box, HOW MUCH, and in WHAT ORDER.", size=15.5, weight=800, anchor="middle")
    svg(W, H, b, "context-window", CE, "The context window holds the system prompt, tools, memory, retrieved documents and the user query; it has a fixed size, and too much content doesn't fit, gets lost in the middle, and costs more.")


def lost_in_the_middle():
    W, H = 1100, 480
    b = title(W, "Lost in the middle", "LLMs use the START and END of a long context best. The middle gets overlooked.")
    x0, y0, w, h = 140, 140, 820, 240
    b += f'<path d="M{x0},{y0 + h} h{w}" stroke="{INK}" stroke-width="2"/><path d="M{x0},{y0 + h} v{-h}" stroke="{INK}" stroke-width="2"/>'
    b += t(x0 + w / 2, y0 + h + 32, "position of the information in the prompt →", size=13.5, anchor="middle", color=SOFT)
    b += t(x0 - 15, y0 + 20, "how well", size=12.5, anchor="end", color=SOFT)
    b += t(x0 - 15, y0 + 38, "it's used", size=12.5, anchor="end", color=SOFT)
    b += (f'<path d="M{x0 + 20},{y0 + 25} C{x0 + 200},{y0 + 200} {x0 + 620},{y0 + 200} {x0 + w - 20},{y0 + 40}" '
          f'fill="none" stroke="{ACCENT}" stroke-width="5" stroke-linecap="round"/>')
    b += note(x0 + 5, y0 - 5, 190, 62, GREEN, rot=-1, tape=False)
    b += t(x0 + 100, y0 + 22, "start: used well", size=14, weight=800, anchor="middle")
    b += t(x0 + 100, y0 + 44, "(primacy effect)", size=12.5, anchor="middle", color=SOFT)
    b += note(x0 + w - 200, y0 - 5, 200, 62, GREEN, rot=1, tape=False)
    b += t(x0 + w - 100, y0 + 22, "end: used well", size=14, weight=800, anchor="middle")
    b += t(x0 + w - 100, y0 + 44, "(recency effect)", size=12.5, anchor="middle", color=SOFT)
    b += note(x0 + w / 2 - 110, y0 + 165, 220, 52, PINK, rot=0, tape=False)
    b += t(x0 + w / 2, y0 + 197, "middle: often missed", size=14, weight=800, anchor="middle", color=BAD)
    b += t(W / 2, 455, "Fix: put the most important information FIRST or LAST, and keep the context short.", size=15, weight=800, anchor="middle")
    svg(W, H, b, "lost-in-the-middle", CE, "A U-shaped curve: information at the start (primacy effect) and end (recency effect) of a long prompt is used well, information in the middle is often missed.")


def context_techniques():
    W, H = 1100, 470
    b = title(W, "5 ways to engineer the context", "Each one changes what goes into the context window.")
    cards = [(BLUE, "Expansion", "ADD what's missing", ["retrieve docs (RAG),", "memory, tool results"]),
             (GREEN, "Selection", "PICK the relevant", ["top k chunks,", "only the right tools"]),
             (YELLOW, "Compression", "SHRINK it", ["summarize history,", "short tool outputs"]),
             (PINK, "Pruning", "REMOVE what's bad", ["duplicates, stale,", "irrelevant, old"]),
             (PURPLE, "Ordering", "ARRANGE it", ["important first", "or last"])]
    for i, (col, name, what, ex) in enumerate(cards):
        x = 40 + i * 207
        b += note(x, 130, 190, 270, col, rot=(-0.8, 0.6, -0.5, 0.7, -0.6)[i])
        b += badge(x + 26, 158, i + 1, r=14)
        b += t(x + 95, 205, name, size=19, weight=800, anchor="middle")
        b += t(x + 95, 235, what, size=13.5, weight=800, anchor="middle", color=ACCENT)
        b += t(x + 95, 290, ex, size=13.5, anchor="middle")
    b += t(W / 2, 440, "Goal: the SMALLEST context that still contains everything the LLM needs, in the best order.", size=15, weight=800, anchor="middle")
    svg(W, H, b, "context-techniques", CE, "Five context engineering techniques: expansion adds missing information, selection picks the relevant, compression shrinks, pruning removes duplicates and stale data, ordering puts important information first or last.")


def stateless_llm():
    W, H = 1100, 460
    b = title(W, "LLMs are stateless: your app must resend the history", "The LLM remembers nothing between calls. 'Memory' is the app sending earlier messages again.")
    calls = [("Call 1", ["You: My name is Asha."], "Nice to meet you, Asha!"),
             ("Call 2", ["You: My name is Asha.", "AI: Nice to meet you…", "You: What's my name?"], "Your name is Asha."),
             ("Call 2, no history", ["You: What's my name?"], "I don't know your name.")]
    for i, (name, msgs, reply) in enumerate(calls):
        x = 40 + i * 350
        col = GREEN if i < 2 else PINK
        b += note(x, 130, 320, 260, col, rot=(-0.6, 0.5, -0.4)[i])
        b += t(x + 20, 165, name, size=17, weight=800)
        b += t(x + 20, 190, "sent to the LLM:", size=12.5, color=SOFT)
        for j, m in enumerate(msgs):
            b += f'<rect x="{x + 18}" y="{200 + j * 38}" width="284" height="30" rx="6" fill="#FFFFFF" stroke="#00000020"/>'
            b += t(x + 28, 220 + j * 38, m, size=12.5, font=MONO)
        b += t(x + 20, 345, "LLM replies:", size=12.5, color=SOFT)
        b += t(x + 20, 368, f'"{reply}"', size=13.5, weight=800, color=BAD if i == 2 else INK)
    b += t(W / 2, 430, "The history is just a LIST of messages. Where you keep that list is the memory question.", size=15, weight=800, anchor="middle")
    svg(W, H, b, "stateless-llm", CE, "Three calls: with the earlier messages resent, the LLM knows the user's name; without the history, it doesn't. The LLM is stateless and the app keeps the message list.")


def stm_vs_ltm():
    W, H = 1100, 520
    b = title(W, "Short-term vs. long-term memory", "Like a chat app: one memory per chat, and one that spans all chats.")
    b += f'<rect x="60" y="130" width="560" height="320" rx="14" fill="#FFFFFF" stroke="{INK}" stroke-width="2"/>'
    b += f'<rect x="60" y="130" width="170" height="320" rx="14" fill="#F3F4F6" stroke="{INK}" stroke-width="2"/>'
    b += t(145, 158, "chats", size=13, weight=800, anchor="middle", color=SOFT)
    chats = ["AI project", "C++ project", "fitness", "skincare"]
    for i, c in enumerate(chats):
        y = 172 + i * 58
        b += f'<rect x="72" y="{y}" width="146" height="44" rx="8" fill="{YELLOW if i == 0 else "#FFFFFF"}" stroke="#00000025"/>'
        b += t(145, y + 28, c, size=13.5, weight=700 if i == 0 else 400, anchor="middle")
    b += t(425, 160, '"AI project" chat', size=14, weight=800, anchor="middle")
    for j, m in enumerate(["You: I use LangChain.", "AI: Great, then…", "You: Add a BM25 retriever", "AI: Here's how…"]):
        b += f'<rect x="250" y="{178 + j * 46}" width="350" height="36" rx="6" fill="{PINK if j % 2 == 0 else BLUE}" stroke="#00000015"/>'
        b += t(262, 201 + j * 46, m, size=13, font=MONO)
    b += note(250, 375, 350, 60, PINK, rot=0, tape=False)
    b += t(425, 400, "SHORT-TERM memory (STM)", size=14.5, weight=800, anchor="middle")
    b += t(425, 422, "within ONE chat / session / thread", size=12.5, anchor="middle")
    b += note(680, 140, 370, 300, GREEN, rot=0.6)
    b += t(865, 180, "LONG-TERM memory (LTM)", size=17, weight=800, anchor="middle")
    b += t(865, 204, "ACROSS all chats", size=13.5, weight=700, anchor="middle", color=SOFT)
    b += t(705, 245, ["• prefers Python + LangChain", "• is learning Agentic AI", "• likes short answers", "• timezone: India"], size=14.5)
    b += t(865, 400, "extracted from chats, saved in a DB,", size=12.5, anchor="middle", color=SOFT)
    b += t(865, 420, "loaded into ANY chat", size=12.5, anchor="middle", color=SOFT)
    b += arrow(630, 300, 675, 300)
    b += t(W / 2, 485, "Both can live in RAM (lost on restart) or be persisted (SQLite, Postgres, vector DB…).", size=14.5, weight=700, anchor="middle")
    svg(W, H, b, "stm-vs-ltm", CE, "A chat app: short-term memory is the message history within one chat thread; long-term memory holds facts about the user extracted across all chats and loaded into any chat.")


def history_strategies():
    W, H = 1100, 600
    b = title(W, "Keeping a long chat history small", "1,000 messages don't fit (and cost too much). Three common fixes.")
    rows = [(PINK, "1  Sliding window", "keep only the last N messages",
             "lost: everything older ✗", 0),
            (YELLOW, "2  Summarize", "an LLM turns old messages into a summary",
             "extra LLM call; may drop key facts ⚠", 1),
            (GREEN, "3  Summary + sliding window", "summary of the old part + last N messages word for word",
             "the common choice ✓", 2)]
    for i, (col, head, sub, verdict, kind) in enumerate(rows):
        y = 125 + i * 150
        b += note(40, y, 1020, 130, col, rot=0, tape=False)
        b += t(65, y + 32, head, size=18, weight=800)
        b += t(65, y + 56, sub, size=13.5, color=SOFT)
        b += t(1035, y + 32, verdict, size=13.5, weight=800, anchor="end", color=GOOD if kind == 2 else (BAD if kind == 0 else "#B45309"))
        # message strip
        for j in range(12):
            x = 65 + j * 58
            old = j < 8
            if kind == 0 and old:
                b += f'<rect x="{x}" y="{y + 72}" width="50" height="38" rx="5" fill="#F3F4F6" stroke="#9CA3AF" stroke-dasharray="4 3"/>'
                b += t(x + 25, y + 96, "✗", size=14, anchor="middle", color="#9CA3AF")
            elif kind == 1 or (kind == 2 and old):
                pass
            else:
                b += f'<rect x="{x}" y="{y + 72}" width="50" height="38" rx="5" fill="#FFFFFF" stroke="{INK}" stroke-width="1.3"/>'
                b += t(x + 25, y + 96, f"m{j + 1}", size=12, anchor="middle", font=MONO)
        if kind in (1, 2):
            b += f'<rect x="65" y="{y + 72}" width="{458 if kind == 2 else 682}" height="38" rx="6" fill="#FFFFFF" stroke="{ACCENT}" stroke-width="2"/>'
            b += t(65 + (229 if kind == 2 else 341), y + 96, "summary of m1–m8" if kind == 2 else "summary of m1–m12", size=13, weight=800, anchor="middle", color=ACCENT)
            if kind == 1:
                for j in range(8, 12):
                    b += f'<rect x="{65 + j * 58}" y="{y + 72}" width="50" height="38" rx="5" fill="none" stroke="none"/>'
        b += t(800, y + 96, "→ sent to the LLM" if True else "", size=13, color=SOFT, italic=True)
    b += t(W / 2, 585, "Other ways: retrieve only the RELEVANT old messages (RAG over history), or let an LLM pick them.", size=14, weight=700, anchor="middle")
    svg(W, H, b, "history-strategies", CE, "Three ways to shrink chat history: a sliding window keeps the last messages and loses older ones; summarizing replaces history with an LLM summary; summary plus sliding window keeps a summary of old messages and the last few verbatim.")


def ltm_types():
    W, H = 1100, 520
    b = title(W, "Long-term memory: what to remember across chats", "Extract it from conversations, store it in a database, load it into future chats.")
    cards = [(BLUE, "Preferences", "how the user likes things", '"prefers short answers"', "user preference"),
             (GREEN, "Facts", "things that are true", '"works on an AI coding agent"', "semantic memory"),
             (YELLOW, "Episodes", "what happened before", '"last week: BM25 bug fixed"', "episodic memory"),
             (PURPLE, "Skills", "how to do something", '"steps to run module 04"', "procedural memory")]
    for i, (col, name, what, ex, kind) in enumerate(cards):
        x = 45 + i * 257
        b += note(x, 130, 235, 230, col, rot=(-0.7, 0.6, -0.5, 0.7)[i])
        b += t(x + 117, 175, name, size=19, weight=800, anchor="middle")
        b += t(x + 117, 202, what, size=13.5, anchor="middle", color=SOFT)
        b += t(x + 117, 260, ex, size=13, anchor="middle", italic=True)
        b += t(x + 117, 330, kind, size=12.5, anchor="middle", color=SOFT, font=MONO)
    flow = [("chat", PINK), ("LLM extracts", YELLOW), ("store (DB)", GREEN), ("load into new chat", BLUE)]
    for i, (lbl, col) in enumerate(flow):
        x = 120 + i * 240
        b += f'<rect x="{x}" y="400" width="190" height="46" rx="23" fill="{col}" stroke="{INK}" stroke-width="1.6"/>'
        b += t(x + 95, 429, lbl, size=14.5, weight=800, anchor="middle")
        if i < 3:
            b += arrow(x + 195, 423, x + 235, 423, width=2)
    b += t(W / 2, 485, "Prune it too: delete stale or wrong memories, or they will mislead every future chat.", size=14, weight=700, anchor="middle")
    svg(W, H, b, "ltm-types", CE, "Four kinds of long-term memory: preferences, facts (semantic), episodes (episodic) and skills (procedural); they are extracted from chats by an LLM, stored in a database and loaded into new chats.")


def rag_pipeline_example():
    W, H = 1100, 690
    b = title(W, "The RAG pipeline, with real data", 'Module 01 on sample_project. Question: "What is the task limit for a free user?"')

    def row(y, label, sub, steps, colors, width, gap):
        out = t(55, y - 14, label, size=17, weight=800, color=ACCENT)
        out += t(55 + len(label) * 12.5 + 14, y - 14, sub, size=13.5, color=SOFT, italic=True)
        for i, ((n, head, line, data), col) in enumerate(zip(steps, colors)):
            x = 50 + i * (width + gap)
            out += note(x, y, width, 175, col, rot=(-0.8, 0.6, -0.5, 0.7, -0.6)[i])
            out += badge(x + 24, y + 26, n, r=14)
            out += t(x + width / 2, y + 66, head, size=17, weight=800, anchor="middle")
            out += t(x + width / 2, y + 90, line, size=12.5, anchor="middle", color=SOFT)
            out += f'<rect x="{x + 12}" y="{y + 108}" width="{width - 24}" height="52" rx="7" fill="#FFFFFF" stroke="#00000020"/>'
            out += t(x + width / 2, y + 129, data, size=12, anchor="middle", font=MONO, weight=700)
            if i < len(steps) - 1:
                out += arrow(x + width + 3, y + 88, x + width + gap - 3, y + 88, width=2.2)
        return out

    b += row(150, "PREPARE", "(once, at startup)", [
        (1, "Load", "read the files", ["13 .py files", "30,503 chars"]),
        (2, "Chunk", "cut into pieces", ["173 chunks", "of ≤ 256 chars"]),
        (3, "Embed", "text → numbers", ["MiniLM: 384", "numbers each"]),
        (4, "Store", "save to search later", ["Chroma", "vector DB"]),
    ], [YELLOW, GREEN, BLUE, PURPLE], 230, 40)
    b += arrow(960, 330, 360, 418, bend=0.05, dashed=True, color=SOFT)
    b += t(700, 366, "step 6 searches the stored index", size=13, color=SOFT, italic=True)
    b += row(425, "ANSWER", "(every question)", [
        (5, "Question", "the user asks", ['"task limit for', 'a free user?"']),
        (6, "Search", "embed it, find nearest", ["compare with", "173 vectors"]),
        (7, "Top k", "keep the best", ["5 chunks", "(k = 5)"]),
        (8, "Prompt", "question + chunks", ["system prompt +", "question + 5 chunks"]),
        (9, "LLM", "writes the answer", ["gpt-4o-mini", '→ "10 tasks"']),
    ], [PINK, YELLOW, GREEN, BLUE, ORANGE], 178, 27)
    b += t(W / 2, 640, "R = retrieval (steps 5–7)   ·   A = augmented prompt (step 8)   ·   G = generation (step 9)", size=15, weight=800, anchor="middle")
    b += t(W / 2, 668, "Steps 1–4: counts measured on sample_project. Steps 6–9: what is supposed to happen; run module 01 to see the real search.", size=12.5, anchor="middle", color=SOFT)
    svg(W, H, b, "rag-pipeline-example", "01-rag", "The RAG pipeline with real data: prepare once by loading 13 files, cutting 173 chunks, embedding each into 384 numbers and storing them in Chroma; answer each question by embedding it, finding the nearest chunks, keeping the top 5, building the prompt and letting gpt-4o-mini answer.")


def eval_outside_pipeline():
    W, H = 1100, 600
    b = title(W, "Eval sits OUTSIDE the pipeline", "The pipeline answers questions. Eval checks the pipeline, like an exam with an answer key.")
    # the pipeline strip
    b += note(40, 120, 1020, 190, "#FFFFFF", rot=0, tape=False)
    b += t(60, 148, "The RAG pipeline: answers questions", size=15, weight=800)
    steps = [("1", "Load"), ("2", "Chunk"), ("3", "Embed"), ("4", "Store"), ("5", "Question"), ("6", "Search"), ("7", "Top k"), ("8", "Prompt"), ("9", "LLM")]
    for i, (n, name) in enumerate(steps):
        x = 60 + i * 110
        col = YELLOW if i < 4 else (GREEN if i < 7 else BLUE)
        b += f'<rect x="{x}" y="170" width="96" height="56" rx="8" fill="{col}" stroke="{INK}" stroke-width="1.4"/>'
        b += t(x + 48, 192, n, size=12, weight=800, anchor="middle", color=SOFT)
        b += t(x + 48, 214, name, size=13.5, weight=800, anchor="middle")
        if i < 8:
            b += f'<path d="M{x + 97},198 h11" stroke="{INK}" stroke-width="1.6" marker-end="url(#head)"/>'
    b += f'<path d="M170,236 v12 h670 v-12" fill="none" stroke="{GOOD}" stroke-width="2"/>'
    b += t(505, 268, "Retrieval metrics check steps 2–7: right chunks?", size=13, weight=800, anchor="middle", color=GOOD)
    b += f'<path d="M940,236 v12 h96 v-12" fill="none" stroke="#7C3AED" stroke-width="2"/>'
    b += t(988, 268, "Generation", size=12.5, weight=800, anchor="middle", color="#7C3AED")
    b += t(988, 288, "step 9: good answer?", size=11.5, anchor="middle", color="#7C3AED")
    # eval box
    b += note(170, 370, 760, 160, ORANGE, rot=0.4)
    b += t(550, 405, "EVAL", size=22, weight=800, anchor="middle")
    b += t(550, 433, "run the golden questions through the pipeline,", size=14, anchor="middle")
    b += t(550, 455, "compare its chunks and answers with the KNOWN right ones", size=14, anchor="middle")
    b += t(550, 495, "→  scores, e.g. Recall@5 · MRR · Faithfulness", size=15, weight=800, anchor="middle", font=MONO)
    b += t(550, 517, "(module 03 BM25 on T1–T9: Hit 0.60, Recall@5 0.48, MRR 0.20)", size=12, anchor="middle", color=SOFT)
    b += note(30, 385, 120, 110, GREEN, rot=-1, tape=False)
    b += t(90, 425, ["golden", "dataset", "T1–T10"], size=13.5, weight=800, anchor="middle")
    b += arrow(155, 430, 190, 430)
    b += arrow(330, 368, 330, 318, color=SOFT)
    b += t(318, 348, "questions in", size=12, anchor="end", color=SOFT, italic=True)
    b += arrow(770, 318, 770, 368, color=SOFT)
    b += t(782, 348, "chunks + answers out", size=12, color=SOFT, italic=True)
    b += t(W / 2, 575, "Runs when YOU change something, not when a user asks a question.", size=15, weight=800, anchor="middle")
    svg(W, H, b, "eval-outside-pipeline", "01-rag", "Eval sits outside the RAG pipeline: golden questions go in, the pipeline's chunks and answers come out, and eval compares them with the known right answers; retrieval metrics check steps 2 to 7 and generation metrics check step 9.")


def eval_when():
    W, H = 1100, 490
    b = title(W, "When does eval run? Three moments", "Most important: offline, every time you change something.")
    cards = [(YELLOW, "1  While building", "offline", ["after EVERY change", "(chunk size, k, model, prompt)"], '"chunk 256 → 512:', 'did Recall@5 go up?"', True),
             (GREEN, "2  Before release", "a quality gate", ["run the golden dataset", "like unit tests in CI"], '"scores dropped?', '→ don\'t ship"', False),
             (BLUE, "3  In production", "online", ["sample real answers:", "LLM judge, user thumbs up/down"], '"failures → new', 'golden questions"', False)]
    for i, (col, head, sub, lines, e1, e2, star) in enumerate(cards):
        x = 50 + i * 345
        b += note(x, 130, 310, 260, col, rot=(-0.7, 0.6, -0.5)[i])
        b += t(x + 155, 175, head, size=19, weight=800, anchor="middle")
        b += t(x + 155, 200, sub, size=13.5, anchor="middle", color=ACCENT, weight=800)
        b += t(x + 155, 245, lines, size=14, anchor="middle")
        b += f'<rect x="{x + 25}" y="300" width="260" height="62" rx="8" fill="#FFFFFF" stroke="#00000020"/>'
        b += t(x + 155, 326, [e1, e2], size=12.5, anchor="middle", font=MONO)
        if star:
            b += i_spark(x + 285, 155, 0.75, fill=ACCENT)
        if i < 2:
            b += arrow(x + 315, 260, x + 340, 260)
    b += f'<path d="M930,395 C930,450 205,450 205,397" fill="none" stroke="{SOFT}" stroke-width="2" stroke-dasharray="6 6" marker-end="url(#head)"/>'
    b += t(W / 2, 470, "production failures feed back into the golden dataset", size=13, anchor="middle", color=SOFT, italic=True)
    svg(W, H, b, "eval-when", "01-rag", "Eval runs at three moments: offline after every change while building, as a quality gate before release, and online in production on sampled answers, whose failures feed back into the golden dataset.")


# ---------------------------------------------------------------------------
# Diagrams: capstone project (my_claude)
# ---------------------------------------------------------------------------
CAP = "capstone"


def _comp(x, y, w, h, name, sub, built, col):
    """A component box: solid + check when built, dashed + 'planned' when not yet."""
    if built:
        out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{col}" stroke="{INK}" stroke-width="1.6"/>'
        out += check(x + w - 16, y + 16, 0.55)
    else:
        out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="#FFFFFF" stroke="#9CA3AF" stroke-width="1.8" stroke-dasharray="6 4"/>'
        out += t(x + w - 10, y + 16, "planned", size=10.5, anchor="end", color=SOFT, italic=True)
    out += t(x + 12, y + 25, name, size=13.5, weight=800, font=MONO, color=INK if built else SOFT)
    out += t(x + 12, y + 45, sub, size=12, color=SOFT)
    return out


def capstone_architecture():
    W, H = 1100, 700
    b = title(W, "my_claude: architecture", "A small Claude Code: it indexes a codebase, then answers questions about it (and later, changes it).")
    # user + repl
    b += note(40, 120, 150, 90, PINK, rot=-1, tape=False) + i_chat(115, 152) + t(115, 195, "you, in a terminal", size=12.5, anchor="middle", weight=700)
    b += arrow(195, 165, 250, 165)
    b += _comp(255, 125, 590, 80, "main.py  (the chat loop)", "/ask <question>   ·   /show_semantic_index   ·   /exit      (rich UI)", True, YELLOW)
    b += t(255 + 295, 225, "↓ uses ↓", size=12, anchor="middle", color=SOFT)
    # three columns
    cols = [(40, "1 · CONTEXT: find the right code", GREEN), (420, "2 · LLM: think and answer", BLUE), (800, "3 · SUPPORT", PURPLE)]
    for x, head, col in cols:
        b += note(x, 240, 350 if x < 800 else 260, 300, col, rot=0, tape=False)
        b += t(x + 15, 265, head, size=14, weight=800)
    comps = [
        (55, 280, "code_parser.py", "tree-sitter: whole functions/classes", True, "#FFFFFF"),
        (55, 340, "indexers/ (3 versions)", "Chroma · Qdrant · Qdrant hybrid", True, "#FFFFFF"),
        (55, 400, "hybrid = dense + BM25", "Qdrant sparse vectors + RRF", True, "#FFFFFF"),
        (55, 460, "graph index", "Neo4j (calls, imports)", False, "#FFFFFF"),
        (435, 280, "llm/factory.py", "OpenAI or Anthropic, from config", True, "#FFFFFF"),
        (435, 340, "agent/ + retrievers/", "agent + search_codebase → top 5 chunks", True, "#FFFFFF"),
        (435, 400, "more tools", "read / grep / edit / run tests", False, "#FFFFFF"),
        (435, 460, "memory", "chat history, summaries", False, "#FFFFFF"),
        (815, 280, "config.yaml + .env", "settings + secrets", True, "#FFFFFF"),
        (815, 340, "observability/logger", "our logs at DEBUG", True, "#FFFFFF"),
        (815, 400, "tracing + evals", "LangSmith, golden set", False, "#FFFFFF"),
    ]
    for x, y, name, sub, built, col in comps:
        b += _comp(x, y, 320 if x < 800 else 230, 52, name, sub, built, col)
    # storage row
    b += t(40, 575, "STORAGE", size=14, weight=800, color=ACCENT)
    stores = [(40, "Qdrant  or  .chromadb/", "cloud / Docker, or a local folder", True), (300, "Elasticsearch :9200", "Docker · not needed now", False),
              (560, "Neo4j :7474/:7687", "Docker or Aura · not used yet", False), (820, "LLM APIs", "OpenAI / Anthropic, keys in .env", True)]
    for x, name, sub, built in stores:
        b += i_db(x + 22, 618, 0.7) if "API" not in name else i_plug(x + 22, 618, 0.7)
        b += t(x + 48, 612, name, size=13, weight=800, font=MONO, color=INK if built else SOFT)
        b += t(x + 48, 632, sub, size=11.5, color=SOFT)
    b += check(60, 680, 0.55) + t(75, 684, "built", size=12.5, weight=700)
    b += f'<rect x="135" y="672" width="22" height="16" rx="4" fill="#FFFFFF" stroke="#9CA3AF" stroke-dasharray="4 3"/>' + t(165, 684, "planned", size=12.5, weight=700)
    svg(W, H, b, "capstone-architecture", CAP, "my_claude architecture: a chat loop on top of three groups. Context: code parser, three indexers (Chroma, Qdrant, Qdrant hybrid) and hybrid BM25 search built; Neo4j planned. LLM: model factory, agent and retrievers built; more tools and memory planned. Support: config and logger built; tracing and evals planned.")


def capstone_indexing():
    W, H = 1100, 520
    b = title(W, "What happens when my_claude starts", "The first run indexes the folder you're in. Later runs reuse the saved index.")
    steps = [(YELLOW, "1  Find files", "get_source_files()", ["code + text files,", "skip .venv, .git,", "node_modules…"]),
             (GREEN, "2  Cut into chunks", "parse_file()", ["code: tree-sitter →", "whole functions/classes", "text: 50 lines, 10 overlap"]),
             (BLUE, "3  Embed", "embed_query()", ["OpenAI", "text-embedding-3-small", "(1 call per chunk)"]),
             (PURPLE, "4  Store", "collection.upsert()", ["ChromaDB in .chromadb/", "id = file::name::line", "+ file, lines, type"])]
    for i, (col, head, fn, lines) in enumerate(steps):
        x = 45 + i * 262
        b += note(x, 130, 240, 250, col, rot=(-0.7, 0.6, -0.5, 0.7)[i])
        b += t(x + 120, 172, head, size=18, weight=800, anchor="middle")
        b += t(x + 120, 198, fn, size=12.5, anchor="middle", font=MONO, color=ACCENT, weight=700)
        b += t(x + 120, 245, lines, size=13.5, anchor="middle")
        if i < 3:
            b += arrow(x + 243, 255, x + 260, 255, width=2)
    b += note(45, 405, 1010, 92, "#FFFFFF", rot=0, tape=False)
    b += t(70, 435, "On sample_project:", size=14, weight=800)
    b += t(240, 435, "13 files → 28 chunks (27 classes, 1 function). Biggest: TaskService, 4,543 characters.", size=14, font=FONT)
    b += t(70, 465, "Next runs:", size=14, weight=800)
    b += t(240, 465, "the index already has chunks, so it is loaded as is (it does not notice code changes yet).", size=14)
    svg(W, H, b, "capstone-indexing", CAP, "my_claude indexing: find source files, cut code into whole functions and classes with tree-sitter, embed each chunk with OpenAI, store in ChromaDB with file, line and type metadata. sample_project gives 28 chunks.")


def capstone_run_modes():
    W, H = 1100, 470
    b = title(W, "Two ways to run my_claude", "Inside the capstone folder while developing, or from ANY project like the real `claude` command.")
    cards = [(YELLOW, "A · Inside capstone_project/", ["cd capstone_project", "uv sync", "uv run my_claude"], "indexes capstone_project itself"),
             (GREEN, "B · From any project (installed)", ["cd capstone_project", "uv tool install --editable . --python 3.12", "cd ~/any/project && my_claude"], "indexes ~/any/project")]
    for i, (col, head, cmds, idx) in enumerate(cards):
        x = 50 + i * 520
        b += note(x, 130, 480, 230, col, rot=(-0.6, 0.6)[i])
        b += t(x + 25, 170, head, size=18, weight=800)
        for j, c in enumerate(cmds):
            b += f'<rect x="{x + 25}" y="{188 + j * 40}" width="430" height="32" rx="6" fill="#FFFFFF" stroke="#00000020"/>'
            b += t(x + 37, 209 + j * 40, "$ " + c, size=12.5, font=MONO)
        b += t(x + 25, 338, "→ " + idx, size=14, weight=800, color=ACCENT)
    rows = [("Where .env is read from", "always capstone_project/.env (found from main.py's folder)"),
            ("Where .chromadb/ is made", "the folder you run my_claude in (one index per project)")]
    for j, (k, v) in enumerate(rows):
        b += t(60, 400 + j * 28, k, size=13.5, weight=800)
        b += t(300, 400 + j * 28, v, size=13.5)
    svg(W, H, b, "capstone-run-modes", CAP, "Two ways to run my_claude: with uv run inside capstone_project, or installed with uv tool install --editable and run as my_claude from any project folder; .env always comes from capstone_project and .chromadb is created in the folder you run from.")


def capstone_roadmap():
    W, H = 1100, 560
    b = title(W, "Build plan: one course section at a time", "Each phase adds one capability, using what the matching module taught.")
    phases = [("1", "Index the code", "tree-sitter + ChromaDB", "modules 01–02", "done", GREEN),
              ("2", "/ask with RAG", "agent + search tool → LLM", "module 01", "done", GREEN),
              ("3", "Hybrid search", "Qdrant: dense + BM25, RRF", "modules 03–04", "done", GREEN),
              ("4", "Code graph", "+ Neo4j: calls, imports", "module 05", "next", YELLOW),
              ("5", "Agent + tools", "read, grep, edit, run tests", "agentic AI pages", "todo", "#FFFFFF"),
              ("6", "Memory", "chat history, summaries", "context engineering", "todo", "#FFFFFF"),
              ("7", "Evals + tracing", "golden set, LangSmith", "RAG Part D, section 4", "todo", "#FFFFFF")]
    for i, (n, head, what, src, status, col) in enumerate(phases):
        r, c = divmod(i, 4)
        x = 45 + c * 258 + (129 if r else 0)
        y = 135 + r * 195
        b += note(x, y, 238, 170, col, rot=0, tape=False)
        b += badge(x + 26, y + 28, n, r=15, fill=GREEN if status == "done" else "#FFFFFF")
        b += t(x + 50, y + 34, head, size=16, weight=800)
        b += t(x + 20, y + 72, what, size=13.5)
        b += t(x + 20, y + 100, "learned in: " + src, size=12, color=SOFT, italic=True)
        lbl = {"done": "✓ done", "next": "→ next", "todo": "to do"}[status]
        b += t(x + 218, y + 150, lbl, size=13, weight=800, anchor="end", color=GOOD if status == "done" else (ACCENT if status == "next" else SOFT))
    b += t(W / 2, 540, "Still open from phase 1: re-index when the code changes (see known issues).", size=14, weight=700, anchor="middle")
    svg(W, H, b, "capstone-roadmap", CAP, "Seven build phases for my_claude: index the code, ask with RAG and hybrid search (done), code graph (next), agent with tools, memory, evals and tracing, each matched to the course module that teaches it.")


def capstone_ask_flow():
    W, H = 1100, 640
    b = title(W, "What happens when you type /ask", '/ask "What is the task limit for a free user?"')
    # lanes
    lanes = [(40, PINK, "you"), (200, YELLOW, "main.py"), (380, GREEN, "agent/"), (620, BLUE, "LLM"), (820, PURPLE, "retrievers/ + vector store")]
    widths = [140, 160, 220, 180, 240]
    for (x, col, name), w in zip(lanes, widths):
        b += f'<rect x="{x}" y="115" width="{w}" height="440" rx="12" fill="{col}" opacity="0.55"/>'
        b += t(x + w / 2, 140, name, size=15, weight=800, anchor="middle", font=MONO if "/" in name or "." in name else FONT)
    steps = [
        (110, 285, 175, "1 /ask …"),
        (290, 470, 205, "2 handle_query()"),
        (500, 690, 235, "3 question + tool list"),
        (690, 500, 265, "4 call search_codebase(q)"),
        (500, 930, 295, "5 retrieve(q, k=5)"),
        (930, 500, 410, "6 5 chunks: file, lines, code"),
        (500, 690, 440, "7 chunks → LLM"),
        (690, 290, 480, "8 answer with file:line"),
        (290, 110, 520, "9 printed as Markdown"),
    ]
    for x1, x2, y, lbl in steps:
        b += arrow(x1, y, x2, y, width=2)
        b += t((x1 + x2) / 2, y - 7, lbl, size=12.5, weight=800, anchor="middle", color=ACCENT)
    b += t(940, 320, ["embed question", "(same embedder)", "→ Qdrant or Chroma", "top 5 (hybrid: RRF)"], size=12, anchor="middle", color=SOFT)
    b += t(500, 330, "build_agent():", size=12, anchor="middle", color=SOFT, font=MONO)
    b += t(500, 346, "create_agent(llm, [tool])", size=11.5, anchor="middle", color=SOFT, font=MONO)
    b += note(150, 570, 800, 52, "#FFFFFF", rot=-0.3, tape=False)
    b += t(550, 594, "Steps 3–7 can repeat: the LLM may search again with different words before answering.", size=14.5, weight=800, anchor="middle")
    b += t(550, 614, "This is agentic RAG: the LLM decides when and what to search.", size=12.5, anchor="middle", color=SOFT)
    svg(W, H, b, "capstone-ask-flow", CAP, "The /ask flow: main.py calls handle_query, the agent sends the question and tools to the LLM, the LLM calls search_codebase, the retriever embeds the question and returns the top 5 chunks from Qdrant or ChromaDB, the LLM answers with file and line references, and main.py prints it as Markdown.")


def capstone_code_map():
    W, H = 1100, 600
    b = title(W, "Code map: which file calls which", "Two paths through the code: building the index (once) and answering (every /ask).")

    def box(x, y, w, name, sub, col):
        out = f'<rect x="{x}" y="{y}" width="{w}" height="58" rx="9" fill="{col}" stroke="{INK}" stroke-width="1.5"/>'
        out += t(x + w / 2, y + 25, name, size=13, weight=800, anchor="middle", font=MONO)
        out += t(x + w / 2, y + 45, sub, size=11.5, anchor="middle", color=SOFT)
        return out
    b += box(430, 115, 240, "main.py", "chat loop, run()", YELLOW)
    # left path: indexing
    b += t(200, 215, "WRITE path: build the index (start-up)", size=13.5, weight=800, anchor="middle", color=ACCENT)
    b += box(80, 235, 240, "indexers/factory.py", "get_indexer() → one of 3 files", GREEN)
    b += box(80, 335, 240, "indexers/<store>.py", "code_parser → index_codebase()", GREEN)
    b += box(80, 435, 240, "Qdrant  or  ChromaDB", "from_documents() / upsert()", "#FFFFFF")
    b += arrow(480, 175, 260, 196, bend=0.05) + arrow(200, 222, 200, 233, width=2) + arrow(200, 295, 200, 333) + arrow(200, 395, 200, 433)
    # right path: answering
    b += t(890, 215, "READ path: answer a question (/ask)", size=13.5, weight=800, anchor="middle", color=ACCENT)
    b += box(770, 235, 240, "agent/orchestrator.py", "handle_query()", BLUE)
    b += box(770, 320, 240, "agent/factory.py", "build_agent(): LLM + tools", BLUE)
    b += box(770, 405, 240, "agent/tools.py", "@tool search_codebase", BLUE)
    b += box(770, 490, 240, "retrievers/<store>.py", "via factory: retrieve(q, k=5)", BLUE)
    b += arrow(620, 175, 840, 196, bend=-0.05) + arrow(890, 222, 890, 233, width=2) + arrow(890, 295, 890, 318) + arrow(890, 380, 890, 403) + arrow(890, 465, 890, 488)
    b += arrow(768, 519, 325, 470, bend=0.06, dashed=True, color=SOFT)
    b += t(560, 520, "reads the same store", size=12, anchor="middle", color=SOFT, italic=True)
    # shared helpers
    b += box(430, 330, 240, "llm/factory.py", "get_llm(), get_embedder()", PURPLE)
    b += t(550, 410, ["used by both paths:", "the SAME embedder indexes and searches"], size=12, anchor="middle", color=SOFT)
    b += t(550, 585, "<store> = semantic_chroma, semantic_qdrant or hybrid_qdrant, picked from config.yaml. Also everywhere: config.py, logger.py.", size=12.5, anchor="middle", color=SOFT)
    svg(W, H, b, "capstone-code-map", CAP, "Code map of my_claude: main.py starts the write path (indexer factory, the chosen indexer and code_parser into Qdrant or ChromaDB) and the read path (orchestrator, agent factory, search tool, retriever factory and the chosen retriever); llm/factory.py supplies the LLM and the same embedder to both.")


def capstone_chroma_vs_qdrant():
    W, H = 1100, 660
    b = title(W, "ChromaDB vs Qdrant: two places to keep vectors", "Both store chunks + vectors and find the nearest ones. They differ in WHERE they run and WHAT searches they can do.")
    # column headers
    b += note(300, 118, 370, 70, GREEN, rot=-0.6) + i_db(335, 153, 0.75)
    b += t(500, 150, "ChromaDB", size=20, weight=800, anchor="middle") + t(500, 174, "a library inside Python", size=13, anchor="middle", color=SOFT)
    b += note(700, 118, 370, 70, BLUE, rot=0.6) + i_db(735, 153, 0.75)
    b += t(900, 150, "Qdrant", size=20, weight=800, anchor="middle") + t(900, 174, "a database server", size=13, anchor="middle", color=SOFT)
    rows = [
        ("1  Where it runs", "inside my_claude's Python process", "Qdrant Cloud, or Docker on your laptop"),
        ("2  Where data lives", ".chromadb/ folder in each project", "on the server: one server, many collections"),
        ("3  Collection name", "codebase  (the folder already", "codebase_<folder>_<hash>_<mode>"),
        ("", "keeps projects apart)", "(the name keeps projects apart)"),
        ("4  Searches it can do", "dense only (meaning)", "dense, sparse (BM25), hybrid (RRF)"),
        ("5  Setup", "nothing: uv sync and go", "QDRANT_URL + QDRANT_API_KEY in .env"),
        ("6  Our files", "semantic_chroma.py", "semantic_qdrant.py, hybrid_qdrant.py"),
        ("7  Pick it when", "learning, offline, one laptop", "you want hybrid search, or a shared index"),
    ]
    y = 225
    for k, left, right in rows:
        if k:
            b += f'<line x1="40" y1="{y - 22}" x2="1060" y2="{y - 22}" stroke="#E7DFD0" stroke-width="1.5"/>'
        b += t(50, y, k, size=14.5, weight=800)
        mono_l = left.startswith(("codebase", ".chromadb", "semantic_"))
        mono_r = right.startswith(("codebase", "semantic_", "QDRANT"))
        b += t(315, y, left, size=13.5, font=MONO if mono_l else FONT)
        b += t(715, y, right, size=13.5, font=MONO if mono_r else FONT, weight=700 if k.startswith("4") else 400)
        y += 46 if rows[rows.index((k, left, right)) + 1 if (k, left, right) != rows[-1] else 0][0] else 26
    b += note(40, 590, 1020, 50, "#FFFFFF", rot=0, tape=False)
    b += t(550, 621, "Same chunks, same embedder, same agent: only config.yaml decides which store is used.", size=14.5, weight=800, anchor="middle")
    svg(W, H, b, "capstone-chroma-vs-qdrant", CAP, "ChromaDB vs Qdrant: Chroma runs inside Python and saves to a .chromadb folder per project, dense search only, nothing to set up. Qdrant is a server (cloud or Docker), one server with a collection per project and mode, supports dense, sparse BM25 and hybrid RRF search, needs a URL and API key.")


def capstone_semantic_vs_hybrid():
    W, H = 1100, 700
    b = title(W, "Qdrant: semantic vs. hybrid", "Same chunks. Hybrid stores one extra vector per chunk, and searches twice.")
    # top: what is stored
    b += t(40, 135, "A · WHAT IS STORED for each chunk (a Qdrant \"point\")", size=14.5, weight=800, color=ACCENT)
    for i, (col, head, rows) in enumerate([
        (GREEN, "semantic_qdrant.py", [("text + metadata", "class BillingService: …  · billing.py · lines 32–59"),
                                       ("dense vector", "[0.012, -0.031, 0.044, …]   1,536 numbers: the MEANING")]),
        (BLUE, "hybrid_qdrant.py", [("text + metadata", "class BillingService: …  · billing.py · lines 32–59"),
                                    ("dense vector", "[0.012, -0.031, 0.044, …]   1,536 numbers: the MEANING"),
                                    ("sparse vector", "{ billing: 4, plan: 3, limit: 2, … }   only the WORDS present")])]):
        x = 40 + i * 525
        b += note(x, 150, 505, 205, col, rot=(-0.4, 0.4)[i], tape=False)
        b += t(x + 18, 180, head, size=15, weight=800, font=MONO)
        for j, (k, v) in enumerate(rows):
            yy = 218 + j * 46
            b += f'<rect x="{x + 18}" y="{yy - 20}" width="469" height="38" rx="7" fill="#FFFFFF" stroke="#00000020"/>'
            b += t(x + 30, yy - 2, k, size=12.5, weight=800)
            b += t(x + 30, yy + 13, v, size=11, font=MONO, color=SOFT)
    b += t(1030, 370, "sparse numbers are an illustration", size=11, anchor="end", color=SOFT, italic=True)
    # bottom: how it searches
    b += t(40, 405, "B · HOW A QUESTION IS SEARCHED   (k = 5)", size=14.5, weight=800, color=ACCENT)
    # semantic row
    b += pill(40, 430, "question", fill=PINK)[0]
    b += arrow(140, 443, 195, 443) + _box(200, 425, 230, "embed (dense)", "same OpenAI embedder", GREEN)
    b += arrow(432, 443, 487, 443) + _box(492, 425, 230, "nearest 5 by meaning", "cosine similarity", GREEN)
    b += arrow(724, 443, 830, 443) + pill(835, 430, "top 5 chunks", fill="#FFFFFF")[0]
    b += t(40, 485, "semantic", size=12, weight=800, color=SOFT, italic=True)
    # hybrid row
    by = 520
    b += pill(40, by + 40, "question", fill=PINK)[0]
    b += arrow(140, by + 50, 195, by + 15) + arrow(140, by + 58, 195, by + 95)
    b += _box(200, by - 5, 230, "dense search: top 5", "by meaning", BLUE)
    b += _box(200, by + 75, 230, "sparse search: top 5", "BM25: by exact words", BLUE)
    b += arrow(432, by + 15, 487, by + 45) + arrow(432, by + 95, 487, by + 65)
    b += _box(492, by + 32, 230, "RRF merge (in Qdrant)", "1 / (2 + rank), summed", YELLOW)
    b += arrow(724, by + 52, 830, by + 52) + pill(835, by + 40, "top 5 chunks", fill="#FFFFFF")[0]
    b += t(40, by + 140, "hybrid", size=12, weight=800, color=SOFT, italic=True)
    b += t(960, by + 110, ["good at BOTH:", "\"how is billing checked?\"", "and \"AuthError\""], size=12, anchor="middle", color=SOFT)
    svg(W, H, b, "capstone-semantic-vs-hybrid", CAP, "Qdrant semantic vs hybrid. Semantic stores text, metadata and a dense vector per chunk and finds the 5 nearest by meaning. Hybrid also stores a sparse BM25 vector, runs a dense search and a sparse search, merges them with RRF inside Qdrant and returns the top 5.")


def _box(x, y, w, name, sub, col):
    out = f'<rect x="{x}" y="{y}" width="{w}" height="40" rx="8" fill="{col}" stroke="{INK}" stroke-width="1.4"/>'
    out += t(x + w / 2, y + 17, name, size=12.5, weight=800, anchor="middle")
    out += t(x + w / 2, y + 33, sub, size=11, anchor="middle", color=SOFT)
    return out


def capstone_store_switch():
    W, H = 1100, 520
    b = title(W, "config.yaml picks the store: no code change", "indexers/factory.py and retrievers/factory.py read 2 settings and return the matching file.")
    b += note(40, 125, 300, 250, YELLOW, rot=-0.8)
    b += t(60, 160, "config.yaml", size=16, weight=800, font=MONO)
    b += t(60, 195, ["vector_store:", "  provider: qdrant", "  retrieval_mode: hybrid", " ", "rag:", "  mode: hybrid"], size=13, font=MONO)
    b += t(60, 355, "(these are the defaults now)", size=11.5, color=SOFT, italic=True)
    b += _box(380, 230, 200, "factory.py", "get_indexer() / get_retriever()", PURPLE)
    b += arrow(342, 250, 377, 250)
    rows = [("provider: chroma", "semantic_chroma.py", "ChromaDB · dense", GREEN, 140),
            ("provider: qdrant + mode: semantic", "semantic_qdrant.py", "Qdrant · dense", GREEN, 230),
            ("provider: qdrant + mode: hybrid", "hybrid_qdrant.py", "Qdrant · dense + BM25 + RRF", BLUE, 320)]
    for cond, f, sub, col, y in rows:
        b += arrow(582, 250, 655, y + 20, bend=0.0, width=2)
        b += t(660, y - 6, cond, size=12, weight=700, color=ACCENT, font=MONO)
        b += _box(660, y, 260, f, sub, col)
    b += check(950, 340, 0.6) + t(970, 345, "default", size=12.5, weight=800, color=GOOD)
    b += note(40, 400, 1020, 100, "#FFFFFF", rot=0, tape=False)
    b += t(60, 430, "Inside hybrid_qdrant.py, retrieval_mode picks the search (both vectors are always stored):", size=14, weight=800)
    b += t(60, 460, "dense  = meaning only      sparse  = BM25 words only      hybrid  = both, merged with RRF", size=13.5, font=MONO)
    b += t(60, 485, "mode: hybrid with provider: chroma falls back to semantic Chroma (Chroma has no BM25) and logs a warning.", size=12.5, color=SOFT)
    svg(W, H, b, "capstone-store-switch", CAP, "config.yaml picks the vector store: provider chroma uses semantic_chroma.py, provider qdrant with mode semantic uses semantic_qdrant.py, provider qdrant with mode hybrid uses hybrid_qdrant.py, where retrieval_mode chooses dense, sparse or hybrid search.")


def capstone_big_picture():
    W, H = 1100, 850
    b = title(W, "my_claude in one picture: who calls whom", "Letters A–C happen once at start-up. Numbers 1–9 happen on every /ask.")

    def box(x, y, w, name, sub, col, mono=True):
        out = f'<rect x="{x + 3}" y="{y + 4}" width="{w}" height="62" rx="10" fill="#000" opacity="0.07"/>'
        out += f'<rect x="{x}" y="{y}" width="{w}" height="62" rx="10" fill="{col}" stroke="{INK}" stroke-width="1.6"/>'
        out += t(x + w / 2, y + 27, name, size=14, weight=800, anchor="middle", font=MONO if mono else FONT)
        out += t(x + w / 2, y + 48, sub, size=12, anchor="middle", color=SOFT)
        return out

    def step(x, y, n, text, anchor="start", col=ACCENT):
        """A numbered badge followed by its label."""
        out = badge(x, y, n, r=12, fill="#FFFFFF")
        dx = 18 if anchor == "start" else -18
        return out + t(x + dx, y + 5, text, size=12.5, weight=800, anchor=anchor, color=col)

    # the system boundary
    b += f'<rect x="205" y="122" width="868" height="530" rx="22" fill="none" stroke="{BAD}" stroke-width="3"/>'
    b += t(225, 145, "my_claude", size=13, weight=800, color=BAD, font=MONO)
    # context region
    b += f'<rect x="230" y="465" width="825" height="170" rx="16" fill="{GREEN}" opacity="0.45"/>'
    b += t(250, 490, "CONTEXT  (context/): find the right code", size=13, weight=800, color=GOOD)
    # the agent = LLM + tools
    b += f'<rect x="812" y="150" width="246" height="268" rx="14" fill="none" stroke="{SOFT}" stroke-width="1.8" stroke-dasharray="7 5"/>'
    b += t(935, 412, "the agent = LLM + tools", size=12, weight=700, anchor="middle", color=SOFT, italic=True)

    # you
    b += note(30, 300, 140, 120, PINK, rot=-1.5)
    b += i_chat(100, 338) + t(100, 383, "you", size=15, weight=800, anchor="middle")
    b += t(100, 404, "/ask …", size=12.5, anchor="middle", font=MONO)

    b += box(245, 320, 210, "main.py", "run(): the chat loop", YELLOW)
    b += box(245, 170, 210, "agent/orchestrator.py", "handle_query()", BLUE)
    b += box(530, 170, 210, "agent/factory.py", "build_agent()", BLUE)
    b += box(830, 170, 210, "LLM", "llm/factory.py: get_llm()", PURPLE, mono=False)
    b += box(830, 320, 210, "agent/tools.py", "@tool search_codebase", BLUE)
    b += box(255, 535, 215, "indexers/", "write: files → chunks → store", "#FFFFFF")
    b += box(830, 535, 210, "retrievers/", "read: question → top 5", "#FFFFFF")
    b += f'<rect x="563" y="539" width="200" height="62" rx="10" fill="#FFFFFF" stroke="{INK}" stroke-width="1.6"/>'
    b += i_db(595, 570, 0.8) + t(690, 566, "Qdrant or", size=13.5, weight=800, anchor="middle") + t(690, 586, "ChromaDB", size=13.5, weight=800, anchor="middle")

    # every /ask: 1-9
    b += arrow(172, 352, 242, 352) + step(186, 330, 1, "")
    b += arrow(300, 318, 300, 236) + step(282, 277, 2, "")
    b += arrow(457, 201, 527, 201) + step(492, 160, 3, "", ) + t(492, 252, "creates", size=11.5, anchor="middle", color=SOFT, italic=True)
    b += arrow(742, 201, 827, 201) + step(785, 178, 4, "", )
    b += arrow(700, 234, 827, 340, bend=-0.08) + step(705, 300, 5, "tools=[search]")
    b += arrow(935, 234, 935, 317) + step(950, 276, 6, "call the tool")
    b += arrow(935, 384, 935, 532) + step(950, 455, 7, "retrieve(q, k=5)")
    b += arrow(827, 557, 766, 557) + arrow(766, 585, 827, 585) + step(797, 523, 8, "")
    b += t(797, 614, "top 5 back", size=11.5, anchor="middle", color=SOFT, italic=True)
    b += arrow(400, 236, 400, 318, dashed=True) + step(415, 277, 9, "answer → printed as Markdown")
    b += arrow(242, 372, 172, 386, dashed=True)

    # start-up: A-C
    b += arrow(300, 384, 330, 532, dashed=True, color=ACCENT) + step(338, 455, "C", "index once", col=ACCENT)
    b += arrow(472, 566, 560, 566) + t(516, 556, "store", size=11.5, anchor="middle", color=SOFT, italic=True)

    # start-up strip
    b += t(40, 690, "START-UP (once, before the first /ask)", size=14, weight=800, color=ACCENT)
    strip = [("A", "Starting", "run()"), ("B", "Initialize", "initialize(): LLM + embedder"), ("C", "Indexing / ingestion", "get_or_create_index()")]
    for i, (n, head, fn) in enumerate(strip):
        x = 40 + i * 350
        b += note(x, 708, 320, 70, YELLOW if i < 2 else GREEN, rot=(-0.5, 0.5, -0.5)[i], tape=False)
        b += badge(x + 28, 743, n, r=14)
        b += t(x + 52, 737, head, size=15, weight=800)
        b += t(x + 52, 760, fn, size=12, font=MONO, color=SOFT)
        if i < 2:
            b += arrow(x + 322, 743, x + 348, 743, width=2)
    b += t(W / 2, 820, "Indexers and retrievers use the SAME embedder, and config.yaml picks the store (Qdrant or ChromaDB).", size=13, anchor="middle", color=SOFT)
    svg(W, H, b, "capstone-big-picture", CAP, "my_claude in one picture. At start-up: A run, B initialize the LLM and embedder, C index the folder into Qdrant or ChromaDB. On every /ask: 1 you type /ask into main.py, 2 main calls handle_query in the orchestrator, 3 which creates the agent with agent/factory.py, 4 using the LLM from llm/factory.py and 5 the search_codebase tool, 6 the LLM calls the tool, 7 which calls the retriever, 8 which gets the top 5 chunks from the store, 9 the answer goes back and is printed as Markdown.")


def capstone_two_stages():
    W, H = 1100, 930
    b = title(W, "How my_claude runs: two stages", "Type my_claude → main.py run() → stage 1 once, then stage 2 for every question.")
    # starting point
    b += f'<rect x="455" y="112" width="190" height="34" rx="8" fill="{INK}"/>' + t(550, 135, "$ my_claude", size=15, weight=700, anchor="middle", color="#FFFFFF", font=MONO)
    b += arrow(550, 148, 550, 170)
    b += f'<rect x="420" y="172" width="260" height="56" rx="10" fill="{YELLOW}" stroke="{INK}" stroke-width="1.6"/>'
    b += t(550, 196, "main.py  →  run()", size=15, weight=800, anchor="middle", font=MONO)
    b += t(550, 216, "the starting point", size=12, anchor="middle", color=SOFT)
    b += arrow(430, 215, 260, 262, bend=0.08) + arrow(670, 215, 840, 262, bend=-0.08)
    b += t(300, 230, "first: initialize()", size=12.5, weight=800, anchor="middle", color=ACCENT)
    b += t(800, 230, "then: wait for /ask (loop)", size=12.5, weight=800, anchor="middle", color=ACCENT)

    def stage(x, col, head, sub, steps, y0=268):
        out = note(x, y0, 440, 600, col, rot=0, tape=False)
        out += t(x + 220, y0 + 30, head, size=17, weight=800, anchor="middle")
        out += t(x + 220, y0 + 52, sub, size=12.5, anchor="middle", color=SOFT)
        for i, (what, code) in enumerate(steps):
            y = y0 + 70 + i * 62
            out += f'<rect x="{x + 15}" y="{y}" width="395" height="50" rx="8" fill="#FFFFFF" stroke="#00000022"/>'
            out += badge(x + 37, y + 25, i + 1, r=12, fill=col)
            out += t(x + 58, y + 21, what, size=13.5, weight=800)
            out += t(x + 58, y + 40, code, size=11.5, font=MONO, color=ACCENT)
        return out

    s1 = [("Build the LLM + the embedder", "main.py · initialize() → llm/factory.py"),
          ("Pick the store from config.yaml", "indexers/factory.py · get_indexer()"),
          ("Index already has chunks? → yes: reuse it", "indexers/<store>.py · index_codebase()"),
          ("No: find the code files", "indexers/code_parser.py · get_source_files()"),
          ("CHUNKING: whole functions / classes", "indexers/code_parser.py · parse_file()"),
          ("EMBEDDING: chunk text → vector", "embedder from llm/factory.py"),
          ("STORE in the vector DB", "from_documents() / upsert()")]
    s2 = [("You type /ask <question>", "main.py → handle_query(question)"),
          ("Build the agent: LLM + search tool", "agent/orchestrator.py → agent/factory.py"),
          ("LLM decides to search, writes its own words", "the LLM (agent loop)"),
          ("The tool is called", "agent/tools.py · search_codebase(words)"),
          ("Pick the matching retriever", "retrievers/factory.py · get_retriever()"),
          ("Embed the words, FETCH the top 5 chunks", "retrievers/<store>.py · retrieve(q, k=5)"),
          ("LLM reads the 5 chunks → writes the answer", "the LLM (or it searches again)"),
          ("Answer printed as Markdown", "main.py · console.print(Markdown(...))")]
    b += stage(30, GREEN, "STAGE 1 · Before any question", "once, at start-up: chunk → embed → store", s1)
    b += stage(630, BLUE, "STAGE 2 · When you /ask", "every question: search → top 5 → answer", s2)
    # shared vector DB in the middle
    b += f'<rect x="483" y="640" width="134" height="110" rx="12" fill="#FFFFFF" stroke="{INK}" stroke-width="1.6"/>'
    b += i_db(550, 680, 1.0) + t(550, 722, "vector DB", size=13.5, weight=800, anchor="middle") + t(550, 740, "Qdrant / Chroma", size=11, anchor="middle", color=SOFT)
    b += arrow(441, 735, 480, 712, width=2.2) + t(470, 770, "writes", size=11.5, weight=800, anchor="middle", color=GOOD)
    b += arrow(620, 690, 643, 690, width=2.2) + arrow(643, 708, 620, 708, width=2.2) + t(632, 770, "reads", size=11.5, weight=800, anchor="middle", color="#1D4ED8")
    # loop back
    b += arrow(1042, 735, 1042, 490, bend=-0.06, dashed=True, color=SOFT)
    b += '<g transform="rotate(-90 1063 612)">' + t(1063, 616, "search again?", size=11.5, anchor="middle", color=SOFT, italic=True) + "</g>"
    b += note(30, 882, 1040, 36, "#FFFFFF", rot=0, tape=False)
    b += t(550, 906, "Both stages use the SAME embedder (llm/factory.py), so a question and a chunk can be compared.", size=13.5, weight=800, anchor="middle")
    svg(W, H, b, "capstone-two-stages", CAP, "How my_claude runs in two stages. The my_claude command calls main.py run(). Stage 1, once at start-up: build the LLM and embedder, pick the store, reuse the index if it has chunks, otherwise find files, chunk them, embed them and store them in the vector DB. Stage 2, for every /ask: handle_query builds the agent, the LLM writes search words, the search_codebase tool calls the retriever, which embeds the words and fetches the top 5 chunks from the vector DB, the LLM writes the answer and main.py prints it.")


def capstone_library():
    W, H = 1100, 430
    b = title(W, "The folders as a library", "An easy way to remember what each folder in my_claude/ does.")
    cards = [(GREEN, "context/indexers/", "the librarian", ["puts books (chunks)", "on the shelf", "", "stage 1"]),
             ("#FFFFFF", "vector DB", "the shelf", ["Qdrant or ChromaDB:", "where the chunks live", "", "both stages"]),
             (GREEN, "context/retrievers/", "the fetcher", ["brings the 5 best", "books for a question", "", "stage 2"]),
             (BLUE, "agent/", "the reader", ["asks for books,", "reads them, answers", "", "stage 2"]),
             (PURPLE, "llm/", "the brain", ["LLM + embedder that", "everyone borrows", "", "both stages"])]
    for i, (col, folder, role, lines) in enumerate(cards):
        x = 35 + i * 210
        b += note(x, 125, 190, 230, col, rot=(-1, 0.8, -0.6, 1, -0.8)[i])
        b += (i_db(x + 95, 170, 0.9) if folder == "vector DB" else i_book(x + 95, 170, 0.9) if "context" in folder else i_brain(x + 95, 170, 0.9) if folder == "llm/" else i_eye(x + 95, 170, 0.9))
        b += t(x + 95, 222, folder, size=13, weight=800, anchor="middle", font=MONO)
        b += t(x + 95, 248, role, size=16, weight=800, anchor="middle", color=ACCENT)
        b += t(x + 95, 278, lines[:2], size=12.5, anchor="middle")
        b += t(x + 95, 335, lines[3], size=11.5, anchor="middle", color=SOFT, italic=True)
    b += t(W / 2, 395, "Not in the flow: observability/ (logs) and config.py + config.yaml (settings) are used by all of them.", size=13, anchor="middle", color=SOFT)
    svg(W, H, b, "capstone-library", CAP, "The my_claude folders as a library: indexers are the librarian who shelves chunks, the vector DB is the shelf, retrievers fetch the 5 best chunks, the agent is the reader who answers, and llm is the brain everyone borrows.")


def capstone_breakpoints():
    W, H = 1100, 800
    b = title(W, "Where to put breakpoints in my_claude", "10 red dots, in the order the code runs. Stop at each one and look at the variables.")

    def bp_card(x, y, n, where, code, look, col):
        out = f'<rect x="{x}" y="{y}" width="490" height="78" rx="9" fill="#FFFFFF" stroke="#00000022"/>'
        out += f'<circle cx="{x + 24}" cy="{y + 26}" r="11" fill="{BAD}" stroke="#7F1D1D" stroke-width="1.5"/>'
        out += t(x + 24, y + 31, str(n), size=11.5, weight=800, anchor="middle", color="#FFFFFF")
        out += t(x + 44, y + 24, where, size=13, weight=800, font=MONO, color=ACCENT)
        out += t(x + 44, y + 45, code, size=11.5, font=MONO)
        out += t(x + 44, y + 66, "look at: " + look, size=12, color=SOFT)
        return out

    s1 = [("main.py:59", "llm, embedder, index = initialize()", "start here; F11 steps into initialize()"),
          ("main.py:33", "return index_codebase(repo_path)", "repo_path; index_codebase.__module__ (which store)"),
          ("indexers/hybrid_qdrant.py:50", "if collection_name in existing:", "collection_name; already indexed? it returns here"),
          ("indexers/hybrid_qdrant.py:71", "chunks = parse_file(filepath)", "F10, then chunks[0].name and .start_line"),
          ("indexers/hybrid_qdrant.py:93", "vector_store = QdrantVectorStore.from_documents(", "len(docs) (28 on sample_project), docs[0]")]
    s2 = [("main.py:77", "response = handle_query(question)", "question: exactly what you typed"),
          ("agent/orchestrator.py:12", "response = agent.invoke({...})", "F10 here runs the whole agent loop"),
          ("agent/tools.py:19", "chunks = retrieve(query, k=5)", "query = the LLM's OWN words; Call Stack panel"),
          ("retrievers/hybrid_qdrant.py:42", "results = vector_store.similarity_search_with_score(", "the same collection_name as dot 3"),
          ("agent/orchestrator.py:13", 'return response["messages"][-1].content', "response['messages']: Human, AI, Tool, AI")]
    for col_i, (x, col, head, sub, rows) in enumerate([(30, GREEN, "STAGE 1 · start-up", "runs once, when you press F5", s1),
                                                        (560, BLUE, "STAGE 2 · /ask", "runs when you type /ask in the terminal", s2)]):
        b += note(x, 120, 510, 560, col, rot=0, tape=False)
        b += t(x + 255, 152, head, size=17, weight=800, anchor="middle")
        b += t(x + 255, 174, sub, size=12.5, anchor="middle", color=SOFT)
        for i, (where, code, look) in enumerate(rows):
            b += bp_card(x + 10, 190 + i * 96, col_i * 5 + i + 1, where, code, look, col)
            if i < 4:
                b += arrow(x + 255, 190 + i * 96 + 80, x + 255, 190 + (i + 1) * 96 - 2, width=1.8)
    b += t(285, 702, "Dots 4–5 are hit only on the FIRST run (no index yet).", size=12.5, weight=700, anchor="middle", color=SOFT)
    b += note(30, 722, 1040, 62, "#FFFFFF", rot=0, tape=False)
    b += t(50, 748, "F5 continue to the next dot    F10 step over a line    F11 step into a function    Shift+F11 step out", size=13.5, weight=800, font=MONO)
    b += t(50, 770, "Line numbers move when the code changes: search for the code shown on each card.", size=12.5, color=SOFT)
    svg(W, H, b, "capstone-breakpoints", CAP, "Where to put breakpoints in my_claude: stage 1 at main.py lines 59 and 33 and hybrid_qdrant indexer lines 50, 71 and 93; stage 2 at main.py line 77, orchestrator lines 12 and 13, tools.py line 19 and the hybrid_qdrant retriever line 42, with what to look at in each.")


# ---------------------------------------------------------------------------
# 02-agentic-ai: MCP
# ---------------------------------------------------------------------------
AG = "02-agentic-ai"


def _pillbox(x, y, w, h, label, col, size=14, mono=False, sub=None):
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{col}" stroke="{INK}" stroke-width="1.6"/>'
    if sub:
        out += t(x + w / 2, y + h / 2 - 3, label, size=size, weight=800, anchor="middle", font=MONO if mono else FONT)
        out += t(x + w / 2, y + h / 2 + 15, sub, size=11.5, anchor="middle", color=SOFT)
    else:
        out += t(x + w / 2, y + h / 2 + size * 0.36, label, size=size, weight=800, anchor="middle", font=MONO if mono else FONT)
    return out


def mcp_why():
    W, H = 1100, 580
    b = title(W, "Why MCP? One standard plug for tools", "Without a standard, every app wires every tool its own way. With MCP, each side is written once.")
    apps = ["my_claude", "Claude Desktop", "VS Code"]
    tools = ["GitHub", "Gmail", "Calendar", "Broker (stocks)"]
    for side, x0 in ((0, 30), (1, 565)):
        b += note(x0, 120, 505, 380, "#FFFFFF" if side == 0 else GREEN, rot=0, tape=False)
        b += t(x0 + 252, 150, "WITHOUT a standard" if side == 0 else "WITH MCP", size=17, weight=800, anchor="middle", color=BAD if side == 0 else GOOD)
        for i, a in enumerate(apps):
            b += _pillbox(x0 + 20, 185 + i * 95, 140, 50, a, YELLOW, size=13.5)
        for j, tl in enumerate(tools):
            b += _pillbox(x0 + 345, 175 + j * 75, 140, 46, tl, BLUE, size=13.5)
        if side == 0:
            for i in range(3):
                for j in range(4):
                    b += f'<path d="M{x0 + 160},{210 + i * 95} C{x0 + 250},{210 + i * 95} {x0 + 255},{198 + j * 75} {x0 + 343},{198 + j * 75}" fill="none" stroke="{BAD}" stroke-width="1.6" opacity="0.7"/>'
            b += t(x0 + 252, 480, "3 apps × 4 tools = 12 custom integrations", size=14, weight=800, anchor="middle", color=BAD)
        else:
            b += f'<rect x="{x0 + 215}" y="185" width="76" height="265" rx="12" fill="{PURPLE}" stroke="{INK}" stroke-width="1.8"/>'
            b += t(x0 + 253, 312, "MCP", size=18, weight=800, anchor="middle")
            b += t(x0 + 253, 332, "protocol", size=11.5, anchor="middle", color=SOFT)
            for i in range(3):
                b += f'<line x1="{x0 + 160}" y1="{210 + i * 95}" x2="{x0 + 215}" y2="{210 + i * 95}" stroke="{GOOD}" stroke-width="2.4"/>'
            for j in range(4):
                b += f'<line x1="{x0 + 291}" y1="{198 + j * 75}" x2="{x0 + 345}" y2="{198 + j * 75}" stroke="{GOOD}" stroke-width="2.4"/>'
            b += t(x0 + 252, 480, "3 MCP clients + 4 MCP servers = 7, each written once", size=14, weight=800, anchor="middle", color=GOOD)
    b += note(30, 515, 1040, 48, "#FFFFFF", rot=0, tape=False)
    b += t(550, 545, "Like USB-C: one plug shape, so any device works with any charger.", size=15, weight=800, anchor="middle")
    svg(W, H, b, "mcp-why", AG, "Why MCP: without a standard, 3 apps and 4 tools need 12 custom integrations; with MCP, each app has an MCP client and each tool an MCP server, 7 pieces each written once, like USB-C.")


def mcp_architecture():
    W, H = 1100, 680
    b = title(W, "MCP: host, clients and servers", "The host app holds one MCP client per server. Each client talks to exactly one server.")
    # zones
    b += f'<rect x="560" y="118" width="510" height="190" rx="14" fill="{GREEN}" opacity="0.35"/>'
    b += t(575, 140, "ON YOUR LAPTOP · transport: stdio", size=13, weight=800, color=GOOD)
    b += f'<rect x="560" y="320" width="510" height="270" rx="14" fill="{BLUE}" opacity="0.45"/>'
    b += t(575, 342, "ON THE INTERNET · transport: streamable HTTP", size=13, weight=800, color="#1D4ED8")
    # host
    b += note(30, 130, 330, 460, YELLOW, rot=0, tape=False)
    b += t(195, 165, "HOST = your app", size=17, weight=800, anchor="middle")
    b += t(195, 186, "my_claude, Claude Desktop, an IDE…", size=12, anchor="middle", color=SOFT)
    b += _pillbox(60, 205, 270, 60, "LLM", PURPLE, size=15, sub="sees all tools from all servers")
    servers = [("Files", "read_file, write_file", 185, "local"), ("Email", "send_email, read_inbox", 262, "local"),
               ("GitHub", "list_prs, create_issue", 385, "remote"), ("Web search", "search", 465, "remote"),
               ("Broker (e.g. Zerodha)", "get_holdings, place_order", 545, "remote")]
    for i, (name, tl, y, where) in enumerate(servers):
        cy = 300 + i * 58
        b += _pillbox(230, cy - 20, 100, 40, f"client {i + 1}", "#FFFFFF", size=13, mono=True)
        b += f'<rect x="760" y="{y - 26}" width="290" height="56" rx="10" fill="#FFFFFF" stroke="{INK}" stroke-width="1.6"/>'
        b += t(775, y - 4, name + " MCP server", size=13.5, weight=800)
        b += t(775, y + 17, "tools: " + tl, size=11.5, font=MONO, color=SOFT)
        b += arrow(332, cy, 757, y, width=2, color=INK)
        b += arrow(757, y + 8, 332, cy + 8, width=1.2, color=SOFT, dashed=True)
    b += t(195, 595 - 10, "1 client ↔ 1 server", size=13.5, weight=800, anchor="middle", color=ACCENT)
    b += t(95, 320, ["the host", "creates", "one client", "per server"], size=12, anchor="middle", color=SOFT)
    # protocol strip
    b += note(30, 605, 1040, 60, "#FFFFFF", rot=0, tape=False)
    b += t(50, 630, "Every server answers the same 2 requests:", size=14, weight=800)
    b += t(400, 630, "tools/list  → \"what tools do you have?\"", size=13.5, font=MONO)
    b += t(400, 652, "tools/call  → \"run this tool with these arguments\"", size=13.5, font=MONO)
    svg(W, H, b, "mcp-architecture", AG, "MCP architecture: the host app contains the LLM and one MCP client per server; local servers like files and email talk over stdio, remote servers like GitHub, web search and a broker talk over streamable HTTP; every server answers tools/list and tools/call.")


def mcp_in_tool_flow():
    W, H = 1100, 430
    b = title(W, "Where MCP fits in the 8-step tool call", "MCP doesn't change the loop. It changes WHERE the tool list comes from and WHERE the tool runs.")
    cols = [(40, "0  start-up", "client → server: tools/list", "the app learns the tools", GREEN),
            (300, "2  app → LLM", "question + those tools", "same as before", YELLOW),
            (560, "4  app runs tool", "client → server: tools/call", "the SERVER runs it", GREEN),
            (820, "5  tool result", "server → client → app", "then step 6 → LLM", YELLOW)]
    for i, (x, h, a, c, col) in enumerate(cols):
        b += note(x, 130, 240, 170, col, rot=(-0.8, 0.6, -0.6, 0.8)[i])
        b += t(x + 120, 170, h, size=17, weight=800, anchor="middle")
        b += t(x + 120, 215, a, size=13, anchor="middle", font=MONO)
        b += t(x + 120, 260, c, size=13, anchor="middle", color=SOFT, italic=True)
        if i < 3:
            b += arrow(x + 243, 215, x + 258, 215, width=2)
    b += note(40, 330, 1020, 70, "#FFFFFF", rot=0, tape=False)
    b += t(550, 360, "Without MCP: tools are functions inside your app (like search_codebase in my_claude).", size=14.5, anchor="middle")
    b += t(550, 385, "With MCP: tools live in separate servers, and any MCP app can use them.", size=14.5, weight=800, anchor="middle")
    svg(W, H, b, "mcp-in-tool-flow", AG, "Where MCP fits in the tool-call loop: at start-up the client asks the server tools/list; step 2 sends those tools to the LLM; at step 4 the client asks the server tools/call and the server runs the tool; step 5 returns the result.")


# ---------------------------------------------------------------------------
# 05-llmops: tracing
# ---------------------------------------------------------------------------
OPS = "05-llmops"


def trace_tree():
    W, H = 1100, 560
    b = title(W, "A trace: every step of one /ask, recorded", "Each line is one step (a 'span'): what went in, what came out, how long, how many tokens.")
    rows = [(0, "agent run", '/ask "How does the app stop a user…"', "4.2 s", YELLOW),
            (1, "LLM call 1", "gpt-4o → decides: call search_codebase", "1.1 s · 620 tokens", PURPLE),
            (1, "tool: search_codebase", 'query = "task limit check"', "0.6 s", GREEN),
            (2, "retrieve(q, k=5)", "embed query + Qdrant hybrid search", "0.5 s", BLUE),
            (1, "LLM call 2", "reads 5 chunks → writes the answer", "2.4 s · 3,100 tokens", PURPLE)]
    bottoms = {}
    for i, (lvl, name, what, cost, col) in enumerate(rows):
        y = 130 + i * 66
        x = 50 + lvl * 50
        bottoms[lvl] = y + 50
        if lvl:
            top = bottoms[lvl - 1] if lvl - 1 in bottoms else y - 16
            b += f'<path d="M{x - 30},{top} L{x - 30},{y + 25} L{x - 2},{y + 25}" fill="none" stroke="{SOFT}" stroke-width="1.6"/>'
        b += f'<rect x="{x}" y="{y}" width="{620 - lvl * 50}" height="50" rx="9" fill="{col}" stroke="{INK}" stroke-width="1.5"/>'
        b += t(x + 14, y + 21, name, size=14, weight=800, font=MONO)
        b += t(x + 14, y + 40, what, size=12, color=SOFT)
        b += t(x + 606 - lvl * 50, y + 21, cost, size=12, weight=700, anchor="end")
    b += t(50, 475, "times and tokens are an example, not a measurement", size=11.5, color=SOFT, italic=True)
    b += note(720, 130, 350, 330, "#FFFFFF", rot=0.6)
    b += t(895, 162, "What a trace answers", size=16, weight=800, anchor="middle")
    qs = ["Which tool did the LLM call?", "With which search words?", "Which 5 chunks came back?", "Which step was slow?", "Where did the tokens go?", "Where did it fail?"]
    for i, q in enumerate(qs):
        b += check(745, 197 + i * 40, 0.6) + t(762, 202 + i * 40, q, size=13.5)
    b += note(50, 495, 1020, 50, YELLOW, rot=0, tape=False)
    b += t(560, 526, "Like the debugger's breakpoints, but recorded for EVERY run, so you can look back later.", size=14.5, weight=800, anchor="middle")
    svg(W, H, b, "trace-tree", OPS, "A trace of one /ask: an agent run containing LLM call 1, the search_codebase tool with its retrieve step, and LLM call 2, each with input, output, time and tokens; a trace answers which tool was called, with which words, what came back, what was slow and where it failed.")


def langsmith_vs_langfuse():
    W, H = 1100, 560
    b = title(W, "LangSmith vs. Langfuse: where do your traces go?", "Both record traces. The big difference: whose computer stores them.")
    for i, (x, col, name, who, path, where, setup) in enumerate([
            (30, BLUE, "LangSmith", "by the LangChain team", ["your app", "internet", "LangSmith cloud"], "smith.langchain.com", "LANGSMITH_TRACING=true + API key"),
            (565, GREEN, "Langfuse", "open source", ["your app", "your laptop / server", "Langfuse in Docker"], "localhost:3000", "run it with Docker, then add its callback")]):
        b += note(x, 120, 505, 330, col, rot=(-0.5, 0.5)[i])
        b += t(x + 252, 158, name, size=22, weight=800, anchor="middle")
        b += t(x + 252, 182, who, size=13, anchor="middle", color=SOFT)
        for j, step in enumerate(path):
            bx = x + 20 + j * 165
            b += _pillbox(bx, 210, 145, 54, step, "#FFFFFF", size=12.5)
            if j < 2:
                b += arrow(bx + 147, 237, bx + 163, 237, width=2)
        b += t(x + 25, 305, "Dashboard:", size=13.5, weight=800) + t(x + 120, 305, where, size=13.5, font=MONO)
        b += t(x + 25, 335, "Setup:", size=13.5, weight=800) + t(x + 120, 335, setup, size=13, font=MONO if i == 0 else FONT)
        if i == 0:
            b += check(45, 380, 0.6) + t(62, 385, "nothing to install, works in minutes", size=13.5)
            b += warn(45, 418, 0.6) + t(62, 423, "your prompts and code are sent to a cloud", size=13.5)
        else:
            b += check(580, 380, 0.6) + t(597, 385, "data never leaves your machine: more security", size=13.5)
            b += warn(580, 418, 0.6) + t(597, 423, "you run and update it yourself", size=13.5)
    b += note(30, 475, 1040, 66, "#FFFFFF", rot=0, tape=False)
    b += t(550, 503, "Learning or a side project → LangSmith is quickest.  Bank, health or company code → self-hosted Langfuse.", size=14, weight=800, anchor="middle")
    b += t(550, 527, "(Langfuse also offers a cloud version, and LangSmith a self-hosted one for companies.)", size=12, anchor="middle", color=SOFT)
    svg(W, H, b, "langsmith-vs-langfuse", OPS, "LangSmith vs Langfuse: LangSmith sends traces over the internet to LangChain's cloud, nothing to install; Langfuse is open source and can run in Docker on your own machine so data never leaves it, which is more secure but you maintain it.")


# ---------------------------------------------------------------------------
# Project ideas
# ---------------------------------------------------------------------------
def project_ideas():
    W, H = 1100, 760
    b = title(W, "3 agent project ideas: what is RAG, what is a tool", "RAG = READ knowledge from documents.   Tools / MCP = get LIVE data or DO something.")
    projects = [
        (YELLOW, "1 · Trading & financial agent", "traders, investors",
         ["ask about a stock or market", "track trades"],
         ["company / annual reports", "market news"],
         ["live prices (market API)", "broker MCP: holdings, orders"]),
        (GREEN, "2 · Personal wealth advisor", "anyone saving money",
         ["upload bank statements, portfolio", "ask simple investment questions", "set a goal: retire, buy a house"],
         ["their bank statements", "RBI guidelines, tax rules, SEBI rules", "mutual fund documents"],
         ["calculator (SIP, returns)", "calendar, email reminders"]),
        (BLUE, "3 · Infra SaaS (DevOps, architects)", "DevOps engineers, architects",
         ["design an architecture (HLD)", "provision it (Terraform)", "operate: monitor, logs, improve"],
         ["logs (memory, CPU)", "runbooks, past incidents"],
         ["cloud provider, git, docker", "Terraform, Prometheus, Grafana"])]
    for i, (col, name, who, does, rag, tools) in enumerate(projects):
        x = 30 + i * 355
        b += note(x, 120, 330, 560, col, rot=(-0.6, 0.5, -0.4)[i])
        b += t(x + 165, 156, name, size=15.5, weight=800, anchor="middle")
        b += t(x + 165, 178, "for: " + who, size=12, anchor="middle", color=SOFT, italic=True)
        for k, (head, items, hc) in enumerate([("USER DOES", does, INK), ("RAG over (read)", rag, GOOD), ("TOOLS / MCP (live, act)", tools, "#1D4ED8")]):
            y = 205 + k * 158
            b += f'<rect x="{x + 15}" y="{y}" width="300" height="140" rx="10" fill="#FFFFFF" stroke="#00000022"/>'
            b += t(x + 30, y + 26, head, size=12.5, weight=800, color=hc)
            for m, it in enumerate(items):
                b += t(x + 30, y + 54 + m * 26, "• " + it, size=13)
    b += note(30, 695, 1040, 50, "#FFFFFF", rot=0, tape=False)
    b += t(550, 726, "Rules and reports change slowly → RAG.   Prices, balances, servers change every second → a tool.", size=14.5, weight=800, anchor="middle")
    svg(W, H, b, "project-ideas", "course", "Three agent project ideas. Trading agent: RAG over company reports and news, tools for live prices and a broker MCP server. Wealth advisor: RAG over bank statements, RBI, tax and SEBI rules and mutual fund documents, tools for calculations and reminders. Infra SaaS: RAG over logs and runbooks, tools for cloud, git, docker, Terraform, Prometheus and Grafana.")


# ---------------------------------------------------------------------------
# Capstone: short-term memory (checkpointer + thread_id)
# ---------------------------------------------------------------------------
def _msg(x, y, w, kind, text, col, faded=False):
    op = ' opacity="0.35"' if faded else ""
    return (f'<g{op}><rect x="{x}" y="{y}" width="{w}" height="34" rx="8" fill="{col}" stroke="{INK}" stroke-width="1.3"/>'
            + t(x + 10, y + 22, kind, size=11.5, weight=800, font=MONO)
            + t(x + 118, y + 22, text, size=13) + "</g>")


def capstone_memory_followup():
    W, H = 1100, 600
    b = title(W, "Why the follow-up question failed", "What the LLM actually SEES on the 2nd /ask: the LLM itself remembers nothing between calls.")
    cols = [(30, "#FFFFFF", "BEFORE: no checkpointer", BAD), (565, GREEN, "NOW: checkpointer + thread_id", GOOD)]
    for i, (x, col, head, hc) in enumerate(cols):
        b += note(x, 120, 505, 400, col, rot=(-0.4, 0.4)[i], tape=False)
        b += t(x + 252, 152, head, size=17, weight=800, anchor="middle", color=hc)
        b += t(x + 25, 188, "1st /ask (earlier)", size=12.5, weight=800, color=SOFT)
        b += _msg(x + 20, 198, 465, "Human", "What does AuthService do?", PINK, faded=not i)
        b += _msg(x + 20, 238, 465, "AI", "It logs users in and checks tokens…", PURPLE, faded=not i)
        b += t(x + 25, 300, "2nd /ask (now)", size=12.5, weight=800, color=SOFT)
        b += _msg(x + 20, 310, 465, "Human", "What are the functions inside it?", PINK)
        b += f'<rect x="{x + 15}" y="{(305 if not i else 192)}" width="475" height="{(46 if not i else 158)}" rx="10" fill="none" stroke="{ACCENT}" stroke-width="2.6" stroke-dasharray="7 5"/>'
        b += t(x + 252, 380, "the orange box = everything sent to the LLM", size=12, anchor="middle", color=ACCENT, weight=700)
        if not i:
            b += cross(x + 45, 425, 0.8) + t(x + 68, 431, "LLM: \"Inside WHAT? What is 'it'?\"", size=15, weight=800)
            b += t(x + 68, 458, ["The first question and answer are gone.", "Each /ask started with an empty message list."], size=13, color=SOFT)
        else:
            b += check(x + 45, 425, 0.8) + t(x + 68, 431, "LLM: \"it\" = AuthService → searches for it", size=15, weight=800)
            b += t(x + 68, 458, ["The checkpointer loaded the earlier messages", "of this thread_id from .memory/memory.db."], size=13, color=SOFT)
    b += note(30, 535, 1040, 50, YELLOW, rot=0, tape=False)
    b += t(550, 566, "Memory = the app re-sending the earlier messages. The checkpointer does that for you.", size=15, weight=800, anchor="middle")
    svg(W, H, b, "capstone-memory-followup", CAP, "Before: the second question 'What are the functions inside it?' is sent alone, so the LLM doesn't know what 'it' is. Now: the checkpointer loads the earlier question and answer of the same thread_id, so the LLM sees all three messages and knows 'it' means AuthService.")


def capstone_memory_cycle():
    W, H = 1100, 640
    b = title(W, "What happens inside one /ask with memory", "You send only the NEW question. The checkpointer adds the old ones, and saves the new ones.")
    # left: code path
    b += note(30, 120, 330, 420, YELLOW, rot=0, tape=False)
    b += t(195, 152, "Your code", size=17, weight=800, anchor="middle")
    rows = [("main.py", "handle_query(question, session_id)"),
            ("orchestrator.py", "build_agent()"),
            ("factory.py", "create_agent(…, checkpointer=…)"),
            ("orchestrator.py", "agent.invoke(new msg, config)")]
    for i, (f, c) in enumerate(rows):
        y = 175 + i * 88
        b += f'<rect x="50" y="{y}" width="290" height="62" rx="9" fill="#FFFFFF" stroke="{INK}" stroke-width="1.4"/>'
        b += t(64, y + 24, f, size=12, weight=800, color=SOFT)
        b += t(64, y + 46, c, size=12.5, font=MONO, weight=700)
        if i < 3:
            b += arrow(195, y + 63, 195, y + 86, width=1.8)
    b += t(195, 530, 'config = {"configurable": {"thread_id": session_id}}', size=10.5, font=MONO, anchor="middle", color=ACCENT, weight=700)
    # middle: agent with checkpointer, numbered steps
    b += note(400, 120, 400, 420, BLUE, rot=0, tape=False)
    b += t(600, 152, "Inside agent.invoke", size=17, weight=800, anchor="middle")
    steps = [("1", "LOAD", "read this thread_id's messages"),
             ("2", "ADD", "put the new question at the end"),
             ("3", "RUN", "LLM ↔ search_codebase (the 8 steps)"),
             ("4", "SAVE", "write every new message back"),
             ("5", "RETURN", "messages[-1] = the answer")]
    for i, (n, v, d) in enumerate(steps):
        y = 175 + i * 70
        b += badge(432, y + 22, n, r=15, fill=ORANGE if n in ("1", "4") else "#FFFFFF")
        b += t(458, y + 19, v, size=14, weight=800)
        b += t(458, y + 39, d, size=12.5, color=SOFT)
    b += arrow(345, 470, 405, 470, width=2)
    # right: db
    b += note(840, 160, 230, 300, "#FFFFFF", rot=0.6)
    b += i_db(955, 220, 1.3, fill=GREEN)
    b += t(955, 275, ".memory/memory.db", size=13, weight=800, anchor="middle", font=MONO)
    b += t(955, 296, "SQLite file on disk", size=12, anchor="middle", color=SOFT)
    b += t(955, 330, ["tables:", "checkpoints, writes"], size=12, anchor="middle", font=MONO)
    b += t(955, 385, ["survives /exit", "and restarts"], size=13, anchor="middle", weight=800, color=GOOD)
    b += arrow(840, 230, 600 + 190, 197, width=2.2, color=GOOD, dashed=True)
    b += t(818, 186, "1 load", size=12.5, weight=800, anchor="middle", color=GOOD)
    b += arrow(790, 397, 840, 380, width=2.2, color=GOOD)
    b += t(815, 418, "4 save", size=12.5, weight=800, anchor="middle", color=GOOD)
    b += note(30, 560, 1040, 62, "#FFFFFF", rot=0, tape=False)
    b += t(550, 586, "build_agent() makes a NEW agent on every /ask, yet memory still works:", size=14.5, weight=800, anchor="middle")
    b += t(550, 608, "the history lives in the SQLite file, not in the agent object.", size=14, anchor="middle")
    svg(W, H, b, "capstone-memory-cycle", CAP, "One /ask with memory: main.py calls handle_query with the session id, the agent is created with a checkpointer and invoked with the new message and thread_id; inside, the checkpointer loads the thread's earlier messages from .memory/memory.db, adds the new question, runs the LLM and tool, saves every new message back, and returns the last message.")


def capstone_sessions():
    W, H = 1100, 560
    b = title(W, "Sessions: one thread_id = one conversation", "memory.db is a cabinet. Each thread_id is a drawer. current_session says which drawer is open.")
    # cabinet
    b += note(40, 120, 470, 380, "#FFFFFF", rot=-0.4)
    b += t(275, 152, ".memory/memory.db", size=16, weight=800, anchor="middle", font=MONO)
    drawers = [("3f9c…e1", "AuthService questions", "4 msgs", True), ("a71d…02", "billing bug, yesterday", "9 msgs", False), ("c05b…7a", "new, empty", "0 msgs", False)]
    for i, (tid, what, n, open_) in enumerate(drawers):
        y = 175 + i * 100
        col = GREEN if open_ else "#F4EFE6"
        b += f'<rect x="65" y="{y}" width="420" height="80" rx="10" fill="{col}" stroke="{INK}" stroke-width="{2.6 if open_ else 1.4}"/>'
        b += f'<rect x="245" y="{y + 8}" width="60" height="8" rx="4" fill="{INK}" opacity="0.5"/>'
        b += t(85, y + 40, "thread_id = " + tid, size=13.5, weight=800, font=MONO)
        b += t(85, y + 64, what, size=13, color=SOFT)
        b += t(470, y + 64, n, size=12.5, anchor="end", weight=700)
    # pointer file
    b += note(580, 140, 220, 120, YELLOW, rot=0.8)
    b += t(690, 175, ".memory/current_session", size=12.5, weight=800, anchor="middle", font=MONO)
    b += t(690, 205, "3f9c…e1", size=18, weight=800, anchor="middle", font=MONO)
    b += t(690, 235, "a text file: just the id", size=12, anchor="middle", color=SOFT)
    b += arrow(578, 205, 490, 215, width=2.4, color=ACCENT)
    b += t(535, 195, "open", size=12.5, weight=800, anchor="middle", color=ACCENT)
    # commands
    cmds = [("start-up", "get_current_session()", "reuse the id in the file, or make a new one"),
            ("/new_session", "new_session()", "new uuid4 → new empty drawer"),
            ("/switch <id>", "switch_session(id)", "point the file at another drawer"),
            ("/session", "", "print the current id")]
    for i, (c, f, d) in enumerate(cmds):
        y = 290 + i * 52
        b += f'<rect x="580" y="{y}" width="490" height="44" rx="9" fill="#FFFFFF" stroke="{INK}" stroke-width="1.3"/>'
        b += t(594, y + 27, c, size=13.5, weight=800, font=MONO)
        b += t(720, y + 19, f, size=11.5, font=MONO, color=SOFT)
        b += t(720, y + 36, d, size=12.5)
    b += note(40, 510, 1030, 40, "#FFFFFF", rot=0, tape=False)
    b += t(555, 536, "Same thread_id → same memory (even after a restart).  New thread_id → a fresh, empty chat.", size=14, weight=800, anchor="middle")
    svg(W, H, b, "capstone-sessions", CAP, "Sessions: memory.db holds one conversation per thread_id, like drawers in a cabinet; the .memory/current_session file holds the id that is in use; start-up reuses it, /new_session makes a new uuid, /switch points to another id, /session prints it.")


def capstone_dont_forget():
    W, H = 1100, 760
    b = title(W, "Lines that are easy to forget", "Each one is short, and the app still RUNS without most of them. It just quietly behaves wrong.")
    items = [
        ("factory.py", "create_agent(…, checkpointer=checkpointer)", "Every /ask starts empty: follow-ups fail", YELLOW),
        ("orchestrator.py", 'agent.invoke(msgs, {"configurable": {"thread_id": id}})', "ValueError: Checkpointer requires … thread_id", YELLOW),
        ("orchestrator.py", 'invoke({"messages": [ only the NEW question ]})', "Sending the old ones too → each is stored twice", YELLOW),
        ("short_term.py", "SqliteSaver(conn), not InMemorySaver()", "We rebuild the agent per /ask: RAM memory is lost", GREEN),
        ("short_term.py", "sqlite3.connect(…, check_same_thread=False)", "Error when another thread uses the connection", GREEN),
        ("tools.py", '@tool + the """docstring"""', "The LLM reads it to decide WHEN to call the tool", BLUE),
        ("factory.py", "system_prompt=SYSTEM_PROMPT", '"always search first, cite files and lines" is lost', BLUE),
        ("main.py", "load_dotenv(…) before anything else", "No API keys: OpenAI / Qdrant calls fail", PINK),
        (".gitignore", ".memory/  .chromadb/  .env", "Your chats, index or keys end up on GitHub", PINK),
    ]
    b += t(60, 138, "FILE", size=12, weight=800, color=SOFT) + t(205, 138, "THE LINE", size=12, weight=800, color=SOFT) + t(700, 138, "IF YOU FORGET IT…", size=12, weight=800, color=BAD)
    for i, (f, line, bad, col) in enumerate(items):
        y = 150 + i * 62
        b += f'<rect x="40" y="{y}" width="1020" height="52" rx="10" fill="{col}" stroke="{INK}" stroke-width="1.3"/>'
        b += t(60, y + 32, f, size=12.5, weight=800, color=SOFT)
        b += f'<rect x="195" y="{y + 9}" width="480" height="34" rx="7" fill="#FFFFFF" stroke="#00000022"/>'
        b += t(207, y + 31, line, size=12, font=MONO, weight=700)
        b += warn(705, y + 26, 0.62) + t(722, y + 31, bad, size=13)
    b += t(550, 735, "yellow = memory wiring · green = the memory store · blue = what the LLM is told · pink = setup and safety", size=12.5, anchor="middle", color=SOFT)
    svg(W, H, b, "capstone-dont-forget", CAP, "Lines that are easy to forget in my_claude: checkpointer in create_agent, thread_id in the invoke config, sending only the new question, SqliteSaver instead of InMemorySaver, check_same_thread=False, the tool docstring, the system prompt, load_dotenv first, and .memory, .chromadb and .env in .gitignore; each with what goes wrong if it is missing.")


def capstone_stm_growth():
    W, H = 1100, 620
    b = title(W, "Why summarize? The history grows with every /ask", "Tokens the LLM receives at the start of each question (measured: 8 questions, each with one search).")
    series = [("no summary", [7, 2547, 5087, 7627, 10167, 12707, 15247, 17787], BAD),
              ("keep 20 (first config)", [7, 2547, 5087, 7627, 10167, 12817, 12817, 12817], "#F59E0B"),
              ("keep 6 (now)", [7, 2547, 2958, 2958, 2958, 2958, 2958, 2958], GOOD)]
    x0, y0, cw, ch = 110, 520, 700, 360  # chart origin (bottom-left), size
    top = 20000
    for v in range(0, top + 1, 5000):
        y = y0 - v / top * ch
        b += f'<line x1="{x0}" y1="{y}" x2="{x0 + cw}" y2="{y}" stroke="#E7DFD0" stroke-width="1"/>'
        b += t(x0 - 10, y + 4, f"{v:,}", size=12, anchor="end", color=SOFT)
    b += t(40, 145, "tokens", size=12.5, weight=800, color=SOFT)
    ty = y0 - 4000 / top * ch
    b += f'<line x1="{x0}" y1="{ty}" x2="{x0 + cw}" y2="{ty}" stroke="{ACCENT}" stroke-width="2" stroke-dasharray="7 5"/>'
    b += t(x0 + 8, ty - 7, "summarize_at_tokens: 4,000", size=12, weight=800, color=ACCENT)
    gw = cw / 8
    for q in range(8):
        gx = x0 + q * gw + 12
        for k, (_, vals, col) in enumerate(series):
            h = vals[q] / top * ch
            b += f'<rect x="{gx + k * 22}" y="{y0 - h:.1f}" width="20" height="{h:.1f}" fill="{col}" stroke="{INK}" stroke-width="0.8"/>'
        b += t(gx + 33, y0 + 22, f"Q{q + 1}", size=13, weight=800, anchor="middle")
    b += t(x0 + cw / 2, y0 + 48, "question number in one session", size=12.5, anchor="middle", color=SOFT)
    # legend + notes
    lx = 840
    for k, (name, vals, col) in enumerate(series):
        y = 170 + k * 34
        b += f'<rect x="{lx}" y="{y - 13}" width="18" height="18" fill="{col}" stroke="{INK}" stroke-width="0.8"/>'
        b += t(lx + 26, y + 1, name, size=12.5, weight=700)
    b += note(835, 290, 245, 240, "#FFFFFF", rot=0.5)
    b += t(850, 320, "Each question adds ~2,540", size=13.5, weight=800)
    b += t(850, 340, "tokens: 4 messages, mostly", size=13.5, weight=800)
    b += t(850, 360, "the 5 code chunks.", size=13.5, weight=800)
    b += t(850, 395, ["No summary: Q8 sends 7×", "as much as Q2, and it never", "stops growing (gpt-4o's limit", "is 128k tokens: ~50 questions)."], size=12.5, color=SOFT)
    b += t(850, 480, ["keep 20: flat only from Q6,", "at ~12,800, 3× the 4,000 set."], size=12.5, color=SOFT)
    svg(W, H, b, "capstone-stm-growth", CAP, "Tokens sent at the start of each question over 8 questions: without summary it grows by about 2,540 per question to 17,787; with keep_last_messages 20 it grows until question 6 and stays at about 12,800; with keep_last_messages 6 it stays at about 2,960 from question 3. The trigger is 4,000 tokens.")


def capstone_stm_summarize():
    W, H = 1100, 690
    b = title(W, "What SummarizationMiddleware does, before each LLM call", "Old messages are squeezed into one summary. The newest ones are kept word for word.")
    # before
    b += t(40, 140, "BEFORE (12 messages, ~7,600 tokens)", size=14, weight=800, color=SOFT)
    OLD = 5  # keep=6 would cut at message 7 (a Tool result), so the cut moves up to its AI call
    msgs = [("Human", "What does AuthService do?", PINK), ("AI", "call search_codebase", PURPLE), ("Tool", "5 chunks · 2,200 tokens", GREEN), ("AI", "It logs users in…", PURPLE),
            ("Human", "Functions inside it?", PINK), ("AI", "call search_codebase", PURPLE), ("Tool", "5 chunks · 2,200 tokens", GREEN), ("AI", "login, logout, …", PURPLE),
            ("Human", "How is a task limit set?", PINK), ("AI", "call search_codebase", PURPLE), ("Tool", "5 chunks · 2,200 tokens", GREEN), ("AI", "PlanTier.max_tasks…", PURPLE)]
    for i, (k, txt, col) in enumerate(msgs):
        y = 152 + i * 34 + (26 if i >= OLD else 0)
        old = i < OLD
        b += f'<rect x="40" y="{y}" width="330" height="28" rx="7" fill="{col}" stroke="{INK}" stroke-width="1.1" opacity="{1 if not old else 0.55}"/>'
        b += t(50, y + 19, k, size=11, weight=800, font=MONO)
        b += t(105, y + 19, txt, size=12.5)
    b += f'<rect x="32" y="146" width="346" height="176" rx="10" fill="none" stroke="{ACCENT}" stroke-width="2.4" stroke-dasharray="7 5"/>'
    b += t(205, 339, "↑ older 5: will be summarized", size=12, weight=800, anchor="middle", color=ACCENT)
    b += t(205, 594, ["↑ newest 7 kept (6 asked + 1, so the", "tool call stays with its result)"], size=12, weight=800, anchor="middle", color=GOOD)
    # steps
    b += note(420, 130, 300, 440, YELLOW, rot=0, tape=False)
    b += t(570, 162, "Steps (every LLM call)", size=16, weight=800, anchor="middle")
    steps = [("1", "Count the tokens", "~7,600"), ("2", "Over the trigger?", "> 4,000 → yes"), ("3", "Cut: old | newest N", "never split a tool call"),
             ("4", "Small LLM call", "writes the summary"), ("5", "Replace old with it", "saved in memory.db")]
    for i, (n, a, c) in enumerate(steps):
        y = 192 + i * 74
        b += badge(450, y + 18, n, r=15, fill=ORANGE if n == "4" else "#FFFFFF")
        b += t(476, y + 15, a, size=14, weight=800)
        b += t(476, y + 36, c, size=12.5, color=SOFT)
    b += arrow(380, 330, 416, 330, width=2.2)
    b += arrow(724, 330, 760, 330, width=2.2)
    # after
    b += t(765, 140, "AFTER (8 messages, ~5,500 tokens)", size=14, weight=800, color=SOFT)
    b += f'<rect x="765" y="152" width="310" height="96" rx="9" fill="{BLUE}" stroke="{INK}" stroke-width="1.6"/>'
    b += t(777, 172, "Human (summary)", size=11, weight=800, font=MONO)
    b += t(777, 194, ["\"User asked what AuthService does", "(login, tokens) and its functions:", "login, logout, get_current_user.\""], size=12, italic=True)
    for i, (k, txt, col) in enumerate(msgs[OLD:]):
        y = 262 + i * 34
        b += f'<rect x="765" y="{y}" width="310" height="28" rx="7" fill="{col}" stroke="{INK}" stroke-width="1.1"/>'
        b += t(775, y + 19, k, size=11, weight=800, font=MONO)
        b += t(830, y + 19, txt, size=12.5)
    b += t(920, 520, ["the summary: a few hundred tokens", "instead of a 2,200-token chunk"], size=12, anchor="middle", color=SOFT)
    b += note(40, 632, 1030, 38, "#FFFFFF", rot=0, tape=False)
    b += t(555, 657, "\"it\" = AuthService is still known (from the summary), but the oldest 2,200-token chunk is gone.", size=14, weight=800, anchor="middle")
    svg(W, H, b, "capstone-stm-summarize", CAP, "Summarization: before each LLM call the middleware counts tokens; if over 4,000 it cuts the history into old and newest messages without splitting a tool call from its result, asks an LLM to summarize the old part, and replaces it with one summary message, which is saved in memory.db. 12 messages become 8: 5 old ones are summarized and 7 kept, because keeping 6 would split a tool call from its result.")


def capstone_trim_vs_summary():
    W, H = 1100, 470
    b = title(W, "Why summarize, not just delete old messages?", "Q1 was about AuthService. Six questions later you ask: \"Go back to the first service. Does it log failed logins?\"")
    cols = [(30, "#FFFFFF", "Keep everything", BAD, "Knows the answer", ["but sends ~18,000 tokens", "every call, growing forever"], "warn"),
            (385, "#FFFFFF", "Delete old (keep last N)", BAD, "\"Which first service?\"", ["Q1 was deleted: the agent", "forgot it ever happened"], "cross"),
            (740, GREEN, "Summarize old + keep last N", GOOD, "\"AuthService: let me check\"", ["the summary still says", "Q1 was about AuthService"], "check")]
    for x, col, head, hc, res, why, ic in cols:
        b += note(x, 125, 330, 260, col, rot=0, tape=False)
        b += t(x + 165, 160, head, size=16, weight=800, anchor="middle")
        mark = {"warn": warn, "cross": cross, "check": check}[ic]
        b += mark(x + 40, 215, 0.9) + t(x + 65, 221, res, size=14.5, weight=800)
        b += t(x + 30, 270, why, size=13.5, color=SOFT)
        b += t(x + 30, 345, {"warn": "cost, speed, 128k limit", "cross": "cheap, but forgetful", "check": "small AND remembers the gist"}[ic], size=13, weight=800, color=hc if ic != "warn" else "#B45309")
    b += note(30, 400, 1040, 50, YELLOW, rot=0, tape=False)
    b += t(550, 431, "A summary is like meeting notes: you don't keep the recording, but you keep what was decided.", size=14.5, weight=800, anchor="middle")
    svg(W, H, b, "capstone-trim-vs-summary", CAP, "Three ways to handle a long chat: keep everything (knows the answer but is large and growing), delete old messages (cheap but forgets Q1 was about AuthService), summarize old messages and keep the last few (small and still remembers the gist).")


# ---------------------------------------------------------------------------
# Capstone: tools (why, which, how risky)
# ---------------------------------------------------------------------------
def capstone_tools_why():
    W, H = 1100, 640
    b = title(W, "Why tools? An LLM can only write text", "It can't look at your files, run anything or change anything. Tools are its eyes and hands.")
    b += t(260, 140, "WITHOUT tools", size=17, weight=800, anchor="middle", color=BAD)
    b += t(810, 140, "WITH tools", size=17, weight=800, anchor="middle", color=GOOD)
    rows = [("How many lines is task_service.py?",
             ["\"About 150 lines, probably.\"", "a guess: it never saw the file"],
             "run_in_directory(\"wc -l task_service.py\")", "\"138 lines.\" (checked)"),
            ("Is there a tests folder?",
             ["\"Yes, tests/ has unit tests.\"", "made up: it sounds likely"],
             "file_exists(\"…/tests\")", "\"No: False.\" (checked)"),
            ("Add a docstring to create_task",
             ["\"Here is the code, paste it in.\"", "YOU do the work; it may not match"],
             "read_file → write_file", "The file is changed. (done)")]
    for i, (q, without, call, res) in enumerate(rows):
        y = 160 + i * 140
        b += f'<rect x="30" y="{y}" width="1040" height="30" rx="15" fill="{PINK}" stroke="{INK}" stroke-width="1.3"/>'
        b += t(550, y + 21, "You: " + q, size=14.5, weight=800, anchor="middle")
        b += note(30, y + 40, 470, 86, "#FFFFFF", rot=0, tape=False)
        b += cross(58, y + 70, 0.8) + t(82, y + 76, without[0], size=14, weight=800)
        b += t(82, y + 102, without[1], size=12.5, color=SOFT, italic=True)
        b += note(580, y + 40, 490, 86, GREEN, rot=0, tape=False)
        b += t(600, y + 68, call, size=12.5, font=MONO, weight=700, color="#1D4ED8")
        b += check(608, y + 98, 0.8) + t(632, y + 104, res, size=14, weight=800)
        b += arrow(505, y + 83, 575, y + 83, width=2)
    b += note(30, 585, 1040, 44, YELLOW, rot=0, tape=False)
    b += t(550, 613, "Without tools the LLM can only TALK about your code. With tools it can CHECK and DO.", size=15, weight=800, anchor="middle")
    svg(W, H, b, "capstone-tools-why", CAP, "Without tools the LLM guesses how many lines task_service.py has, invents a tests folder and hands you code to paste. With tools it runs wc -l (138 lines), checks the folder exists (False) and reads then writes the file itself.")


def capstone_toolbox():
    W, H = 1100, 600
    b = title(W, "my_claude's 9 tools, in 3 groups", "Colour = how much damage a wrong call can do. Green: only reads. Orange: changes files. Red: can do anything.")
    groups = [("🔎 Find", "agent/tools.py", "by meaning, in the index", [("search_codebase(query)", GREEN, "5 chunks most like the question")]),
              ("📁 Files", "tools/filesystem_tools.py", "exact, current files", [("list_directory(directory)", GREEN, "what's in a folder"), ("file_exists(file_path)", GREEN, "True / False"),
               ("read_file(file_path)", GREEN, "the whole file, now"), ("write_file(file_path, content)", ORANGE, "REPLACES the whole file"),
               ("append_file(file_path, content)", ORANGE, "adds at the end"), ("delete_file(file_path)", "#FCA5A5", "gone, no undo")]),
              ("💻 Terminal", "tools/terminal_tools.py", "any shell command, 30 s max", [("run_command(command)", "#FCA5A5", "pytest, git status, wc -l…"), ("run_in_directory(command, directory)", "#FCA5A5", "same, in a folder")])]
    xs = [30, 300, 720]
    ws = [250, 400, 350]
    for (head, f, sub, tools), x, w in zip(groups, xs, ws):
        b += note(x, 120, w, 400, "#FFFFFF", rot=0.3 if x == 300 else -0.3)
        b += t(x + w / 2, 152, head, size=18, weight=800, anchor="middle")
        b += t(x + w / 2, 174, f, size=11.5, anchor="middle", color=SOFT, font=MONO)
        b += t(x + w / 2, 194, sub, size=12.5, anchor="middle", color=SOFT, italic=True)
        for j, (name, col, what) in enumerate(tools):
            y = 212 + j * 50
            b += f'<rect x="{x + 15}" y="{y}" width="{w - 30}" height="44" rx="8" fill="{col}" stroke="{INK}" stroke-width="1.2"/>'
            b += t(x + 27, y + 19, name, size=12, font=MONO, weight=800)
            b += t(x + 27, y + 36, what, size=11.5, color=SOFT)
    b += note(30, 535, 1040, 50, YELLOW, rot=0, tape=False)
    b += t(550, 566, "search_codebase finds WHERE (by meaning). read_file shows WHAT is there now. The terminal CHECKS (runs it).", size=14, weight=800, anchor="middle")
    svg(W, H, b, "capstone-toolbox", CAP, "my_claude's 9 tools in 3 groups: find (search_codebase), files (list_directory, file_exists, read_file, write_file, append_file, delete_file) and terminal (run_command, run_in_directory), coloured by risk: read-only green, changes files orange, delete and shell commands red.")


def capstone_tools_trace():
    W, H = 1100, 620
    b = title(W, "One request, several tool calls", "\"Add a docstring to TaskService.create_task.\" The agent loops: think → call a tool → read the result → …")
    steps = [("1", "search_codebase", '"TaskService create_task"', "→ task_service.py, lines 36–63", GREEN, "find WHERE"),
             ("2", "read_file", '"task_service.py"', "→ all 138 lines, as they are now", GREEN, "see WHAT is there"),
             ("3", "write_file", '"task_service.py", <all 138 lines + docstring>', "→ \"Written to task_service.py\"", ORANGE, "CHANGE it"),
             ("4", "run_in_directory", '"python -m py_compile task_service.py", "."', "→ (no output) = no syntax error", "#FCA5A5", "CHECK it")]
    for i, (n, tool, args, res, col, why) in enumerate(steps):
        y = 130 + i * 98
        b += badge(60, y + 38, n, r=18, fill=ORANGE)
        b += f'<rect x="95" y="{y}" width="740" height="78" rx="10" fill="{col}" stroke="{INK}" stroke-width="1.4"/>'
        b += t(112, y + 28, tool + "(" + args + ")", size=13, font=MONO, weight=800)
        b += t(112, y + 56, res, size=13.5)
        b += t(870, y + 45, why, size=16, weight=800)
        if i < 3:
            b += arrow(60, y + 58, 60, y + 116, width=1.8)
    b += note(30, 530, 1040, 72, "#FFFFFF", rot=0, tape=False)
    b += t(550, 558, "Each step is the 8-step tool call again: the LLM ASKS, my_claude RUNS it, the result goes back.", size=14.5, weight=800, anchor="middle")
    b += t(550, 584, "Step 2 matters: write_file replaces the WHOLE file, so the agent must read it first or it loses code.", size=13.5, anchor="middle", color=BAD)
    svg(W, H, b, "capstone-tools-trace", CAP, "Adding a docstring takes four tool calls: search_codebase finds task_service.py lines 36 to 63, read_file reads all 138 lines, write_file writes the file back with the docstring, and run_in_directory checks it compiles. write_file replaces the whole file, so reading first matters.")


# ---------------------------------------------------------------------------
# Capstone: MCP in my_claude
# ---------------------------------------------------------------------------
def capstone_mcp_big_picture():
    W, H = 1100, 640
    b = title(W, "MCP in my_claude: tools other people wrote, plugged in", "my_claude starts 2 MCP servers on your laptop and talks to each one through a pipe (stdio).")
    # host
    b += note(30, 120, 420, 440, YELLOW, rot=0, tape=False)
    b += t(240, 152, "my_claude = the HOST", size=18, weight=800, anchor="middle")
    b += _pillbox(55, 170, 370, 54, "LLM (gpt-4o)", PURPLE, size=15, sub="sees all 48 tools, picks one")
    b += f'<rect x="55" y="240" width="370" height="96" rx="10" fill="#FFFFFF" stroke="{INK}" stroke-width="1.4"/>'
    b += t(70, 263, "the agent's tools list", size=13, weight=800)
    b += f'<rect x="70" y="275" width="105" height="48" rx="8" fill="{GREEN}" stroke="{INK}" stroke-width="1.1"/>' + t(122, 296, "8 ours", size=13, weight=800, anchor="middle") + t(122, 314, "search, files…", size=10.5, anchor="middle", color=SOFT)
    b += f'<rect x="183" y="275" width="115" height="48" rx="8" fill="{BLUE}" stroke="{INK}" stroke-width="1.1"/>' + t(240, 296, "26 GitHub", size=13, weight=800, anchor="middle") + t(240, 314, "issues, PRs…", size=10.5, anchor="middle", color=SOFT)
    b += f'<rect x="306" y="275" width="108" height="48" rx="8" fill="{ORANGE}" stroke="{INK}" stroke-width="1.1"/>' + t(360, 296, "14 filesystem", size=12.5, weight=800, anchor="middle") + t(360, 314, "read, edit, tree…", size=10.5, anchor="middle", color=SOFT)
    b += f'<rect x="55" y="352" width="370" height="190" rx="10" fill="#FFFFFF" stroke="{INK}" stroke-width="1.4"/>'
    b += t(70, 376, "MultiServerMCPClient", size=13.5, weight=800, font=MONO)
    b += t(70, 396, "(mcp/mcp_client.py): one client per server", size=12, color=SOFT)
    for i, (n, col) in enumerate((("client → github", BLUE), ("client → filesystem", ORANGE))):
        y = 415 + i * 62
        b += f'<rect x="70" y="{y}" width="230" height="46" rx="8" fill="{col}" stroke="{INK}" stroke-width="1.2"/>'
        b += t(185, y + 29, n, size=13, weight=800, anchor="middle", font=MONO)
    # servers
    b += f'<rect x="490" y="120" width="300" height="440" rx="14" fill="{GREEN}" opacity="0.3"/>'
    b += t(640, 145, "ON YOUR LAPTOP (started by npx)", size=12.5, weight=800, anchor="middle", color=GOOD)
    servers = [(170, "GitHub MCP server", "@modelcontextprotocol/server-github", BLUE, "26 tools"), (390, "Filesystem MCP server", "@modelcontextprotocol/server-filesystem", ORANGE, "14 tools")]
    for y, name, pkg, col, n in servers:
        b += f'<rect x="510" y="{y}" width="260" height="120" rx="12" fill="{col}" stroke="{INK}" stroke-width="1.8"/>'
        b += t(640, y + 30, name, size=15, weight=800, anchor="middle")
        b += t(640, y + 52, pkg, size=9.5, anchor="middle", font=MONO, color=SOFT)
        b += t(640, y + 82, n, size=14, weight=800, anchor="middle")
        b += t(640, y + 104, "a separate program (Node.js)", size=11.5, anchor="middle", color=SOFT)
    b += arrow(302, 438, 507, 230, width=2.2)
    b += arrow(302, 500, 507, 450, width=2.2)
    b += t(445, 390, "stdio", size=13, weight=800, anchor="middle", color=ACCENT)
    b += t(445, 407, "(pipes)", size=11.5, anchor="middle", color=ACCENT)
    # outside
    b += note(830, 150, 245, 150, "#FFFFFF", rot=0.6)
    b += t(952, 185, "github.com API", size=15, weight=800, anchor="middle")
    b += t(952, 210, ["your repos, issues, PRs", "uses GITHUB_TOKEN", "from .env"], size=12.5, anchor="middle", color=SOFT)
    b += arrow(772, 230, 828, 230, width=2.2)
    b += t(800, 220, "HTTPS", size=10.5, anchor="middle", color=SOFT)
    b += note(830, 370, 245, 150, "#FFFFFF", rot=-0.6)
    b += i_doc(952, 405, 0.8)
    b += t(952, 450, "your project folder", size=15, weight=800, anchor="middle")
    b += t(952, 473, ["only ${CWD}: outside it,", "\"Access denied\""], size=12.5, anchor="middle", color=SOFT)
    b += arrow(772, 450, 828, 450, width=2.2)
    b += note(30, 575, 1040, 48, "#FFFFFF", rot=0, tape=False)
    b += t(550, 605, "We wrote 0 lines of GitHub code: the server already has the tools. my_claude only plugs it in.", size=14.5, weight=800, anchor="middle")
    svg(W, H, b, "capstone-mcp-big-picture", CAP, "my_claude is the host: its LLM sees 48 tools, 8 of ours, 26 from GitHub and 14 from the filesystem server. A MultiServerMCPClient holds one client per server and talks over stdio pipes to two server programs started with npx on your laptop; the GitHub server calls the github.com API with GITHUB_TOKEN, the filesystem server can only touch the project folder.")


def capstone_mcp_files():
    W, H = 1100, 660
    b = title(W, "The MCP files, and what each one does", "Read top to bottom: from a JSON list of servers to 40 extra tools in the agent.")
    rows = [("1", "mcp_servers.json", "WHAT to start", ['"github": {"command": "npx",', '  "args": ["-y", "@modelcontextprotocol/server-github"],', '  "env": {"GITHUB_PERSONAL_ACCESS_TOKEN": "${GITHUB_TOKEN}"}}'], YELLOW,
             "a list, like a shopping list. No secrets: only ${…} placeholders"),
            ("2", "mcp/mcp_config.py", "FILL the ${…}", ['${GITHUB_TOKEN}  →  the token in capstone_project/.env', '${CWD}          →  the folder you started my_claude in'], PINK,
             "so the JSON can be committed safely"),
            ("3", "mcp/mcp_client.py", "START + ASK", ['session = await stack.enter_async_context(client.session(name))   # start ONCE, keep open', 'tools += await load_mcp_tools(session, server_name=name, tool_name_prefix=True)   # 26 + 14'], BLUE,
             "starts each server once, asks tools/list, wraps each as a LangChain tool; skips a broken server"),
            ("4", "agent/factory.py", "MERGE", ['tools = [search_codebase, …our 8…, *mcp_tools]   # 48', 'create_agent(llm, tools=tools, …)'], GREEN,
             "to the LLM, an MCP tool looks just like ours"),
            ("5", "main.py", "ONCE, at start-up", ['async with (AsyncSqliteSaver… as checkpointer, AsyncExitStack() as mcp_stack):', '    agent = await build_agent(checkpointer, mcp_stack)   # in initialize()'], PURPLE,
             "built once; leaving the block (/exit, Ctrl+C) stops the servers")]
    for i, (n, f, job, code, col, why) in enumerate(rows):
        y = 118 + i * 102
        b += badge(50, y + 42, n, r=18, fill=ORANGE)
        b += f'<rect x="80" y="{y}" width="230" height="86" rx="10" fill="{col}" stroke="{INK}" stroke-width="1.5"/>'
        b += t(195, y + 36, f, size=13.5, weight=800, anchor="middle", font=MONO)
        b += t(195, y + 62, job, size=15, weight=800, anchor="middle")
        b += f'<rect x="325" y="{y}" width="745" height="86" rx="10" fill="#FFFFFF" stroke="#D6CCB8" stroke-width="1.5"/>'
        for k, line in enumerate(code):
            b += t(340, y + 22 + k * 19, line, size=11.5, font=MONO)
        b += t(340, y + 22 + len(code) * 19 + 4, "→ " + why, size=12.5, color=SOFT, italic=True)
        if i < 4:
            b += arrow(50, y + 62, 50, y + 120, width=1.8)
    svg(W, H, b, "capstone-mcp-files", CAP, "The MCP files in order: mcp_servers.json lists what to start with placeholders; mcp_config.py fills GITHUB_TOKEN from .env and CWD with the current folder; mcp_client.py starts each server once, keeps its session open and gets 40 tools with name prefixes; agent/factory.py merges them with our 8 tools; main.py builds the agent once inside an async with block that stops the servers on exit.")


def capstone_mcp_prefix():
    W, H = 1100, 520
    b = title(W, "Why tool_name_prefix=True? Two tools with one name", "The filesystem server has read_file, write_file, list_directory… and so do we.")
    for i, (x, col, head, hc) in enumerate([(30, "#FFFFFF", "WITHOUT the prefix", BAD), (565, GREEN, "WITH tool_name_prefix=True", GOOD)]):
        b += note(x, 120, 505, 300, col, rot=(-0.4, 0.4)[i], tape=False)
        b += t(x + 252, 152, head, size=17, weight=800, anchor="middle", color=hc)
        b += t(x + 25, 190, "ours", size=12.5, weight=800, color=SOFT) + t(x + 270, 190, "from the MCP server", size=12.5, weight=800, color=SOFT)
        for k, nm in enumerate(["read_file", "write_file", "list_directory"]):
            y = 205 + k * 50
            b += f'<rect x="{x + 20}" y="{y}" width="190" height="38" rx="8" fill="{GREEN}" stroke="{INK}" stroke-width="1.2"/>' + t(x + 115, y + 25, nm, size=13, font=MONO, weight=800, anchor="middle")
            mcp = nm if i == 0 else "filesystem_" + nm
            b += f'<rect x="{x + 265}" y="{y}" width="220" height="38" rx="8" fill="{ORANGE}" stroke="{INK}" stroke-width="1.2"/>' + t(x + 375, y + 25, mcp, size=12 if i else 13, font=MONO, weight=800, anchor="middle")
            b += t(x + 237, y + 26, "=" if i == 0 else "≠", size=20, weight=800, anchor="middle", color=BAD if i == 0 else GOOD)
        if i == 0:
            b += cross(x + 40, 385, 0.8) + t(x + 62, 391, ["Same name: the LLM can't tell them apart,", "and one silently replaces the other."], size=13, weight=700)
        else:
            b += check(x + 40, 385, 0.8) + t(x + 62, 391, ["Every name is unique: <server>_<tool>,", "e.g. github_create_issue."], size=13, weight=700)
    b += note(30, 440, 1040, 62, YELLOW, rot=0, tape=False)
    b += t(550, 466, "Still a catch: now there are TWO tools that read a file (ours and filesystem_). Same job, different", size=14, weight=800, anchor="middle")
    b += t(550, 488, "argument names (directory vs. path), so the LLM can mix them up. Keep one set (roadmap issue 26).", size=14, weight=800, anchor="middle")
    svg(W, H, b, "capstone-mcp-prefix", CAP, "Without tool_name_prefix our read_file, write_file and list_directory have the same names as the filesystem server's tools, so one replaces the other. With the prefix they become filesystem_read_file and so on. But there are still two sets of file tools with different argument names, so keeping one set is better.")


def _zone(x, y, w, h, label, col, lc):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{col}" opacity="0.4" stroke="{lc}" stroke-width="1.5" stroke-dasharray="8 6"/>'
            + t(x + 18, y + 26, label, size=14, weight=800, color=lc))


def _pipe(x1, x2, y, col):
    """A thick 'pipe' between two boxes, with an arrow on it showing the direction."""
    lo, hi = min(x1, x2), max(x1, x2)
    out = f'<rect x="{lo}" y="{y - 13}" width="{hi - lo}" height="26" rx="13" fill="{col}" stroke="{INK}" stroke-width="1.4"/>'
    return out + arrow(x1 + (12 if x2 > x1 else -12), y, x2 - (16 if x2 > x1 else -16), y, width=2.6)


def mcp_stdio():
    W, H = 1100, 650
    b = title(W, "stdio: the server is a program on YOUR computer", "The host starts it, then they talk through pipes: one line of JSON in, one line out.")
    b += _zone(30, 115, 1040, 375, "YOUR LAPTOP (no network needed)", GREEN, GOOD)
    b += note(60, 165, 270, 250, YELLOW, rot=-0.6, tape=False)
    b += t(195, 200, "HOST", size=20, weight=800, anchor="middle")
    b += t(195, 224, "my_claude", size=14, anchor="middle", color=SOFT, font=MONO)
    b += _pillbox(95, 279, 200, 48, "MCP client", "#FFFFFF", size=15, sub="inside the host")
    b += note(770, 165, 270, 250, ORANGE, rot=0.6, tape=False)
    b += t(905, 200, "MCP SERVER", size=20, weight=800, anchor="middle")
    b += t(905, 224, "a child program", size=14, anchor="middle", color=SOFT)
    b += t(905, 250, ["npx -y @model…/", "server-filesystem"], size=12, anchor="middle", font=MONO)
    b += t(905, 330, ["started by the host,", "stops when the", "host stops"], size=13, anchor="middle", color=SOFT)
    # 1 start
    b += arrow(335, 175, 765, 175, bend=-0.08, color=ACCENT, width=3)
    b += badge(380, 138, 1) + t(402, 144, "the host STARTS the program", size=14, weight=800)
    # 2 stdin
    b += _pipe(330, 770, 260, BLUE)
    b += badge(360, 232, 2) + t(382, 238, "stdin: requests go IN", size=14, weight=800)
    b += t(550, 300 - 4, '{"method":"tools/call","params":{"name":"list_directory"…}}', size=11.5, anchor="middle", font=MONO, color=SOFT)
    # 3 stdout
    b += _pipe(770, 330, 345, PURPLE)
    b += badge(360, 384, 3) + t(382, 390, "stdout: answers come OUT", size=14, weight=800)
    b += t(550, 412, '{"result":{"content":[{"text":"[FILE] auth.py…"}]}}', size=11.5, anchor="middle", font=MONO, color=SOFT)
    # 4 stderr
    b += arrow(905, 420, 905, 455, dashed=True, color=SOFT, width=2)
    b += badge(560, 462, 4) + t(582, 468, "stderr: logs go to your terminal →", size=13.5, weight=800)
    b += t(825, 470, '"…Server running on stdio"', size=12, font=MONO, color=SOFT)
    # bottom facts
    b += note(30, 510, 1040, 120, "#FFFFFF", rot=0, tape=False)
    rows = [(check, "No URL, no port, no internet between host and server"), (check, "No login: the server runs as YOU, with your files"),
            (check, "Fast: a pipe on the same machine"), (cross, "Only THIS host can use it (one app, one user)")]
    for k, (fn, txt) in enumerate(rows):
        x, y = 60 + (k % 2) * 520, 545 + (k // 2) * 50
        b += fn(x, y, 0.8) + t(x + 22, y + 5, txt, size=14.5, weight=700)
    svg(W, H, b, "mcp-stdio", AG, "stdio transport: on your laptop the host (my_claude) starts the MCP server as a child program, sends requests as JSON lines on its stdin, reads answers on its stdout, and the server's logs go to stderr. No network and no login, but only that one host can use it.")


def mcp_http():
    W, H = 1100, 690
    b = title(W, "Streamable HTTP: the server lives at a URL", "It is already running on another computer. Many apps connect to it over the network.")
    b += _zone(30, 115, 360, 425, "YOUR LAPTOP / YOUR TEAM", GREEN, GOOD)
    b += _zone(690, 115, 380, 425, "ANOTHER COMPUTER (cloud)", BLUE, "#1D4ED8")
    clients = [("my_claude", "session e625…"), ("Claude Desktop", "session a4c8…"), ("a teammate's agent", "session 7f1b…")]
    for i, (nm, sid) in enumerate(clients):
        y = 160 + i * 125
        b += note(55, y, 300, 90, YELLOW, rot=(-0.6, 0.4, -0.3)[i], tape=False)
        b += t(75, y + 32, "HOST: " + nm, size=15.5, weight=800)
        b += t(75, y + 55, "MCP client", size=13, color=SOFT)
        b += t(75, y + 76, sid, size=12, font=MONO, color=ACCENT)
        b += arrow(360, y + 38, 712, 300 + (i - 1) * 40, width=2.2)
        b += arrow(712, 312 + (i - 1) * 40, 360, y + 56, width=1.3, dashed=True, color=SOFT)
    b += note(715, 165, 330, 330, ORANGE, rot=0.5, tape=False)
    b += t(880, 200, "MCP SERVER", size=20, weight=800, anchor="middle")
    b += t(880, 225, "always running, run by someone else", size=12.5, anchor="middle", color=SOFT)
    b += f'<rect x="735" y="242" width="290" height="34" rx="8" fill="#FFFFFF" stroke="{INK}" stroke-width="1.2"/>'
    b += t(880, 265, "https://api.githubcopilot.com/mcp/", size=12, anchor="middle", font=MONO, weight=700)
    b += t(880, 345, ["gives each client its own", "session id (one server,", "many clients at once)"], size=13, anchor="middle", color=SOFT)
    # labels on the arrows
    b += badge(470, 175, 1) + t(492, 170, "POST /mcp", size=14, weight=800, font=MONO) + t(492, 190, "+ a token or OAuth login", size=12.5, color=SOFT)
    b += badge(470, 470, 2) + t(492, 465, "the answer comes back:", size=14, weight=800) + t(492, 485, "JSON, or a stream of events", size=12.5, color=SOFT)
    # bottom facts
    b += note(30, 560, 1040, 115, "#FFFFFF", rot=0, tape=False)
    rows = [(check, "Many people and apps share one server"), (check, "Nothing to install: you just need the URL"),
            (warn, "Needs a login: anyone on the network could call it"), (cross, "Can't see the files on your laptop")]
    for k, (fn, txt) in enumerate(rows):
        x, y = 60 + (k % 2) * 520, 595 + (k // 2) * 48
        b += fn(x, y, 0.8) + t(x + 22, y + 5, txt, size=14.5, weight=700)
    svg(W, H, b, "mcp-http", AG, "Streamable HTTP transport: the MCP server runs on another computer at a URL such as https://api.githubcopilot.com/mcp/. Several hosts (my_claude, Claude Desktop, a teammate's agent) send POST requests with a token, each gets its own session id, and answers come back as JSON or a stream. Shared and nothing to install, but it needs a login and can't see your laptop's files.")


def _laptop(x, y, w, h):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{GREEN}" opacity="0.45" stroke="{GOOD}" stroke-width="1.5" stroke-dasharray="7 5"/>'
            + t(x + 12, y + 22, "your laptop", size=12.5, weight=800, color=GOOD))


def _cloud(x, y, w, h, label="internet"):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{BLUE}" opacity="0.5" stroke="#1D4ED8" stroke-width="1.5" stroke-dasharray="7 5"/>'
            + t(x + 12, y + 22, label, size=12.5, weight=800, color="#1D4ED8"))


def mcp_three_setups():
    W, H = 1100, 640
    b = title(W, "Local or remote? Ask: where does the SERVER run?", "Not where the work happens. Three real setups:")
    cols = [("A", "Local server, local work", "filesystem server", "my_claude today", GOOD),
            ("B", "Local server, remote work", "our GitHub server", "my_claude today", GOOD),
            ("C", "Remote server", "GitHub's hosted server", "an option (issue 28)", "#1D4ED8")]
    for i, (letter, head, ex, tag, tc) in enumerate(cols):
        x = 30 + i * 355
        b += note(x, 115, 330, 505, "#FFFFFF", rot=(-0.4, 0.2, 0.4)[i], tape=False)
        b += badge(x + 30, 145, letter, r=16, fill=YELLOW)
        b += t(x + 55, 151, head, size=16.5, weight=800)
        b += t(x + 165, 177, "e.g. " + ex, size=13, anchor="middle", color=SOFT)
        b += _laptop(x + 20, 195, 290, 230 if i < 2 else 90)
        b += _pillbox(x + 45, 228, 240, 42, "my_claude (host)", YELLOW, size=13.5)
        if i == 0:
            b += arrow(x + 165, 272, x + 165, 300)
            b += t(x + 175, 292, "stdio", size=12, font=MONO, color=SOFT)
            b += _pillbox(x + 45, 302, 240, 42, "filesystem server", ORANGE, size=13.5)
            b += arrow(x + 165, 346, x + 165, 372)
            b += _pillbox(x + 45, 374, 240, 40, "📁 project files", "#FFFFFF", size=13.5)
            txt = ["Everything stays on your", "laptop. No internet,", "no account, no token."]
        elif i == 1:
            b += arrow(x + 165, 272, x + 165, 300)
            b += t(x + 175, 292, "stdio", size=12, font=MONO, color=SOFT)
            b += _pillbox(x + 45, 302, 240, 42, "GitHub server (npx)", ORANGE, size=13.5)
            b += _cloud(x + 20, 440, 290, 80)
            b += _pillbox(x + 60, 470, 210, 38, "api.github.com", "#FFFFFF", size=13.5, mono=True)
            b += arrow(x + 165, 346, x + 165, 466, width=2.6)
            b += t(x + 175, 392, ["HTTPS + your", "GITHUB_TOKEN"], size=12, color=SOFT)
            txt = None
        else:
            b += _cloud(x + 20, 300, 290, 220, "GitHub's computers")
            b += arrow(x + 165, 272, x + 165, 340, width=2.6)
            b += t(x + 175, 330, "Streamable HTTP", size=12, font=MONO, color=SOFT)
            b += _pillbox(x + 45, 342, 240, 42, "GitHub MCP server", ORANGE, size=13.5)
            b += arrow(x + 165, 386, x + 165, 438)
            b += _pillbox(x + 60, 442, 210, 38, "GitHub's data", "#FFFFFF", size=13.5)
            txt = None
        if txt:
            b += t(x + 165, 470, txt, size=13.5, anchor="middle", weight=700)
        sub = {0: ["transport: stdio"], 1: ["transport: stdio, but the", "server calls GitHub's API"], 2: ["transport: Streamable HTTP", "nothing installed locally"]}[i]
        b += t(x + 165, 552, sub, size=13, anchor="middle", color=SOFT)
        b += t(x + 165, 600, tag, size=13.5, weight=800, anchor="middle", color=tc)
    svg(W, H, b, "mcp-three-setups", AG, "Three setups. A: local server, local work: my_claude starts the filesystem server over stdio and it reads project files; nothing leaves the laptop. B: local server, remote work: my_claude starts the GitHub server over stdio on the laptop, and that server calls api.github.com with your token. C: remote server: my_claude talks Streamable HTTP to GitHub's hosted MCP server; nothing is installed locally. A and B are my_claude today.")


def mcp_local_or_remote():
    W, H = 1100, 640
    b = title(W, "Which one should I use?", "Answer two questions, top to bottom.")
    b += note(270, 115, 560, 90, YELLOW, rot=0, tape=True)
    b += badge(300, 145, 1)
    b += t(550, 150, "Does the tool need things that are only", size=17, weight=800, anchor="middle")
    b += t(550, 174, "on YOUR computer?", size=17, weight=800, anchor="middle")
    b += t(550, 196, "your files, your terminal, an app running on your laptop", size=13, anchor="middle", color=SOFT)
    b += note(30, 280, 400, 340, GREEN, rot=-0.6, tape=False)
    b += t(230, 315, "LOCAL server · stdio", size=19, weight=800, anchor="middle", color=GOOD)
    ex_l = ["read / write project files", "run tests and shell commands", "git on this repo", "a local database (SQLite file)", "control your browser or IDE"]
    for k, e in enumerate(ex_l):
        b += check(60, 352 + k * 38, 0.65) + t(78, 357 + k * 38, e, size=14.5)
    b += t(230, 600, "private · fast · no login", size=13.5, weight=800, anchor="middle", color=SOFT)
    b += arrow(380, 205, 260, 275, width=2.6) + t(285, 240, "YES", size=15, weight=800, color=GOOD)
    b += arrow(700, 205, 720, 245, width=2.6) + t(722, 232, "NO", size=15, weight=800, color=BAD)
    b += note(470, 250, 600, 92, YELLOW, rot=0.3, tape=False)
    b += badge(500, 280, 2)
    b += t(780, 283, "Do many people or apps need the same server,", size=15.5, weight=800, anchor="middle")
    b += t(780, 306, "or does the provider keep the code and secrets?", size=15.5, weight=800, anchor="middle")
    b += t(780, 328, "e.g. a company tool, a SaaS like Slack or Jira", size=13, anchor="middle", color=SOFT)
    b += note(470, 385, 330, 235, BLUE, rot=0.5, tape=False)
    b += t(635, 418, "REMOTE server · HTTP", size=18, weight=800, anchor="middle", color="#1D4ED8")
    ex_r = ["GitHub's hosted server", "Slack, Jira, Notion", "the company database", "web search"]
    for k, e in enumerate(ex_r):
        b += check(500, 455 + k * 36, 0.65) + t(518, 460 + k * 36, e, size=14.5)
    b += t(635, 603, "shared · nothing to install · login", size=12.5, weight=800, anchor="middle", color=SOFT)
    b += arrow(640, 342, 640, 382, width=2.4) + t(650, 370, "YES", size=14, weight=800, color=GOOD)
    b += note(830, 385, 240, 235, "#FFFFFF", rot=-0.5, tape=False)
    b += t(950, 418, "Either works", size=18, weight=800, anchor="middle")
    b += t(950, 455, ["Start local: it's the", "simplest (one line in", "mcp_servers.json).", "", "Move to remote when", "other people or apps", "need it too."], size=13.5, anchor="middle")
    b += arrow(960, 342, 950, 382, width=2.4) + t(968, 370, "NO", size=14, weight=800, color=BAD)
    svg(W, H, b, "mcp-local-or-remote", AG, "Decision: 1. Does the tool need things only on your computer (files, terminal, a local app)? Yes: a local server with stdio, e.g. project files, tests and shell commands, git, a SQLite file, your browser. No: 2. Do many people or apps need the same server, or does the provider keep the code and secrets? Yes: a remote server with Streamable HTTP, e.g. GitHub's hosted server, Slack, Jira, Notion, a company database, web search. No: either works; start local and move to remote when others need it.")


def capstone_mcp_sessions():
    W, H = 1100, 560
    b = title(W, "Start the server once, or on every tool call?", "Same 3 tool calls, two ways of using MultiServerMCPClient.")
    def step(x, y, w, label, col):
        return f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="7" fill="{col}" stroke="{INK}" stroke-width="1.2"/>' + t(x + w / 2, y + 22, label, size=12.5, weight=700, anchor="middle")
    for i, (x, head, hc, sub) in enumerate([(30, "BEFORE: client.get_tools()", BAD, "a new session for each tool call"),
                                            (565, "NOW: one session per server", GOOD, "opened at start-up, closed on /exit")]):
        b += note(x, 115, 505, 345, "#FFFFFF", rot=(-0.4, 0.4)[i], tape=False)
        b += t(x + 252, 148, head, size=17, weight=800, anchor="middle", color=hc, font=MONO if i == 0 else FONT)
        b += t(x + 252, 170, sub, size=13, anchor="middle", color=SOFT)
        if i == 0:
            rows = [("start-up", ["start", "hello", "tools/list", "stop"]), ("call 1", ["start", "hello", "call", "stop"]),
                    ("call 2", ["start", "hello", "call", "stop"]), ("call 3", ["start", "hello", "call", "stop"])]
            for r, (lab, steps) in enumerate(rows):
                y = 195 + r * 52
                b += t(x + 20, y + 22, lab, size=13, weight=800)
                for k, s in enumerate(steps):
                    col = ORANGE if s == "start" else (GREEN if s in ("call", "tools/list") else "#FFFFFF")
                    b += step(x + 100 + k * 98, y, 90, s, col)
            b += cross(x + 40, 425, 0.8) + t(x + 62, 431, "4 server starts. Each start can take seconds.", size=14, weight=800)
        else:
            b += step(x + 20, 195, 90, "start", ORANGE) + step(x + 118, 195, 90, "hello", "#FFFFFF") + step(x + 216, 195, 90, "tools/list", GREEN)
            b += t(x + 330, 217, "← once, in initialize()", size=12.5, color=SOFT)
            b += f'<line x1="{x + 65}" y1="232" x2="{x + 65}" y2="386" stroke="{ORANGE}" stroke-width="5" stroke-dasharray="2 6" stroke-linecap="round"/>'
            for r in range(3):
                y = 247 + r * 52
                b += step(x + 118, y, 90, f"call {r + 1}", GREEN)
                b += t(x + 220, y + 22, "the server is already running", size=12.5, color=SOFT)
            b += step(x + 20, 390, 90, "stop", "#FFFFFF") + t(x + 120, 412, "← when you type /exit (or Ctrl+C)", size=12.5, color=SOFT)
            b += check(x + 40, 445, 0.8) + t(x + 62, 451, "1 server start. Calls took 0.00–0.02 s in our test.", size=14, weight=800)
    b += note(30, 478, 1040, 66, YELLOW, rot=0, tape=False)
    b += t(550, 505, "How we noticed: \"GitHub MCP Server running on stdio\" was printed AGAIN in the middle of a question.", size=14, weight=800, anchor="middle")
    b += t(550, 528, "That line is printed each time a server starts. Now it appears once per server, at start-up.", size=14, anchor="middle")
    svg(W, H, b, "capstone-mcp-sessions", CAP, "Before: client.get_tools() made a new session for each tool call, so 3 calls meant 4 server starts (start-up plus one per call), each start, hello, call, stop. Now: one session per server, started once in initialize(), used for every call, and stopped on /exit or Ctrl+C. One start; calls took 0.00 to 0.02 seconds in our test.")


# ---------------------------------------------------------------------------
# 00 · AI basics (for readers who know nothing about AI yet)
# ---------------------------------------------------------------------------
BASICS = "00-ai-basics"


def llm_next_word():
    W, H = 1100, 600
    b = title(W, "How an LLM writes: one small piece at a time", "It guesses the most likely next piece, adds it, and guesses again.")
    # round 1
    rows = [("The capital of France is", "Paris", [("Paris", 0.92), ("a", 0.03), ("the", 0.02), ("located", 0.01)]),
            ("The capital of France is Paris", ".", [(".", 0.81), (",", 0.12), ("and", 0.04), ("!", 0.01)])]
    for r, (prompt, pick, probs) in enumerate(rows):
        y = 130 + r * 215
        b += badge(50, y + 45, r + 1, r=17, fill=YELLOW)
        b += note(80, y, 330, 92, "#FFFFFF", rot=(-0.5, 0.4)[r], tape=False)
        b += t(98, y + 28, "text so far", size=12.5, weight=800, color=SOFT)
        b += t(98, y + 58, prompt, size=15, weight=700, font=MONO if False else FONT)
        b += arrow(415, y + 46, 470, y + 46)
        b += note(475, y + 6, 150, 82, PURPLE, rot=0, tape=False)
        b += i_brain(512, y + 47, 0.8, fill="#FFFFFF") + t(540, y + 42, "LLM", size=17, weight=800) + t(540, y + 62, "guesses", size=12, color=SOFT)
        b += arrow(630, y + 46, 675, y + 46)
        b += note(680, y - 8, 230, 140, "#FFFFFF", rot=0, tape=False)
        b += t(695, y + 14, "how likely is each next piece?", size=11.5, weight=800, color=SOFT)
        for i, (word, p) in enumerate(probs):
            yy = y + 30 + i * 25
            hot = i == 0
            b += t(695, yy + 13, word, size=13, weight=800 if hot else 400, font=MONO)
            b += f'<rect x="778" y="{yy + 2}" width="{max(3, p * 82):.0f}" height="14" rx="3" fill="{GREEN if hot else "#D6CCB8"}"/>'
            b += t(895, yy + 13, f"{round(p * 100)}%", size=12, anchor="end", weight=800 if hot else 400)
        b += arrow(915, y + 46, 955, y + 46)
        b += f'<rect x="960" y="{y + 26}" width="110" height="40" rx="20" fill="{GREEN}" stroke="{INK}" stroke-width="1.6"/>'
        b += t(1015, y + 52, f'adds "{pick}"', size=14, weight=800, anchor="middle")
        if r == 0:
            b += (f'<path d="M1015,{y + 68} V{y + 175} H245 V{y + 207}" fill="none" stroke="{ACCENT}" stroke-width="2.2" '
                  f'stroke-dasharray="6 6" stroke-linejoin="round" marker-end="url(#head)"/>')
            b += t(640, y + 196, "…and goes again with the longer text", size=13, weight=800, color=ACCENT, anchor="middle")
    b += note(30, 512, 1040, 72, YELLOW, rot=0, tape=False)
    b += t(550, 540, "That's all an LLM does: continue text. It learned which piece usually comes next by reading a huge amount of text.", size=14.5, weight=800, anchor="middle")
    b += t(550, 564, "The pieces are called tokens (about ¾ of a word). The percentages here are made-up examples.", size=13.5, anchor="middle", color=SOFT)
    svg(W, H, b, "llm-next-word", BASICS, "How an LLM writes: given the text 'The capital of France is', it scores every possible next piece (Paris 92%, a 3%, the 2%), adds the most likely one, and repeats with the longer text, which then gets a full stop. The percentages are made-up examples.")


def llm_gaps():
    W, H = 1100, 690
    b = title(W, "What an LLM can't do alone, and what fixes it", "Every topic in this repo exists to fill one of these four gaps.")
    # centre
    b += note(400, 255, 300, 165, PURPLE, rot=0, tape=True)
    b += i_brain(550, 300, 1.1, fill="#FFFFFF")
    b += t(550, 352, "the LLM", size=22, weight=800, anchor="middle")
    b += t(550, 376, "reads text in, writes text out", size=13.5, anchor="middle", color=SOFT)
    b += t(550, 398, "(nothing else)", size=13.5, anchor="middle", color=SOFT)
    gaps = [
        (40, 125, YELLOW, "1", "It doesn't know YOUR data", "your code, your docs, today's numbers", "RAG: look it up, put it in the prompt", "01-rag · 03-graph-rag", (400, 290)),
        (700, 125, PINK, "2", "It forgets everything", "each call starts from zero", "Memory: the app re-sends the chat history", "04-context-engineering", (700, 290)),
        (40, 450, GREEN, "3", "It can't DO anything", "can't read files, run code, open a ticket", "Tools + agents: the app runs what the LLM asks", "02-agentic-ai (incl. MCP)", (400, 390)),
        (700, 450, BLUE, "4", "You can't see if it works", "it sounds sure even when wrong", "Evals + tracing: test it, watch each step", "01-rag pages 12–15 · 05-llmops", (700, 390)),
    ]
    for x, y, col, n, gap, eg, fix, where, (ax, ay) in gaps:
        b += note(x, y, 360, 165, col, rot=(-0.6 if x < 500 else 0.6), tape=False)
        b += badge(x + 30, y + 32, n, r=17, fill="#FFFFFF")
        b += cross(x + 70, y + 32, 0.75) + t(x + 90, y + 38, gap, size=16.5, weight=800)
        b += t(x + 25, y + 66, eg, size=13, color=SOFT, italic=True)
        b += check(x + 37, y + 99, 0.75) + t(x + 57, y + 104, fix, size=13.5, weight=800)
        b += f'<rect x="{x + 25}" y="{y + 122}" width="310" height="28" rx="8" fill="#FFFFFF" stroke="{INK}" stroke-width="1.2"/>'
        b += t(x + 180, y + 141, "learn it: " + where, size=12.5, anchor="middle", font=MONO)
    b += note(250, 628, 600, 48, "#FFFFFF", rot=0, tape=False)
    b += t(550, 658, "The capstone my_claude uses all four → capstone_project/", size=15, weight=800, anchor="middle")
    svg(W, H, b, "llm-gaps", BASICS, "The LLM in the middle only reads text in and writes text out. Four gaps: 1. it doesn't know your data, fixed by RAG (01-rag, 03-graph-rag); 2. it forgets everything between calls, fixed by memory (04-context-engineering); 3. it can't do anything, fixed by tools and agents (02-agentic-ai, including MCP); 4. you can't see if it works, fixed by evals and tracing (01-rag pages 12 to 15, 05-llmops). The capstone my_claude uses all four.")


if __name__ == "__main__":
    llm_next_word()
    llm_gaps()
    mcp_stdio()
    mcp_http()
    mcp_three_setups()
    mcp_local_or_remote()
    capstone_mcp_sessions()
    capstone_mcp_big_picture()
    capstone_mcp_files()
    capstone_mcp_prefix()
    capstone_tools_why()
    capstone_toolbox()
    capstone_tools_trace()
    capstone_stm_growth()
    capstone_stm_summarize()
    capstone_trim_vs_summary()
    capstone_memory_followup()
    capstone_memory_cycle()
    capstone_sessions()
    capstone_dont_forget()
    mcp_why()
    mcp_architecture()
    mcp_in_tool_flow()
    trace_tree()
    langsmith_vs_langfuse()
    project_ideas()
    capstone_breakpoints()
    capstone_two_stages()
    capstone_library()
    # capstone_big_picture()  # replaced by the animated GIF "flow" in make_animations.py
    capstone_chroma_vs_qdrant()
    capstone_semantic_vs_hybrid()
    capstone_store_switch()
    capstone_ask_flow()
    capstone_code_map()
    capstone_architecture()
    capstone_indexing()
    capstone_run_modes()
    capstone_roadmap()
    eval_outside_pipeline()
    eval_when()
    rag_pipeline_example()
    context_window()
    lost_in_the_middle()
    context_techniques()
    stateless_llm()
    stm_vs_ltm()
    history_strategies()
    ltm_types()
    what_is_a_fact()
    code_graph_example()
    graph_rag_overview()
    structured_output()
    vector_vs_graph()
    types_of_rag()
    # tool_calling_flow()  # replaced by the animated GIF in make_animations.py
    agent_as_tool()
    rrf_steps()
    three_searches_example()
    modules_compared()
    eval_why_metrics()
    eval_three_levels()
    golden_dataset_levels()
    precision_recall()
    ranked_list_metrics()
    ndcg_example()
    faithfulness_vs_relevancy()
    eval_stack()
    advanced_rag_map()
    hyde()
    corrective_vs_self_rag()
    raptor_tree()
    hybrid_architecture()
    hybrid_combinations()
    inverted_index()
    bm25_factors()
    semantic_vs_lexical()
    hybrid_rag()
    hybrid_vs_agentic()
    course_roadmap()
    k_cut_ranked_list()
    ast_tree()
    ast_vs_characters()
    ast_uses()
    with_without_rag()
    chunking()
    overlap()
    embeddings()
    chunk_k_grid()
    k_vs_tokens()
    where_answer_lives()
    two_failures()
    agent_loop()
    building_blocks()
    classic_vs_agentic_rag()
