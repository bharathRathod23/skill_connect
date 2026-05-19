# Gaps

> Source: Context Wizard. Gaps are first-class outputs — every weak-evidence
> field becomes a gap rather than an invented value.
> Tags drive cycle behavior:
>
> - `blocking` — pack cannot be marked ready until resolved.
> - `non-blocking` — pack ready, but downstream cycles should be cautious.
> - `needs-human-decision` — autonomous resolver MUST defer to a human.
> - `needs-more-evidence` — needs another extraction or doc reading pass.

## Open Gaps

This new-pack cycle surfaced the gaps below. The bookkeeper assigns stable `gap_id`s when each gap is recorded; `context-manifest.yaml.gaps` and `bookkeeper-events.jsonl` are the authoritative trail.

**needs-human-decision (8):**

- `product:non_goals` — MVP non-goals not enumerated; only the developer can decide what is explicitly out of scope for v1.0.
- `tech-stack:languages` — Primary implementation language(s) not chosen; developer delegated stack selection to Conductor.
- `tech-stack:frameworks` — Web / mobile / backend frameworks not chosen.
- `tech-stack:runtime_platform` — Runtime / platform target not chosen.
- `tech-stack:dependencies` — No manifest exists; dependency set depends on framework selection.
- `tech-stack:infrastructure` — Hosting / cloud provider not chosen; user noted no cloud lock-in.
- `decisions:primary_delivery_target_conflict` — PRD §4.2 names Android v8+ as the primary platform, but `user_provided_context.md:7` overrides to PWA / web-first; reconcile and record canonical answer.
- `decisions:tech_stack_rationale` — Conductor's eventual stack selection requires explicit What/Why/Alternatives/Falsification entries per `decisions.md` format.

**needs-more-evidence (4):**

- `workflow:commit_conventions` — Target directory is not a git repository yet; cannot derive convention signal.
- `architecture:module_boundaries` — No source code exists; module boundaries cannot be inferred.
- `commands:build` — No build tooling exists; depends on tech-stack selection.
- `commands:test` — No test framework chosen; depends on tech-stack selection.

**non-blocking (13):**

- `workflow:branching_strategy` — No git repo initialised yet.
- `workflow:ci_cd` — No CI configuration; greenfield.
- `workflow:release_cadence` — No release history.
- `testing:test_layout` — No tests/ directory.
- `testing:test_runner` — No test runner chosen.
- `testing:coverage_expectations` — No coverage policy declared.
- `testing:test_data_fixtures` — No fixtures present.
- `architecture:data_flow` — High inference cost; defer until implementation begins.
- `commands:run` — No runtime entry point yet.
- `commands:lint` — No linter chosen.
- `commands:deploy` — No deploy pipeline.
- `risk-zones:hot_spots` — Not a git repo; no churn history available.
- `risk-zones:revert_prone` — No git history.

## Resolved Gaps

_(no gaps resolved yet)_

## Format

Each gap entry has:

- `gap_id` — stable id minted by the bookkeeper (`<category>-<timestamp>`).
- `description` — what's missing or uncertain, in one sentence.
- `tag` — one of the four tags above.
- `category` — which artifact area this affects.
- `source_of_uncertainty` — what specifically signaled the gap.
- `recommended_action` — concrete next step.
- `raised_at_iso` / `raised_by_actor` — bookkeeper metadata.
- `resolution` / `resolved_at_iso` / `resolved_by_actor` — set on close.

## Provenance

See `context-manifest.yaml.gaps`. Every gap mutation
(`gap_recorded` / `gap_resolved` / `gap_updated`) is in
`bookkeeper-events.jsonl`.
