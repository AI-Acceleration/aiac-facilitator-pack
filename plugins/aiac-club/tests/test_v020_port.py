"""Reverse-port of the AIAC Facilitator Pack v0.2.0 security and setup fixes.

Renders the complete participant set with `generar.py participante
--con-prerrequisitos` for representative profiles and checks the generated
files, not the templates:

* windows + grupo + mentores
* mac + solo
* linux (two fixtures)

Every profile is a string variant of the fictitious fixtures in
tests/fixtures/generar/ — no real participant data.
"""
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "generar"

EXPECTED_ALLOW = [
    "Bash(git status)", "Bash(git status --short)", "Bash(git diff)",
    "Bash(git log --oneline)", "Bash(git remote -v)", "Bash(ls *)", "Bash(wc *)",
]
EXPECTED_ASK = [
    "Bash(cat *)", "Bash(head *)", "Bash(tail *)", "Bash(grep *)", "Bash(diff *)",
    "Bash(sed *)", "Bash(sort *)", "Bash(git show *)", "Bash(git -C *)", "Bash(git -c *)",
    "Bash(git add *)", "Bash(git commit *)", "Bash(git push *)", "Bash(gh repo create *)",
]
# Rules that must never be granted anywhere in a generated file.
BLANKET = ("Bash(git *)", "Bash(mkdir *)", "Bash(git remote *)", "Bash(gws *)",
           "Bash(~/bin/gws *)", "Bash(python3 *)", "Bash(python *)", "Bash(py *)",
           "Bash(node *)", "Bash(pip install *)")
BARE_TOOLS = {"Bash", "Read", "Write", "Edit", "Glob", "Grep", "Bash(*)"}
PACK_URL = "https://github.com/AI-Acceleration/cc-starter-pack.git"
PACK_SHA = "a85d906849f1fbd200d0e44a59b0d1f24b450135"
PACK_SKILLS = ("session-close", "load-context", "retro", "skill-create", "project-create",
               "deep-research", "deep-planning", "fermi-decomposition", "inbox-clear")
# Participant materials carry no regional note at all.
REGIONAL_NOTE = re.compile(r"(?i)(supported-regions|regiones admitidas|países y regiones|supported countries)")
# sha256 of the aiac-merge-settings.py block as published in AIAC Facilitator Pack v0.2.0.
MERGE_SCRIPT_SHA256 = "7a01c76e20f4d55cba96d04ac0db691e12fea267c394456cfd62ece13ada98e3"
# Wording that would tell someone to use a VPN to reach Claude.
VPN_CIRCUMVENTION = re.compile(
    r"(?i)(vas a necesitar (una )?vpn|vpn (es )?(requerida|obligatoria|necesaria)"
    r"|activa(r)? (la |tu |una )?vpn|vpn activa|need a vpn|vpn is \*{0,2}required|keep (the )?vpn on"
    r"|expressvpn|vpn.{0,40}claude\.ai|claude\.ai.{0,40}vpn)")
JSON_BLOCK = re.compile(r"^```json\n(.*?)\n```$", re.DOTALL | re.MULTILINE)
PYTHON_BLOCK = re.compile(r"^```python\n(.*?)^```$", re.DOTALL | re.MULTILINE)


def _variant(base, **changes):
    text = (FIXTURES / base).read_text(encoding="utf-8")
    for key, value in changes.items():
        new, n = re.subn(r"(?m)^%s: .*$" % key, "%s: %s" % (key, value), text, count=1)
        assert n == 1, "fixture %s has no '%s:'" % (base, key)
        text = new
    return text


PROFILES = {
    "win-grupo-mentores": ("perfil-beto-mac-solo.md",
                           dict(os="windows", formato="grupo", mentores="si")),
    "mac-solo": ("perfil-ana-windows-grupo.md", dict(os="mac", formato="solo")),
    "linux-beto": ("perfil-beto-mac-solo.md", dict(os="linux")),
    "linux-ana": ("perfil-ana-windows-grupo.md", dict(os="linux")),
}


def _render_all():
    out = {}
    with tempfile.TemporaryDirectory() as d:
        for name, (base, changes) in PROFILES.items():
            folder = Path(d) / name
            folder.mkdir()
            perfil = folder / "perfil-aiac.md"
            perfil.write_text(_variant(base, **changes), encoding="utf-8")
            r = subprocess.run(
                [sys.executable, str(ROOT / "tools" / "generar.py"), "participante",
                 "--perfil", str(perfil), "--out", str(folder), "--con-prerrequisitos"],
                capture_output=True, text=True)
            if r.returncode != 0:
                raise AssertionError("%s did not render: %s" % (name, r.stderr))
            files = {}
            for line in r.stdout.splitlines():
                p = Path(line)
                files[p.name] = p.read_text(encoding="utf-8")
            out[name] = files
    return out


def _pick(files, prefix):
    found = [t for n, t in files.items() if n.startswith(prefix)]
    assert len(found) == 1, (prefix, sorted(files))
    return found[0]


class GeneratedParticipantSet(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = _render_all()

    def each(self):
        for name, files in self.out.items():
            for fname, text in files.items():
                yield name, fname, text

    def test_no_blanket_or_interpreter_rule_anywhere(self):
        for name, fname, text in self.each():
            with self.subTest(profile=name, file=fname):
                for rule in BLANKET:
                    self.assertNotIn(rule, text)

    def test_settings_block_has_the_exact_v020_lists(self):
        for name, files in self.out.items():
            setup = _pick(files, "Claude Code Setup Prompt")
            blocks = [json.loads(b) for b in JSON_BLOCK.findall(setup) if '"permissions"' in b]
            with self.subTest(profile=name):
                self.assertEqual(len(blocks), 1)
                perms = blocks[0]["permissions"]
                self.assertEqual(perms["allow"], EXPECTED_ALLOW)
                self.assertEqual(perms["ask"], EXPECTED_ASK)
                self.assertEqual(perms["deny"], [])
                self.assertFalse(set(perms["allow"]) & BARE_TOOLS)
                stop = blocks[0]["hooks"]["Stop"][0]["hooks"][0]["command"]
                os_ = name.split("-")[0]
                want = {"win": "powershell.exe", "mac": "afplay", "linux": "paplay"}[os_]
                self.assertIn(want, stop)

    def test_every_json_allow_list_in_every_file_is_narrow(self):
        for name, fname, text in self.each():
            for raw in JSON_BLOCK.findall(text):
                try:
                    data = json.loads(raw)
                except ValueError:
                    continue
                allow = (data.get("permissions") or {}).get("allow") if isinstance(data, dict) else None
                if allow is None:
                    continue
                with self.subTest(profile=name, file=fname):
                    self.assertLessEqual(set(allow), set(EXPECTED_ALLOW))

    def test_merge_script_is_the_pack_script_and_settings_are_never_printed(self):
        for name, files in self.out.items():
            setup = _pick(files, "Claude Code Setup Prompt")
            with self.subTest(profile=name):
                scripts = [b for b in PYTHON_BLOCK.findall(setup) if "aiac-merge-settings.py" in b]
                self.assertEqual(len(scripts), 1)
                self.assertEqual(hashlib.sha256(scripts[0].encode("utf-8")).hexdigest(), MERGE_SCRIPT_SHA256)
                self.assertIn("~/.claude/aiac-merge-settings.py - <<'JSON'", setup)
                self.assertNotRegex(setup, r"jq [^\n`]*~/\.claude/settings\.json")
                self.assertNotIn("cat ~/.claude/settings.json", setup)
                self.assertIn("nunca con «don't ask again»", setup)
                self.assertIn("nunca «Yes, and don't ask again»", setup)
                if name.startswith("win"):
                    self.assertIn("py ~/.claude/aiac-merge-settings.py", setup)
                    self.assertNotIn("python3 ~/.claude/aiac-merge-settings.py", setup)
                    self.assertIn("usa `python`", setup)
                else:
                    self.assertIn("python3 ~/.claude/aiac-merge-settings.py", setup)

    def test_merge_script_runs_and_merges_without_printing_values(self):
        setup = _pick(self.out["mac-solo"], "Claude Code Setup Prompt")
        ref = [b for b in PYTHON_BLOCK.findall(setup) if "aiac-merge-settings.py" in b][0]
        self.assertEqual(hashlib.sha256(ref.encode("utf-8")).hexdigest(), MERGE_SCRIPT_SHA256)
        block = [json.loads(b) for b in JSON_BLOCK.findall(_pick(self.out["mac-solo"],
                 "Claude Code Setup Prompt")) if '"permissions"' in b][0]
        secret = "sk" + "-" + "SYNTHETIC-0000"
        with tempfile.TemporaryDirectory() as home:
            script = Path(home) / "merge.py"
            script.write_text(ref, encoding="utf-8")
            settings = Path(home) / ".claude" / "settings.json"
            settings.parent.mkdir()
            settings.write_text(json.dumps({"env": {"API_KEY": secret},
                                            "permissions": {"allow": ["Bash(ls *)"],
                                                            "deny": ["Read(~/.ssh/**)"]}}))
            r = subprocess.run([sys.executable, str(script), "-"], input=json.dumps(block),
                               capture_output=True, text=True, env={"HOME": home, "PATH": "/usr/bin:/bin"})
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertNotIn(secret, r.stdout + r.stderr)
            self.assertTrue(r.stdout.strip().splitlines()[-1].startswith("Verified:"))
            merged = json.loads(settings.read_text())
            self.assertEqual(merged["env"]["API_KEY"], secret)
            self.assertIn("Read(~/.ssh/**)", merged["permissions"]["deny"])
            self.assertEqual(merged["permissions"]["ask"], EXPECTED_ASK)

    def test_first_push_is_guarded(self):
        for name, files in self.out.items():
            setup = _pick(files, "Claude Code Setup Prompt")
            beto = name in ("win-grupo-mentores", "linux-beto")
            owner = "beto-ensayo" if beto else "ana-prueba"
            repo = "inventario-repuestos" if beto else "conciliacion-facturas"
            with self.subTest(profile=name):
                self.assertIn('if [ -e ~/dev/%s ]; then' % repo, setup)
                self.assertIn("cd ~/dev/%s && gh repo create %s/%s --private --source . --remote origin"
                              % (repo, owner, repo), setup)
                self.assertNotRegex(setup, r"gh repo create[^\n]*--push")
                self.assertIn("**Si imprime cualquier error, PARA.**", setup)
                self.assertIn("cd ~/dev/%s && git remote get-url --push --all origin && git log --oneline" % repo, setup)
                self.assertIn("**exactamente una línea**", setup)
                self.assertIn("cd ~/dev/%s && gh repo view github.com/%s/%s --json nameWithOwner,visibility"
                              % (repo, owner, repo), setup)
                self.assertIn('"visibility": "PRIVATE"', setup)
                self.assertIn("cd ~/dev/%s && git rev-parse HEAD && git ls-remote https://github.com/%s/%s.git refs/heads/main"
                              % (repo, owner, repo), setup)
                self.assertIn("cd ~/dev/%s && git push -u origin main" % repo, setup)
                self.assertIn("**Nunca crees un *personal access token* clásico** para esto", setup)
                paso12 = setup[setup.index("## PASO 12:"):setup.index("## PASO 12.5:")]
                for line in re.findall(r"^cd ~/dev/[^\n]*|^git [^\n]*", paso12, re.M):
                    self.assertTrue(line.startswith("cd ~/dev/%s && " % repo), line)
                self.assertNotRegex(paso12, r"(?m)^\s*git -C ")
                self.assertNotIn("git remote add origin", setup)

    def test_starter_pack_is_pinned_and_old_repo_is_gone(self):
        for name, fname, text in self.each():
            with self.subTest(profile=name, file=fname):
                self.assertNotIn("~/.aiac/cc-starter-pack &&", text)
                if PACK_URL in text:
                    self.assertIn("git clone --depth 1 --branch v1.0.1 %s" % PACK_URL, text)
                    self.assertIn('!= "%s" ]' % PACK_SHA, text)
                    self.assertIn('(cd "$PACK_TMP/cc-starter-pack" && bash ./install.sh)', text)
        for name, files in self.out.items():
            setup = _pick(files, "Claude Code Setup Prompt")
            skills = _pick(files, "Prompt — ")
            with self.subTest(profile=name):
                self.assertIn(PACK_URL, setup)
                self.assertIn(PACK_URL, skills)
                paso0 = setup[setup.index("## PASO 0:"):setup.index("## PASO 1:")]
                for skill in PACK_SKILLS:
                    self.assertIn("`/%s`" % skill, paso0)
                self.assertNotIn("/extract", skills)

    def test_status_check_is_shared_with_share_only(self):
        for name, files in self.out.items():
            prevuelo = _pick(files, "Prompt de pre-vuelo")
            with self.subTest(profile=name):
                self.assertIn("Corre `bash ~/Downloads/aiac-status-check.sh.txt --share` y muéstrame su salida tal cual como se imprime.", prevuelo)
                self.assertIn("----- AIAC STATUS (safe to share) -----", prevuelo)
        for name, fname, text in self.each():
            for m in re.finditer(r"(?:Corre|Run) `bash [^`\n]*aiac-status-check[^`\n]*`", text):
                with self.subTest(profile=name, file=fname):
                    self.assertIn(" --share`", m.group(0))

    def test_no_vpn_circumvention_and_no_regional_note(self):
        for name, fname, text in self.each():
            with self.subTest(profile=name, file=fname):
                self.assertIsNone(VPN_CIRCUMVENTION.search(text))
                self.assertIsNone(REGIONAL_NOTE.search(text))
        for name, files in self.out.items():
            with self.subTest(profile=name):  # the corporate-network note stays
                self.assertIn("si la red de tu empresa bloquea `claude.ai`, `github.com` u `obsidian.md`, "
                              "pídele a TI que los permita", _pick(files, "Prerrequisitos"))

    def test_no_regional_note_in_participant_templates_or_email(self):
        for path in sorted((ROOT / "plantillas").glob("*.md")):
            with self.subTest(file=str(path.relative_to(ROOT))):
                self.assertIsNone(REGIONAL_NOTE.search(path.read_text(encoding="utf-8")))

    def test_vpn_pattern_catches_the_retired_wording(self):
        for old in ("Como estás en Venezuela, vas a necesitar VPN para acceder a claude.ai",
                    "Since you're in Venezuela, you'll need a VPN to access claude.ai",
                    "⚠️ Recuerda activar VPN antes de correr los chequeos",
                    "the VPN is required — Claude Code does not work without it",
                    "give the direct download link (`https://www.expressvpn.com/download`)"):
            with self.subTest(old=old):
                self.assertIsNotNone(VPN_CIRCUMVENTION.search(old))

    def test_no_vpn_circumvention_in_facilitator_sources(self):
        for d in ("plantillas", "references", "skills"):
            for path in sorted((ROOT / d).rglob("*.md")):
                with self.subTest(file=str(path.relative_to(ROOT))):
                    self.assertIsNone(VPN_CIRCUMVENTION.search(path.read_text(encoding="utf-8")))

    def test_precompact_blocks_and_says_compaction_is_off(self):
        for name, files in self.out.items():
            setup = _pick(files, "Claude Code Setup Prompt")
            with self.subTest(profile=name):
                self.assertIn('{"decision": "block", "reason": "La compactación automática está apagada', setup)
                self.assertNotIn('"continue": false', setup)
                self.assertIn("apaga la compactación automática", setup)
                self.assertNotRegex(setup, r"(?i)freno")

    def test_preflight_vault_location_and_line(self):
        for name, files in self.out.items():
            prevuelo = _pick(files, "Prompt de pre-vuelo")
            with self.subTest(profile=name):
                self.assertIn('mkdir -p "$HOME/AIAC-Vault/00 HUB/00 INBOX"', prevuelo)
                self.assertNotRegex(prevuelo, r"Desktop/[^\s`]*Vault")  # the vault never lives on the Desktop
                self.assertNotIn("sí se acepta", prevuelo)
                for cloud in ("OneDrive", "Dropbox", "Google Drive", "iCloud"):
                    self.assertIn(cloud, prevuelo)
                self.assertIn("«Abrir carpeta como bóveda»", prevuelo)
                self.assertIn("NUNCA «Crear nueva bóveda»", prevuelo)
                self.assertIn(".obsidian", prevuelo)
                self.assertIn("gh auth login --hostname github.com --git-protocol https --web", prevuelo)
                self.assertIn("grep -o '\"organizationType\": *\"[^\"]*\"' \"$HOME/.claude.json\"", prevuelo)
                self.assertIn("PREVUELO: LISTO · CUENTA: organización", prevuelo)
                self.assertIn('grep -F -- "Claude Code Setup Prompt — ', prevuelo)
                if name.startswith("win"):
                    self.assertIn("C:/Users/USUARIO/AIAC-Vault", prevuelo)
                    self.assertIn("pwd -W", prevuelo)

    def test_mentor_variant_survives(self):
        files = self.out["win-grupo-mentores"]
        self.assertIn("en la reunión corta con tu mentor", _pick(files, "Prompt de pre-vuelo"))


if __name__ == "__main__":
    unittest.main()
