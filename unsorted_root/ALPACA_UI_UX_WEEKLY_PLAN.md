# ALPACA Options Lab — UI/UX Weekly Change Plan (Weeks 1–14)

Date: January 2, 2026
Scope: Per-week UI/UX change plan aligned to the AGEP 14-week roadmap. Each week's entry describes the UI/UX work to be delivered at the end of that week, acceptance criteria, testing notes, and rollout guidance. Oracle Cloud integrations are excluded from this plan.

---

Principles applied across all weeks
- Maintain backwards compatibility for existing Dash users during transition.
- Changes are incremental: every week ends with a testable, deployable artifact (visual spec, static HTML, or JS/CSS change) so production can be validated by UX and engineering.
- Accessibility, keyboard navigation, and responsiveness are non-negotiable acceptance criteria.
- Provide Playwright selectors and snapshot targets for each visual change to enable automated verification.

---

Week 1 — Baseline: Minimal UI changes; UX audit and micro-interaction catalog

Objective
- Produce a complete inventory of current UI components in `alpaca-options-lab` (Dash layout, chart widgets, chain table components, command palette, admin monitors).
- Deliver a micro-interaction catalog describing existing behaviors, keyboard shortcuts, and known DOM fragilities.

UI Deliverables
- `ui_inventory.json`: list of components, their file locations, primary selectors, and current responsibilities.
- `micro_interaction_catalog.md`: documented behaviors (hover, click, drag), expected timing, and edge-case notes.

Expected Changes
- No visual/functional changes to production UI other than adding data-* attributes and stable IDs to fragile elements to enable deterministic Playwright tests. (Non-destructive DOM annotations.)

Acceptance Criteria
- `ui_inventory.json` present in repo root.
- All main interactive elements have stable selectors (data-test-id) added where missing.
- Playwright smoke test can locate the main pages by stable selectors.

Testing
- Run the existing Playwright clicker tests; update selectors to use new `data-test-id` attributes.

Rollout
- Safe, low-risk change; can be merged immediately. Notify QA about selector updates.


Week 2 — Chain UX stabilization & quick-order microflows

Objective
- Improve chain table ergonomics and add a compact quick-order microflow for rapid limit order entry.

UI Deliverables
- Chain row redesign spec (compact and expanded states).
- Quick-order widget mock and implementation: small overlay near each strike that supports quantity, price, and one-click preview.

Expected Changes
- Chain rows will have a condensed default layout with a toggle to expand for deep details.
- Quick-order overlay is keyboard-accessible: focusable via `Tab`, `Enter` opens, `Esc` closes.
- Inline validation messages for poor liquidity / invalid size.

Acceptance Criteria
- Chain page load time unchanged by more than 10% (performance budget).
- Quick-order flow passes Playwright end-to-end: open overlay, submit preview, cancel.
- Accessibility: overlay has aria-labelledby and roles; overlay is navigable via keyboard only.

Testing
- Add Playwright tests targeting `data-test-id=