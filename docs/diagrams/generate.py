"""Generate backend-pipeline.excalidraw (monochrome, one canvas). Run: python generate.py backend-pipeline.excalidraw
Render: npx -y mcp-excalidraw-server render backend-pipeline.excalidraw --out backend-pipeline.png"""
import json, random, sys, textwrap

OUT = sys.argv[1]
INK, MUTED, PAPER, ZONE = "#1e1e1e", "#868e96", "#ffffff", "#f8f9fa"
SANS, MONO = 2, 3
els = []
rnd = random.Random(7)


def base(id, type, x, y, w, h, **kw):
    e = {"id": id, "type": type, "x": x, "y": y, "width": w, "height": h, "angle": 0,
         "strokeColor": INK, "backgroundColor": "transparent", "fillStyle": "solid", "strokeWidth": 1,
         "strokeStyle": "solid", "roughness": 0, "opacity": 100, "groupIds": [], "frameId": None,
         "roundness": None, "seed": rnd.randint(1, 2**31), "version": 1, "versionNonce": rnd.randint(1, 2**31),
         "isDeleted": False, "boundElements": [], "updated": 1, "link": None, "locked": False}
    e.update(kw)
    els.append(e)
    return e


def lines_h(text, size):
    return len(text.split("\n")) * size * 1.25


def text(id, x, y, s, size=16, font=SANS, w=None, color=INK, align="left", container=None, h=None):
    h = h or lines_h(s, size)
    w = w or max(len(l) for l in s.split("\n")) * size * (0.6 if font == MONO else 0.55)
    return base(id, "text", x, y, w, h, strokeColor=color, text=s, originalText=s, fontSize=size,
                fontFamily=font, textAlign=align, verticalAlign="middle" if container else "top",
                containerId=container, autoResize=True, lineHeight=1.25)


def box(id, x, y, w, h, label=None, size=16, font=SANS, align="center", bold=False, dashed=False, fill=PAPER, pad=14):
    r = base(id, "rectangle", x, y, w, h, backgroundColor=fill, strokeWidth=3 if bold else 1,
             strokeStyle="dashed" if dashed else "solid", roundness={"type": 3})
    if label:
        th = lines_h(label, size)
        t = text(id + "-t", x + pad, y + (h - th) / 2, label, size, font, w=w - 2 * pad, align=align, container=id)
        r["boundElements"].append({"id": t["id"], "type": "text"})
    return r


def zone(id, x, y, w, h, title, tx=None):
    base(id, "rectangle", x, y, w, h, backgroundColor=ZONE, strokeColor=MUTED, strokeStyle="dashed",
         roundness={"type": 3})
    text(id + "-title", tx or x + 24, y + 18, title, 20, SANS, color=INK)


def arrow(id, pts, start=None, end=None, dashed=False, color=INK, head="arrow"):
    x0, y0 = pts[0]
    rel = [[px - x0, py - y0] for px, py in pts]
    xs, ys = [p[0] for p in rel], [p[1] for p in rel]
    a = base(id, "arrow", x0, y0, max(xs) - min(xs), max(ys) - min(ys), strokeColor=color,
             strokeStyle="dashed" if dashed else "solid", strokeWidth=1.5, points=rel, lastCommittedPoint=None,
             startArrowhead=None, endArrowhead=head, elbowed=False,
             startBinding={"elementId": start, "focus": 0, "gap": 4} if start else None,
             endBinding={"elementId": end, "focus": 0, "gap": 4} if end else None)
    for target in (start, end):
        if target:
            next(e for e in els if e["id"] == target)["boundElements"].append({"id": id, "type": "arrow"})
    return a


def bullets(items, width=44):
    out = []
    for it in items:
        out += textwrap.wrap(it, width, initial_indent="• ", subsequent_indent="   ")
    return "\n".join(out)


# ---------------------------------------------------------------- layout grid
X0, COLW, GAP = 80, 400, 40
col = lambda i: X0 + i * (COLW + GAP)
RIGHT = col(6) + COLW
FULLW = RIGHT - X0

# ---------------------------------------------------------------- title
text("title", X0, 40, "AI Atlas India — Content Engine: the backend pipeline", 40, SANS)
text("subtitle", X0, 100, "api/ · FastAPI (Python 3.13) on Vercel · Neon Postgres · every arrow is a real call in the code. "
     "Thick border = a person decides. Dashed = outside service.", 18, SANS, color=MUTED)

# ---------------------------------------------------------------- 1. callers
y = 160
zone("z-callers", X0 - 30, y, FULLW + 60, 230, "1   Who calls the API")
callers = [
    ("c-admin", "Admin screens (web/app/admin)\nNext.js Server Actions\nAuthorization: Bearer CRON_SECRET\nsigned login cookie in front (proxy.ts)", False),
    ("c-cron", "Scheduler (.github/workflows/jobs.yml)\nevery 30 min → POST /jobs/social\ndaily 06:00 IST → /jobs/collect, /jobs/rank\nsame Bearer CRON_SECRET", False),
    ("c-expert", "Expert's browser (web /review/<code>)\none-time link code in the URL\n+ personal code in X-Expert-Code\nno password, noindex", True),
    ("c-public", "Public site + web/proxy.ts\nGET /pages, /pages/{slug} (render answers)\nPOST /hits for AI crawlers and\nAI-assistant visits (waitUntil)", False),
]
cw = (FULLW - 3 * 40) / 4
for i, (cid, label, human) in enumerate(callers):
    box(cid, X0 + i * (cw + 40), y + 64, cw, 130, label, 16, bold=human)

# ---------------------------------------------------------------- 2. gate
y = 440
zone("z-gate", X0 - 30, y, FULLW + 60, 180, "2   API gate · api/main.py")
gw = (FULLW - 40) / 2
box("g-secret", X0, y + 60, gw, 90,
    "6 routers + GET /health · core/auth.py · require_secret()\nBearer CRON_SECRET on every admin route and every /jobs/* route  →  else 401", 16)
box("g-public", X0 + gw + 40, y + 60, gw, 90,
    "Public routes: GET /pages, /pages/{slug}, /experts, /health\n/review/{code}: sha256(code) must match + assigned expert's code  →  else 403 / 410", 16)
for i, cid in enumerate(["c-admin", "c-cron", "c-expert", "c-public"]):
    cx = X0 + i * (cw + 40) + cw / 2
    target = "g-secret" if i < 2 else "g-public"
    arrow(f"a-c{i}", [[cx, 160 + 64 + 130 + 4], [cx, y + 60 - 4]], cid, target)

# ---------------------------------------------------------------- 3. pipeline
y = 680
STAGES = [
    dict(id="s1", head="1 · COLLECT + RANK\nquestions/ · Level 2", human=False,
         eps="POST /jobs/collect\nPOST /jobs/rank\nGET  /questions\nPOST /questions/{id}/select",
         steps=["collect(): each source in the SOURCES registry fetches; INSERT … ON CONFLICT (source_url) skips known ones; max 20 new a run",
                "rank(): unranked questions in batches → llm(best, json) + prompts/rank.txt → parse_ranking() → score, reason, merged_into",
                "select: a person picks one → check_move new → selected"],
         foot="uses  llm() · get_json() · check_move()\nwrites  questions"),
    dict(id="s2", head="2 · DRAFT\ndrafts/ · Level 3", human=False,
         eps="POST /questions/{id}/draft\n     {source_urls, source_texts}\nGET  /drafts\nGET  /drafts/{id}",
         steps=["sources.gather(): fetch_text() (https only) → html_to_text(), or pasted page text",
                "build_prompt() + prompts/draft.txt: answer only from these pages",
                "llm(best, json) → parse_draft(): each fact's snippet must be quoted from its page; drop_unsourced()",
                "rejected → retry with the reason, inside a 240 s budget",
                "build_json_ld(): schema.org Article, built by code",
                "save_draft(): new version + facts (url, snippet, checked_on)"],
         foot="uses  llm() · get_text() · check_move()\nwrites  drafts, facts"),
    dict(id="s3", head="3 · FACT PRE-CHECK\ndrafts/ · a person checks", human=True,
         eps="POST /drafts/{id}/precheck\n     {verified_fact_ids}",
         steps=["admin screen shows each fact next to its source page and quoted snippet",
                "a person ticks the facts they confirmed → facts.verified = true",
                "any fact still unticked → draft stays put, list returned",
                "all ticked → check_move draft → prechecked"],
         foot="uses  check_move()\nwrites  facts.verified, drafts.status"),
    dict(id="s4", head="4 · EXPERT REVIEW\nreview/ · Level 4 · the expert decides", human=True,
         eps="POST /drafts/{id}/send {expert}\nGET  /experts\nGET  /review/{code}\nPOST /review/{code}",
         steps=["send: only the newest version; new_token() → only sha256(code) stored; link expires in 14 days",
                "review_email() → send_email() via Resend",
                "expert opens the link with their personal code",
                "check_decision(): approved | edited | rejected + first-hand advice; works once",
                "an edit is stored beside the original, so before and after are both kept"],
         foot="uses  check_move() · Resend\nwrites  reviews, drafts.status"),
    dict(id="s5", head="5 · PUBLISH\npages/ · Level 4", human=False,
         eps="POST /drafts/{id}/publish\nGET  /pages\nGET  /pages/{slug}",
         steps=["check_move approved | edited → published (nothing else can publish)",
                "check_cap(): refuses past MAX_PAGES = 20",
                "slugify(title) → pages row",
                "web /q/<slug> renders it: AI disclosure, sources + checked dates, expert credit and advice, JSON-LD"],
         foot="uses  check_move() · check_cap()\nwrites  pages"),
    dict(id="s6", head="6 · SOCIAL\nsocial/ · Level 5", human=False,
         eps="POST /pages/{slug}/post\nPOST /posts/{id}/schedule\nPOST /jobs/social\nGET  /social\nPOST /replies/{id}/decide",
         steps=["write_post(): llm() + prompts/post.txt; check_text() ≤ 300 chars; link_facets() in UTF-8 bytes",
                "/jobs/social: send_due_posts() → bluesky.create_post()",
                "fetch_replies(): notifications → to_answer() keeps only replies and mentions to us",
                "draft_replies(): write_reply() → llm(); a person approves each → sent | discarded",
                "refresh_post_stats(): likes, reposts, replies",
                "no follow, like, repost or DM code exists"],
         foot="uses  llm() · check_move() · bluesky.py\nwrites  posts, replies"),
    dict(id="s7", head="7 · MEASURE + SUGGEST\nstats/ · Level 6", human=False,
         eps="POST /hits {crawler|referral}\nPOST /uploads {ga4|gsc|gsc_ai}\nGET  /stats\nPOST /jobs/suggest",
         steps=["/hits: one counter per bot, page and day (GPTBot, ClaudeBot, ChatGPT referrals …)",
                "/uploads: GA4 / Search Console CSV → parse_csv() → totals()",
                "/stats: everything the Results screen shows",
                "suggest(): gather() results + ranked questions → llm() → parse_suggestion(): up to 3 real question ids",
                "a person picks the next question → stage 1"],
         foot="uses  llm()\nwrites  hits, uploads, suggestions"),
]
HEAD_H, EP_H, FOOT_H = 80, 150, 70
step_txt = [bullets(s["steps"]) for s in STAGES]
STEP_H = max(lines_h(t, 16) for t in step_txt) + 36
pipe_h = 110 + HEAD_H + 24 + EP_H + 24 + STEP_H + 24 + FOOT_H + 40
zone("z-pipe", X0 - 30, y, FULLW + 60, pipe_h, "3   The pipeline · one folder per stage, each with router.py (endpoints) + plain functions (services)")
top = y + 110
loop_y = y + 80
for i, s in enumerate(STAGES):
    x = col(i)
    box(s["id"], x, top, COLW, HEAD_H, s["head"], 20, bold=s["human"])
    box(s["id"] + "-ep", x, top + HEAD_H + 24, COLW, EP_H, s["eps"], 16, MONO, align="left")
    box(s["id"] + "-st", x, top + HEAD_H + 24 + EP_H + 24, COLW, STEP_H, step_txt[i], 16, align="left")
    fy = top + HEAD_H + 24 + EP_H + 24 + STEP_H + 24
    box(s["id"] + "-ft", x, fy, COLW, FOOT_H, s["foot"], 15, MONO, align="left", fill=ZONE)
    for a, b, k in [(s["id"], s["id"] + "-ep", "1"), (s["id"] + "-ep", s["id"] + "-st", "2"), (s["id"] + "-st", s["id"] + "-ft", "3")]:
        pass  # stacked boxes read top-down; no arrows needed inside a column
    if i:
        arrow(f"a-flow{i}", [[col(i - 1) + COLW + 4, top + HEAD_H / 2], [x - 4, top + HEAD_H / 2]],
              STAGES[i - 1]["id"], s["id"])
# gate → pipeline: one arrow per gate box into the stage band
for gid, i in [("g-secret", 1), ("g-public", 4)]:
    pass
gx = X0 + FULLW / 2
arrow("a-gate", [[gx, 440 + 60 + 90 + 4], [gx, y - 4]], None, None)
text("a-gate-l", gx + 12, 440 + 160, "routes to", 15, SANS, color=MUTED)

# feedback loop: stage 7 → stage 1, above the stage headers (crosses nothing)
arrow("a-loop", [[col(6) + COLW / 2, top - 4], [col(6) + COLW / 2, loop_y], [col(0) + COLW / 2, loop_y],
                 [col(0) + COLW / 2, top - 4]], dashed=True)
text("a-loop-l", col(3) + 20, loop_y - 24, "feedback loop: a picked suggestion becomes the next question", 15, SANS, color=MUTED)

# ---------------------------------------------------------------- 4. outside services, under the stage that calls them
y = 680 + pipe_h + 50
zone("z-ext", X0 - 30, y, FULLW + 60, 220, "4   Outside services · official APIs only", tx=col(2) + 20)
ext_top = y + 64
EXT = [
    (0, [("e-se", "Stack Exchange API\n/2.3/search/advanced"), ("e-hn", "Hacker News Search\n(Algolia) /api/v1/search")]),
    (1, [("e-pages", "GPU providers' own pages\nhttps only, text kept for quotes")]),
    (3, [("e-resend", "Resend API\nPOST /emails → expert inbox")]),
    (5, [("e-bsky", "Bluesky · bsky.social/xrpc\ncreateSession, createRecord,\nlistNotifications, getPosts")]),
    (6, [("e-ga", "GA4 + Search Console\nCSV exports, uploaded by hand")]),
]
for i, items in EXT:
    n = len(items)
    w = (COLW - (n - 1) * 20) / n
    for k, (eid, label) in enumerate(items):
        box(eid, col(i) + k * (w + 20), ext_top, w, 110, label, 15, dashed=True)
        stage_ft = STAGES[i]["id"] + "-ft"
        ex = col(i) + k * (w + 20) + w / 2
        arrow(f"a-{eid}", [[ex, fy + FOOT_H + 4], [ex, ext_top - 4]], stage_ft, eid)
for i, note in [(2, "stage 3: no outside call,\na person reads the sources"), (4, "no outside call: web /q/<slug>\nreads GET /pages/{slug}")]:
    text(f"ext-note{i}", col(i) + 20, ext_top + 30, note, 15, SANS, color=MUTED)

# the loop arrow must not cross the stage → service arrows: move it below them? keep it inside the pipe zone (above).

# ---------------------------------------------------------------- 5. shared core
y = y + 220 + 50
zone("z-core", X0 - 30, y, FULLW + 60, 420, "5   Shared core · api/core/ (every stage imports these)")
ct = y + 64
CORE_W = (FULLW - 3 * 40) / 4
box("k-status", X0, ct, CORE_W, 150,
    "core/status.py · check_move(kind, from, to)\none table of allowed moves for\nquestion, draft, post, reply\nanything else → HTTP 409", 16)
box("k-llm", X0 + (CORE_W + 40), ct, CORE_W, 150,
    "core/llm · llm(prompt, json, best, deadline)\none OpenAI-compatible client\ntries each model, list twice; 270 s cap\nFALLBACK (dev | final) · FALLBACK_BEST", 16)
box("k-http", X0 + 2 * (CORE_W + 40), ct, CORE_W, 150,
    "core/http.py · get_json(), get_text()\nstdlib urllib, one User-Agent,\ngzip, size limit, 20 s timeout", 16)
box("k-db", X0 + 3 * (CORE_W + 40), ct, CORE_W, 150,
    "core/db.py · get_conn()\npsycopg 3, plain SQL\ncore/config.py: keys from env only", 16)
# LLM providers under llm()
pw = (CORE_W * 2 + 40 - 2 * 20) / 3
pt = ct + 150 + 60
for k, (pid, label) in enumerate([("p-gemini", "Gemini\n(OpenAI-compatible)"), ("p-groq", "Groq\ngpt-oss-120b / 20b"),
                                  ("p-or", "OpenRouter\nNemotron, Gemma (free)")]):
    px = X0 + k * (pw + 20)
    box(pid, px, pt, pw, 90, label, 15, dashed=True)
llm_cx = X0 + (CORE_W + 40) + CORE_W / 2
for k, pid in enumerate(["p-gemini", "p-groq", "p-or"]):
    px = X0 + k * (pw + 20) + pw / 2
    arrow(f"a-{pid}", [[llm_cx, ct + 150 + 4], [llm_cx, ct + 150 + 30], [px, ct + 150 + 30], [px, pt - 4]], dashed=False)
text("llm-note", X0 + 2 * (CORE_W + 40), pt + 10,
     "best=True (drafts, ranking): Nemotron → Groq 120b → Gemini Flash\n"
     "normal (posts, replies, suggestions): Gemini → Groq → OpenRouter\n"
     "a busy or failed model is skipped; no key in .env = provider skipped", 15, SANS, color=MUTED)

# ---------------------------------------------------------------- 6. database
y = y + 420 + 50
zone("z-db", X0 - 30, y, FULLW + 60, 200, "6   Neon Postgres · api/db/schema.sql (10 tables)")
tables = ["questions", "drafts", "facts", "reviews", "pages", "posts", "replies", "hits", "uploads", "suggestions"]
tw = (FULLW - 9 * 24) / 10
for k, t in enumerate(tables):
    box(f"t-{t}", X0 + k * (tw + 24), y + 70, tw, 70, t, 16, MONO)
db_cx = X0 + 3 * (CORE_W + 40) + CORE_W / 2
arrow("a-db", [[db_cx, ct + 150 + 4], [db_cx, y - 4]], "k-db", None)
text("db-note", db_cx + 12, ct + 190, "get_conn()", 15, SANS, color=MUTED)

# ---------------------------------------------------------------- 7. rules + status flows
y = y + 200 + 50
zone("z-rules", X0 - 30, y, FULLW + 60, 310, "7   Status flows (core/status.py) and the hard rules the code enforces")
flows = ("question:  new → selected → drafted\n"
         "draft:  draft → prechecked → in_review → approved | edited | rejected\n"
         "publish:  approved | edited → published  (max 20 in total)\n"
         "post:  drafted → scheduled → sent | failed  (failed → scheduled again)\n"
         "reply:  fetched → drafted → sent | discarded  (a person decides)")
box("r-flows", X0, y + 64, FULLW / 2 - 20, 210, flows, 16, MONO, align="left")
rules = bullets([
    "Nothing is published unless the expert approved or edited it (check_move).",
    "At most 20 published answers in total (check_cap, MAX_PAGES = 20).",
    "Every fact keeps its source URL, a quoted snippet and the date it was checked; unsourced facts are dropped.",
    "Review links work once and expire; only sha256 of the code is stored.",
    "Bluesky: only our own answers; a person approves every reply; no follows, likes, reposts or DMs.",
    "Official APIs and exports only: no scraping of Google, People also ask or Quora; no Reddit.",
], 78)
box("r-rules", X0 + FULLW / 2 + 20, y + 64, FULLW / 2 - 20, 210, rules, 16, align="left")

json.dump({"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": els,
           "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {}},
          open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(els), "elements")
