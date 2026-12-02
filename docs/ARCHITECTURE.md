# Architecture

Status: **all levels built (1 to 6, plus the Level 7 A/B test)** and live at [gpu.aiatlasindia.com](https://gpu.aiatlasindia.com).
Start from the [README](../README.md); the repo map there links every file. This page explains how the parts fit.
The same pipeline as a picture: [backend-pipeline.png](diagrams/backend-pipeline.png) (more formats in [`diagrams/`](diagrams/)).

## Overview
```
                 ┌──────────────────────────── web/ (Next.js 16 on Vercel) ─────────────────────────────┐
 Readers ──────► │ Public pages, server-rendered: / , /q/[slug] , /about , sitemap.xml , robots.txt ,  │
 AI crawlers ──► │ llms.txt. Vyohm's GA4 tag on every public page; PostHog on the one A/B test page.    │
                 │ proxy.ts (before every page): admin login check; logs AI crawler / AI assistant hits │
 Admin (me) ───► │ /admin: questions, drafts, fact check, send to expert, publish, Bluesky, results     │
 Expert ───────► │ /review/[code]: approve, edit or reject (opens only with their personal code)        │
                 └───────────────────────────────────┬──────────────────────────────────────────────────┘
                                                     │ HTTPS + JSON (server side only, bearer secret)
                 ┌───────────────────────────────────▼──── api/ (FastAPI on Vercel) ─────────────────────┐
 GitHub ───────► │ /jobs/* (secret-protected): collect, rank, social (send due posts, fetch replies)    │
 Actions cron    │ questions · drafts (LLM) · review (email + one-time links) · pages · social · stats  │
                 └──────┬──────────────┬────────────────┬──────────────┬───────────────┬────────────────┘
                        │              │                │              │               │
                  Neon Postgres   Gemini / Groq /     Resend        Bluesky API   Stack Exchange,
                                  OpenRouter (LLMs)  (expert email) (posts, replies) Hacker News APIs
 GA4 and Search Console have no API access for us: their CSV exports are uploaded on the Results screen.
```

## The flow (the demo shows exactly this)
1. **Collect.** The daily cron pulls questions from 2 official sources and stores where each came from.
2. **Rank and merge.** The LLM scores each question as a buying question, stores the reason, and merges near-duplicates.
3. **Draft.** For a selected question I pick 1 to 4 provider pages. The API fetches the page text and the LLM drafts the answer, title, meta description and alt text **only from those pages**. Each fact is stored with its URL, exact quote and checked date; a fact whose quote is not on the page is dropped with the sentences that cite it. JSON-LD is built by code, not the LLM.
4. **Pre-check.** On the draft screen I open each source (the link highlights the quote) and tick the facts.
5. **Expert review.** Resend emails a one-time link (only its hash is stored, D24) that opens only with the assigned expert's personal code (D30). They approve, edit or reject and add their own advice. Every version is kept.
6. **Publish.** Only approved or expert-edited drafts become pages; the 20-page cap is enforced. The page credits the expert and says AI drafted it.
7. **Social.** The LLM writes a post; I schedule it; the cron sends it when due. Replies and mentions are fetched, the LLM drafts an answer, and a person approves each one before it is sent.
8. **Measure.** The Results screen shows AI crawler and AI assistant visits (from `proxy.ts`), uploaded GA4 and Search Console CSVs, and Bluesky counts. The LLM suggests up to 3 questions to answer next; I pick.

## Status flow (one table, [`api/core/status.py`](../api/core/status.py); anything else is refused with 409)
```
question: new → selected → drafted (drafting again makes a new version)
draft:    draft → prechecked → in_review → approved | edited | rejected
                                            approved / edited → published (max 20)
post:     drafted → scheduled → sent | failed (failed → scheduled to retry)
reply:    fetched → drafted → sent | discarded (only a person's approval sends it)
```

## Backend: `api/`
| Folder | Holds | Endpoints |
|---|---|---|
| [`core/`](../api/core/) | `config.py` (env vars), `db.py` (`get_conn()`), `http.py`, `auth.py` (bearer secret for jobs and admin calls), `status.py` (allowed moves), `llm/` (`llm()` with fallback across Gemini, Groq and OpenRouter; JSON mode; per-model time limit) | `GET /health` (in [`main.py`](../api/main.py)) |
| [`db/`](../api/db/) | `schema.sql` (all tables and the `final_drafts` view), `init_db.py`, `testurl.py` (local test copy), `wipe.sql` | |
| [`questions/`](../api/questions/) | Level 2: `sources/` (Stack Exchange, Hacker News), `queries.py`, `collect.py`, `rank.py`, `prompts/rank.txt` | `POST /jobs/collect`, `POST /jobs/rank`, `GET /questions`, `POST /questions/{id}/select` |
| [`drafts/`](../api/drafts/) | Level 3: `sources.py` (fetch a page or take pasted text), `draft.py` (prompt, `parse_draft()` checks, JSON-LD, save), `timeline.py`, `prompts/draft.txt` | `POST /questions/{id}/draft`, `GET /drafts`, `GET /drafts/{id}`, `POST /drafts/{id}/precheck` |
| [`review/`](../api/review/) | Level 4: `review.py` (one-time codes as sha256 hashes, decisions, email), `experts.py` (expert names and code check), `email.html` | `GET /experts`, `POST /drafts/{id}/send`, `GET`/`POST /review/{code}` (public, needs the expert's code) |
| [`pages/`](../api/pages/) | Level 4: `pages.py` (`MAX_PAGES = 20`, `check_cap()`, `slugify()`) | `POST /drafts/{id}/publish`, `GET /pages`, `GET /pages/{slug}` (public) |
| [`social/`](../api/social/) | Level 5: `bluesky.py` (the only Bluesky code: no follow, like, repost or DM), `social.py` (text and link rules, who we may answer), `write.py` + `prompts/post.txt`, `prompts/reply.txt`, `jobs.py`, `setup.py` (bot label, run once) | `POST /pages/{slug}/post`, `POST /posts/{id}/schedule`, `POST /jobs/social`, `GET /social`, `POST /replies/{id}/decide` |
| [`stats/`](../api/stats/) | Level 6: `stats.py` (CSV parsing and totals, suggestion check), `suggest.py`, `prompts/suggest.txt` | `POST /hits`, `POST /uploads`, `GET /stats`, `POST /jobs/suggest` |
| [`tests/`](../api/tests/) | `test_questions.py`, `test_drafts.py`, `test_review.py`, `test_social.py`, `test_stats.py`: no network, database or LLM | |

## Frontend: `web/`
| Folder | Holds |
|---|---|
| [`app/(site)/`](../web/app/%28site%29/) | Public pages with the hub header and footer: home (cached answer list with search and Default / Newest sort), about, `q/[slug]/` (one answer: AI disclosure, expert credit and advice, sources with dates, JSON-LD) |
| [`app/admin/`](../web/app/admin/) | The admin desk, one `page.tsx`: `/admin` overview, `?q=ID` question, `?draft=ID` draft, `?view=social` Bluesky, `?view=results` results. `_lib/api.ts` (types, loaders, next step), `_lib/actions.ts` (Server Actions for every button), `_components/` (DraftForm, DraftView, QuestionPanel, SocialView, ResultsView, Problem) |
| [`app/review/`](../web/app/review/) | The expert's page `[token]/page.tsx`, its Server Action, `code.ts`. `noindex`, no analytics |
| [`app/login/`](../web/app/login/) | Admin sign-in; sets a signed cookie (D27) |
| [`app/sitemap.ts`](../web/app/sitemap.ts), [`robots.ts`](../web/app/robots.ts), [`llms.txt/`](../web/app/llms.txt/route.ts) | For search engines and AI assistants |
| [`components/`](../web/components/) | Header, Footer, AnswerList, Markdown, ActionForm (toasts), AdviceFirstTest (Level 7) |
| [`lib/`](../web/lib/) | `api.ts` (server-side API caller), `site.ts` (site facts, answer order, A/B test page), `answers.ts`, `session.ts` (login cookie), `aiTraffic.ts` (AI crawler and assistant detection), `sources.ts`; tests in `*.test.mjs` |
| [`proxy.ts`](../web/proxy.ts) | Before every request: AI-visit counting for public pages, login check for `/admin` |

## Data (Neon Postgres, [`schema.sql`](../api/db/schema.sql))
| Table | Holds |
|---|---|
| `questions` | text, source, source_url, score, rank_reason, merged_into, status |
| `drafts` | question_id, version, title, body, meta_description, alt_text, json_ld, status |
| `facts` | draft_id, n, claim, source_url, snippet (exact quote), checked_on, verified |
| `reviews` | draft_id, token_hash (the link's code is never stored), expires_at, expert, decision, the expert's edits (body, title, meta description, alt text), advice, note, decided_at |
| `final_drafts` (view) | the expert's edit where there is one, else the approved draft: what every public page shows |
| `pages` | draft_id, slug, published_at (at most 20 rows) |
| `posts` | page_id, text, send_at, status, uri, likes, reposts, replies, quotes |
| `replies` | the reply we were sent, our drafted answer, status. **Deleted after the assignment.** |
| `hits` | AI crawler / AI assistant visit counts per day and page (no IP, nothing about the person) |
| `uploads` | GA4 and Search Console CSV exports |
| `suggestions` | the AI's "what to answer next" and its reasons |

## Secrets (environment variables, never committed; templates in the `.env.example` files)
- **api/** ([`.env.example`](../api/.env.example)): `DATABASE_URL`, `GEMINI_API_KEY`, `GROQ_API_KEY`, `OPENROUTER_API_KEY`, `CRON_SECRET`, `RESEND_API_KEY`, `EXPERT_EMAIL`, `MAIL_FROM`, `EXPERT_CODES`, `SITE_URL`, `BLUESKY_HANDLE`, `BLUESKY_APP_PASSWORD`, `LLM_MODE`.
- **web/** ([`.env.example`](../web/.env.example)): `API_URL`, `CRON_SECRET`, `ADMIN_USER`, `ADMIN_PASSWORD`, `NEXT_PUBLIC_SITE_URL`, `NEXT_PUBLIC_GA_ID`, `NEXT_PUBLIC_POSTHOG_PROJECT_TOKEN`, `NEXT_PUBLIC_POSTHOG_HOST`.
- **GitHub Actions** ([`jobs.yml`](../.github/workflows/jobs.yml)): `API_URL`, `CRON_SECRET`.

## Hosting and scheduling
- Two Vercel projects from this one repo: `web/` (the subdomain points here) and `api/`.
- Public pages are server-rendered, so search engines and AI crawlers see the real text.
- [GitHub Actions](../.github/workflows/jobs.yml): every 30 minutes `POST /jobs/social`; daily at 06:00 IST `POST /jobs/collect` then `/jobs/rank`.
