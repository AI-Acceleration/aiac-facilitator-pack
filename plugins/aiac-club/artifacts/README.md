# Artifacts

Facilitator-side instruments. Nothing here goes to a participant verbatim, except the status check when the facilitator chooses to attach it.

| File | What it is |
|---|---|
| `aiac-prep-postcondition.py` | Blocking post-condition of `/aiac-club:aiac-prep`. Solo: `--participante <carpeta> --gate`. Group: `--cohort "<cohorte>" --gate` (vault from config `vault.root` or `--vault`). Exit 0 = every promised artifact exists and is clean; 1 = actionable findings; **2 = the check itself could not run — treat it exactly like 1**. It imports the generator's file names and its `GENERADO` mark from `tools/generar.py`, so a naming convention never lives in two places. |
| `aiac-status-check.sh` | **v2.0**, byte-identical to the `aiac-status-check.sh` that the public **AIAC Facilitator Pack** ships in its Co-Facilitator Kit (the pack-root `test_club_plugin.py` and this plugin's `tests/test_status_check.py` pin it). Read-only; prints check names and `DONE` / `NOT DONE` / `SKIPPED (optional)` in a final `----- AIAC STATUS (safe to share) -----` … `----- END -----` block. It never prints the remote URL or settings values. |

## The status check is an optional prep attachment

`/aiac-club:aiac-prep` may attach it to the materials email as **`aiac-status-check.sh.txt`** (byte-identical; mail and chat apps block `.sh` attachments). When it was attached:

- The participant's Claude runs it **only** with `--share` and shows the output exactly as printed: «Corre `bash ~/Downloads/aiac-status-check.sh.txt --share` y muéstrame su salida tal cual como se imprime.»
- The participant shares that safe-to-share block with **the facilitator only**. The full report (and `--details`) stays in the participant's own terminal; nobody forwards it anywhere.
- It runs first in both Phase 0 procedures: solo `references/session-phase0.md` Block 0, group `references/session-phase0-group.md` Pre-Flight item 1.

When it was not attached, both procedures use the short verbal check instead. The script is never pasted into a participant's terminal.

It checks the Club layout (unprefixed skills in `~/.claude/skills/`, a `*Journey*.md` program brief).

**Why it helps:** a participant's own «I'm ready» rarely reflects their real setup state. A read-only diagnostic whose safe-to-share block they send back does.
