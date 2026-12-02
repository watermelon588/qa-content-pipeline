// What the home page's answer list shows and searches. Plain functions, so they can be tested without a browser
// (run from web/:  node --test lib/answers.test.mjs).

/** One answer on the home page. `trust` is empty if the answer's details couldn't be loaded. */
export type AnswerCard = {
  slug: string;
  title: string;
  preview: string;
  trust: string;
  providers: string[];
  bluesky: string | null; // link to our Bluesky post about it, once sent
  published: string; // when it went live (ISO date), for "Newest first"
};

export type SortBy = "strongest" | "newest";

/** A sorted copy. "strongest" follows the hand-picked `order` (slugs); answers not in it go last, newest first. */
export function sortCards(cards: AnswerCard[], by: SortBy, order: string[]): AnswerCard[] {
  const newest = (a: AnswerCard, b: AnswerCard) => Date.parse(b.published) - Date.parse(a.published);
  const place = (c: AnswerCard) => (order.includes(c.slug) ? order.indexOf(c.slug) : order.length);
  return [...cards].sort(by === "newest" ? newest : (a, b) => place(a) - place(b) || newest(a, b));
}

/** The first ordinary paragraph of an answer: no headings, lists, tables, [n] fact markers or ** bold marks. */
export function previewOf(body: string): string {
  const paragraph = body
    .replace(/\r/g, "")
    .split(/\n\s*\n/)
    .map((block) => block.trim())
    .find((block) => block && !/^(#|\||[-*]\s)/.test(block));
  return (paragraph ?? "")
    .replace(/\s*\[\d+\]/g, "")
    .replace(/\*\*/g, "")
    .replace(/\s+/g, " ");
}

/** True when every typed word appears somewhere in the question, the preview or a provider's name. */
export function matches(card: AnswerCard, query: string): boolean {
  const text = [card.title, card.preview, ...card.providers].join(" ").toLowerCase();
  return query.toLowerCase().split(/\s+/).every((word) => text.includes(word));
}
