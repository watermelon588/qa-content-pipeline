# Level 7: A/B test on one answer page

_Plan written 1 Dec 2026, before the test started. The results section is filled in when it stops._

## What we test
- **Page:** https://gpu.aiatlasindia.com/q/cost-efficient-ml-development-with-cloud-gpus-in-india
- **Control:** the page as it is: the answer, then the expert's advice box ("From [expert]"), then sources.
- **Test:** the same page with the expert's advice box moved **above** the answer.
- Presentation only. Same words, same facts, same sources, same URL. No new AI wording, so no new expert approval is needed (guide, Level 7).

## Hypothesis
A short, human-written verdict at the top gives readers a reason to keep going, so readers who see the expert's advice first scroll further down the answer than readers who see it last.

## Metric
- **Primary:** scroll depth. PostHog adds `$prev_pageview_max_scroll_percentage` (0 to 1, how far down the page the visitor got) to the `$pageleave` event when someone leaves the page. Compared as the **mean per variant**.
- **Secondary:** time on page, `$prev_pageview_duration` (seconds) on the same event.
- **Who counts:** visitors PostHog put in a variant (it records an exposure when the page reads the flag).

## When we stop, and how we decide
- **Stop:** 8:00 PM IST on Wed 2 Dec 2026, whatever the numbers say (the submission deadline is 11:59 PM that day).
- **Call a winner only if both hold:** at least 100 exposed visitors in each variant, **and** PostHog gives one variant at least 95% chance to win. Otherwise the result is **"not enough data to call it"**, reported with the numbers.
- We expect "not enough data": the site is new and the test runs about a day. That is the honest outcome, and we will not extend the test or drive traffic to it (no friends clicking, no planted links).

## Set-up
- **Tool:** our own free PostHog account (US cloud), not Vyohm's. Feature flag key `expert-advice-above-or-below-the-answer` (PostHog named it after the experiment), variants `control` and `test`, 50/50.
- **Code:** `web/components/AdviceFirstTest.tsx` (about 35 lines) and a few lines in `web/app/(site)/q/[slug]/page.tsx`. PostHog's script is downloaded and started **only on this one page**, and only when `NEXT_PUBLIC_POSTHOG_PROJECT_TOKEN` is set. Click tracking, session replay and surveys are off; no one is identified, so no person profiles.
- **Disclosure:** the test page says a layout test is running and what the PostHog cookie records.
- **Kit rule:** the design kit says no trackers of our own. The guide's Level 7 explicitly asks for our own PostHog or GrowthBook account, so PostHog runs for this test only, on this page only, and is removed afterwards.

## Google's testing rules ([Google: minimize A/B testing impact](https://developers.google.com/search/docs/crawling-indexing/website-testing))
- **No cloaking:** the server sends every visitor and Googlebot the same HTML (the control order). The variant only changes order in the browser, the same way for a crawler that runs JavaScript as for a person.
- **No variant URLs**, so no redirects are needed; the page keeps its own `rel="canonical"`.
- **Remove the test when it ends:** on 3 Dec, delete `AdviceFirstTest.tsx`, put the two lines back in the page, uninstall `posthog-js`, and remove the PostHog variables in Vercel.

## Known weaknesses
- **Flicker:** in the test variant, the advice box moves to the top a moment after the page loads (once PostHog answers). Visitors who scroll in that moment may see a jump.
- **Short and small:** about one day of a new site's traffic. Bots that run JavaScript may be counted.
- **Leaves by link:** if a visitor follows a link inside the site, PostHog stays on for that visit and records the next page too. Only this page's `$pageleave` events are used.

## Results
- **Ran:** launched 2 Dec (about midday IST); the flag key in the code was wrong for the first part, so until `1e485a9` went live every visitor saw control. Stop time: 8 PM IST, 2 Dec.
- **Traffic context:** GA4 counts 19 active users on the whole site from 21 Nov to 2 Dec, so the pre-set bar (100 exposed visitors per variant) could not be reached.
- **One of the exposures is ours:** a check visit on 2 Dec landed in `test`. Leave it out.
- **Verdict: not enough data to call it.** PostHog's per-variant counts, mean scroll depth and win probability: _add from the PostHog results screenshot_ (`submission/screens/5-posthog-experiment.png`).
- **Next:** remove the test on 3 Dec as planned.
