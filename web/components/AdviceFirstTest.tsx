"use client";
// Level 7 A/B test (plan and results: docs/EXPERIMENT.md). Rendered on ONE answer page only, so PostHog never
// loads anywhere else. The server always sends the normal order (answer, then the expert's advice), which is
// what Googlebot and visitors without JavaScript see. In the browser, PostHog puts each visitor in "control"
// or "test"; "test" moves the advice above the answer. Same words, same URL, only the order changes.
// Docs: https://posthog.com/docs/libraries/next-js and https://posthog.com/docs/experiments/adding-experiment-code
import { useEffect, useState, type ReactNode } from "react";

const FLAG = "expert-advice-above-or-below-the-answer"; // the experiment's feature flag key in PostHog
const KEY = process.env.NEXT_PUBLIC_POSTHOG_PROJECT_TOKEN;

export default function AdviceFirstTest({ body, advice }: { body: ReactNode; advice: ReactNode }) {
  const [adviceFirst, setAdviceFirst] = useState(false);

  useEffect(() => {
    if (!KEY) return; // no key = test switched off: normal page, nothing sent
    // Imported here, not at the top, so the PostHog code is only downloaded on the test page.
    import("posthog-js").then(({ default: posthog }) => {
      posthog.init(KEY, {
        api_host: process.env.NEXT_PUBLIC_POSTHOG_HOST,
        defaults: "2026-08-30", // records pageviews and page leaves; a page leave carries how far the visitor scrolled
        person_profiles: "identified_only", // we never identify anyone, so no person profiles are made
        // Only what the test needs. The project's dashboard settings could switch these on otherwise.
        autocapture: false,
        capture_dead_clicks: false,
        capture_heatmaps: false,
        capture_performance: false,
        capture_exceptions: false,
        disable_session_recording: true,
        disable_surveys: true,
      });
      // getFeatureFlag (not getAllFlags) is what records that this visitor saw a variant ("exposure").
      posthog.onFeatureFlags(() => setAdviceFirst(posthog.getFeatureFlag(FLAG) === "test"));
    });
  }, []);

  return adviceFirst ? <>{advice}{body}</> : <>{body}{advice}</>;
}
