// Shared motion helper for the next visual phase. Respect the user's setting.
export function motionAllowed() {
  return !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
}
// The original perspective/rotation choreography remains in TrendPilot_V4.html.
