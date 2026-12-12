---
title: AIAC Lifecycle Reference (aiac-club)
scope: "Phase 0 (solo + group) and Phase 1. Phase 2 and Phase 3 are not in aiac-club."
---

# AIAC Lifecycle Reference

The **single canonical source** for the participant lifecycle used by the five `aiac-club` skills (`club`, `aiac-track-create`, `aiac-prep`, `aiac-session`, `aiac-close`). The skills read this file and do not restate it.

Vault paths below are relative to config `vault.root`; folder names come from config `vault.projects` and `program.participant_root` (`references/config.md`).

---

## State Machine

| Phase | Name | Begins with | Ends with → output | Delivery shape | In aiac-club |
|---|---|---|---|---|---|
| **0** | Onboarding | Invite sent | Session 1 done → **working setup** (vault + CLAUDE.md + private GitHub repo + router test passed) | One live session (~90 min solo, ~150 min group) | ✅ |
| **1** | Fundamentals | Session 1 closed | **1st project completed** | Async follow-ups + short optional sessions (Pull / Embedded / Hybrid / Reactivation) | ✅ |
| **2** | Second Brain Build | Phase 2 initiation session | Graduation | 2-month arc | ⛔ stop: «Phase 2 no está en aiac-club» |
| **3** | Post-Graduation | Graduation | (ongoing) | — | ⛔ stop: «Phase 3 no está en aiac-club» |

### Transitions

| Transition | Guard | Mechanism |
|---|---|---|
| 0 → 1 | Session 1 closed and the fresh-window router test (Gate 5) passed. No evidence of the result → flip with a dated `router_test: unverified` line and a 7-day Next Action. A member parked before Gate 5 is not flipped. Gate 6 `github_verified: unknown` is recorded, it does not block the flip | `aiac-close` (Phase 0) flips the tracking brief to `phase: "Phase 1"` and `stage: "post-session"` (solo Step 4.5, group Step 7.5); then `aiac-track-create --update --phase 1` augments it |
| 1 → 2 | First project completed | Out of scope: `aiac-club` reports the participant as ready and stops |
| any → Consulting | The participant asks for hands-on implementation beyond coaching | Flag it to the facilitator in the session report; the hand-off is not in this pack |

### Phase 0 internal funnel (pre-session stages)

| Stage | Name | Trigger | `stage:` value |
|---|---|---|---|
| **1** | Invited | Invitation with the Intake form sent (manual — not in this pack) | `1` |
| **2** | Prereqs | Form received → prerequisites email sent (manual — not in this pack; its text is the rendered `plantillas/prerrequisitos.es.md`) | `2` |
| **3** | Scheduled | Prerequisites confirmed → calendar slot agreed | `3` |
| **4** | Prepped | Materials sent by `/aiac-club:aiac-prep` (whoever sends them writes `stage: 4`) | `4` |
| **Live** | Session | `/aiac-club:aiac-session` | _(transient — never persisted; `stage:` stays `4`)_ |
| **Post** | Closed | `/aiac-club:aiac-close` | `"post-session"` |

The five persisted `stage:` values are `1`, `2`, `3`, `4`, `"post-session"`.

---

## Phase 0 Group Gates — CANONICAL

**Six gates.** Every file that needs them links here and does not restate them.

| Gate | Phase | What the participant pastes | Notes |
|---|---|---|---|
| **1 — Setup + Briefs** | B | Vault root listing showing the PARA folders **and** `CLAUDE.md` | — |
| **2 — GitHub (local)** | C | `gh repo view github.com/<owner>/<repo> --json nameWithOwner,visibility` showing `"visibility": "PRIVATE"` **plus** `git rev-parse HEAD` (40-character SHA; Gate 6 compares its first 7) | ⛔ **Not `git remote -v`**: a configured remote proves a URL was typed, not that a repo exists. |
| **3 — First Exercise** | D | Path of the created project brief | Must be its **final** path under the projects folder — see the routing note below. |
| **4 — Skills Config** | E | The output of paso 2.7 «Verificación final» of the rendered Skills y config prompt | No `/statusline-setup` on this path: it overwrites the `statusline.sh` that Setup paso 3.5 installed. |
| **5 — Router + Dual Close** | F | A `/session-close` line confirming the brief was updated | Plus verbal confirmation that the router test passed in a fresh window. |
| **6 — GitHub, server-side** | post-F | The SHA the **participant** prints from the API for their own repo: `gh api repos/<owner>/<repo>/commits --jq '.[0].sha[0:7]'` (Path A) | Must equal the first 7 of the Gate 2 SHA. The facilitator's own query is only a cross-check: a 404 on a participant's **private** repo is `github_verified: unknown`, never a FAIL. A pending collaborator invitation is a FAIL. |

**Live paste grid — six columns:**

```
              G1   G2   G3   G4   G5   G6
Member A      ✅   ✅   ✅   ✅   ✅   ✅
Member B      ✅   ✅   ⏳   —    —    —
Member C      ✅   🚫   —    —    —    —    (parked at G2)
```

Legend: ✅ paste received · ⏳ in flight · 🚫 parked · — gate not yet open.

⚠ **Gate 3 routing note.** `project-create` saves the brief to the inbox by design, while the Gate 5 router test resolves natural language against the projects folder. Any procedure that uses `project-create` and later tests the router carries the inbox → projects move as its own visible step (the rendered Setup does this in Fase D).

---

## Mode Resolution

The canonical precedence for every invocation. `--phase`, `--mode` and `--format` are real flags; when present they win outright.

### Out-of-scope stops (run FIRST)

- A cohort brief with `etapa:` (AIAC Círculos), or one that declares `materials: cohort-doc` → stop: «Una cohorte con `etapa:` es de AIAC Círculos, que no está en aiac-club.»
- Resolved Phase 2 or 3 → stop: «Phase 2 no está en aiac-club» / «Phase 3 no está en aiac-club».
- English materials (`idioma: en`, or a participant whose `language:` is English) → stop: «aiac-club sólo trae el camino en español».

### Phase resolution (aiac-prep, aiac-session, aiac-close, aiac-track-create)

First match wins:

1. **`--phase` flag.**
2. **Tracking brief `phase:`** — `<participant folder>/<Name> — Phase 0 Tracking.md`. The file keeps that name across all phases (it is augmented in place, never renamed). A participant with no tracking brief but a hand-made project brief that carries `phase:` → read `phase:` from that brief.
3. **Program brief Stage tables** — only when config `program.brief_path` is set and the tracking brief is missing or has no `phase:`. A row in Stage 1/2/3/4 → Phase 0; a post-session row → Phase 1.
4. **Ask the facilitator** — «Tracking brief found but no `phase:` field. Confirm phase before proceeding.»

### Sub-mode resolution — Phase 1 only

1. **`--mode` flag** (`pull|embedded|hybrid|reactivation`).
2. **Tracking brief `session_mode:`** — set by the previous close.
3. **External-sync detection** — the participant and the facilitator share a standing recurring meeting where AIAC is one item → `embedded`; if the facilitator presents first in that meeting → `hybrid`.
4. **21-day silence** — no message from the participant for 21+ days → `reactivation`.
5. **Default** → `pull`.

### Format resolution (aiac-prep, aiac-session, aiac-close)

1. **`--format` flag** (`solo|group`).
2. **The argument names a cohort brief** (Cohort resolution below) → `group`.
3. **Intake `Cohort` column** — non-empty for the participant (only when config `intake.sheet_id` is set) → `group`.
4. **Default** → `solo`.

Phase 1 group → error: «Phase 1 group sessions not yet scoped. Use `--format solo`.»

### Cohort resolution (group format)

A cohort is located **by its own brief, never by a hardcoded tree**:

1. **`--cohort-root` flag** — explicit folder.
2. **Brief lookup** — search the projects folder for the note whose `cohort:` frontmatter equals the argument (`cohort_name:` is accepted as a read alias). Files under folders named `backups`, `backup`, `archive`, `archives`, `_archive`, `archivo` or `archivos` are never the brief. Several matches → keep the one with `category: project` or `program` (agendas, grids and minutes carry the same `cohort:`); still several → keep the one named after its own folder (`<cohort>/<cohort>.md`). Still zero or several → stop and ask. A participant's own `— Phase 0 Tracking.md` is never the cohort brief.

Everything the group procedures need derives from that brief:

| Value | Resolution | Fallback if absent |
|---|---|---|
| `{{COHORT_BRIEF}}` | the matched brief | — (stop) |
| `{{COHORT_ROOT}}` | the folder containing `{{COHORT_BRIEF}}` | — (stop). If that folder holds several cohorts' notes, propose moving the brief into its own folder first; never write derived artifacts next to other cohorts' notes. |
| `{{ROSTER}}` | `participants:` (or `members:`) wikilinks on the brief | — (stop: a gap in the roster is not a pass). Never `attendees:`. |
| `{{STAFFING_MODEL}}` | `staffing_model:` — `solo` \| `co-facilitator` \| `mentor-assisted` | `solo` |
| `{{PARTICIPANT_ROOT}}` | `participant_root:` | config `program.participant_root` |
| `{{LANGUAGE}}` | `language:`; else infer `es` when `register:` mentions Spanish, tuteo or voseo | — (stop: the register sweep is directional and cannot run without it) |

**Per-participant folder:** the folder containing the member's tracking brief if one exists; otherwise `{{PARTICIPANT_ROOT}}/<Nombre>/`. All of a participant's documents live in that ONE folder.

### Ambiguity rule

If phase or format remain ambiguous after every step above, stop and ask the facilitator before generating anything. Never assume.

---

## Frontmatter Spec

Fields on the **participant tracking brief** (`<Name> — Phase 0 Tracking.md`):

| Field | Type | Values | Notes |
|---|---|---|---|
| `phase` | string | `"Phase 0"` \| `"Phase 1"` | Set at creation; flipped by `aiac-close`. Required. (`"Phase 2"`/`"Phase 3"` may exist on records from a fuller pipeline; aiac-club stops on them.) |
| `session_mode` | string | `"pull"` \| `"embedded"` \| `"hybrid"` \| `"reactivation"` | Phase 1 only; set by `aiac-close`. |
| `format` | string | `"solo"` \| `"group"` | Default `solo`. |
| `stage` | int/string | `1` \| `2` \| `3` \| `4` \| `"post-session"` | Phase 0 funnel; `"Live"` is never persisted. |
| `consulting` | object | `{date: "YYYY-MM-DD", status: "flagged"}` | Optional flag; durable across phases. |
| `cohort` | string | the cohort note's name, verbatim | Only for members of a cohort with its own note. |
| `fluency` | string | `"1/3"` \| `"2/3"` \| `"3/3"` | From Intake; used for case weighting. |
| `tier` | string | `"Pro"` \| `"Max"` \| `"Team"` | Claude plan; Pro adds the survival kit. |
| `os` | string | `"Mac"` \| `"Windows"` \| `"Linux"` | Drives OS-aware rendering. |
| `language` | string | e.g. `"Spanish (tuteo, Venezuelan)"` | Register for every generated doc and email. |
| `github_verified` | string | `true` \| `false` \| `unknown` | Written by `aiac-close` from Gate 6. |

**Program brief** (optional, config `program.brief_path`): standard brief frontmatter plus Stage 1–4 tables (the cohort axis). The tracking brief is the participant axis; update both when state changes, never merge them.

---

## Dispatch Map

| Skill | Phase 0 solo | Phase 0 group | Phase 1 solo | Phase 1 group | Phase 2 / 3 |
|---|---|---|---|---|---|
| `aiac-prep` | `prep-phase0.md` | `prep-phase0.md` + `prep-phase0-group.md` | `prep-phase1.md` | error (not scoped) | stop |
| `aiac-session` | `session-phase0.md` | `session-phase0-group.md` | `session-phase1.md` | error (not scoped) | stop |
| `aiac-close` | `close-phase0.md` | `close-phase0.md` + `close-phase0-group.md` | `close-phase1.md` | error (not scoped) | stop |
| `aiac-track-create` | `track-create-phase0.md` | `track-create-phase0.md` (per member) | `track-create-phase1.md` | `track-create-phase1.md` (per member) | stop |

All files are under `references/`.
