#!/usr/bin/env python3
"""
aiac-prep-postcondition.py — BLOCKING post-condition gate for `/aiac-club:aiac-prep`.

Group mode (`--cohort`) checks that the Session Agenda exists, embeds the configured
deck URLs, lists every canonical gate, and that every member's ONE folder holds the
generator-named materials (`tools/generar.NOMBRES`), each stamped with the generator's
mark and free of unfilled markers. Solo mode (`--participante <folder>`) checks one
participant's folder the same way.

EXIT CONTRACT
-------------
    0  every assertion passed
    1  actionable: a promised artifact is missing or malformed
    2  THE CHECK ITSELF FAILED — could not resolve, could not read, unexpected error

Callers MUST treat exit 2 exactly like exit 1. A check that could not look and a
check that found nothing emit the same silence otherwise, and silence is never a pass.

Vault root: `--vault`; else config `vault.root`; else `AIAC_VAULT_ROOT`; else the current
folder when it contains `00 HUB/` or `.obsidian/`; else exit 2 (ask). Never resolved through
a ~/CLAUDE.md router: a guessed vault could be the wrong tree.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
import unicodedata


def fold(s: str) -> str:
    """Accent- and case-insensitive key for matching a roster name to a filename.

    Spanish rosters carry accents that filenames often drop ('José Pérez' on the
    roster, 'Jose Perez' on disk). An exact-path check would report phantom failures
    on a complete cohort, and a gate that cries wolf gets waived.
    """
    return "".join(
        c for c in unicodedata.normalize("NFD", s.casefold()) if unicodedata.category(c) != "Mn"
    ).strip()

# The canonical gate count lives in references/aiac-lifecycle.md § Phase 0 Group Gates.
# It is parsed from that file rather than hardcoded here, so this checker cannot be the
# next thing that drifts. If the parse fails, that is exit 2, not a default.
LIFECYCLE_REL = "references/aiac-lifecycle.md"

# AIAC phase letter → generar.NOMBRES key of that phase's artifact (labels only; never a path).
DEFAULT_PHASE_INPUTS = {
    "B": "setup",
    "E": "skills-config",
    "post": "next-steps",
}

# Checked for every member unconditionally — not "AIAC lifecycle phases" the way B/E/post
# are, just always-expected generator outputs (pre-flight prompt + the participant's own
# profile). Kept separate from DEFAULT_PHASE_INPUTS because they have no phase letter.
GENERATOR_ONLY_KEYS = ["prevuelo", "perfil"]

# The full set of generar.NOMBRES keys this gate expects in a member's ONE folder, in
# the order the brief specifies. Built from DEFAULT_PHASE_INPUTS + GENERATOR_ONLY_KEYS
# so there is exactly one place that lists "setup" before "skills-config" etc.
GENERATOR_EXPECTED = list(DEFAULT_PHASE_INPUTS.values()) + GENERATOR_ONLY_KEYS

PHASE_LABELS = {
    "B": "Phase B setup+project prompt",
    "C": "Phase C material",
    "D": "Phase D material",
    "E": "Phase E skills config prompt",
    "F": "Phase F material",
    "post": "Next Steps Brief",
}

# Readable label per generar.NOMBRES key, for the generator-canonical (undeclared layout)
# findings — distinct from PHASE_LABELS, which is keyed by AIAC phase letter and stays in
# use for a declared `phase_inputs:` layout.
GENERATOR_LABELS = {
    "setup": "Claude Code Setup Prompt",
    "skills-config": "Skills and Config prompt",
    "next-steps": "Next Steps Brief",
    "prevuelo": "Prompt de pre-vuelo",
    "perfil": "perfil-aiac.md",
}

# The prefix generar.render() stamps on every rendered (non-perfil) output is imported from
# generar.MARCA_PREFIJO in import_generar() — one constant, never a copy typed here.
GENERATOR_MARKER = None  # set by import_generar()

# An unresolved conditional block left in rendered output — generar.render() always
# resolves or raises on these, so finding one means the file did not come from a clean
# render (or was hand-edited after).
RE_BLOQUE_CRUDO = re.compile(r"\{\{#si\b|\{\{/si\}\}|\{\{#no\b|\{\{/no\}\}")


def resolve_phase_inputs(fm: dict) -> tuple[dict, bool]:
    """Read `phase_inputs:` from the cohort brief (a cohort may declare its own layout).

    Declared form (flat, so the dependency-free parser can read it):

        phase_inputs:
          - "B|materiales/Setup — {name}.md"
          - "post|materiales/Next Steps — {name}.md"

    Left of the pipe is the phase key; right is a path template resolved against the
    cohort root; `{name}` interpolates the participant. Returns (mapping, declared).
    A declared layout is checked for EXISTENCE only (hand-made materials carry no
    generator mark). Undeclared → ({}, False) and the generator layout applies.
    """
    declared = fm.get("phase_inputs")
    if not isinstance(declared, list) or not declared:
        return {}, False
    out: dict[str, str] = {}
    for row in declared:
        if not isinstance(row, str) or "|" not in row:
            continue
        phase, _, pattern = row.partition("|")
        out[phase.strip()] = pattern.strip()
    return (out, True) if out else ({}, False)

GATE_RE = re.compile(r"\bGate\s+([1-9])\b")

# Folders whose copies of a brief are NOT the brief: dated backups and archives carry the
# same `cohort:` and `category:` and would make every lookup ambiguous. Pruned by folder
# name (accent/case-folded).
EXCLUDED_DIRS = {"backups", "backup", "archive", "archives", "_archive", "archivo", "archivos"}

# Agendas of ONE session may be split across days. The newest agenda's date and every
# agenda dated up to this many days before it are one session; older agendas belong to
# earlier sessions.
SESSION_WINDOW_DAYS = 6
RE_FECHA = re.compile(r"(\d{4}-\d{2}-\d{2})")


class CheckError(Exception):
    """Raised when the check itself cannot proceed. Always becomes exit 2."""


# Facilitator config (tools/config.py). Filled by load_config(); defaults come from there.
CONFIG: dict = {}
PROJECTS_REL = "01 PROJECTS"
CONFIG_PARTICIPANT_ROOT = "01 PROJECTS/AI Acceleration/AI Acceleration Phase0"
CONFIG_DECKS: list = []


def load_config(plugin_root: str, need_file: bool) -> None:
    """Read the keys this gate uses. A missing config is exit 2 only when the vault must
    come from it (group mode without --vault); a broken one is always exit 2."""
    global PROJECTS_REL, CONFIG_PARTICIPANT_ROOT, CONFIG_DECKS
    tools_dir = os.path.join(plugin_root, "tools")
    if tools_dir not in sys.path:
        sys.path.insert(0, tools_dir)
    try:
        import config as cfgmod  # type: ignore
    except Exception as exc:  # noqa: BLE001
        raise CheckError(f"cannot import tools/config.py: {exc}") from exc
    try:
        raw = cfgmod.cargar()
    except cfgmod.NoPudo as exc:
        if need_file or os.path.isfile(str(cfgmod.ruta())):
            raise CheckError(str(exc)) from exc
        raw = {}
    for key in ("vault.projects", "program.participant_root", "decks.es"):
        CONFIG[key] = cfgmod.valor(raw, key)
    # config → AIAC_VAULT_ROOT → the folder Claude Code was opened in if it looks like a
    # vault (00 HUB/ or .obsidian/); never a router file. Empty = stop and ask.
    CONFIG["vault.root"] = cfgmod.vault_root(raw)
    PROJECTS_REL = CONFIG["vault.projects"]
    CONFIG_PARTICIPANT_ROOT = CONFIG["program.participant_root"]
    decks = CONFIG["decks.es"]
    CONFIG_DECKS = [d for d in decks if isinstance(d, str) and d.strip()] if isinstance(decks, list) else []


# --------------------------------------------------------------------------- utils


def read_text(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError as exc:
        raise CheckError(f"cannot read {path}: {exc}") from exc


def parse_frontmatter(text: str) -> dict:
    """Minimal YAML-frontmatter reader: scalars and simple '- ' lists only.

    Deliberately dependency-free (pyyaml is not guaranteed on a facilitator's
    machine, and this gate must run anywhere the skill runs).
    """
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    out: dict = {}
    key = None
    for raw in text[3:end].splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw.lstrip().startswith("- ") and key:
            out.setdefault(key, [])
            if isinstance(out[key], list):
                out[key].append(raw.lstrip()[2:].strip().strip('"').strip("'"))
            continue
        if ":" in raw and not raw.startswith((" ", "\t")):
            key, _, val = raw.partition(":")
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            out[key] = val if val else []
    return out


def canonical_gate_count(plugin_root: str) -> int:
    """Read the gate count from the canonical table. A failed parse is exit 2."""
    path = os.path.join(plugin_root, LIFECYCLE_REL)
    text = read_text(path)
    marker = "## Phase 0 Group Gates"
    idx = text.find(marker)
    if idx == -1:
        raise CheckError(
            f"canonical gate table not found in {path} (looked for '{marker}'). "
            "Refusing to assume a count."
        )
    # The section runs to the next level-2 heading, not a fixed window (L8).
    nxt = text.find("\n## ", idx + len(marker))
    section = text[idx : nxt if nxt != -1 else len(text)]
    gates = {int(m) for m in GATE_RE.findall(section)}
    if not gates:
        raise CheckError(f"canonical gate table in {path} lists no gates. Refusing to assume.")
    return max(gates)


# ----------------------------------------------------------------- cohort resolution

# A member's own tracking brief ("<Name> — Phase 0 Tracking.md") is per-person,
# not the cohort's brief — even if it happens to carry a `cohort:`/`cohort_name:` field
# matching the cohort under check. It must never be mistaken FOR the cohort brief.
TRACKING_BRIEF_SUFFIX = " — Phase 0 Tracking.md"


def _cohort_field(fm: dict) -> str | None:
    """A brief's cohort identity — `cohort:` primary, `cohort_name:` an accepted alias."""
    return fm.get("cohort") or fm.get("cohort_name")


def resolve_cohort(vault: str, cohort: str, explicit_root: str | None) -> tuple[str, str, dict]:
    """Return (cohort_brief_path, cohort_root, frontmatter).

    Per aiac-lifecycle.md § Cohort resolution: located by its own brief, never a
    hardcoded tree. Zero or multiple matches is exit 2 — never a guess. Matches on
    `cohort:` or its `cohort_name:` alias; never on a per-member tracking brief (see
    TRACKING_BRIEF_SUFFIX).
    """
    if explicit_root:
        root = os.path.abspath(explicit_root)
        if not os.path.isdir(root):
            raise CheckError(f"--cohort-root does not exist: {root}")
        briefs = sorted(glob.glob(os.path.join(glob.escape(root), "*.md")))  # M5: «[» in a folder name
        for b in briefs:
            if b.endswith(TRACKING_BRIEF_SUFFIX):
                continue
            fm = parse_frontmatter(read_text(b))
            if _cohort_field(fm) == cohort:
                return b, root, fm
        raise CheckError(f"no brief with cohort: '{cohort}' found in {root}")

    projects = os.path.join(vault, PROJECTS_REL)
    if not os.path.isdir(projects):
        raise CheckError(f"vault has no '{PROJECTS_REL}' at {projects} (config key vault.projects)")

    matches: list[tuple[str, dict]] = []
    for dirpath, dirnames, filenames in os.walk(projects):
        dirnames[:] = [d for d in dirnames if not d.startswith(".") and fold(d) not in EXCLUDED_DIRS]
        for fn in filenames:
            if not fn.endswith(".md") or fn.endswith(TRACKING_BRIEF_SUFFIX):
                continue
            full = os.path.join(dirpath, fn)
            try:
                head = read_text(full)[:4000]
            except CheckError:
                continue
            fm = parse_frontmatter(head)
            if _cohort_field(fm) == cohort:
                matches.append((full, fm))

    # The cohort's own brief is a project/program note. Derived artifacts that
    # legitimately carry the same cohort: value — the Session Agenda, the Pre-Flight
    # grid, meeting minutes — are NOT the brief. Filter by category rather than by
    # filename, which varies per program.
    if len(matches) > 1:
        primary = [m for m in matches if m[1].get("category") in ("project", "program")]
        if len(primary) == 1:
            matches = primary
        elif len(primary) > 1:
            # Last tiebreak: a cohort brief is named after its own folder
            # (`<cohort>/<cohort>.md`); a stray copy elsewhere in the tree is not.
            named = [
                m for m in primary
                if fold(os.path.splitext(os.path.basename(m[0]))[0])
                == fold(os.path.basename(os.path.dirname(m[0])))
            ]
            if len(named) == 1:
                matches = named

    if not matches:
        raise CheckError(
            f"no brief found with frontmatter cohort: '{cohort}' anywhere under {projects}. "
            "The cohort is located by its own brief — add the 'cohort:' (or 'cohort_name:') "
            "field or pass --cohort-root."
        )
    if len(matches) > 1:
        listing = "\n".join(f"    {p}" for p, _ in matches)
        raise CheckError(f"cohort '{cohort}' is ambiguous — {len(matches)} briefs match:\n{listing}")

    brief, fm = matches[0]
    return brief, os.path.dirname(brief), fm


# ------------------------------------------------------- generator-canonical materials


def import_generar(plugin_root: str):
    """Import `tools/generar.py` from the plugin so filenames come from ONE source.

    Filenames and the generator mark come from the generator itself (`NOMBRES`,
    `MARCA_PREFIJO`), so a naming convention never lives in two places.

    A failed import is exit 2 (CheckError) — never a silent skip of the generator-name
    checks; that would make an unreachable generator look identical to a passing gate.
    """
    tools_dir = os.path.join(plugin_root, "tools")
    if tools_dir not in sys.path:
        sys.path.insert(0, tools_dir)
    try:
        import generar  # type: ignore
    except Exception as exc:  # noqa: BLE001 — any import failure is exit 2, never a guess
        raise CheckError(f"cannot import generar from {tools_dir}: {exc}") from exc
    for attr in ("NOMBRES", "RE_MARCADOR", "MARCA_PREFIJO"):
        if not hasattr(generar, attr):
            raise CheckError(f"generar at {tools_dir} has no '{attr}' — cannot check names")
    global GENERATOR_MARKER
    GENERATOR_MARKER = generar.MARCA_PREFIJO
    return generar.NOMBRES, generar.RE_MARCADOR


def runtime_marker_names(plugin_root: str) -> set[str]:
    """Marker names whose `origen` is 'runtime' in `plantillas/_parametros.json`.

    These are markers generar.render() deliberately leaves in place (e.g. VAULT_PATH,
    filled by the participant at runtime, not by the generator) — never a residue
    finding. The path is injectable via the AIAC_PARAMETROS_JSON env var so this checker
    never hardcodes a runtime name itself (that would be the same drift risk import_generar()
    exists to avoid) and so tests can declare their own runtime set without touching the
    plugin's real `_parametros.json`.
    """
    path = os.environ.get("AIAC_PARAMETROS_JSON") or os.path.join(plugin_root, "plantillas", "_parametros.json")
    text = read_text(path)
    try:
        data = json.loads(text)
    except ValueError as exc:
        raise CheckError(f"_parametros.json invalid at {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise CheckError(f"_parametros.json at {path} is not a JSON object")
    return {k for k, v in data.items() if isinstance(v, dict) and v.get("origen") == "runtime"}


def carpeta_participante(vault: str, nombre: str, participant_root: str) -> str:
    """Resolve the ONE folder holding a participant's generated materials.

    Rule: search `<projects>/**/<nombre> — Phase 0 Tracking.md` first (accent- and
    case-insensitive via `fold()`). If found, its folder IS the participant's folder —
    first match by sorted path when more than one exists (deterministic, never a guess).
    Otherwise fall back to `<participant_root>/<nombre>/`.
    """
    projects = os.path.join(vault, PROJECTS_REL)
    target = fold(f"{nombre}{TRACKING_BRIEF_SUFFIX}")
    matches: list[str] = []
    if os.path.isdir(projects):
        for dirpath, dirnames, filenames in os.walk(projects):
            dirnames[:] = [d for d in dirnames if not d.startswith(".")]
            for fn in filenames:
                if fn.endswith(".md") and fold(fn) == target:
                    matches.append(os.path.join(dirpath, fn))
    if matches:
        return os.path.dirname(sorted(matches)[0])
    root = participant_root if os.path.isabs(participant_root) else os.path.join(vault, participant_root)
    return os.path.join(root, nombre)


def default_participant_root(vault: str) -> str:
    """Default `participant_root` when a cohort brief declares none: the config key
    `program.participant_root` (relative to the vault)."""
    return os.path.join(vault, CONFIG_PARTICIPANT_ROOT)


def resolve_existing(folder: str, filename: str) -> str | None:
    """Find `filename` inside `folder`, tolerating accent/case drift (see `fold()`)."""
    target = os.path.join(folder, filename)
    if os.path.isfile(target) and os.path.getsize(target) > 0:
        return target
    try:
        entries = os.listdir(folder)
    except OSError:
        return None
    folded = {fold(f): os.path.join(folder, f) for f in entries}
    hit = folded.get(fold(filename))
    if hit and os.path.getsize(hit) > 0:
        return hit
    return None


def nombre_generado(folder: str, fallback: str) -> str:
    """The NAME the generator used for this folder's files.

    `generar.py participante` names every file from the perfil's `NAME:` (often a short
    first name), while the roster and the folder carry the full name. So the
    folder's own `perfil-aiac.md` is the authority; the roster/folder name is only the
    fallback when there is no readable perfil (then a mismatch still surfaces as
    INPUT MISSING, exactly as before). Call after `import_generar()` put tools/ on sys.path.
    """
    ruta = resolve_existing(folder, "perfil-aiac.md")
    if not ruta:
        return fallback
    try:
        import generar  # type: ignore
        with open(ruta, encoding="utf-8-sig") as fh:
            nombre = generar.parse_perfil(fh.read()).valores.get("NAME", "").strip()
    except Exception:  # noqa: BLE001 — an unreadable perfil falls back; the files still get checked
        return fallback
    return nombre or fallback


def content_findings(path: str, key: str, display: str, runtime_names: set, re_marcador) -> list[str]:
    """Assert one generated file's content against the generator's own contract.

    Every expected file: no marker RE_MARCADOR matches that is not declared `runtime`
    in `_parametros.json`, and no raw `{{#si/#no}}` conditional block left unresolved.
    Every expected file EXCEPT the perfil (which generar.py never renders — it is the
    participant's own input) must also carry generar.render()'s GENERATOR_MARKER.
    """
    text = read_text(path)
    label = GENERATOR_LABELS.get(key, key)
    out: list[str] = []
    if key != "perfil" and GENERATOR_MARKER not in text:
        out.append(f"NOT GENERATED ({label}) — {display}: missing the '{GENERATOR_MARKER}' marker")
    residue = sorted({m for m in re_marcador.findall(text) if m not in runtime_names})
    if residue:
        out.append(f"UNFILLED MARKER ({label}) — {display}: {residue}")
    if RE_BLOQUE_CRUDO.search(text):
        out.append(f"UNRESOLVED CONDITIONAL ({label}) — {display}: a {{{{#si/#no}}}} block was left unresolved")
    return out


# ------------------------------------------------------------ session agendas (split days)


def agenda_date(path: str, text: str) -> str | None:
    """An agenda's session date: frontmatter `session_date:`, else the date in its filename."""
    val = parse_frontmatter(text).get("session_date")
    if isinstance(val, str):
        m = RE_FECHA.search(val)
        if m:
            return m.group(1)
    m = RE_FECHA.search(os.path.basename(path))
    return m.group(1) if m else None


def select_agendas(root: str, session_dates: list[str] | None) -> list[tuple[str, str, str | None]]:
    """Return [(path, text, date)] for the agendas of the session under check.

    A session can be split across days, one agenda per day; every one is checked.

    - `--session-date` given → exactly the agendas with those dates.
    - otherwise → the newest dated agenda plus every agenda dated within
      SESSION_WINDOW_DAYS before it (one session); older agendas are earlier sessions.
    - no agenda carries a date → the last one by name, as before (one undated agenda).
    """
    import datetime as _dt

    paths = sorted(glob.glob(os.path.join(glob.escape(root), "Session Agenda — *.md")))  # M5
    items = []
    for p in paths:
        text = read_text(p)
        items.append((p, text, agenda_date(p, text)))
    if not items:
        return []
    if session_dates:
        wanted = set(session_dates)
        return [it for it in items if it[2] in wanted]
    dated = [it for it in items if it[2]]
    if not dated:
        return [items[-1]]
    try:
        newest = max(_dt.date.fromisoformat(it[2]) for it in dated)
    except ValueError as exc:
        raise CheckError(f"an agenda carries an unreadable session date: {exc}") from exc
    keep = []
    for it in dated:
        d = _dt.date.fromisoformat(it[2])
        if 0 <= (newest - d).days <= SESSION_WINDOW_DAYS:
            keep.append(it)
    return keep


# ------------------------------------------------------------------------- the gate


def run_participante_mode(carpeta_arg: str, plugin_root: str, gate: bool) -> int:
    """'Solo' mode: gate ONE participant's folder directly, no cohort at all.

    For the individual/1:1 onboarding path (`formato: solo`) there is no Session Agenda,
    no gate count, no roster — just one participant with one folder. `--participante`
    skips cohort resolution entirely and asserts the same generator-name contract
    (`content_findings`) that the cohort ('grupo') path asserts per member.

    The participant's display name is taken from the folder's own basename (a member's
    folder is named after them), or from the NAME of its perfil-aiac.md.
    """
    folder = os.path.abspath(carpeta_arg)
    if not os.path.isdir(folder):
        raise CheckError(f"--participante folder does not exist: {folder}")
    nombre = os.path.basename(folder.rstrip(os.sep))
    nombres, re_marcador = import_generar(plugin_root)
    runtime_names = runtime_marker_names(plugin_root)
    nombre = nombre_generado(folder, nombre)

    print(f"participant folder : {folder}")
    print(f"participant name   : {nombre}")

    findings: list[str] = []
    for key in GENERATOR_EXPECTED:
        filename = nombres[key].format(NAME=nombre)
        found = resolve_existing(folder, filename)
        if not found:
            findings.append(f"INPUT MISSING ({GENERATOR_LABELS.get(key, key)}) — {filename}")
            continue
        findings.extend(content_findings(found, key, os.path.basename(found), runtime_names, re_marcador))

    print()
    if not findings:
        print(f"aiac-prep post-condition — OK (participant '{nombre}')")
        return 0

    print(f"aiac-prep post-condition — {len(findings)} ACTIONABLE finding(s):", file=sys.stderr)
    for f in findings:
        print(f"  ✗ {f}", file=sys.stderr)
    print(
        "\nFix each row or record an explicit waiver naming what ships unverified.",
        file=sys.stderr,
    )
    return 1 if gate else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Post-condition gate for /aiac-club:aiac-prep")
    ap.add_argument("--cohort", default=None, help="cohort name (matches the brief's cohort: field)")
    ap.add_argument(
        "--participante",
        default=None,
        metavar="CARPETA",
        help="'solo' mode: check ONE participant's folder directly, no cohort resolution",
    )
    ap.add_argument("--vault", default="", help="vault root (default: vault.root from the config)")
    ap.add_argument("--cohort-root", default=None, help="explicit cohort folder (skips lookup)")
    ap.add_argument("--gate", action="store_true", help="exit non-zero on findings")
    ap.add_argument(
        "--session-date",
        action="append",
        default=None,
        metavar="YYYY-MM-DD",
        help="check only the agendas of these dates (repeatable; a split-day session has two). "
        f"Default: the newest agenda and every agenda up to {SESSION_WINDOW_DAYS} days before it",
    )
    args = ap.parse_args(argv)
    if not args.cohort and not args.participante:
        ap.error("either --cohort or --participante is required")

    plugin_root = os.environ.get(
        "CLAUDE_PLUGIN_ROOT", os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    )
    try:
        load_config(plugin_root, need_file=False)
    except CheckError as exc:
        print(f"SCAN FAILED — {exc}", file=sys.stderr)
        return 2

    if args.participante:
        try:
            return run_participante_mode(args.participante, plugin_root, args.gate)
        except CheckError as exc:
            print(f"SCAN FAILED — {exc}", file=sys.stderr)
            return 2

    # The vault comes from --vault or the facilitator's config — never a guessed path.
    # A vault that is named but does not exist is exit 2.
    vault = args.vault or CONFIG.get("vault.root", "")
    if not vault:
        print("SCAN FAILED — no vault: pass --vault, set vault.root in the config or "
              "AIAC_VAULT_ROOT, or run from the vault folder (it must contain 00 HUB/ or "
              ".obsidian/). Ask the facilitator which folder is the vault.", file=sys.stderr)
        return 2
    vault = os.path.expanduser(vault)
    if not os.path.isdir(vault):
        print(f"SCAN FAILED — vault not found at '{vault}'", file=sys.stderr)
        return 2

    try:
        brief, root, fm = resolve_cohort(vault, args.cohort, args.cohort_root)
        expected_gates = canonical_gate_count(plugin_root)
    except CheckError as exc:
        print(f"SCAN FAILED — {exc}", file=sys.stderr)
        return 2

    findings: list[str] = []
    print(f"cohort brief : {os.path.relpath(brief, vault)}")
    print(f"cohort root  : {os.path.relpath(root, vault)}")
    print(f"staffing     : {fm.get('staffing_model') or 'solo (default)'}")

    # --- 1. The Session Agenda(s) exist ----------------------------------------
    # A session split across days has one agenda per day; every one is checked.
    if fm.get("materials") and fm.get("materials") != "per-member":
        print(f"SCAN FAILED — 'materials: {fm.get('materials')}' is not supported by aiac-club "
              "(only per-member materials)", file=sys.stderr)
        return 2
    try:
        agendas = select_agendas(root, args.session_date)
    except CheckError as exc:
        print(f"SCAN FAILED — {exc}", file=sys.stderr)
        return 2
    if not agendas:
        wanted = f" dated {', '.join(args.session_date)}" if args.session_date else ""
        findings.append(
            f"AGENDA MISSING — no 'Session Agenda — *.md'{wanted} in the cohort root. "
            "This is Group Step 9, the artifact this mode calls its most important."
        )

    for agenda_path, agenda_text, agenda_dt in agendas:
        name = os.path.basename(agenda_path)
        print(f"agenda       : {name} ({len(agenda_text.splitlines())} lines)")
        tag = f" [{name}]" if len(agendas) > 1 else ""

        # --- 2. Deck URLs actually present, not just deck names -----------------
        # Only when the facilitator configured decks (config decks.es): then the agenda must
        # carry their links, not just their names — nobody should hunt for a URL mid-session.
        if CONFIG_DECKS:
            # Every configured deck must be linked (the procedure says «each URL»; a checker that
            # only failed at zero would pass an agenda that dropped half the decks).
            missing = [i + 1 for i, u in enumerate(CONFIG_DECKS) if u not in agenda_text]
            if missing:
                findings.append(
                    f"DECK LINKS MISSING{tag} — {len(missing)} of {len(CONFIG_DECKS)} configured decks "
                    f"(decks.es positions {missing}) are not linked in the agenda. Put each deck's link "
                    "next to its phase."
                )
            else:
                print(f"deck URLs    : all {len(CONFIG_DECKS)} configured decks linked")
        else:
            print("deck URLs    : not checked (decks.es is empty in the config)")

        # --- 3. Gate count matches canonical -----------------------------------
        found_gates = {int(m) for m in GATE_RE.findall(agenda_text)}
        if not found_gates:
            findings.append(f"GATES MISSING{tag} — the agenda mentions no gates at all.")
        elif max(found_gates) < expected_gates:
            findings.append(
                f"GATE DRIFT{tag} — agenda tops out at Gate {max(found_gates)}, canonical is "
                f"Gate {expected_gates}. Likely built from a pre-Gate-6 agenda as a template."
            )
        else:
            print(f"gates        : up to Gate {max(found_gates)} (canonical {expected_gates}) ✓")

        # --- 4. Superseded Gate 2 proof ----------------------------------------
        # Any instruction to paste/show `git remote -v` as the Gate 2 proof (L8: not only
        # the literal «paste git remote -v»), in English or Spanish.
        if re.search(r"(paste|pega|pegar|muestra|show)[^\n]{0,40}git remote -v", agenda_text, re.I):
            findings.append(
                f"SUPERSEDED GATE 2 PROOF{tag} — the agenda instructs `git remote -v`. A configured "
                "remote prints for a repo that does not exist; use `gh repo view --json …` + `git log`."
            )

    # --- 5b. Per-member phase inputs -----------------------------------------------
    participant_root = fm.get("participant_root") or default_participant_root(vault)
    if not os.path.isabs(participant_root):
        participant_root = os.path.join(vault, participant_root)

    def wikilinks(values) -> list[str]:
        return [
            re.sub(r"^\[\[|\]\]$", "", v).split("|")[0].strip()
            for v in (values or [])
            if isinstance(v, str)
        ]

    # The roster is `participants:` (or the Club's `members:`) on the cohort BRIEF, else the
    # agendas' own `participants:`. NEVER `attendees:`: that is who is in the room, and it
    # includes co-facilitators and mentors.
    members = wikilinks(fm.get("participants"))
    roster_field = "brief participants:"
    if not members:
        # The Club cohort note may keep its roster under `members:` (same wikilink shape).
        members = wikilinks(fm.get("members"))
        roster_field = "brief members:"
    if not members:
        for _p, atext, _d in agendas:
            for m in wikilinks(parse_frontmatter(atext).get("participants")):
                if m not in members:
                    members.append(m)
        roster_field = "agenda participants:"

    phase_inputs, declared = resolve_phase_inputs(fm)
    print(f"layout       : {'declared phase_inputs:' if declared else 'AIAC default (no phase_inputs: in brief)'}")

    if not members:
        findings.append(
            "ROSTER UNREADABLE — no 'participants:' or 'members:' wikilinks on the cohort brief "
            "(nor 'participants:' on the agenda), so per-member artifacts could not be checked. "
            "'attendees:' is never read as the roster: it includes mentors and facilitators. "
            "Declare the roster on the brief. A gap in coverage is not a pass."
        )
    else:
        print(f"members      : {len(members)} (from {roster_field})")

        if declared:
            # Declared `phase_inputs:` checks EXISTENCE only against its own path
            # templates (see resolve_phase_inputs()).
            missing_by_phase: dict[str, list[str]] = {}
            # Cache the folded directory listings once — one stat storm, not N×M.
            dir_cache: dict[str, dict[str, str]] = {}

            def resolve_target(pattern: str, name: str) -> bool:
                target = pattern.format(participant_root=participant_root, name=name)
                if not os.path.isabs(target):
                    target = os.path.join(root, target)
                if os.path.isfile(target) and os.path.getsize(target) > 0:
                    return True
                # Fall back to an accent/case-folded match inside the same directory.
                d = os.path.dirname(target)
                if d not in dir_cache:
                    try:
                        dir_cache[d] = {fold(f): os.path.join(d, f) for f in os.listdir(d)}
                    except OSError:
                        dir_cache[d] = {}
                hit = dir_cache[d].get(fold(os.path.basename(target)))
                return bool(hit and os.path.getsize(hit) > 0)

            for name in members:
                for phase, pattern in phase_inputs.items():
                    if not resolve_target(pattern, name):
                        missing_by_phase.setdefault(phase, []).append(name)
            for phase, who in sorted(missing_by_phase.items()):
                label = PHASE_LABELS.get(phase, phase)
                findings.append(
                    f"INPUT MISSING ({label}) — {len(who)}/{len(members)} members: {', '.join(who[:6])}"
                    + (" …" if len(who) > 6 else "")
                )
        else:
            # Generator layout: ONE folder per member (carpeta_participante()), filenames
            # from generar.NOMBRES, content checked against the generator's contract.
            # Any resource failure here is exit 2.
            try:
                nombres, re_marcador = import_generar(plugin_root)
                runtime_names = runtime_marker_names(plugin_root)
                missing_by_key: dict[str, list[str]] = {}
                for name in members:
                    folder = carpeta_participante(vault, name, participant_root)
                    if not os.path.isdir(folder):
                        # The member's whole folder is missing — ONE finding, not one per
                        # expected file (five findings would just repeat the same fact).
                        findings.append(
                            f"CARPETA NO ENCONTRADA — carpeta de {name} no encontrada "
                            f"({os.path.relpath(folder, vault)})"
                        )
                        continue
                    nombre = nombre_generado(folder, name)
                    for key in GENERATOR_EXPECTED:
                        filename = nombres[key].format(NAME=nombre)
                        found = resolve_existing(folder, filename)
                        if not found:
                            missing_by_key.setdefault(key, []).append(name)
                            continue
                        display = os.path.relpath(found, vault)
                        findings.extend(content_findings(found, key, display, runtime_names, re_marcador))
            except CheckError as exc:
                print(f"SCAN FAILED — {exc}", file=sys.stderr)
                return 2
            for key in GENERATOR_EXPECTED:
                who = missing_by_key.get(key)
                if who:
                    label = GENERATOR_LABELS.get(key, key)
                    findings.append(
                        f"INPUT MISSING ({label}) — {len(who)}/{len(members)} members: {', '.join(who[:6])}"
                        + (" …" if len(who) > 6 else "")
                    )

    return report(findings, args)


def report(findings: list[str], args) -> int:
    print()
    if not findings:
        print(f"aiac-prep post-condition — OK (cohort '{args.cohort}')")
        return 0

    print(f"aiac-prep post-condition — {len(findings)} ACTIONABLE finding(s):", file=sys.stderr)
    for f in findings:
        print(f"  ✗ {f}", file=sys.stderr)
    print(
        "\nFix each row or record an explicit waiver naming what ships unverified.",
        file=sys.stderr,
    )
    return 1 if args.gate else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except CheckError as exc:  # any unreached-resource path
        print(f"SCAN FAILED — {exc}", file=sys.stderr)
        sys.exit(2)
    except Exception as exc:  # noqa: BLE001 — an unexpected crash is exit 2, never a pass
        print(f"SCAN FAILED — unexpected error: {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(2)
