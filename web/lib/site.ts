// One place for the facts that appear on every page. Change them here, not in the pages.

export const SITE_NAME = "AI Atlas India";
export const HUB_URL = "https://aiatlasindia.com";
export const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL ?? "https://gpu.aiatlasindia.com";
export const GA_ID = process.env.NEXT_PUBLIC_GA_ID; // GA4 measurement ID from Vyohm, e.g. G-XXXXXXX

// The section Vyohm assigned (setup email, 22 Nov 2026).
export const SECTION_NAME = "GPU cloud and AI infrastructure in India"; // formal name
export const SECTION_TITLE = "GPU and cloud"; // short name used by the hub and in the header
export const SECTION_LEDE = "Where to rent compute in India and what it costs.";

// Exact wording required by the guide on every page. Do not edit.
export const OWNERSHIP_LINE =
  "AI Atlas India is owned by Vyohm AI Private Limited, which also sells AI products. We cover every provider, Vyohm included, by the same rules.";

// Who is credited on the About page. null = not confirmed yet, the page says so honestly.
export const BUILDER_NAME = "Rohit Maity";
// The expert reviewers, listed on the About page. Each answer page names the one who approved it, which the API sends
// (api/review/experts.py holds the same names; change both together). Only names they agreed to have shown.
export const EXPERTS = ["Sanath W, Senior DevOps Engineer", "Prince Patel"];
export const BLUESKY_URL: string | null = "https://bsky.app/profile/watermelon588.bsky.social"; // set once the automated account exists

// Links into the shared hub. These pages belong to Vyohm's hub, not to this section.
const hub = (path: string) => `${HUB_URL}${path}`;
export const NAV = [
  { label: "Sections", href: hub("/#sections") },
  { label: "Providers", href: hub("/providers/") },
  { label: "How we evaluate", href: hub("/how-we-evaluate/") },
  { label: "Editorial policy", href: hub("/editorial-policy/") },
];
export const CONTACT = { label: "Contact", href: hub("/contact/") };
export const FOOTER_GUIDE = [
  { label: "Provider index", href: hub("/providers/") },
  { label: "How we evaluate", href: hub("/how-we-evaluate/") },
  { label: "Editorial policy", href: hub("/editorial-policy/") },
  { label: "Reviewers", href: hub("/reviewers/") },
];
export const FOOTER_SITE = [
  { label: "Ownership and disclosures", href: hub("/disclosures/") },
  { label: "Contact", href: hub("/contact/") },
  { label: "Privacy", href: hub("/privacy/") },
  { label: "Section kit", href: hub("/kit/") },
];
export const SECTIONS = ["WhatsApp", "CRM", "ERP", "Voice", "Indic", "GPU", "Sellers", "Factory"];
export const THIS_SECTION = "GPU";

// Level 7: the one answer page running the A/B test (docs/EXPERIMENT.md). Kept here, not in the client
// component, because a value exported from a "use client" file is not a plain string on the server.
export const TEST_SLUG = "cost-efficient-ml-development-with-cloud-gpus-in-india";

// The home page's default order, strongest answer first. Picked by a person from what each answer shows: how many
// checked facts it cites, from how many providers' pages, and whether the expert added real advice. An answer with
// a known open error goes last until it is fixed. Answers not listed here come after, newest first.
export const STRONGEST_FIRST = [
  "cost-efficient-ml-development-with-cloud-gpus-in-india", // 24 facts, 3 providers, expert edited + advice
  "dedicated-gpu-server-providers-in-india-yotta-and-nebius-compared", // 23 facts, 2 providers, advice
  "where-to-rent-a-gpu-cheaply-in-india", // 12 facts, 3 providers, approved as written + advice
  "does-any-cloud-service-provide-free-gpu-access", // 14 facts, 4 providers, longest advice
  "comparing-cloud-gpu-options-for-model-training-in-2024", // 10 facts, 3 providers, advice
  "serverless-gpu-options-compared-for-indian-buyers", // 5 facts, 3 providers, advice
  "big-vs-small-gpu-clouds-for-fine-tuning-llms", // 10 facts, 1 provider, no advice
  "google-cloud-gpu-options-for-inference-apis", // 6 facts, 1 provider
  "best-cloud-gpu-platform-for-indian-ai-workloads-compared", // 33 facts, but the expert flagged a wrong storage price
];
