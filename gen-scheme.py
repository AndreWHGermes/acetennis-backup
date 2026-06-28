#!/usr/bin/env python3
"""Generate SVG scheme of Hermes Agent prompt assembly pipeline. White bg, Russian."""

import os, textwrap

W, H = 1400, 2600
BG = "#ffffff"
BORDER = "#cbd5e1"

C_SYSTEM = "#2563eb"
C_USER = "#059669"
C_CONTROL = "#d97706"
C_EXTERNAL = "#7c3aed"
C_OUTPUT = "#dc2626"
C_TEAL = "#0891b2"

T_MAIN = "#1e293b"
T_SUB = "#64748b"
T_LIGHT = "#94a3b8"

B_INPUT = "#eff6ff"
B_STABLE = "#e0e7ff"
B_CONTEXT = "#f3e8ff"
B_VOLATILE = "#ecfdf5"
B_OUT = "#fee2e2"
B_GATE = "#fef9c3"
B_SKILLS = "#fff7ed"
B_AGENT = "#eef2ff"

L = []  # lines buffer
def a(s): L.append(s)

def rx(x, y, w, h, fill, stroke=BORDER, sw=1, r=6, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

def tx(x, y, txt, fill=T_MAIN, fs=12, anchor="start", bold=False):
    fw = ' font-weight="bold"' if bold else ""
    safe = txt.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
    a(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{fill}" font-family="Arial,sans-serif" font-size="{fs}"{fw}>{safe}</text>')

def blk(x, y, w, h, bg, lines, stroke=BORDER, sw=1, fs=11):
    rx(x, y, w, h, bg, stroke, sw)
    if isinstance(lines, str): lines = [lines]
    n = len(lines)
    lh = fs + 3
    total = n * lh
    sy = y + (h - total)//2
    for i, ln in enumerate(lines):
        tx(x+8, sy + i*lh + fs - 2, ln, fs=fs)

def tg(x, y, txt, color):
    a(f'<rect x="{x}" y="{y}" width="{len(txt)*6+12}" height="16" rx="3" fill="{color}"/>')
    a(f'<text x="{x+6}" y="{y+12}" fill="white" font-family="Arial,sans-serif" font-size="9" font-weight="bold">{txt}</text>')

def ar(x1, y1, x2, y2, label="", color=C_SYSTEM, dash=""):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    marker_id = f"ah-{color[1:]}"
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="2" marker-end="url(#{marker_id})"{ds}/>')
    if label:
        mx, my = (x1+x2)//2, (y1+y2)//2
        tx(mx, my-8, label, T_SUB, fs=9, anchor="middle")

# Gen markers
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
a('<defs>')
for c in [C_SYSTEM, C_USER, C_CONTROL, C_EXTERNAL, C_OUTPUT]:
    a(f'<marker id="ah-{c[1:]}" markerWidth="10" markerHeight="7" refX="10" refY="3.5" orient="auto"><polygon points="0 0,10 3.5,0 7" fill="{c}"/></marker>')
a('</defs>')

rx(0, 0, W, H, BG, sw=0)

# ============ HEADER: AGENT CARD ============
rx(30, 20, 1340, 120, B_AGENT, C_SYSTEM, 2)
tx(50, 50, "Hermes Agent", C_SYSTEM, 22, bold=True)
tx(50, 74, "AI-assistent dlya avtomatizatsii i razrabotki", T_SUB, 14)
tx(50, 94, "Dolzhnost: Sistemnyy orkestrator i ispolnitelnyy agent", T_MAIN, 12)

# Info card
rx(550, 35, 400, 90, "white", C_SYSTEM, 1)
tx(565, 55, "Klyuchevye kharakteristiki:", C_SYSTEM, 11, bold=True)
tx(565, 73, "* Sobiraet kontekst iz 3 urovney (STABLE/CONTEXT/VOLATILE)", T_MAIN, 10)
tx(565, 88, "* Primnyaet Gates-filtry dlya aktivatsii blokov", T_MAIN, 10)
tx(565, 103, "* Keshiruet prompt na vsyu sessiyu (bayt-stabilnost)", T_MAIN, 10)

# Legend
rx(1020, 35, 320, 90, "#f0fdf4", C_USER, 1)
tx(1035, 55, "Logicheskie potoki:", C_USER, 11, bold=True)
tx(1035, 73, "Sinii = sborka prompta", T_MAIN, 9)
tx(1035, 88, "Zelenyy = polzovatelskiy potok", T_MAIN, 9)
tx(1035, 103, "Oranzhevyy = config/upravlenie", T_MAIN, 9)
tx(1035, 118, "Fioletovyy = vneshnie kanaly", T_MAIN, 9)

# ============ SEC 1: INPUT ============
Y1 = 165
rx(30, Y1, 1340, 130, B_INPUT, C_USER, 2)
tx(50, Y1+28, "1  VKHOD - Zapros polzovatelya postupayet iz raznykh kanalov", C_USER, 15, bold=True)

inputs = [
    (50, "Telegram", "chaty, gruppy, topiki"),
    (230, "CLI / Terminal", "neposredstvennyy vvod"),
    (410, "API / HTTP", "vneshnie sistemy"),
    (590, "Cron", "avtomaticheskie zadachi"),
    (770, "Delegation", "delegatsiya ot drugikh agentov"),
    (950, "MCP / Pluginy", "vneshnie integratsii"),
]
for ix, title, desc in inputs:
    blk(ix, Y1+50, 160, 35, B_INPUT, [title, desc], C_USER, fs=9)

# Router
rx(420, Y1+95, 560, 50, "#fefce8", C_CONTROL, 1.5)
tx(700, Y1+117, "Marshrutizator (Gateway)", C_CONTROL, 13, anchor="middle", bold=True)
tx(700, Y1+137, "Opredelyaet: profil agenta | topik | platformu | otpravitelya | tip zadachi", T_SUB, 10, anchor="middle")

ar(700, Y1+85, 700, Y1+95, "", C_USER)

# ============ SEC 2: SYSTEM PROMPT ============
Y2 = 315
SECTION_BG = "#f8fafc"
rx(30, Y2, 1340, 900, SECTION_BG, C_SYSTEM, 2)
tx(50, Y2+28, "2  SBORKA SISTEMNOGO PROMPTA (build_system_prompt_parts)", C_SYSTEM, 15, bold=True)
tg(50, Y2+36, "system_prompt.py", C_SYSTEM)
tx(1200, Y2+30, "Keshiruetsya na vsyu sessiyu -> prefix-cache LLM", T_SUB, 10, anchor="end")

# Comment
rx(1010, Y2+45, 330, 65, "#fffbeb", C_CONTROL, 1)
tx(1020, Y2+62, "Kommentariy:", C_CONTROL, 10, bold=True)
tx(1020, Y2+78, "Kazhdyy blok v STABLE imeet uslovie", T_MAIN, 10)
tx(1020, Y2+93, "vklyucheniya (Gate). Yesli uslovie ne", T_MAIN, 10)
tx(1020, Y2+105, "vypolneno - blok propuskayetsya", T_MAIN, 10)

# ---- STABLE ----
X_S, W_S, Y_S, H_S = 50, 360, Y2+50, 795
rx(X_S, Y_S, W_S, H_S, B_STABLE, C_SYSTEM, 1)
tx(X_S+10, Y_S+22, "STABLE - Bazovye direktivy", C_SYSTEM, 12, bold=True)
tx(X_S+10, Y_S+36, "Sobiravutsya odin raz, ne menyayutsya v sessii", T_SUB, 9)

stable = [
    "1. SOUL.md - identichnost agenta",
    "2. Hermes Help Guidance",
    "3. Task Completion Guidance",
    "4. Parallel Tool Call Guidance",
    "5. Tool-specific guidance",
    "6. Computer Use Guidance",
    "7. Nous Subscription",
    "8. Tool-Use Enforcement",
    "9. Model-family guidance",
    "10. Skills Index Prompt",
    "11. Environment Hints",
    "12. Coding Posture Blocks",
    "13. Python Env Probe",
    "14. Active Profile Hint",
    "15. Platform Hint",
    "16. Alibaba workaround",
]
srcs = [
    "~/.hermes/SOUL.md", "konstanta", "config: task_completion_guidance",
    "config: parallel_tool_call", "po tipu instrumenta", "pri computer_use",
    "podpiska Nous", "config: tool_use_enforcement", "match regex",
    "~/.hermes/skills/*.md", "OS / lokalnyy bek", "pri code-srede",
    "python/pip/uv", "profile name", "Telegram/CLI/API", "provider=alibaba",
]
for i, (nm, src) in enumerate(zip(stable, srcs)):
    y = Y_S + 50 + i*45
    rx(X_S+8, y, 344, 38, "#dbeafe", C_SYSTEM, 1)
    tx(X_S+18, y+15, nm, T_MAIN, 10, bold=True)
    tx(X_S+18, y+30, "Istochnik: " + src, T_SUB, 8)
    rx(X_S+8, y, 4, 38, C_CONTROL, sw=0, r=2)
    tx(X_S+345, y+12, "G", C_CONTROL, 8, anchor="end")

# ---- CONTEXT ----
X_C, W_C, Y_C, H_C = 450, 400, Y_S, 280
rx(X_C, Y_C, W_C, H_C, B_CONTEXT, C_EXTERNAL, 1)
tx(X_C+10, Y_C+22, "CONTEXT - Kontekstnye fayly proekta", C_EXTERNAL, 12, bold=True)
tx(X_C+10, Y_C+36, "Skanyruyutsya v korne proekta, pervyy naydennyy pobezhdayet", T_SUB, 9)

ctx = [
    ("Caller system_message", "iz gateway / CLI / API"),
    ("AGENTS.md / agents.md", "koren proekta"),
    ("CLAUDE.md / claude.md", "koren proekta"),
    (".cursorrules + .cursor/rules/*.mdc", "koren proekta"),
    (".hermes.md / HERMES.md", "git root (walk up)"),
    ("Prioritet poiska", ".hermes.md > AGENTS > CLAUDE > .cursor"),
]
for i, (nm, src) in enumerate(ctx):
    y = Y_C + 50 + i*34
    rx(X_C+8, y, 384, 28, "#ede9fe", C_EXTERNAL, 1)
    tx(X_C+16, y+11, nm, T_MAIN, 9, bold=True)
    tx(X_C+16, y+22, src, T_SUB, 8)

# ---- VOLATILE ----
X_V, W_V = 890, 440
rx(X_V, Y_C, W_V, H_C, B_VOLATILE, C_USER, 1)
tx(X_V+10, Y_C+22, "VOLATILE - Pamyat, metadannye, vneshnie provaydery", C_USER, 12, bold=True)
tx(X_V+10, Y_C+36, "Slepki na start sessii, fiksiruyutsya vnutri odnov", T_SUB, 9)

vol = [
    ("MEMORY.md", "MemoryStore.format_for_system_prompt() + slepok iz SQLite"),
    ("USER.md - profil polzovatelya", "iz memory_tool.py: predpochteniya / kontekst"),
    ("External Memory Provider", "plagin / ACP - vneshnyaya pamyat"),
    ("Timestamp (data, bez minut)", "hermes_time.now() - bayt-stabilnost"),
    ("Session ID + Model + Provider", "konfiguratsiya sessii - identifikatsiya"),
]
for i, (nm, src) in enumerate(vol):
    y = Y_C + 50 + i*42
    rx(X_V+8, y, 424, 36, "#d1fae5", C_USER, 1)
    tx(X_V+16, y+10, nm, T_MAIN, 9, bold=True)
    tx(X_V+16, y+21, src, T_SUB, 8)

# ---- SKILLS DEEP DIVE ----
Y_SK = Y_C + H_C + 15
rx(X_C, Y_SK, W_C+W_V+20, 195, B_SKILLS, C_CONTROL, 1, dash="6,3")
tx(X_C+10, Y_SK+22, "Detalizatsiya: Skills Index (build_skills_system_prompt)", C_CONTROL, 12, bold=True)

sk = [
    ("1", "Skanirovanie", "~/.hermes/skills/ + skills.external_dirs"),
    ("2", "Keshirovanie", "in-process LRU + .skills_prompt_snapshot.json"),
    ("3", "Filtratsiya", "platforma / okruzhenie / disabled / conditions"),
    ("4", "Rendering", "build_skills_system_prompt() v prompt_builder.py:1354"),
    ("5", "Vstraivanie", "v STABLE kak Skills Index Prompt (blok 10)"),
]
for i, (num, title, desc) in enumerate(sk):
    y = Y_SK + 32 + i*30
    rx(X_C+8, y, 813, 26, "#fff7ed", C_CONTROL, 1)
    tx(X_C+20, y+10, num + ". " + title, T_MAIN, 10, bold=True)
    tx(X_C+170, y+10, desc, T_SUB, 9)

# ---- GATES ----
Y_GT = Y_SK + 195 + 10
rx(X_C, Y_GT, W_C+W_V+20, 175, "#fefce8", C_CONTROL, 1)
tx(X_C+10, Y_GT+22, "Detalizatsiya: Gates - usloviya vklyucheniya blokov", C_CONTROL, 12, bold=True)

gates = [
    ("config.yaml", "agent.* parametry", "task_completion, parallel_tool_call, memory_enabled..."),
    ("Nalichie instrumenta", "valid_tool_names", "memory, skills_list, computer_use..."),
    ("Regex po modeli", "TOOL_USE_ENFORCEMENT_MODELS", "gpt|gemini|grok|deepseek|qwen|glm..."),
    ("Provayder", "agent.provider", "alibaba / google / openai / custom"),
    ("Okruzhenie", "backend + platform", "lokalny / udalenny, coding snapshot, WSL"),
]
for i, (nm, cond, ex) in enumerate(gates):
    y = Y_GT + 32 + i*27
    rx(X_C+8, y, 813, 23, "#fefce8", C_CONTROL, 1)
    tx(X_C+18, y+9, nm, T_MAIN, 10, bold=True)
    tx(X_C+220, y+9, cond, T_SUB, 9)
    tx(X_C+440, y+9, "Primer: " + ex, T_SUB, 8)

# ============ SEC 3: FULL REQUEST ============
Y3 = Y2 + 905
rx(30, Y3, 1340, 120, "#f0fdf4", C_USER, 2)
tx(50, Y3+28, "3  FORMIROVANIE POLNOGO ZAPROSA K LLM", C_USER, 15, bold=True)

rx(60, Y3+45, 340, 40, B_STABLE, C_SYSTEM, 1)
tx(230, Y3+68, "SYSTEM (stable + context + volatile)", T_MAIN, 11, anchor="middle")

rx(430, Y3+45, 260, 40, B_CONTEXT, C_EXTERNAL, 1)
tx(560, Y3+68, "History (istoriya chata)", T_MAIN, 11, anchor="middle")

rx(720, Y3+45, 260, 40, B_VOLATILE, C_USER, 1)
tx(850, Y3+68, "USER (vkhodnoye soobshcheniye)", T_MAIN, 11, anchor="middle")

tx(415, Y3+68, "+", C_SYSTEM, 20, anchor="middle")
tx(705, Y3+68, "+", C_SYSTEM, 20, anchor="middle")

tx(1000, Y3+58, "Dopolnitelno:", T_SUB, 10)
rx(1000, Y3+65, 310, 25, "#fef3c7", C_CONTROL, 1)
tx(1155, Y3+83, "Ephemeral system_prompt (opts.)", T_MAIN, 10, anchor="middle")

tx(70, Y3+108, "Kommentariy: Vse 3 chasti soyedinyayutsya cherez newline. K keshirovannomu SYSTEM kazhdyy raund dobavlyayutsya novyy USER i History.", T_SUB, 9)

# ============ SEC 4: LLM EXECUTION ============
Y4 = Y3 + 130
rx(30, Y4, 1340, 130, "#eff6ff", C_EXTERNAL, 2)
tx(50, Y4+28, "4  ISPOLNENIYE V LLM CHEREZ PROVAYDERA", C_EXTERNAL, 15, bold=True)

llm = [
    (60, "OpenAI-sovmestimyy API", "provayder iz konfiga"),
    (310, "Failover", "rewrite_prompt_model_identity()"),
    (560, "Streaming / Non-streaming", "potok / polnyy otvet"),
    (810, "Tool calls -> execution", "parsing + validatsiya + zapusk"),
    (1060, "Prefix caching", "bayt-stabilnost"),
]
for ix, title, desc in llm:
    rx(ix, Y4+45, 220, 50, "#dbeafe", C_EXTERNAL, 1)
    tx(ix+8, Y4+62, title, T_MAIN, 10, bold=True)
    tx(ix+8, Y4+82, desc, T_SUB, 9)

tx(70, Y4+117, "Kommentariy: Pri smene provaydera vyzyvaetsya rewrite_prompt_model_identity() - zamenyayet stroki Model/Provider pryamo v kesh, bez peresborki vsego prompta.", T_SUB, 9)

# ============ SEC 5: OUTPUT ============
Y5 = Y4 + 140
rx(30, Y5, 1340, 180, B_OUT, C_OUTPUT, 2)
tx(50, Y5+28, "5  VYKHOD - Otvet polzovatelyu + pobochnye effekty", C_OUTPUT, 15, bold=True)

out = [
    (60, "Tekstovyy otvet", "v chat polzovatelya"),
    (230, "Rezultaty instrumentov", "terminal / browser / file"),
    (400, "Side-effekty", "fayly / cron / deploy"),
    (570, "Obnovlenie pamyati", "MEMORY.md / USER.md"),
    (740, "Cron zadachi", "fonovye zadaniya"),
    (910, "Delegatsiya dalshe", "podagenty"),
]
for ix, title, desc in out:
    rx(ix, Y5+45, 160, 45, "#fff5f5", C_OUTPUT, 1)
    tx(ix+8, Y5+62, title, T_MAIN, 10, bold=True)
    tx(ix+8, Y5+80, desc, T_SUB, 9)

tx(60, Y5+105, "Obratnaya svyaz:", T_SUB, 10, bold=True)
tx(60, Y5+122, "* Pamyat (MEMORY.md / USER.md) obnovlyayetsya i budet podkhvachena v sleduyushchey sessii", T_SUB, 10)
tx(60, Y5+138, "* Pri szhatii konteksta (context_compressor) - kesh prompta invalidiruyetsya", T_SUB, 10)
tx(60, Y5+154, "* Cron i Delegation zapuskayut novye sessii s novoy sborkoy prompta", T_SUB, 10)

# ============ MAIN FLOW ARROWS ============
ar(700, Y1+130, 700, Y1+165, "", C_USER)
ar(700, Y2+900, 700, Y2+905, "", C_SYSTEM)
ar(700, Y3+120, 700, Y3+130, "", C_USER)
ar(700, Y4+130, 700, Y4+140, "", C_EXTERNAL)

# Horizontal connections between columns
ar(X_S+W_S, Y2+450, X_C, Y2+450, "Stroki prosto skleivayutsya cherez newline", C_SYSTEM, "6,3")
ar(X_C+W_C, Y2+450, X_V, Y2+450, "", C_SYSTEM, "6,3")

# ============ FOOTER ============
YF = Y5 + 195
rx(30, YF, 1340, 80, "#f8fafc", BORDER, 1)
tx(50, YF+22, "Istochniki dannykh dlya skhemy:", C_SYSTEM, 11, bold=True)

srcs = [
    "/opt/hermes/agent/system_prompt.py (orkestrator sborki)",
    "/opt/hermes/agent/prompt_builder.py (konstanty, zagruzchiki)",
    "/opt/hermes/agent/context_compressor.py (invalidatsiya kesha)",
    "/opt/hermes/tools/memory_tool.py (slepki pamyati)",
]
for i, s in enumerate(srcs):
    col, row = i % 2, i // 2
    tx(50 + col*680, YF+40 + row*18, "* " + s, T_SUB, 9)

tx(50, YF+76, "Data sbora: 27 iyunya 2026 g.", T_LIGHT, 9)

a('</svg>')

out = '\n'.join(L)
os.makedirs("/opt/data/schemes", exist_ok=True)
path = "/opt/data/schemes/hermes-prompt-pipeline-white.svg"
with open(path, 'w', encoding='utf-8') as f:
    f.write(out)
print(f"Written: {path}")
print(f"Size: {os.path.getsize(path)} bytes")
print(f"Lines: {len(L)}")
