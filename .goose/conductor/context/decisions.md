# Decisions

> Source: Context Wizard. Decisions are extracted from doc evidence (ADRs,
> README sections, design docs), historical patterns in commits, or
> user-confirmed statements via the orientation skill. Inference alone is
> not enough — every decision listed here has a `source_pointer`.

## Format

Each decision lists:

- **What** — the decision in one sentence.
- **Why** — the rationale (must trace to a source).
- **Alternatives** — what was considered and rejected.
- **Falsification** — what would make us reverse this.
- **Source** — file:line, commit SHA, or interview answer ID.

## Decisions

### D1 — Web application (PWA) is the primary delivery target

- **What:** Build SkillConnect as a web-first Progressive Web App as the primary delivery target.
- **Why:** Developer is operating greenfield with no existing infra, no team constraints, and no cloud-provider lock-in; web-first lets a small team ship one codebase that covers desktop and low-end-device browsers.
- **Alternatives:** Native Android-first (the PRD §4.2 default; Android v8+ named "Primary platform — highest India market share") and parallel native iOS launch. _(needs-more-evidence)_ on detailed rejection rationale.
- **Falsification:** Stakeholders reaffirm Android-primary per PRD §4.2; or India-market data shows native-app retention materially beats PWA for personal-services bookings.
- **Source:** `user_provided_context.md:7` (2026-05-18). NOTE: This overrides PRD §4.2 which names Android v8+ as the primary platform; a `needs-human-decision` gap is open to reconcile.

### D2 — Tech-stack and architecture selection delegated to Conductor

- **What:** All concrete tech-stack and architecture choices (language, framework, database, hosting, etc.) are delegated to Conductor to select "what is technically best-in-class" for the product described in the PRD.
- **Why:** Developer has no existing infra, no team constraints, and no cloud-provider lock-in (greenfield).
- **Alternatives:** Developer-prescribed stack; vendor-locked stack. Not chosen — developer explicitly delegated.
- **Falsification:** Developer asserts a specific stack preference that overrides Conductor's selection.
- **Source:** `user_provided_context.md:5-9` (2026-05-18).

## Provenance

See `context-manifest.yaml`. Decisions without strong evidence are tracked
as `needs-human-decision` gaps in `gaps.md`, not invented entries here.
