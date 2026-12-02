// Checks for the home page's answer preview and search. Run from web/:  node --test lib/answers.test.mjs
import assert from "node:assert/strict";
import { test } from "node:test";
import { matches, previewOf, sortCards } from "./answers.ts";

test("the preview is the first plain paragraph, without markers or bold marks", () => {
  const body = "## Short answer\r\n\r\n| a | b |\r\n|---|---|\r\n\r\n- a bullet\r\n\r\nRent **per hour** first [1].\r\nThen compare [12].\r\n\r\nMore.";
  assert.equal(previewOf(body), "Rent per hour first. Then compare.");
  assert.equal(previewOf("## Only a heading"), "");
});

test("search needs every word, ignores case and also looks at providers", () => {
  const card = { slug: "x", title: "Fine-tuning on GPU clouds", preview: "Compare hourly prices.", trust: "", providers: ["E2E Networks"] };
  assert.equal(matches(card, ""), true);
  assert.equal(matches(card, "  e2e PRICES "), true);
  assert.equal(matches(card, "prices aws"), false);
});

test("strongest follows the picked order, unlisted answers go last (newest first); newest sorts by date", () => {
  const card = (slug, published) => ({ slug, published });
  const cards = [card("a", "2026-11-27T10:00:00+00:00"), card("b", "2026-12-02T10:00:00+00:00"),
                 card("c", "2026-11-29T10:00:00+00:00"), card("d", "2026-12-01T10:00:00+00:00")];
  const slugs = (list) => list.map((c) => c.slug).join("");
  assert.equal(slugs(sortCards(cards, "strongest", ["c", "a"])), "cabd");
  assert.equal(slugs(sortCards(cards, "newest", ["c", "a"])), "bdca");
  assert.equal(slugs(cards), "abcd"); // the original list is not changed
});
