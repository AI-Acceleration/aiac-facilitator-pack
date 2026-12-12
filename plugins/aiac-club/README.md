# aiac-club — el método AI Acceleration Club para facilitadores

Plugin de Claude Code para facilitadores certificados del AI Acceleration Club. Cubre **Phase 0** (sesión de onboarding, 1-on-1 o en cohorte) y **Phase 1** (sesiones de seguimiento), con materiales en **español**.

| Skill | Qué hace |
|---|---|
| `/aiac-club:club` | Lee dónde está un participante o una cohorte y propone el siguiente paso, con sus argumentos. No escribe ni envía nada. |
| `/aiac-club:aiac-track-create` | Crea la ficha de tracking del participante (desde tu hoja de Intake o a mano) y la pasa a Phase 1. |
| `/aiac-club:aiac-prep` | Prepara la sesión: perfil del caso, materiales rendidos con `tools/generar.py`, agenda, borradores de correo, post-condición. |
| `/aiac-club:aiac-session` | Conductor en vivo: fases, compuertas (Gates 1–6) y parqueo con 1-on-1. |
| `/aiac-club:aiac-close` | Cierre: minuta, verificación de GitHub, borrador del correo de seguimiento, paso a Phase 1. |

**Nunca envía un correo sin tu aprobación.** Por defecto sólo deja borradores; tú los envías desde tu cliente.

**No incluye:** AIAC Círculos, el camino en inglés, Phase 2 / Phase 3, ni las skills de invitación, correo de prerrequisitos, triage, compartir o respuestas async. Donde el método las usa, el skill te dice que ese paso es manual y en una línea cómo hacerlo.

## Instalación

`<dueño>/<repo>` es el repo del Facilitator Pack que te compartieron (o la ruta de tu clon local):

```bash
claude plugin marketplace add <dueño>/<repo>
claude plugin install aiac-club@aiac-facilitator-pack
```

(o, dentro de Claude Code: `/plugin marketplace add <dueño>/<repo>` y `/plugin install aiac-club@aiac-facilitator-pack`). `aiac-facilitator-pack` es el nombre del marketplace que declara el repo. Abre una sesión nueva para que carguen los skills.

**Requisitos:** Claude Code, Python 3.9+, `git`, `gh` (con sesión iniciada). Opcionales: la CLI `gws` (para leer tu hoja de Intake y tu Gmail), `jq`, `node` (sólo para los tests del Apps Script).

## Configuración (obligatoria, una vez)

Cada facilitador usa **su propio** vault, su propia hoja de Intake y su propio correo. Copia `config.example.json` a `~/.config/aiac-club/config.json` (o a la ruta que pongas en `AIAC_CLUB_CONFIG`) y llénalo:

```bash
mkdir -p ~/.config/aiac-club
cp <ruta-del-plugin>/config.example.json ~/.config/aiac-club/config.json
```

`<ruta-del-plugin>` es la carpeta `plugins/aiac-club/` de tu clon del repo (o, dentro de una sesión de Claude Code, `${CLAUDE_PLUGIN_ROOT}`). Luego comprueba:

```bash
python3 <ruta-del-plugin>/tools/config.py check --need vault.root facilitator.name facilitator.email
python3 <ruta-del-plugin>/tools/config.py pin
```

Todas las claves, sus valores por defecto y qué skill usa cada una: `references/config.md`. Las mínimas: `vault.root`, `facilitator.name`, `facilitator.email`. Si no pones `vault.root`, los skills usan `AIAC_VAULT_ROOT` o la carpeta donde abriste Claude Code si es un vault (tiene `00 HUB/` o `.obsidian/`); si no, te preguntan.

### Tu hoja de Intake (opcional, recomendada)

`references/phase0-intake-config.md` explica cómo montar tu hoja (`references/intake-sheet-header.csv`), tu formulario y el Apps Script (`references/phase0-intake-apps-script.gs`, con `createIntakeFormES` para crear el formulario con los títulos exactos). Sin hoja, los skills piden los datos a mano (`--manual`).

## Cómo se usa

1. Recibes el formulario de un candidato → `/aiac-club:club "<nombre>"` te dice qué sigue.
2. Antes de la sesión → `/aiac-club:aiac-prep "<nombre>"` (o `--format group "<cohorte>"`).
3. En la sesión → `/aiac-club:aiac-session "<nombre>"`.
4. Después → `/aiac-club:aiac-close "<nombre>"`.

## Tests

```bash
cd plugins/aiac-club && python3 -m unittest discover -s tests -v
node tests/apps_script_migration_test.js references/phase0-intake-apps-script.gs
```

---

## English (short)

`aiac-club` is the AI Acceleration Club method for certified facilitators: **Phase 0** (onboarding session, solo or cohort) and **Phase 1**, with **Spanish** participant materials rendered deterministically by `tools/generar.py`. Five skills: `club` (sequencer), `aiac-track-create`, `aiac-prep`, `aiac-session`, `aiac-close`. It never sends mail on its own: drafts by default, and an optional `mail.send_command` only after you approve the exact text.

Install: `claude plugin marketplace add <owner>/<repo>` (the Facilitator Pack repo you were given, or a local clone path) then `claude plugin install aiac-club@aiac-facilitator-pack`. Configure once: copy `config.example.json` to `~/.config/aiac-club/config.json` (or set `AIAC_CLUB_CONFIG`) and fill at least `vault.root`, `facilitator.name`, `facilitator.email`; every key is documented in `references/config.md`. Out of scope: AIAC Círculos, the English template path, Phase 2/3, and the invite / prerequisites-email / triage / share / async-reply skills (the sequencer marks those steps as manual).
