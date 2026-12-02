<p align="center">
  <img src="web/public/favicon.svg" alt="AI Atlas India mark" width="72" height="72">
</p>

<h1 align="center">AI Atlas India · GPU Content Engine</h1>

<p align="center">
  <b>AI drafts. A real expert approves. Every fact is sourced and dated.</b><br>
  An AI content engine for the <i>GPU cloud and AI infrastructure</i> section of
  <a href="https://aiatlasindia.com">AI Atlas India</a>, built for <b>Vyohm AI</b>.
</p>

<p align="center">
  <a href="https://gpu.aiatlasindia.com"><b>Live site</b></a> ·
  <a href="https://youtu.be/OlX_rp5gKFg">Demo video</a> ·
  <a href="docs/WRITEUP.pdf">One-page write-up (PDF)</a> ·
  <a href="#4-pipeline-diagram">Pipeline diagram</a> ·
  <a href="https://zaxx-blog.hashnode.dev/building-a-human-in-the-loop-ai-content-pipeline-with-fastapi-next-js-and-postgres">Build blog</a> ·
  <a href="docs/ARCHITECTURE.md">Architecture</a> ·
  <a href="https://bsky.app/profile/watermelon588.bsky.social">Bluesky</a>
</p>

<p align="center">
  <img alt="Next.js 16" src="https://img.shields.io/badge/Next.js-16-0f1b2d">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-Python_3.13-0f1b2d">
  <img alt="Postgres" src="https://img.shields.io/badge/Neon-Postgres-0f1b2d">
  <img alt="Bluesky" src="https://img.shields.io/badge/Bluesky-AT_Protocol-0f1b2d">
  <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-f4c430">
</p>

---

**This README is the starting point.** Everything else in the repo is linked from here, in the order you would read it.

## Contents
1. [What this is](#1-what-this-is)
2. [Demo video](#demo-video)
3. [How it works](#3-how-it-works)
4. [Pipeline diagram](#4-pipeline-diagram)
5. [Screens, step by step](#5-screens-step-by-step)
6. [Results](#6-results)
7. [Rules enforced in code](#7-rules-enforced-in-code)
8. [How to read this repo](#8-how-to-read-this-repo)
9. [Repo map: every folder and file](#9-repo-map-every-folder-and-file)
10. [Run it locally and test it](#10-run-it-locally-and-test-it)
11. [Credits and license](#11-credits-and-license)

## 1. What this is

**[Vyohm AI](https://aiatlasindia.com)** runs **AI Atlas India**, an independent guide that helps Indian business owners
choose AI providers. This repo is my entry for Vyohm AI's content-engine assignment
([the brief](Vyohm_AI_Content_Engine_Candidate_Guide.pdf)): build and run one section of the site end to end. The section
lives at **[gpu.aiatlasindia.com](https://gpu.aiatlasindia.com)** and answers the real questions people ask before they
rent or buy GPU compute in India: cost, which provider, which GPU, and where the data stays.

All seven levels of the brief are built: public pages (1), questions (2), sourced drafts (3), expert review and
publishing (4), Bluesky (5), results and suggestions (6), and the bonus A/B test (7).

<p align="center">
  <img src="docs/expert-guide/3-published-answer.png" alt="A published answer, credited to the expert who approved it" width="820">
  <br><sub>A published answer: AI-assisted, approved by a named expert, every fact linked to its source.</sub>
</p>

## Demo video

**[Watch the demo on YouTube](https://youtu.be/OlX_rp5gKFg)** (under 5 minutes: one answer from question to expert to published page to Bluesky to results).
The script it follows is summarised in [Screens, step by step](#5-screens-step-by-step).

**How it was built:** the story of the build, the decisions and what went wrong is in the blog post
[Building a human-in-the-loop AI content pipeline with FastAPI, Next.js and Postgres](https://zaxx-blog.hashnode.dev/building-a-human-in-the-loop-ai-content-pipeline-with-fastapi-next-js-and-postgres).

## 3. How it works

```
collect ─► rank ─► draft ─► check facts ─► expert review ─► publish ─► Bluesky ─► results
 (APIs)    (AI)    (AI)       (admin)      (code-locked)    (≤ 20)    (human-ok)  (AI suggests)
```

| Step | What happens | Code |
|---|---|---|
| **Collect** | Questions from Stack Exchange and Hacker News through their official APIs, at most 20 new per run. No scraping. | [`api/questions/`](api/questions/) |
| **Rank** | The AI scores each one as a buying question, explains why, and merges duplicates. | [`rank.py`](api/questions/rank.py), [prompt](api/questions/prompts/rank.txt) |
| **Draft** | Free models write only from the provider pages I pick. Every fact must quote its source word for word; a fact that fails is dropped with the sentences citing it. | [`api/drafts/`](api/drafts/), [prompt](api/drafts/prompts/draft.txt) |
| **Check facts** | I open each source (the link highlights the quote) and tick the facts. | [`DraftView.tsx`](web/app/admin/_components/DraftView.tsx) |
| **Expert review** | A one-time link, locked to one expert's personal code. They approve, edit (title, search text, image text, answer) or reject. | [`api/review/`](api/review/), [`web/app/review/`](web/app/review/) |
| **Publish** | Only approved answers, hard-capped at 20 in code. Each page names the expert who approved it. | [`api/pages/`](api/pages/), [answer page](web/app/%28site%29/q/[slug]/page.tsx) |
| **Bluesky** | The AI drafts posts and replies; a person schedules every post and approves every reply. A GitHub Action sends due posts every 30 minutes. | [`api/social/`](api/social/), [prompts](api/social/prompts/), [scheduler](.github/workflows/jobs.yml) |
| **Results** | AI-crawler and AI-assistant visits from our own logs, uploaded GA4 and Search Console CSVs, Bluesky counts, and AI suggestions for what to write next (a person picks). | [`api/stats/`](api/stats/), [prompt](api/stats/prompts/suggest.txt), [`ResultsView.tsx`](web/app/admin/_components/ResultsView.tsx) |
| **A/B test** | One answer page: the expert's advice above or below the answer, measured by scroll depth in our own PostHog. | [`AdviceFirstTest.tsx`](web/components/AdviceFirstTest.tsx), [plan and result](docs/EXPERIMENT.md) |

The five prompts the engine sends to the LLMs: [rank](api/questions/prompts/rank.txt) ·
[draft](api/drafts/prompts/draft.txt) · [post](api/social/prompts/post.txt) · [reply](api/social/prompts/reply.txt) ·
[suggest](api/stats/prompts/suggest.txt).

## 4. Pipeline diagram

The whole backend on one page: who calls the API, each stage's endpoints and functions, the outside services, the
shared core, the tables, and the status rules. Every arrow is a real call in the code.

<p align="center">
  <a href="docs/diagrams/backend-pipeline.png"><img src="docs/diagrams/backend-pipeline.png" alt="Backend AI pipeline: callers, API gate, seven stages with endpoints and functions, outside services, shared core, database tables, status flows" width="100%"></a>
  <br><sub>Click to open full size. Also as <a href="docs/diagrams/backend-pipeline.svg">SVG</a> and editable
  <a href="docs/diagrams/backend-pipeline.excalidraw">Excalidraw</a> (open at excalidraw.com); drawn by
  <a href="docs/diagrams/generate.py"><code>generate.py</code></a>.</sub>
</p>

## 5. Screens, step by step

Screenshots from the local test copy (sample data), in the order of the flow. Folder: [`walkthrough/screens/`](walkthrough/screens/).

| # | Step | Screens |
|---|---|---|
| 1 | Public home and sign-in | [home](walkthrough/screens/00-home.png) · [login](walkthrough/screens/01-login.png) · [desk](walkthrough/screens/02-desk-empty.png) |
| 2 | Questions ranked and picked | [ranked list](walkthrough/screens/04-ranked-list.png) · [one question](walkthrough/screens/05-question-ranked.png) |
| 3 | Draft from sources | [draft form](walkthrough/screens/07-draft-form.png) · [draft](walkthrough/screens/08-draft.png) |
| 4 | Fact check | [unchecked](walkthrough/screens/10-facts-unchecked.png) · [ticked](walkthrough/screens/11-facts-ticked.png) · [pre-checked](walkthrough/screens/12-prechecked.png) · [sent to expert](walkthrough/screens/13-sent.png) |
| 5 | Expert review | [expert page](walkthrough/screens/15-expert-page.png) · [decision](walkthrough/screens/16-expert-decision.png) · [approved](walkthrough/screens/17-approved.png) |
| 6 | Published | [published](walkthrough/screens/18-published.png) · [public page](walkthrough/screens/19-public-page.png) · [sources](walkthrough/screens/20-public-sources.png) |
| 7 | Bluesky | [screen](walkthrough/screens/21-bluesky-screen.png) · [post written](walkthrough/screens/22-post-written.png) · [scheduled](walkthrough/screens/23-post-scheduled.png) |

The expert's own walkthrough, with its screenshots, is the [Expert reviewer guide (PDF)](docs/expert-guide/AI-Atlas-India-Expert-Reviewer-Guide.pdf).

## 6. Results

21 Nov to 2 Dec 2026: 19 GA4 users, 9 Search Console impressions, 20 AI-crawler visits (GPTBot, Claude-User,
OAI-SearchBot), 0 AI-assistant referrals, 5 Bluesky posts, 9 expert-approved answers live. Details and what broke are
in the [one-page write-up](docs/WRITEUP.md) ([PDF](docs/WRITEUP.pdf)); the A/B test is in [EXPERIMENT](docs/EXPERIMENT.md).

## 7. Rules enforced in code
- Nothing is published unless an expert approved it; the AI's version and the expert's edits are both kept ([`status.py`](api/core/status.py)).
- At most **20** published answers ([`pages.py`](api/pages/pages.py)).
- Every fact carries its source link, an exact quote and the date it was checked ([`draft.py`](api/drafts/draft.py)).
- Bluesky: our own answers only, a person approves every reply, no automated follows, likes, reposts or DMs ([`bluesky.py`](api/social/bluesky.py), checked by [`test_social.py`](api/tests/test_social.py)).
- No secrets, expert contact details or commenter data in the repo.

## 8. How to read this repo

Read in this order; each step links to the next level of detail.

1. **This README:** what it is, the flow, where everything lives.
2. **[WRITEUP](docs/WRITEUP.md)** ([PDF](docs/WRITEUP.pdf)): one page on how it works, the prompts, how the AI's output is checked, results, what broke.
3. **[Pipeline diagram](#4-pipeline-diagram)** then **[ARCHITECTURE](docs/ARCHITECTURE.md):** every folder, endpoint, table and secret, and the status flow.
4. **[DECISIONS](docs/DECISIONS.md):** each design choice (D1 to D32) and why.
5. **[EXPERIMENT](docs/EXPERIMENT.md):** the Level 7 A/B test plan and result.
6. **Code:** start at [`api/main.py`](api/main.py) (all API routes) and [`web/app/`](web/app/) (all pages); each feature folder has a `router.py` with its endpoints listed at the top.
7. **[Blog post](https://zaxx-blog.hashnode.dev/building-a-human-in-the-loop-ai-content-pipeline-with-fastapi-next-js-and-postgres):** the build story in a personal voice, if you want the why behind the what.
8. Background, if needed: [PROJECT_CONTEXT](docs/PROJECT_CONTEXT.md) (the brief, rules, checklists),
   [HANDOFF](docs/HANDOFF.md) (session-by-session log, including every "what broke"),
   [GLOSSARY](docs/GLOSSARY.md) (terms in plain words).

## 9. Repo map: every folder and file

| Path | What it is |
|---|---|
| [`README.md`](README.md) | This file: the entry point |
| [`Vyohm_AI_Content_Engine_Candidate_Guide.pdf`](Vyohm_AI_Content_Engine_Candidate_Guide.pdf) | The assignment brief from Vyohm AI |
| [`CLAUDE.md`](CLAUDE.md), [`AGENTS.md`](AGENTS.md), [`web/AGENTS.md`](web/AGENTS.md) | Instructions for the AI coding assistant used to build this |
| [`LICENSE`](LICENSE) | MIT license for the code |
| [`.github/workflows/jobs.yml`](.github/workflows/jobs.yml) | Scheduler: every 30 min sends due Bluesky posts and fetches replies; daily collects and ranks questions |
| [`.claude/launch.json`](.claude/launch.json) | Dev-server launch settings for the desktop app |
| **[`docs/`](docs/)** | **All documentation** |
| ├ [`WRITEUP.md`](docs/WRITEUP.md) / [`.pdf`](docs/WRITEUP.pdf) | The one-page write-up for the submission |
| ├ [`ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Folders, endpoints, tables, secrets, status flow |
| ├ [`DECISIONS.md`](docs/DECISIONS.md) | Design decisions and their reasons |
| ├ [`EXPERIMENT.md`](docs/EXPERIMENT.md) | Level 7 A/B test: hypothesis, metric, stop rule, result |
| ├ [`PROJECT_CONTEXT.md`](docs/PROJECT_CONTEXT.md) | The brief summarised, rules, scoring, checklists |
| ├ [`HANDOFF.md`](docs/HANDOFF.md) | Running log of each work session, newest first |
| ├ [`GLOSSARY.md`](docs/GLOSSARY.md) | Plain-English definitions |
| ├ [`diagrams/`](docs/diagrams/) | The backend pipeline diagram: [PNG](docs/diagrams/backend-pipeline.png), [SVG](docs/diagrams/backend-pipeline.svg), [Excalidraw](docs/diagrams/backend-pipeline.excalidraw), and [`generate.py`](docs/diagrams/generate.py) that draws it |
| └ [`expert-guide/`](docs/expert-guide/) | [Guide PDF](docs/expert-guide/AI-Atlas-India-Expert-Reviewer-Guide.pdf), its source [`guide.html`](docs/expert-guide/guide.html), onboarding [`emails.md`](docs/expert-guide/emails.md), screenshots |
| **[`walkthrough/screens/`](walkthrough/screens/)** | **Screenshots of the full flow** (listed in [section 5](#5-screens-step-by-step)) |
| **[`api/`](api/)** | **Backend: FastAPI (Python 3.13)** |
| ├ [`main.py`](api/main.py) | The app: mounts every router, `/health` |
| ├ [`core/`](api/core/) | Shared: [`config.py`](api/core/config.py) (env vars), [`db.py`](api/core/db.py) (Postgres), [`http.py`](api/core/http.py), [`auth.py`](api/core/auth.py) (bearer secret), [`status.py`](api/core/status.py) (allowed status moves), [`llm/`](api/core/llm/) (`llm()` with fallback across Gemini, Groq, OpenRouter) |
| ├ [`db/`](api/db/) | [`schema.sql`](api/db/schema.sql) (all tables), [`init_db.py`](api/db/init_db.py), [`testurl.py`](api/db/testurl.py) (local test copy), [`wipe.sql`](api/db/wipe.sql) (test-data wipe) |
| ├ [`questions/`](api/questions/) | Level 2: [`sources/`](api/questions/sources/) (Stack Exchange, Hacker News), [`queries.py`](api/questions/queries.py), [`collect.py`](api/questions/collect.py), [`rank.py`](api/questions/rank.py), [`router.py`](api/questions/router.py) |
| ├ [`drafts/`](api/drafts/) | Level 3: [`sources.py`](api/drafts/sources.py) (page fetch), [`draft.py`](api/drafts/draft.py) (prompt, checks, save), [`timeline.py`](api/drafts/timeline.py), [`router.py`](api/drafts/router.py) |
| ├ [`review/`](api/review/) | Level 4: [`review.py`](api/review/review.py) (one-time codes, decisions, email), [`experts.py`](api/review/experts.py), [`email.html`](api/review/email.html), [`router.py`](api/review/router.py) |
| ├ [`pages/`](api/pages/) | Level 4: [`pages.py`](api/pages/pages.py) (20-page cap, slugs), [`router.py`](api/pages/router.py) (publish, public pages) |
| ├ [`social/`](api/social/) | Level 5: [`bluesky.py`](api/social/bluesky.py), [`social.py`](api/social/social.py), [`write.py`](api/social/write.py), [`jobs.py`](api/social/jobs.py), [`setup.py`](api/social/setup.py), [`router.py`](api/social/router.py) |
| ├ [`stats/`](api/stats/) | Level 6: [`stats.py`](api/stats/stats.py) (CSV parsing, totals), [`suggest.py`](api/stats/suggest.py), [`router.py`](api/stats/router.py) |
| └ [`tests/`](api/tests/) | Unit tests per level (no network, no database, no LLM) |
| **[`web/`](web/)** | **Frontend: Next.js 16 (App Router, TypeScript)** |
| ├ [`proxy.ts`](web/proxy.ts) | Runs before every page: admin login check, counts AI crawler and AI-assistant visits |
| ├ [`app/(site)/`](web/app/%28site%29/) | Public pages: [home](web/app/%28site%29/page.tsx), [about](web/app/%28site%29/about/page.tsx), [one answer](web/app/%28site%29/q/[slug]/page.tsx) |
| ├ [`app/admin/`](web/app/admin/) | The admin desk: [`page.tsx`](web/app/admin/page.tsx), [`_components/`](web/app/admin/_components/) (draft, question, Bluesky, results views), [`_lib/`](web/app/admin/_lib/) (API calls, button actions) |
| ├ [`app/review/`](web/app/review/) | The expert's review page and its action |
| ├ [`app/login/`](web/app/login/) | Admin sign-in |
| ├ [`app/sitemap.ts`](web/app/sitemap.ts), [`robots.ts`](web/app/robots.ts), [`llms.txt/`](web/app/llms.txt/route.ts) | Files for search engines and AI assistants |
| ├ [`components/`](web/components/) | Header, Footer, AnswerList (search and sort), Markdown, ActionForm, AdviceFirstTest (A/B test) |
| └ [`lib/`](web/lib/) | [`api.ts`](web/lib/api.ts), [`site.ts`](web/lib/site.ts) (site facts, answer order), [`answers.ts`](web/lib/answers.ts), [`session.ts`](web/lib/session.ts), [`aiTraffic.ts`](web/lib/aiTraffic.ts), [`sources.ts`](web/lib/sources.ts), with tests |

## 10. Run it locally and test it
```bash
# web: http://localhost:3000
npm --prefix web install && npm --prefix web run dev

# api: http://localhost:8000/health
python -m venv api/.venv
api/.venv/Scripts/python -m pip install -r api/requirements.txt
api/.venv/Scripts/python -m uvicorn main:app --app-dir api --reload --port 8000
```
Copy [`api/.env.example`](api/.env.example) to `api/.env` and [`web/.env.example`](web/.env.example) to `web/.env.local`,
then create the tables: `cd api && .venv/Scripts/python -m db.init_db`. To try the whole flow without touching live
data, use the local test copy ([`api/db/testurl.py`](api/db/testurl.py), steps in [HANDOFF](docs/HANDOFF.md)).

```bash
cd api && .venv/Scripts/python -m unittest tests.test_questions tests.test_drafts tests.test_review tests.test_social tests.test_stats -v
cd web && node --test lib/session.test.mjs lib/answers.test.mjs && npm run lint && npm run build
```

## 11. Credits and license
- **Built by** [Rohit Maity](https://github.com/watermelon588), for Vyohm AI's content-engine assignment.
- **Expert reviewers:** Sanath W (Senior DevOps Engineer) and Prince Patel, who approve every published answer.
- **AI Atlas India** and its design system belong to **Vyohm AI Private Limited**; this section follows their section kit.
- Questions come from the [Stack Exchange API](https://api.stackexchange.com) and the [Hacker News Algolia API](https://hn.algolia.com/api).
- Language models by Google Gemini, Groq and OpenRouter (NVIDIA Nemotron and others) on their free tiers.
- AI coding tools were used while building this; every line was reviewed by the author.

The code is released under the [MIT License](LICENSE). The AI Atlas India name, logo and design system are Vyohm AI's
and are not covered by this license. Published answer text belongs to AI Atlas India.
