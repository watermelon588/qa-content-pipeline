"""Ask the LLM to draft an answer from the sources, check its work, and save it.
The reply is untrusted: parse_draft() rejects anything we can't verify, so a made-up fact never reaches the table."""
import json
import re
import time
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

from psycopg.types.json import Jsonb

from core.llm.client import llm

PROMPT = (Path(__file__).parent / "prompts" / "draft.txt").read_text(encoding="utf-8")

IST = timezone(timedelta(hours=5, minutes=30))  # India has no daylight saving, so a fixed offset is exact
PUBLISHER = {"@type": "Organization", "name": "AI Atlas India", "url": "https://aiatlasindia.com"}
MIN_SNIPPET = 10   # a 3-character "quote" would match almost any page
MAX_SNIPPET = 500  # the prompt asks for at most 300; real quotes often run longer, and they're still exact
MAX_CITES = 3      # times one fact may be cited in the body
TRIES = 3          # drafts per request; each retry is told why the last one was rejected
BUDGET = 240       # seconds for the WHOLE draft request (downloads + every try). Vercel kills a request at 300 s with
                   # no error message, so we stop well before and answer with a real reason instead.
MIN_TRY = 60       # seconds a retry needs; with less left we stop and say why the last try failed


def today_ist():
    return datetime.now(IST).date()


def _norm(text):
    """The words of the text only: lower case, no punctuation or spacing. Models often "tidy" a quote when copying
    it (curly quotes, dashes, a dropped bracket) and the words are still the same, so those must still match."""
    return " ".join(re.findall(r"[\w₹$%]+", text.lower()))


def _quoted(snippet, page):
    """True if the page holds this quote word for word. A quote may skip text with "..." if every piece is there.
    (A right quote under the WRONG link stays false: the body's claim then names the wrong provider.)"""
    pieces = [p for p in (_norm(part) for part in re.split(r"\.\.\.|…", snippet)) if p]
    return bool(pieces) and all(p in page for p in pieces)


def build_prompt(question, sources):
    """Fill the three blanks in one pass, so text inside a page or the question can't be mistaken for a blank."""
    block = "\n".join(
        f'<source url="{s["url"]}">\n{s["text"].replace("</source>", "")}\n</source>' for s in sources
    )
    today = today_ist()
    values = {"question": question, "sources": block, "today": f"{today.day} {today:%B %Y}"}  # "22 November 2026"
    return re.sub(r"\{(question|sources|today)\}", lambda m: values[m.group(1)], PROMPT)


def parse_draft(raw, sources):
    """Turn the LLM's reply into a clean draft dict, or raise ValueError saying what is wrong (the message is
    shown to the LLM on the retry). Facts must quote a real source word for word; body markers must have facts."""
    match = re.search(r"\{.*\}", raw, re.S)  # tolerate ```json fences and chatter around the object
    if not match:
        raise ValueError("the reply has no JSON object")
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError as e:
        raise ValueError(f"the reply is not valid JSON: {e}") from e

    draft = {}
    for key, low, high in (("title", 1, 110), ("meta_description", 1, 200), ("alt_text", 1, 200), ("body", 200, 20_000)):
        value = data.get(key)
        value = value.strip() if isinstance(value, str) else ""
        if not low <= len(value) <= high:
            raise ValueError(f"'{key}' must be {low} to {high} characters (it is {len(value)})")
        draft[key] = value

    pages = {s["url"]: _norm(s["text"]) for s in sources}
    facts, numbers = [], set()
    for item in data.get("facts") if isinstance(data.get("facts"), list) else []:
        # A fact we can't verify is DROPPED (with every sentence that cites it, below) instead of failing the
        # whole draft: one over-long quote used to throw away an otherwise good answer and cost minutes per retry.
        try:
            n = int(item["n"])
            claim, url, snippet = (str(item[k]).strip() for k in ("claim", "source_url", "snippet"))
        except (KeyError, TypeError, ValueError):
            continue
        if (n in numbers or url not in pages or not claim or not MIN_SNIPPET <= len(snippet) <= MAX_SNIPPET
                or not _quoted(snippet, pages[url])):
            continue
        numbers.add(n)
        facts.append({"n": n, "claim": claim, "source_url": url, "snippet": snippet})

    draft["body"] = drop_unsourced(draft["body"], numbers)
    counts = Counter(int(m) for m in re.findall(r"\[(\d+)\]", draft["body"]))
    cited = set(counts)
    if not cited or len(draft["body"]) < 200:
        raise ValueError("too little of the body is backed by a checked fact. Cite facts with markers like [1], and "
                         f"copy each snippet word for word from its source ({MIN_SNIPPET} to {MAX_SNIPPET} characters)")
    # One quote can't back many different claims (code can't judge meaning, so it limits how far one fact stretches).
    overused = sorted(n for n, times in counts.items() if times > MAX_CITES)
    if overused:
        raise ValueError(f"fact(s) {overused} are cited more than {MAX_CITES} times. "
                         "Give each separate claim its own fact with its own snippet")
    draft["facts"] = [f for f in facts if f["n"] in cited]  # a fact the body never uses is dropped

    questions = data.get("expert_questions")
    questions = questions if isinstance(questions, list) else []
    draft["expert_questions"] = [str(q).strip() for q in questions if str(q).strip()][:3]
    return draft


def drop_unsourced(body, good):
    """Remove every sentence (or table row) that cites a fact number not in `good`, or that states a price or a
    percentage without citing any fact, so no number is left without a checked source. Other lines stay."""
    def bad(text):
        markers = re.findall(r"\[(\d+)\]", text)
        if not markers and re.search(r"[₹$]\s?\d|\d\s?%", text):
            return True
        return any(int(n) not in good for n in markers)

    # "[5,14]" -> "[5][14]", so a grouped marker is checked number by number like the others
    body = re.sub(r"\[(\d+(?:\s*,\s*\d+)+)\]", lambda m: "".join(f"[{n.strip()}]" for n in m.group(1).split(",")), body)
    lines = []
    for line in body.split("\n"):
        if line.lstrip().startswith("|"):  # a table row: keep or drop it whole
            kept = "" if bad(line) else line
        else:
            kept = " ".join(s for s in re.split(r"(?<=[.!?])\s+", line) if not bad(s))
        if kept.strip() or not line.strip():  # a line emptied by the cut goes; blank lines stay
            lines.append(kept)
    return "\n".join(lines).strip()


def generate(question, sources, deadline=None):
    """Draft, check, and retry with the reason if the check failed. Returns the clean draft dict.
    deadline: time.monotonic() value the whole request must end by (the router starts it before downloading).
    Raises ValueError if every try was rejected, RuntimeError if every model is down."""
    prompt = build_prompt(question, sources)
    feedback = ""
    deadline = deadline or time.monotonic() + BUDGET
    tries = 0
    while tries < TRIES and (not tries or deadline - time.monotonic() >= MIN_TRY):  # no time left: stop and say why
        tries += 1
        try:
            return parse_draft(llm(prompt + feedback, json=True, best=True, deadline=deadline), sources)
        except ValueError as e:
            error = str(e)
            feedback = (f"\n\nYOUR PREVIOUS REPLY WAS REJECTED: {error}\nCheck EVERY fact for the same problem, not only "
                        "the one named. Reply again with the corrected JSON object only.")
    raise ValueError(f"the draft was rejected {tries} time(s), last reason: {error}. Try again, or pick fewer pages")


def build_json_ld(draft):
    """Structured data for search engines (schema.org Article). Built by code from the checked fields, never
    taken from the LLM, so it is always valid and says nothing the page doesn't. Level 4 adds the page address,
    publish date and the expert reviewer once those exist."""
    return {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": draft["title"],
        "description": draft["meta_description"],
        "inLanguage": "en-IN",
        "dateModified": today_ist().isoformat(),
        "author": PUBLISHER,
        "publisher": PUBLISHER,
        "citation": sorted({f["source_url"] for f in draft["facts"]}),
    }


def save_draft(conn, question_id, draft):
    """Save the draft as the next version for this question, plus its facts. Returns (draft_id, version)."""
    version = conn.execute(
        "SELECT COALESCE(MAX(version), 0) + 1 FROM drafts WHERE question_id = %s", (question_id,)
    ).fetchone()[0]
    draft_id = conn.execute(
        "INSERT INTO drafts (question_id, version, title, body, meta_description, alt_text, json_ld, expert_questions) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id",
        (question_id, version, draft["title"], draft["body"], draft["meta_description"], draft["alt_text"],
         Jsonb(build_json_ld(draft)), draft["expert_questions"]),
    ).fetchone()[0]
    for fact in draft["facts"]:
        conn.execute(
            "INSERT INTO facts (draft_id, n, claim, source_url, snippet, checked_on) VALUES (%s, %s, %s, %s, %s, %s)",
            (draft_id, fact["n"], fact["claim"], fact["source_url"], fact["snippet"], today_ist()),
        )
    return draft_id, version
