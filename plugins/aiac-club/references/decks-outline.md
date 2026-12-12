---
category: reference
tags:
  - ai-acceleration-club
  - phase-0-group
  - presentation-architecture
description: "Outline of the eight live decks of a Phase 0 group session, one per phase block. Each facilitator builds their own decks from this outline and lists their URLs in config decks.es; the agenda and the post-condition read them from there."
---

# Phase 0 Group Session — Deck outline

**Your decks, your links.** This plugin ships no decks. Build your own from the outline below (Google Slides, Keynote, PowerPoint — anything you can screen-share) and list their URLs, in the order Deck 1 → Deck 8, in config `decks.es` (`references/config.md`). `aiac-prep` then puts each deck's link next to its phase in the Session Agenda, and `artifacts/aiac-prep-postcondition.py` checks that the agenda carries them. With `decks.es` empty, the agenda names each deck without a link and the post-condition does not check links.

## The dual-artifact model

A live teaching deck and an async knowledge base are **different products**. Don't try to use one tool for both.

| Artifact | Tool | Purpose | Who uses it | When |
|---|---|---|---|---|
| **Live deck** (8 sets, mapped to phase blocks) | Google Slides | Slide-by-slide manual control synced to the facilitator's spoken script during the live call | The facilitator presents; the cohort sees it during the session | Live, screen-shared |
| **Async knowledge base** (optional) | e.g. NotebookLM | Chat-with-sources, audio overview, briefing docs — members dig in between sessions | Cohort members async | Pre-read + post-session reference |

Both pull from the same source library. The Google Slides themselves can be ingested by NotebookLM as a source, so the two artifacts cross-feed.

## Why NOT NotebookLM for the live deck

NotebookLM's outputs (Audio Overview, Video Overview, Briefing Doc, Mind Map, Slide Deck via `generate slide-deck`) are **AI-generated narratives**. They follow NotebookLM's interpretation of the sources, not the facilitator's curated message hierarchy. Calling something "Slide 3" in NotebookLM doesn't give you slide-by-slide control to advance/pause/back-track in sync with what the facilitator is saying. For a live session that depends on tight script-to-visual sync, this is the wrong tool.

NotebookLM's `generate slide-deck` output (downloaded as PPTX) could be used as a **starting draft** that's then edited in Google Slides — useful for content-heavy decks like Deck 3 (Obsidian/PARA/GTD). But the final live deck always lives where the facilitator can advance it manually.

## Choosing a tool

| Tool | Verdict |
|---|---|
| **Google Slides** ✅ | Native to Workspace stack; `gws` CLI access; easy share with cohort post-session; NotebookLM can ingest as source; Google Meet screen-share is frictionless |
| Keynote | Mac-only sharing friction; harder to update collaboratively; no NotebookLM ingest |
| Marp / reveal.js | Git-trackable in plugin repo (good), but plainer visually; weaker in Spanish typography |
| PowerPoint | Worse aesthetics; no upside |
| Obsidian Advanced Slides | In vault (good), but rough presentation experience; cohort doesn't have Obsidian |

## The 8 decks (mapped 1:1 to session phases)

Keep them in one folder you can share with the cohort after the session.

### Deck 1 — Why AI Acceleration Club (Phase A — pre-Block 0)

**Slides:** 5 · **Live time:** 5 min in Phase A kickoff · **Async:** can go with the invitation as a pre-read

| # | Slide | Speaker note |
|---|-------|--------------|
| 1 | Title — circle name, date | Welcome; ground in why we're here |
| 2 | The Program: Phase 0 → Phase 1 → what comes after | Visual progression map |
| 3 | Why Circles (not 1-on-1) | Peer-driven learning thesis |
| 4 | What Phase 0 Achieves | Vault + repo + case + router in 2 hrs |
| 5 | What's Next (Phase 1 preview) | Async homework → first project |

### Deck 2 — Demo Framing (Phase A — Block 1)

**Slides:** 3 · **Live time:** 3 min during/around the live demo

| # | Slide | Speaker note |
|---|-------|--------------|
| 1 | "3 Key Messages" | CLAUDE.md = system's brain / `/session-close` discipline / corrections-as-learning |
| 2 | Live demo context | Tailored to the cohort's industry (`references/demo-bank.md`) |
| 3 | "What you just saw" recap | Three things Claude did autonomously |

### Deck 3 — Obsidian / PARA / GTD (Phase A — Block 1.5)

**Slides:** 8 · **Live time:** 7 min walkthrough

| # | Slide | Speaker note |
|---|-------|--------------|
| 1 | Title — Tu Segundo Cerebro | Frame Obsidian as second-brain |
| 2 | Plain-text markdown, yours forever | No vendor lock-in |
| 3 | PARA framework | Projects / Areas / Reference / Archives |
| 4 | GTD: Capture → Clarify → Organize → Engage | The 4 GTD moves |
| 5 | Wikilinks + graph view | Connect notes → network |
| 6 | Command palette (cmd+P) | Discoverability |
| 7 | Where Claude Code fits in | CLAUDE.md = rules; folders = data |
| 8 | "Your vault is about to populate" | Cliffhanger for Phase B |

### Deck 4 — Git/GitHub 101 (Phase C — NEW vs 1-on-1)

**Slides:** 8-10 · **Live time:** 3 min TEACH block before the demonstrator goes

This deck carries the most rework risk; revise it after your first cohort's retro.

| # | Slide | Speaker note |
|---|-------|--------------|
| 1 | What is version control? | "Time-machine for your files" |
| 2 | Repo = folder with history | Show before/after screenshot |
| 3 | Commits as save-states | Describe + capture snapshot |
| 4 | Branches = parallel realities (briefly) | Don't dwell |
| 5 | Remote (GitHub) vs local | Why push matters |
| 6 | The 5-command workflow | init → add → commit → remote → push |
| 7 | Why we use this for the vault | Backup, collaboration, rollback |
| 8 | .gitignore | Never commit secrets/data |
| 9 | Common gotchas | Auth, merge conflicts |
| 10 | "You're about to do this in 10 min" | Cliffhanger for Phase C PARALLEL |

### Deck 5 — Setup prompt intro (Phase B kickoff)

**Slides:** 3 · **Live time:** 2 min

| # | Slide | Speaker note |
|---|-------|--------------|
| 1 | What the Setup prompt does | The steps → a complete environment |
| 2 | CLAUDE.md chain | Global router → vault → repo |
| 3 | TWO briefs per participant (NEW) | Case + Journey, same folder |

### Deck 6 — Skills + Plugins intro (Phase E kickoff)

**Slides:** 3 · **Live time:** 2 min

| # | Slide | Speaker note |
|---|-------|--------------|
| 1 | What is a Skill | Reusable procedure, invoke with `/name` |
| 2 | Compound Engineering + Superpowers plugins | What they give you |
| 3 | "Skills activate in NEW sessions only" | Critical setup for Phase F |

### Deck 7 — Status Line + Context Window (pre-read async; Phase E confirmation)

**Slides:** 3-4 · **Live time:** 1 min in Phase E to confirm status line is visible

| # | Slide | Speaker note |
|---|-------|--------------|
| 1 | Why context window matters | Quality degrades past thresholds |
| 2 | The 3 thresholds | 50% target / 50-70% degraded / 70%+ wall |
| 3 | Compaction options | `/session-close` + `/clear` OR `/compact` |
| 4 | Status line shows it at a glance | Installed by Setup paso 3.5 (never `/statusline-setup`, which overwrites it) |

### Deck 8 — First Exercise + Homework framing (Phase D kickoff)

**Slides:** 3-4 · **Live time:** 3 min TEACH

| # | Slide | Speaker note |
|---|-------|--------------|
| 1 | Camino A vs Camino B | Data-ready vs needs-to-gather |
| 2 | "Kickoff not finish" | 10-min scaffold; depth = homework |
| 3 | Week 1 homework overview | Points to Next Steps Brief PART 1 |
| 4 | "When stuck, come back" | No-shame async support model |
