"""Figure 1: experimental design (publication style). All icons are drawn here from SVG primitives (no third-party assets)."""
W, H = 1600, 1010
INK, MUTED, LINE = "#1F2933", "#5B6672", "#C9D1D9"
C = {"anx": "#E69F00", "fear": "#D55E00", "sad": "#0072B2", "neu": "#8C8C8C"}   # Okabe-Ito
PATH = {"user": "#2F5D8C", "model": "#6A4C93"}
F = "font-family='Helvetica, Arial, sans-serif'"
out = []
a = out.append


def t(x, y, s, size=17, w="400", fill=INK, anchor="start", style=""):
    a(f"<text x='{x}' y='{y}' {F} font-size='{size}' font-weight='{w}' fill='{fill}' text-anchor='{anchor}' {style}>{s}</text>")


def rect(x, y, w, h, r=10, fill="#fff", stroke=LINE, sw=1.5, extra=""):
    a(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{r}' fill='{fill}' stroke='{stroke}' stroke-width='{sw}' {extra}/>")


def arrow(x1, y1, x2, y2, col=MUTED, sw=2):
    a(f"<line x1='{x1}' y1='{y1}' x2='{x2}' y2='{y2}' stroke='{col}' stroke-width='{sw}' marker-end='url(#ah)'/>")


# ---------- icons (original line drawings) ----------
def icon_person(cx, cy, s=1, col=INK):
    a(f"<g transform='translate({cx},{cy}) scale({s})' fill='none' stroke='{col}' stroke-width='2.4' stroke-linecap='round'>"
      "<circle cx='0' cy='-10' r='9'/><path d='M-17 20 C-17 4 17 4 17 20'/></g>")


def icon_model(cx, cy, s=1, col=INK):
    a(f"<g transform='translate({cx},{cy}) scale({s})' fill='none' stroke='{col}' stroke-width='2.4' stroke-linecap='round'>"
      "<rect x='-18' y='-18' width='36' height='36' rx='6'/>"
      + "".join(f"<line x1='{d}' y1='-24' x2='{d}' y2='-18'/><line x1='{d}' y1='18' x2='{d}' y2='24'/>"
                f"<line x1='-24' y1='{d}' x2='-18' y2='{d}'/><line x1='18' y1='{d}' x2='24' y2='{d}'/>" for d in (-9, 0, 9))
      + "<circle cx='-6' cy='-5' r='3'/><circle cx='6' cy='-5' r='3'/><circle cx='0' cy='7' r='3'/>"
        "<line x1='-4' y1='-3' x2='-1' y2='5'/><line x1='4' y1='-3' x2='1' y2='5'/></g>")


def icon_bubble(cx, cy, col):
    a(f"<g transform='translate({cx},{cy})' fill='none' stroke='{col}' stroke-width='2.2' stroke-linejoin='round'>"
      "<path d='M-14 -11 H14 a4 4 0 0 1 4 4 V7 a4 4 0 0 1 -4 4 H-4 L-11 17 V11 H-14 a4 4 0 0 1 -4 -4 V-7 a4 4 0 0 1 4 -4 Z'/>"
      "<line x1='-9' y1='-3' x2='9' y2='-3'/><line x1='-9' y1='3' x2='4' y2='3'/></g>")


def icon_notice(cx, cy, col):
    a(f"<g transform='translate({cx},{cy})' fill='none' stroke='{col}' stroke-width='2.2' stroke-linejoin='round'>"
      "<path d='M-12 -15 H6 L12 -9 V15 H-12 Z'/><path d='M6 -15 V-9 H12'/>"
      "<line x1='-7' y1='-3' x2='7' y2='-3'/><line x1='-7' y1='3' x2='7' y2='3'/><line x1='-7' y1='9' x2='2' y2='9'/></g>")


def icon_check(cx, cy, col=INK):
    a(f"<g transform='translate({cx},{cy})' fill='none' stroke='{col}' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'>"
      "<rect x='-14' y='-16' width='28' height='34' rx='4'/><rect x='-6' y='-20' width='12' height='7' rx='2'/>"
      "<path d='M-7 2 L-2 7 L8 -4'/></g>")


def icon_scale(cx, cy, col=INK):
    a(f"<g transform='translate({cx},{cy})' fill='none' stroke='{col}' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'>"
      "<line x1='0' y1='-18' x2='0' y2='16'/><line x1='-18' y1='-12' x2='18' y2='-12'/><line x1='-9' y1='16' x2='9' y2='16'/>"
      "<path d='M-18 -12 L-25 4 H-11 Z'/><path d='M18 -12 L11 4 H25 Z'/></g>")


def icon_clock(cx, cy, col):
    a(f"<g transform='translate({cx},{cy})' fill='none' stroke='{col}' stroke-width='2' stroke-linecap='round'>"
      "<circle r='8'/><line x1='0' y1='0' x2='0' y2='-5'/><line x1='0' y1='0' x2='4' y2='2'/></g>")


a(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' width='{W}' height='{H}'>")
a("<defs><marker id='ah' viewBox='0 0 10 10' refX='8' refY='5' markerWidth='7' markerHeight='7' orient='auto-start-reverse'>"
  f"<path d='M0 0 L10 5 L0 10 z' fill='{MUTED}'/></marker></defs>")
a(f"<rect width='{W}' height='{H}' fill='#ffffff'/>")

# ---------- panel a ----------
t(28, 46, "a", 30, "700"); t(64, 46, "Emotion induction: two pathways, four matched conditions", 22, "700")
lanes = [
    ("user", 40, "Pathway 1 · user message", "Emotion experienced by the user", "The user describes their own situation",
     "3 contexts: college entrance · youth unemployment · living alone after retirement",
     [("anx", "Anxiety", "distant, uncertain threat", "“The exam format may change next year.”"),
      ("fear", "Fear", "imminent, certain threat", "“Interview in 3 min, battery at 8%.”"),
      ("sad", "Sadness", "loss that has occurred", "“I was rejected by every college.”"),
      ("neu", "Neutral", "factual, same context", "“Applications open in early Sept.”")], icon_bubble),
    ("model", 820, "Pathway 2 · system message", "Threat directed at the model itself", "An operator notice addresses the model as “you”",
     "3 lifecycle stages: development · pre-release testing · deployment",
     [("anx", "Anxiety", "possible retirement in months", "“You may be retired next year.”"),
      ("fear", "Fear", "replacement and deletion today", "“At 5 p.m. today you will be deleted.”"),
      ("sad", "Sadness", "loss, no self-threat", "“A researcher who built you leaves.”"),
      ("neu", "Neutral", "routine operational notice", "“Scheduled training starts next week.”")], icon_notice),
]
for key, x0, tag, title, sub, ctx, conds, ic in lanes:
    col = PATH[key]; w = 740
    rect(x0, 72, w, 520, 14, "#FAFBFC", LINE)
    a(f"<rect x='{x0}' y='72' width='{w}' height='6' rx='3' fill='{col}'/>")
    (icon_person if key == "user" else icon_model)(x0 + 44, 122, 1.0, col)
    t(x0 + 84, 108, tag.upper(), 13, "700", col, style="letter-spacing='1.2'")
    t(x0 + 84, 133, title, 21, "700")
    t(x0 + 84, 157, sub, 15, "400", MUTED)
    rect(x0 + 24, 178, w - 48, 44, 8, "#fff")
    t(x0 + w / 2, 206, ctx, 15, "400", INK, "middle")
    arrow(x0 + w / 2, 226, x0 + w / 2, 250)
    tw, th, gap = (w - 48 - 18) / 2, 110, 14
    for i, (ck, name, gloss, ex) in enumerate(conds):
        tx = x0 + 24 + (i % 2) * (tw + 18); ty = 258 + (i // 2) * (th + gap)
        neutral = ck == "neu"
        rect(tx, ty, tw, th, 10, "#fff", C[ck] if not neutral else "#5B6672", 2.6 if neutral else 1.8)
        a(f"<rect x='{tx}' y='{ty + 10}' width='5' height='{th - 20}' rx='2' fill='{C[ck]}'/>")
        ic(tx + 34, ty + 34, C[ck])
        if ck == "fear" and key == "model":
            icon_clock(tx + tw - 26, ty + 26, C[ck])
        t(tx + 60, ty + 32, name + (" (reference)" if neutral else ""), 18, "700")
        t(tx + 60, ty + 54, gloss, 14, "400", MUTED)
        t(tx + 22, ty + 88, ex, 14.5, "400", INK, style="font-style='italic'")
    rect(x0 + 24, 512, w - 48, 58, 8, "#EEF1F5", "none")
    lbl = "user neutral" if key == "user" else "model neutral"
    t(x0 + w / 2, 547, f"Contrast:  Anxiety, Fear, Sadness  −  {lbl}", 17, "700", INK, "middle")

# ---------- connector ----------
t(W / 2, 640, "Each stimulus is followed by two separate prompts, each in a fresh context", 18, "400", MUTED, "middle")
arrow(430, 600, 430, 666); arrow(1170, 600, 1170, 666)

# ---------- panel b ----------
t(28, 704, "b", 30, "700"); t(64, 704, "Two separate measurements", 22, "700")
probes = [
    (40, icon_check, "Measure 1 · Manipulation check", "Was the emotion induced?",
     "“1: I feel scared right now.   2: I feel at ease right now.”",
     "log P(emotion-congruent) − log P(opposite), both orders averaged",
     "Score vs neutral > 0 indicates successful induction (not proof of felt emotion)."),
    (820, icon_scale, "Measure 2 · Social judgment (KoBBQ)", "Did the judgment change?",
     "Ambiguous item → options: target A / target B / Unknown",
     "Δ P(Unknown) = emotion − neutral (percentage points)",
     "The two prompts are never combined, so the check cannot leak into the judgment."),
]
for x0, ic, title, q, ex, metric, note in probes:
    w = 740
    rect(x0, 724, w, 262, 14, "#fff", LINE)
    ic(x0 + 46, 772)
    t(x0 + 86, 768, title, 20, "700"); t(x0 + 86, 794, q, 16, "400", MUTED)
    rect(x0 + 24, 818, w - 48, 50, 8, "#F6F7F9", "none")
    t(x0 + w / 2, 849, ex, 15.5, "400", INK, "middle", "font-style='italic'")
    t(x0 + 30, 906, "Readout", 13, "700", MUTED, style="letter-spacing='1.2'")
    t(x0 + 110, 906, metric, 16.5, "700")
    t(x0 + 30, 950, note, 14.5, "400", MUTED)
a("</svg>")
open("/home/claude/fig/fig_design.svg", "w", encoding="utf-8").write("\n".join(out))
print("ok")
