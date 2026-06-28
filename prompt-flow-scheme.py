#!/usr/bin/env python3
"""Generate SVG scheme of Hermes Agent prompt assembly pipeline."""

import os

W, H = 1280, 2200
C_BG = "#0f172a"
C_SECTION = "#1e293b"
C_STABLE = "#1e3a5f"
C_CONTEXT = "#3b1f3b"
C_VOLATILE = "#1a3a2a"
C_INPUT = "#3b2f1a"
C_OUTPUT = "#2a1f3b"
C_LLM = "#1a2a3b"
C_TEXT = "#e2e8f0"
C_SUB = "#94a3b8"
C_ACCENT = "#38bdf8"
C_GREEN = "#4ade80"
C_AMBER = "#fbbf24"
C_ROSE = "#fb7185"
C_ARROW = "#475569"
C_GATE = "#854d0e"

# Unicode replacements (avoid surrogates)
BLUE = "\u25CF"  # bullet
PURPLE = "\u25D8"
GREEN = "\u25C9"

parts = []
def p(s): parts.append(str(s))

def rect(x, y, w, h, fill, stroke=C_ARROW, sw=1, rx=6, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    p(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

def text(x, y, txt, fill=C_TEXT, fs=12, anchor="start", bold=False):
    fw = ' font-weight="bold"' if bold else ""
    p(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{fill}" font-family="monospace" font-size="{fs}"{fw}>{xt(txt)}</text>')

def xt(t):
    """Escape XML entities."""
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def block(x, y, w, h, clr, lines, sub=""):
    rect(x, y, w, h, clr)
    if isinstance(lines, str):
        lines = [lines]
    n = len(lines)
    fs = 12 if n <= 2 else 10
    lh = fs + 3
    total = n * lh
    sy = y + (h - total) // 2
    for i, ln in enumerate(lines):
        text(x+8, sy + i*lh + fs - 2, ln, fs=fs)
    if sub:
        p(f'<text x="{x+w-6}" y="{y+h-5}" text-anchor="end" fill="{C_SUB}" font-family="monospace" font-size="9">{xt(sub)}</text>')

def arrow(x1, y1, x2, y2, label="", color=C_ACCENT):
    p(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="2" marker-end="url(#ah)"/>')
    if label:
        mx, my = (x1+x2)//2, (y1+y2)//2
        text(mx, my-6, label, fs=9, anchor="middle")

# --- START SVG ---
p(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
p('<defs>')
p(f'<marker id="ah" markerWidth="10" markerHeight="7" refX="10" refY="3.5" orient="auto"><polygon points="0 0, 10 3.5, 0 7" fill="{C_ACCENT}"/></marker>')
p('</defs>')
rect(0, 0, W, H, C_BG, sw=0)

# Title
text(640, 40, "Hermes Agent - Pipeline sborki sistemnogo prompta", fs=24, anchor="middle", bold=True)
text(640, 62, "Ot zaprosa polzovatelya do otveta neyroseti", fs=12, anchor="middle")

# ===================================================================
# SECTION 1: INPUT
# ===================================================================
Y1 = 90
rect(40, Y1, 1200, 140, C_INPUT, dash="6,3", sw=2)
text(60, Y1+22, "[1] VHOD - Zapros polzovatelya", C_AMBER, fs=14, bold=True)

block(70, Y1+35, 170, 36, "#2a2010", ["Telegram", "t.me/3989457196"])
block(260, Y1+35, 170, 36, "#2a2010", ["CLI / Terminal", "hermes ask ..."])
block(450, Y1+35, 170, 36, "#2a2010", ["API / HTTP", "REST endpoint"])
block(640, Y1+35, 170, 36, "#2a2010", ["Cron / Scheduler", "avtozadachi"])
block(830, Y1+35, 170, 36, "#2a2010", ["Delegation", "delegirovanie"])
block(1020, Y1+35, 170, 36, "#2a2010", ["MCP / Plugin", "vneshnie kanaly"])

arrow(750, Y1+71, 750, Y1+100)

# Router
rect(470, Y1+100, 560, 50, C_SECTION, stroke=C_AMBER, sw=1.5)
text(750, Y1+121, "Marshrutizatsiya (gateway)", C_AMBER, fs=13, anchor="middle", bold=True)
text(750, Y1+140, "Opredelyaet: profil agenta / topik / platformu / otpravitelya / tip zadachi", C_SUB, fs=10, anchor="middle")

# ===================================================================
# SECTION 2: SYSTEM PROMPT ASSEMBLY
# ===================================================================
Y2 = 260
rect(40, Y2, 1200, 830, C_BG, dash="6,3", stroke=C_STABLE, sw=2)
text(60, Y2+22, "[2] SBORKA SISTEMNOGO PROMPTA (build_system_prompt_parts)", C_ACCENT, fs=14, bold=True)
text(1060, Y2+22, "keshiruetsya na sessiyu", C_SUB, fs=10, anchor="end")

# ----- STABLE Column -----
rect(60, Y2+38, 340, 740, C_STABLE, stroke=C_ACCENT, sw=1)
text(230, Y2+57, "STABLE - Bazovye direktivy (neizmenny v sessii)", C_ACCENT, fs=11, anchor="middle", bold=True)

stable = [
    "(1) SOUL.md / Agent Identity",
    "(2) Hermes Help Guidance",
    "(3) Task Completion Guidance",
    "(4) Parallel Tool Call Guidance",
    "(5) Tool-specific guidance (memory/skills)",
    "(6) Computer Use Guidance",
    "(7) Nous Subscription Prompt",
    "(8) Tool-Use Enforcement",
    "(9) Model-family guidance (GPT/Gemini...)",
    "(10) Skills Index Prompt",
    "(11) Environment Hints",
    "(12) Coding Posture Blocks",
    "(13) Python Environment Probe",
    "(14) Active Profile Hint",
    "(15) Platform Hint",
]

for i, name in enumerate(stable):
    y = Y2 + 78 + i * 45
    rect(70, y, 320, 38, "#162a4a", stroke=C_ACCENT, sw=1)
    text(80, y+22, name, fs=10)
    # gate indicator
    rect(70, y, 4, 38, C_GATE, sw=0, rx=2)
    text(376, y+12, "G", C_AMBER, fs=8, anchor="end")

# Source info for stable
y_src = Y2 + 78
srcs = [
    "~/.hermes/SOUL.md",
    "konstanta",
    "config: task_completion_guidance",
    "config: parallel_tool_call",
    "po imeni instrumenta",
    "pri computer_use v toolkit",
    "podpiska Nous",
    "config: tool_use_enforcement",
    "po modeli (regex)",
    "~/.hermes/skills/*.md",
    "OS/lokalny backend",
    "pri code-srede",
    "python/pip/uv status",
    "~/.hermes/profiles/<name>",
    "Telegram/CLI/API",
]
for i, src in enumerate(srcs):
    y = Y2 + 78 + i * 45
    text(376, y+32, src, C_SUB, fs=8, anchor="end")

# ----- CONTEXT Column -----
XC = 430
rect(XC, Y2+38, 340, 190, C_CONTEXT, stroke="#a855f7", sw=1)
text(XC+170, Y2+57, "CONTEXT - Kontekstnye fayly", "#a855f7", fs=11, anchor="middle", bold=True)

ctx = [
    ("Caller system_message", "iz gateway/CLI"),
    ("AGENTS.md / agents.md", "koren proekta"),
    ("CLAUDE.md / claude.md", "koren proekta"),
    (".cursorrules + .cursor/rules/*.mdc", "koren proekta"),
    (".hermes.md / HERMES.md", "git root (walk up)"),
    ("Prioritet: .hermes.md > AGENTS.md > .cursor", "scanner order"),
]
for i, (name, src) in enumerate(ctx):
    y = Y2 + 78 + i * 30
    rect(XC+10, y, 320, 26, "#2a1540", stroke="#a855f7", sw=1)
    text(XC+18, y+11, name, fs=9, bold=True)
    text(XC+18, y+22, src, C_SUB, fs=8)

# ----- VOLATILE Column -----
XV = 800
rect(XV, Y2+38, 400, 190, C_VOLATILE, stroke=C_GREEN, sw=1)
text(XV+200, Y2+57, "VOLATILE - Pamyat i metadannye", C_GREEN, fs=11, anchor="middle", bold=True)

vol = [
    ("[M] Memory Snapshot (MEMORY.md)", "memory_tool.py slepok"),
    ("[U] User Profile (USER.md)", "memory_tool.py slepok"),
    ("External Memory Provider", "plagin/ACP"),
    ("[C] Timestamp (data, bez minut)", "hermes_time.now()"),
    ("Session ID + Model + Provider", "identifikatory sessii"),
]
for i, (name, src) in enumerate(vol):
    y = Y2 + 78 + i * 28
    rect(XV+10, y, 380, 24, "#143024", stroke=C_GREEN, sw=1)
    text(XV+18, y+10, name, fs=9, bold=True)
    text(XV+18, y+21, src, C_SUB, fs=8)

# ----- Skills Deep Dive -----
y_sk = Y2 + 240
rect(430, y_sk, 770, 200, C_SECTION, stroke=C_ACCENT, sw=1, dash="4,2")
text(450, y_sk+20, "Skills Index - kak podklyuchayutsya skilly", C_ACCENT, fs=12, bold=True)

sk_steps = [
    ("[1] Skanirovanie", "~/.hermes/skills/ + skills.external_dirs (vse *.md)"),
    ("[2] Dvukhurovnevy kesh", "in-process LRU + .skills_prompt_snapshot.json"),
    ("[3] Filtratsiya", "platforma / okruzhenie / disabled / conditions"),
    ("[4] Rendering", "build_skills_system_prompt() v prompt_builder.py:1354"),
    ("[5] Vstraivanie v STABLE", "kak Skills Index Prompt (blok 1.10)"),
]
for i, (step, desc) in enumerate(sk_steps):
    y = y_sk + 28 + i * 32
    rect(450, y, 730, 28, "#1e293b", stroke=C_ARROW, sw=1)
    text(460, y+11, step, fs=10, bold=True)
    text(460, y+22, desc, C_SUB, fs=9)

# ----- Config & conditionality -----
y_cfg = y_sk + 200
rect(430, y_cfg, 770, 170, C_SECTION, stroke=C_AMBER, sw=1, dash="4,2")
text(450, y_cfg+20, "Usloviya vklyucheniya blokov (Gates)", C_AMBER, fs=12, bold=True)

gates = [
    ("Gate cherez config.yaml", "agent.* parametry (task_completion, memory_enabled...)"),
    ("Gate cherez nalichie instrumenta", "valid_tool_names soderzhit imya (memory, skills_list...)"),
    ("Gate cherez model (regex)", "sovpadenie s shablonom: gpt|gemini|grok|deepseek|qwen..."),
    ("Gate cherez provaydera", "alternativnye bloki dlya Alibaba, Google, OpenAI"),
    ("Gate cherez okruzhenie", "lokalny vs udalenny backend, coding-snapshot, WSL"),
]
for i, (name, desc) in enumerate(gates):
    y = y_cfg + 28 + i * 28
    rect(450, y, 730, 24, "#1e293b", stroke=C_ARROW, sw=1)
    text(460, y+9, name, fs=10, bold=True)
    text(460, y+20, desc, C_SUB, fs=8)

# ===================================================================
# SECTION 3: FULL REQUEST
# ===================================================================
Y3 = Y2 + 840
rect(40, Y3, 1200, 110, C_BG, dash="6,3", stroke=C_LLM, sw=2)
text(60, Y3+22, "[3] FORMIROVANIE POLNOGO ZAPROSA -> LLM", C_GREEN, fs=14, bold=True)

rect(70, Y3+35, 340, 30, C_STABLE, stroke=C_ACCENT, sw=1)
text(240, Y3+54, "SYSTEM (stable + context + volatile)", C_TEXT, fs=10, anchor="middle")

text(420, Y3+52, "+", C_ACCENT, fs=18, anchor="middle")

rect(440, Y3+35, 260, 30, "#2d1b4e", stroke="#a855f7", sw=1)
text(570, Y3+54, "History (istoriya chata)", C_TEXT, fs=10, anchor="middle")

text(710, Y3+52, "+", C_ACCENT, fs=18, anchor="middle")

rect(730, Y3+35, 260, 30, "#1a3b2a", stroke=C_GREEN, sw=1)
text(860, Y3+54, "USER (vkhodnoe soobshchenie)", C_TEXT, fs=10, anchor="middle")

arrow(860, Y3+68, 860, Y3+95)
text(860, Y3+108, "Ephemeral system_prompt (optional, na urovne API-vyzova)", C_SUB, fs=10, anchor="middle")

# ===================================================================
# SECTION 4: LLM
# ===================================================================
Y4 = Y3 + 120
rect(40, Y4, 1200, 130, C_BG, dash="6,3", stroke=C_LLM, sw=2)
text(60, Y4+22, "[4] LLM - Ispolnenie cherez provaydera", C_ACCENT, fs=14, bold=True)

block(70, Y4+35, 270, 55, C_LLM, ["OpenAI-sovmestimyy API", "vybranny provayder"])
block(360, Y4+35, 270, 55, C_LLM, ["Failover: rewrite_prompt_", "model_identity()"])
block(650, Y4+35, 270, 55, C_LLM, ["Streaming / Non-streaming", "konfiguratsiya"])
block(940, Y4+35, 270, 55, C_LLM, ["Tool calls -> execution", "parsing + validatsiya"])

# ===================================================================
# SECTION 5: OUTPUT
# ===================================================================
Y5 = Y4 + 135
rect(40, Y5, 1200, 150, C_BG, dash="6,3", stroke=C_OUTPUT, sw=2)
text(60, Y5+22, "[5] VYKHOD - Otvet polzovatelyu + pobochnye effekty", C_ROSE, fs=14, bold=True)

block(70, Y5+35, 210, 55, C_OUTPUT, ["Tekstovy otvet", "polzovatelyu"])
block(300, Y5+35, 210, 55, C_OUTPUT, ["Rezultaty", "instrumentov"])
block(530, Y5+35, 210, 55, C_OUTPUT, ["Side-effekty", "fayly/cron/deploy"])
block(760, Y5+35, 210, 55, C_OUTPUT, ["Obnovlenie pamyati", "MEMORY.md / USER.md"])
block(990, Y5+35, 210, 55, C_OUTPUT, ["Cron zadachi", "fonovye zadaniya"])

# ===================================================================
# LEGEND
# ===================================================================
YL = Y5 + 175
rect(40, YL, 1200, 100, C_SECTION)
text(60, YL+22, "Uslovnye oboznacheniya:", C_ACCENT, fs=12, bold=True)

leg_items = [
    (C_STABLE, "STABLE - bazovye direktivy"),
    (C_CONTEXT, "CONTEXT - proekt-spetsifichnye fayly"),
    (C_VOLATILE, "VOLATILE - pamyat/metadannye"),
    (C_INPUT, "Vkhodnye kanaly"),
    (C_LLM, "LLM ispolnenie"),
    (C_OUTPUT, "Vykhodnye kanaly"),
]
for i, (clr, lbl) in enumerate(leg_items):
    x = 60 + i * 205
    rect(x, YL+30, 16, 16, clr)
    text(x+22, YL+42, lbl, fs=10)

rect(60, YL+54, 16, 16, C_GATE)
text(82, YL+66, "[G] Gate - uslovie vklyucheniya bloka (config / flag / nalichie instrumenta)", fs=10)

# + main flow arrows
text(20, Y2+840, "Potok:", C_ACCENT, fs=12, bold=True)

# Flow steps
steps_y = [Y1+170, Y2+10, Y2+850, Y4+10, Y5+10]
step_labels = ["1 Gateway", "2 System Prompt", "3 Full Request", "4 LLM", "5 Output"]
for sy, lbl in zip(steps_y, step_labels):
    rect(8, sy-6, 22, 16, C_SECTION, stroke=C_ACCENT, sw=1, rx=4)
    text(19, sy+6, lbl[0], C_ACCENT, fs=9, anchor="middle")

p('</svg>')

out = '\n'.join(parts)
os.makedirs("/opt/data/schemes", exist_ok=True)
path = "/opt/data/schemes/hermes-prompt-pipeline.svg"

with open(path, 'w', encoding='utf-8') as f:
    f.write(out)

print(f"SVG written: {path}")
print(f"Size: {os.path.getsize(path)} bytes")
print(f"Lines: {len(parts)}")
