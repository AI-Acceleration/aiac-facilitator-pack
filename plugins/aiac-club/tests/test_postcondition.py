"""Tests for artifacts/aiac-prep-postcondition.py.

Covers: single-folder participant resolution (`carpeta_participante`), generator-canonical
filenames (`generar.NOMBRES` — never hardcoded here), content assertions (generator mark /
unfilled markers / unresolved conditional blocks), a declared `phase_inputs:` layout, the
`--participante` solo mode, and vault resolution from --vault or the facilitator config.

Fixtures use FICTITIOUS people ("Ana Prueba", "Beto Ensayo") in a throwaway tempdir vault.
"""
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import unittest
from io import StringIO
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

# Never read the developer's real facilitator config: point at a path that does not exist.
os.environ["AIAC_CLUB_CONFIG"] = str(Path(tempfile.gettempdir()) / "aiac-club-tests-no-config.json")
os.environ.pop("AIAC_VAULT_ROOT", None)

sys.path.insert(0, str(ROOT / "tools"))
import generar as g  # noqa: E402 — used to build filenames the SAME way the checker does

_spec = importlib.util.spec_from_file_location(
    "aiac_prep_postcondition", str(ROOT / "artifacts" / "aiac-prep-postcondition.py"))
pc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pc)

COHORT = "Prueba Club"
PARTICIPANT_ROOT_REL = "01 PROJECTS/AI Acceleration/AI Acceleration Phase0"
MARKER = (
    f"{g.MARCA_PREFIJO} plantillas/setup.es.md v9.9.9 — "
    "no se edita a mano; se corrige la plantilla o el perfil -->\n"
)

BRIEF = """---
category: project
cohort: "{cohort}"
language: es
participant_root: "{participant_root}"
participants:
  - "[[Ana Prueba]]"
  - "[[Beto Ensayo]]"
---

# {cohort}
"""

AGENDA = """# Session Agenda — {cohort}

Deck 1: https://docs.google.com/presentation/d/AAAAAAAAAAAAAAAAAAAAAAAA/edit

Gate 6 checklist done.
"""

PARAMETROS = json.dumps({
    "NAME": {"requerido": True, "origen": "ficha", "descripcion": "nombre"},
    "VAULT_PATH": {"requerido": False, "origen": "runtime", "descripcion": "lo llena el participante"},
})


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def generated(body: str = "cuerpo\n") -> str:
    return MARKER + body


def perfil(name: str) -> str:
    return f"---\nNAME: {name}\n---\n## PROJECT_BRIEF\nHola\n"


def write_member_outputs(folder: Path, name: str) -> None:
    for key in pc.GENERATOR_EXPECTED:
        filename = g.NOMBRES[key].format(NAME=name)
        write(folder / filename, perfil(name) if key == "perfil" else generated())


def build_vault(tmp: Path) -> Path:
    vault = tmp / "vault"
    cohort_root = vault / "01 PROJECTS" / COHORT
    write(cohort_root / f"{COHORT}.md", BRIEF.format(cohort=COHORT, participant_root=PARTICIPANT_ROOT_REL))
    write(cohort_root / f"Session Agenda — {COHORT}.md", AGENDA.format(cohort=COHORT))

    # Ana Prueba: tracking brief + outputs OUTSIDE participant_root — carpeta_participante()
    # must find her folder via the tracking brief, not via {participant_root}/{name}/.
    ana_dir = vault / "01 PROJECTS" / "AI Acceleration" / "Ana Prueba"
    write(ana_dir / "Ana Prueba — Phase 0 Tracking.md", "---\nname: Ana Prueba\n---\n")
    write_member_outputs(ana_dir, "Ana Prueba")

    # Beto Ensayo: no tracking brief anywhere — falls back to <participant_root>/<name>/.
    beto_dir = vault / PARTICIPANT_ROOT_REL / "Beto Ensayo"
    write_member_outputs(beto_dir, "Beto Ensayo")

    return vault


def run(argv):
    out, err = StringIO(), StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        rc = pc.main(argv)
    return rc, out.getvalue(), err.getvalue()


class GeneratorCanonicalLayout(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.vault = build_vault(Path(self.tmp.name))
        self.parametros = Path(self.tmp.name) / "_parametros.json"
        write(self.parametros, PARAMETROS)
        patcher = mock.patch.dict(os.environ, {
            "AIAC_PARAMETROS_JSON": str(self.parametros),
            "CLAUDE_PLUGIN_ROOT": str(ROOT),
        })
        patcher.start()
        self.addCleanup(patcher.stop)

    def ana_dir(self) -> Path:
        return self.vault / "01 PROJECTS" / "AI Acceleration" / "Ana Prueba"

    def beto_dir(self) -> Path:
        return self.vault / PARTICIPANT_ROOT_REL / "Beto Ensayo"

    def argv(self, *extra):
        return ["--cohort", COHORT, "--vault", str(self.vault), "--gate", *extra]

    # (a) todo presente y marcado → exit 0 con --gate
    def test_a_all_present_and_marked_exits_zero(self):
        rc, _out, err = run(self.argv())
        self.assertEqual(rc, 0, err)

    def test_carpeta_participante_finds_tracking_brief_folder(self):
        found = pc.carpeta_participante(str(self.vault), "Ana Prueba", str(self.vault / PARTICIPANT_ROOT_REL))
        self.assertEqual(os.path.normpath(found), os.path.normpath(str(self.ana_dir())))

    def test_carpeta_participante_falls_back_to_participant_root(self):
        found = pc.carpeta_participante(str(self.vault), "Beto Ensayo", str(self.vault / PARTICIPANT_ROOT_REL))
        self.assertEqual(os.path.normpath(found), os.path.normpath(str(self.beto_dir())))

    # (b) falta la marca <!-- GENERADO en el Setup de Ana → exit 1 y el mensaje nombra el archivo
    def test_b_missing_generado_marker_names_the_file(self):
        setup_name = g.NOMBRES["setup"].format(NAME="Ana Prueba")
        write(self.ana_dir() / setup_name, "cuerpo sin marca de generador\n")
        rc, _out, err = run(self.argv())
        self.assertEqual(rc, 1)
        self.assertIn(setup_name, err)
        self.assertIn("NOT GENERATED", err)

    # (c) {{PROJECT_NAME}} en el Next Steps de Beto → exit 1
    def test_c_unfilled_marker_in_next_steps_exits_one(self):
        next_name = g.NOMBRES["next-steps"].format(NAME="Beto Ensayo")
        path = self.beto_dir() / next_name
        write(path, generated("Tu proyecto: {{PROJECT_NAME}}\n"))
        rc, _out, err = run(self.argv())
        self.assertEqual(rc, 1)
        self.assertIn("PROJECT_NAME", err)

    # (d) {{VAULT_PATH}} y {{title}} presentes → exit 0
    def test_d_runtime_marker_and_obsidian_property_do_not_fail(self):
        next_name = g.NOMBRES["next-steps"].format(NAME="Ana Prueba")
        path = self.ana_dir() / next_name
        write(path, generated("cd {{VAULT_PATH}} · # {{title}}\n"))
        rc, _out, err = run(self.argv())
        self.assertEqual(rc, 0, err)

    # (e) falta perfil-aiac.md → exit 1
    def test_e_missing_perfil_exits_one(self):
        (self.ana_dir() / "perfil-aiac.md").unlink()
        rc, _out, err = run(self.argv())
        self.assertEqual(rc, 1)
        self.assertIn("perfil-aiac.md", err)

    # (f) --participante <carpeta de Ana> sin --cohort → exit 0 en el caso sano
    def test_f_participante_mode_without_cohort_exits_zero(self):
        rc, _out, err = run(["--participante", str(self.ana_dir()), "--gate"])
        self.assertEqual(rc, 0, err)

    def test_f_participante_mode_reports_missing_file(self):
        (self.ana_dir() / "perfil-aiac.md").unlink()
        rc, _out, err = run(["--participante", str(self.ana_dir()), "--gate"])
        self.assertEqual(rc, 1)
        self.assertIn("perfil-aiac.md", err)

    def test_neither_cohort_nor_participante_is_exit_two(self):
        with self.assertRaises(SystemExit) as cm:
            run(["--vault", str(self.vault)])
        self.assertEqual(cm.exception.code, 2)

    def test_unresolved_conditional_block_exits_one(self):
        prevuelo_name = g.NOMBRES["prevuelo"].format(NAME="Beto Ensayo")
        path = self.beto_dir() / prevuelo_name
        write(path, generated("{{#si os=mac}}no cerrado\n"))
        rc, _out, err = run(self.argv())
        self.assertEqual(rc, 1)
        self.assertIn("UNRESOLVED CONDITIONAL", err)
        self.assertIn("{{#si/#no}}", err)

    def test_participante_missing_folder_is_exit_two(self):
        rc, _out, err = run(["--participante", str(self.vault / "no existe"), "--gate"])
        self.assertEqual(rc, 2)
        self.assertIn("SCAN FAILED", err)

    # --- Fix round 1/5 (2026-09-27) -------------------------------------------------

    # Item 1: a CheckError raised inside the cohort per-member branch must make
    # pc.main() RETURN 2, not raise out of it (the in-process exit-2 contract).
    def test_import_generar_failure_in_cohort_mode_is_exit_two(self):
        with mock.patch.object(pc, "import_generar", side_effect=pc.CheckError("boom")):
            rc, _out, err = run(self.argv())
        self.assertEqual(rc, 2)
        self.assertIn("SCAN FAILED", err)
        self.assertIn("boom", err)

    def test_runtime_marker_names_failure_in_cohort_mode_is_exit_two(self):
        with mock.patch.object(pc, "runtime_marker_names", side_effect=pc.CheckError("kaboom")):
            rc, _out, err = run(self.argv())
        self.assertEqual(rc, 2)
        self.assertIn("SCAN FAILED", err)
        self.assertIn("kaboom", err)

    # Item 3 (minor): fold()-matched, not a literal glob — roster carries the accent,
    # the tracking brief on disk does not (same drift `fold()` itself documents).
    def test_carpeta_participante_matches_tracking_brief_by_fold(self):
        jose_dir = self.vault / "01 PROJECTS" / "AI Acceleration" / "Jose Perez"
        write(jose_dir / "Jose Perez — Phase 0 Tracking.md", "---\nname: Jose Perez\n---\n")
        found = pc.carpeta_participante(str(self.vault), "José Pérez", str(self.vault / PARTICIPANT_ROOT_REL))
        self.assertEqual(os.path.normpath(found), os.path.normpath(str(jose_dir)))

    # Item 4: a member whose folder does not exist at all → ONE finding, not one
    # INPUT MISSING per expected file.
    def test_missing_folder_entirely_is_one_finding_not_five(self):
        shutil.rmtree(self.beto_dir())
        rc, _out, err = run(self.argv())
        self.assertEqual(rc, 1)
        self.assertEqual(err.count("carpeta de Beto Ensayo no encontrada"), 1)
        self.assertNotIn("INPUT MISSING", err)  # no per-file findings for Beto's 5 files


class DeclaredLayout(unittest.TestCase):
    """A cohort declaring `phase_inputs:` uses hand-made materials: no marker, no perfil."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.vault = Path(self.tmp.name) / "vault"
        self.cohort_root = self.vault / "01 PROJECTS" / "Otro Programa" / COHORT
        brief = """---
category: project
cohort: "{cohort}"
participant_root: "01 PROJECTS/Otro Programa/{cohort}/curso"
phase_inputs:
  - "B|curso/prompts-sesion-1/Prompt Sesion 1 — {{name}}.md"
  - "post|curso/next-steps/Next Steps Brief — {{name}}.md"
participants:
  - "[[Ana Prueba]]"
---

# {cohort}
""".format(cohort=COHORT)
        write(self.cohort_root / f"{COHORT}.md", brief)
        write(self.cohort_root / f"Session Agenda — {COHORT}.md", AGENDA.format(cohort=COHORT))
        # Hand-made outputs: no generator mark, no perfil-aiac.md at all.
        write(self.cohort_root / "curso" / "prompts-sesion-1" / "Prompt Sesion 1 — Ana Prueba.md", "contenido hecho a mano\n")
        write(self.cohort_root / "curso" / "next-steps" / "Next Steps Brief — Ana Prueba.md", "contenido hecho a mano\n")
        patcher = mock.patch.dict(os.environ, {"CLAUDE_PLUGIN_ROOT": str(ROOT)})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_declared_phase_inputs_does_not_require_marker_or_perfil(self):
        rc, _out, err = run(["--cohort", COHORT, "--vault", str(self.vault), "--gate"])
        self.assertEqual(rc, 0, err)


class CohortFieldAliasAndTrackingExclusion(unittest.TestCase):
    """Fix round 1/5 (2026-09-27), item 2 (routed from Task 8's review)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.vault = Path(self.tmp.name) / "vault"

    # A note declaring ONLY `cohort_name:` (no `cohort:` at all) must still resolve.
    def test_resolve_cohort_accepts_cohort_name_alias(self):
        cohort_root = self.vault / "01 PROJECTS" / COHORT
        write(cohort_root / f"{COHORT}.md", f"""---
category: project
cohort_name: "{COHORT}"
---

# {COHORT}
""")
        brief, root, fm = pc.resolve_cohort(str(self.vault), COHORT, None)
        self.assertEqual(os.path.normpath(root), os.path.normpath(str(cohort_root)))
        self.assertEqual(fm.get("cohort_name"), COHORT)

    # A participant's OWN tracking brief carrying `cohort: X` must never be mistaken
    # for cohort X's brief — here it is the ONLY file with that cohort value, so if it
    # were wrongly accepted, resolve_cohort would return it instead of failing.
    def test_tracking_brief_is_never_taken_as_cohort_brief(self):
        tracking = self.vault / "01 PROJECTS" / "AI Acceleration" / "Ana Prueba" / "Ana Prueba — Phase 0 Tracking.md"
        write(tracking, f"""---
category: project
cohort: "{COHORT}"
---
""")
        with self.assertRaises(pc.CheckError):
            pc.resolve_cohort(str(self.vault), COHORT, None)

    def test_tracking_brief_excluded_with_explicit_cohort_root(self):
        root = self.vault / "cohort-root"
        write(root / "Ana Prueba — Phase 0 Tracking.md", f"""---
cohort: "{COHORT}"
---
""")
        with self.assertRaises(pc.CheckError):
            pc.resolve_cohort(str(self.vault), COHORT, str(root))

    # default_participant_root(): declared participant_root: always wins (asserted at the
    # main()-integration level by every other test in this file, which all declare it) —
    # here confirm the UNDECLARED fallback is the config key program.participant_root.
    def test_default_participant_root_comes_from_config(self):
        got = pc.default_participant_root(str(self.vault))
        self.assertEqual(
            os.path.normpath(got),
            os.path.normpath(str(self.vault / pc.CONFIG_PARTICIPANT_ROOT)),
        )


class NombreDelPerfil(unittest.TestCase):
    """File names come from the perfil's NAME (short), not the roster/folder name (full)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.vault = build_vault(Path(self.tmp.name))
        self.parametros = Path(self.tmp.name) / "_parametros.json"
        write(self.parametros, PARAMETROS)
        patcher = mock.patch.dict(os.environ, {
            "AIAC_PARAMETROS_JSON": str(self.parametros),
            "CLAUDE_PLUGIN_ROOT": str(ROOT),
        })
        patcher.start()
        self.addCleanup(patcher.stop)
        # Beto's folder is «Beto Ensayo», but his perfil says NAME: Beto → files «… — Beto.md».
        self.beto = self.vault / PARTICIPANT_ROOT_REL / "Beto Ensayo"
        shutil.rmtree(self.beto)
        write_member_outputs(self.beto, "Beto")

    def test_cohorte_usa_el_name_del_perfil(self):
        rc, _out, err = run(["--cohort", COHORT, "--vault", str(self.vault), "--gate"])
        self.assertEqual(rc, 0, err)

    def test_participante_usa_el_name_del_perfil(self):
        rc, out, err = run(["--participante", str(self.beto), "--gate"])
        self.assertEqual(rc, 0, err)
        self.assertIn("participant name   : Beto", out)

    def test_sin_perfil_cae_al_nombre_de_la_carpeta(self):
        (self.beto / "perfil-aiac.md").unlink()
        rc, _out, err = run(["--participante", str(self.beto), "--gate"])
        self.assertEqual(rc, 1)
        self.assertIn("Beto Ensayo", err)


class RosterMembers(unittest.TestCase):
    """The Club cohort note may keep its roster under `members:`."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.vault = build_vault(Path(self.tmp.name))
        self.parametros = Path(self.tmp.name) / "_parametros.json"
        write(self.parametros, PARAMETROS)
        patcher = mock.patch.dict(os.environ, {
            "AIAC_PARAMETROS_JSON": str(self.parametros),
            "CLAUDE_PLUGIN_ROOT": str(ROOT),
        })
        patcher.start()
        self.addCleanup(patcher.stop)
        self.brief = self.vault / "01 PROJECTS" / COHORT / f"{COHORT}.md"
        write(self.brief, self.brief.read_text(encoding="utf-8").replace("participants:", "members:"))

    def test_members_es_el_roster(self):
        rc, out, err = run(["--cohort", COHORT, "--vault", str(self.vault), "--gate"])
        self.assertEqual(rc, 0, err)
        self.assertIn("members      : 2 (from brief members:)", out)

    def test_members_con_un_faltante_sale_uno(self):
        shutil.rmtree(self.vault / PARTICIPANT_ROOT_REL / "Beto Ensayo")
        rc, _out, err = run(["--cohort", COHORT, "--vault", str(self.vault), "--gate"])
        self.assertEqual(rc, 1)
        self.assertIn("Beto Ensayo", err)



class _VaultCase(unittest.TestCase):
    """Shared setUp: the generator-canonical vault plus a test-only _parametros.json."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.vault = build_vault(Path(self.tmp.name))
        self.parametros = Path(self.tmp.name) / "_parametros.json"
        write(self.parametros, PARAMETROS)
        patcher = mock.patch.dict(os.environ, {
            "AIAC_PARAMETROS_JSON": str(self.parametros),
            "CLAUDE_PLUGIN_ROOT": str(ROOT),
        })
        patcher.start()
        self.addCleanup(patcher.stop)
        self.root = self.vault / "01 PROJECTS" / COHORT
        self.brief = self.root / f"{COHORT}.md"

    def argv(self, *extra):
        return ["--cohort", COHORT, "--vault", str(self.vault), "--gate", *extra]


class BackupCopiesOfTheBrief(_VaultCase):
    """Dated brief backups under `<cohort>/backups/` carry the same `cohort:` and
    `category: project`; they must never make the lookup ambiguous."""

    def test_backups_folder_is_never_a_cohort_brief(self):
        text = self.brief.read_text(encoding="utf-8")
        write(self.root / "backups" / f"{COHORT} — backup 2026-12-02.md", text)
        write(self.root / "Backups" / "Archive" / "brief-pre-cierre.md", text)
        rc, out, err = run(self.argv())
        self.assertEqual(rc, 0, err)
        self.assertIn(f"cohort brief : 01 PROJECTS/{COHORT}/{COHORT}.md", out)

    def test_stray_copy_outside_backups_loses_to_the_brief_named_after_its_folder(self):
        write(self.root / "notas" / "copia del brief.md", self.brief.read_text(encoding="utf-8"))
        brief, root, _fm = pc.resolve_cohort(str(self.vault), COHORT, None)
        self.assertEqual(Path(brief).name, f"{COHORT}.md")
        self.assertEqual(os.path.normpath(root), os.path.normpath(str(self.root)))

    def test_two_folder_named_briefs_are_still_ambiguous(self):
        write(self.vault / "01 PROJECTS" / "Otra" / "Otra.md", self.brief.read_text(encoding="utf-8"))
        rc, _out, err = run(self.argv())
        self.assertEqual(rc, 2)
        self.assertIn("ambiguous", err)


class RosterNeverFromAttendees(_VaultCase):
    """`attendees:` lists co-facilitators and mentors too; it is never the roster."""

    def setUp(self):
        super().setUp()
        text = self.brief.read_text(encoding="utf-8")
        text = text.replace('participants:\n  - "[[Ana Prueba]]"\n  - "[[Beto Ensayo]]"\n', "")
        write(self.brief, text)
        write(self.root / f"Session Agenda — {COHORT}.md", "---\nattendees:\n"
              '  - "[[Ana Prueba]]"\n  - "[[Mentora Uno]]"\n  - "[[Facilitador Dos]]"\n---\n'
              + AGENDA.format(cohort=COHORT))

    def test_attendees_are_not_the_roster(self):
        rc, _out, err = run(self.argv())
        self.assertEqual(rc, 1)
        self.assertIn("ROSTER UNREADABLE", err)
        self.assertNotIn("Mentora Uno", err)
        self.assertNotIn("CARPETA NO ENCONTRADA", err)

    def test_agenda_participants_still_count(self):
        write(self.root / f"Session Agenda — {COHORT}.md", "---\nparticipants:\n"
              '  - "[[Ana Prueba]]"\n  - "[[Beto Ensayo]]"\nattendees:\n  - "[[Mentora Uno]]"\n---\n'
              + AGENDA.format(cohort=COHORT))
        rc, out, err = run(self.argv())
        self.assertEqual(rc, 0, err)
        self.assertIn("members      : 2 (from agenda participants:)", out)


def dated_agenda(day: str, ok: bool = True, extra: str = "") -> str:
    body = AGENDA.format(cohort=COHORT) if ok else f"# Session Agenda — {COHORT}\n\nGate 3.\n"
    return f"---\nsession_date: {day}\n---\n{body}{extra}"


class SplitDaySession(_VaultCase):
    """A session split across two dates has two agendas; both are checked."""

    def setUp(self):
        super().setUp()
        (self.root / f"Session Agenda — {COHORT}.md").unlink()
        write(self.root / f"Session Agenda — {COHORT} — 2026-12-09.md", dated_agenda("2026-12-09"))
        write(self.root / f"Session Agenda — {COHORT} — 2026-12-10.md", dated_agenda("2026-12-10"))

    def test_both_days_checked(self):
        rc, out, err = run(self.argv())
        self.assertEqual(rc, 0, err)
        self.assertIn("2026-12-09.md", out)
        self.assertIn("2026-12-10.md", out)

    def test_defect_in_the_first_day_is_found(self):
        write(self.root / f"Session Agenda — {COHORT} — 2026-12-09.md", dated_agenda("2026-12-09", ok=False))
        rc, _out, err = run(self.argv())
        self.assertEqual(rc, 1)
        self.assertIn(f"GATE DRIFT [Session Agenda — {COHORT} — 2026-12-09.md]", err)

    def test_earlier_session_agenda_is_out_of_scope(self):
        write(self.root / f"Session Agenda — {COHORT} — 2026-09-23.md", dated_agenda("2026-09-23", ok=False))
        rc, out, err = run(self.argv())
        self.assertEqual(rc, 0, err)
        self.assertNotIn("2026-09-23", out)

    def test_session_date_flag_selects_the_agendas(self):
        write(self.root / f"Session Agenda — {COHORT} — 2026-09-23.md", dated_agenda("2026-09-23", ok=False))
        rc, _out, err = run(self.argv("--session-date", "2026-09-23"))
        self.assertEqual(rc, 1)
        self.assertIn("GATE DRIFT", err)

    def test_session_date_with_no_agenda_is_agenda_missing(self):
        rc, _out, err = run(self.argv("--session-date", "2026-01-01"))
        self.assertEqual(rc, 1)
        self.assertIn("AGENDA MISSING", err)


class VaultArgumentNeverFallsBack(_VaultCase):
    """A named vault that does not exist is exit 2; with no --vault the vault comes only from
    the config's vault.root — never a guessed path."""

    def test_named_vault_missing_is_exit_two(self):
        missing = str(Path(self.tmp.name) / "no-such-vault")
        rc, _out, err = run(["--cohort", COHORT, "--vault", missing, "--gate"])
        self.assertEqual(rc, 2)
        self.assertIn("vault not found", err)
        self.assertIn("no-such-vault", err)

    def test_config_vault_missing_is_exit_two(self):
        cfg = Path(self.tmp.name) / "config.json"
        missing = str(Path(self.tmp.name) / "config-vault")
        write(cfg, json.dumps({"vault": {"root": missing}}))
        with mock.patch.dict(os.environ, {"AIAC_CLUB_CONFIG": str(cfg)}):
            rc, _out, err = run(["--cohort", COHORT, "--gate"])
        self.assertEqual(rc, 2)
        self.assertIn("config-vault", err)

    def test_no_vault_and_no_config_is_exit_two(self):
        rc, _out, err = run(["--cohort", COHORT, "--gate"])
        self.assertEqual(rc, 2)
        self.assertIn("SCAN FAILED", err)

    def test_config_vault_is_used_when_none_is_named(self):
        cfg = Path(self.tmp.name) / "config.json"
        write(cfg, json.dumps({"vault": {"root": str(self.vault)}}))
        with mock.patch.dict(os.environ, {"AIAC_CLUB_CONFIG": str(cfg)}):
            rc, _out, err = run(["--cohort", COHORT, "--gate"])
        self.assertEqual(rc, 0, err)

    def test_aiac_vault_root_env_is_used_when_config_is_empty(self):
        with mock.patch.dict(os.environ, {"AIAC_VAULT_ROOT": str(self.vault)}):
            rc, _out, err = run(["--cohort", COHORT, "--gate"])
        self.assertEqual(rc, 0, err)

    def test_cwd_is_used_only_when_it_looks_like_a_vault(self):
        old = os.getcwd()
        try:
            os.chdir(self.vault)
            rc, _out, err = run(["--cohort", COHORT, "--gate"])
            self.assertEqual(rc, 2)          # no 00 HUB/ nor .obsidian/: not a vault, ask
            (self.vault / ".obsidian").mkdir()
            rc, _out, err = run(["--cohort", COHORT, "--gate"])
            self.assertEqual(rc, 0, err)
        finally:
            os.chdir(old)

    def test_configured_decks_must_be_linked(self):
        cfg = Path(self.tmp.name) / "config.json"
        deck = "https://docs.google.com/presentation/d/DECK-DE-PRUEBA/edit"
        write(cfg, json.dumps({"vault": {"root": str(self.vault)}, "decks": {"es": [deck]}}))
        with mock.patch.dict(os.environ, {"AIAC_CLUB_CONFIG": str(cfg)}):
            rc, _out, err = run(["--cohort", COHORT, "--gate"])
        self.assertEqual(rc, 1)
        self.assertIn("DECK LINKS MISSING", err)

    def test_every_configured_deck_must_be_linked(self):
        cfg = Path(self.tmp.name) / "config.json"
        linked = "https://docs.google.com/presentation/d/AAAAAAAAAAAAAAAAAAAAAAAA/edit"  # in AGENDA
        other = "https://docs.google.com/presentation/d/DECK-DOS/edit"
        write(cfg, json.dumps({"vault": {"root": str(self.vault)}, "decks": {"es": [linked, other]}}))
        with mock.patch.dict(os.environ, {"AIAC_CLUB_CONFIG": str(cfg)}):
            rc, _out, err = run(["--cohort", COHORT, "--gate"])
        self.assertEqual(rc, 1)
        self.assertIn("1 of 2 configured decks", err)

    def test_spanish_git_remote_proof_is_superseded(self):
        agenda = self.root / f"Session Agenda — {COHORT}.md"
        write(agenda, agenda.read_text(encoding="utf-8") + "\nGate 2: pega la salida de `git remote -v`\n")
        rc, _out, err = run(self.argv())
        self.assertEqual(rc, 1)
        self.assertIn("SUPERSEDED GATE 2 PROOF", err)

    def test_cohort_doc_materials_are_not_supported(self):
        write(self.brief, self.brief.read_text(encoding="utf-8").replace(
            "language: es\n", "language: es\nmaterials: cohort-doc\n"))
        rc, _out, err = run(self.argv())
        self.assertEqual(rc, 2)
        self.assertIn("materials", err)


class GlobCharactersInTheCohortFolder(_VaultCase):
    """A cohort folder named with «[ ]» must not be read as a glob character class."""

    def setUp(self):
        super().setUp()
        bracketed = self.root.parent / f"{COHORT} [2026]"
        self.root.rename(bracketed)
        self.root = bracketed
        self.brief = bracketed / f"{COHORT}.md"

    def test_agendas_found_under_a_bracketed_folder(self):
        rc, out, err = run(self.argv())
        self.assertNotIn("AGENDA MISSING", err)
        self.assertIn("[2026]", out + err)

    def test_explicit_cohort_root_with_brackets(self):
        rc, _out, err = run(self.argv("--cohort-root", str(self.root)))
        self.assertNotIn("no brief with cohort", err)
        self.assertNotIn("AGENDA MISSING", err)


if __name__ == "__main__":
    unittest.main()
