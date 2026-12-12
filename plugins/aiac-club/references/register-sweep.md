---
category: reference
tags: [ai-acceleration-club, register, voseo, tuteo, sweep, gate]
description: "Canonical Spanish-register sweep gate for every aiac-club skill that generates or drafts participant-facing Spanish. THREE complementary sweeps, each catching a class the others structurally cannot. Single source of truth — skills point here rather than carrying their own copy."
---

# Register Sweep — the canonical gate

> **Why one file.** Every skill that writes participant-facing Spanish (`aiac-prep`, `aiac-close`, and any email draft) points here. Copies of a sweep drift; a fix that lands in one copy and not the others leaves the gap invisible, because the amended copy now passes. `tools/generar.py` reads sweep A's list from this file.

## Step 0 — Resolve the direction FIRST

Read the participant's register from the tracking brief's `language:` field, or the intake form's Language + Circle:

- **Venezuelan · Chilean · Mexican · Colombian** → **tuteo** → run the sweeps as written below.
- **Argentine · Uruguayan** → **voseo** → run the **INVERSE** (sweep A' only; see §Direction below).

⚠ **A sweep run in the wrong direction fires on every correct line and catches nothing.** Against an Argentine participant the tuteo-direction sweep reports dozens of "hits" of correct Spanish. Resolve direction before running anything.

## The three sweeps — run ALL THREE, require zero real hits from each

They are complementary by construction: each catches a class the others **structurally cannot see**.

### A. Word list — catches non-imperative voseo (`tenés`, `podés`, `vos`)

```bash
grep -rinoE "\b(vos|tenés|podés|sabés|querés|necesitás|cargá|revisá|subí|bajá|mantenelos|pegalos|guardalos|descargá|aceptalo|elegí|corré|mirá|dejá|fijate|acordate|decímelo|avisame|hacés|tendés|conseguís|abrí|usá|tomá|generá|escribí|llená|trabajá|empezá|instalá|probá|agregá|armá|apuntá|chequeá|nombrá|conectá|verificá|confirmá|pegá|dejalo|creame)\b" <files>
```

### B. Structural — catches accented imperatives the list will always miss

Voseo imperatives are stressed on the final syllable, so they end in an accented `á`/`é`/`í`. Sweep for the **shape**, then eyeball:

```bash
grep -rhoE "\b[A-Za-zÁÉÍÓÚáéíóúñÑ]{3,}[áéí]\b" <files> | sort -u
```

Subtract the known-safe set — these end in an accented vowel and are **not** voseo, so never "fix" one:
`está · aquí · acá · allá · más · así · sí · qué · también · según · además · día(s) · país · café · porqué · cuál(es) · después · inglés · esté · línea · área(s)` · any **first-person past** (`creé`, `ejecuté`, `revisé`) · any **proper noun** (`Samaná`, `Bogotá`).

### C. Unaccented enclitics — invisible to BOTH A and B

Voseo enclitic imperatives are stressed on the *stem*, so they carry **no written accent at all**, while their tuteo forms are the accented ones (`dime`, `cuéntame`, `avísame`, `fíjate`, `acuérdate`, `déjame`, `guíame`) — exactly backwards from what sweep B detects.

```bash
grep -rinoE "\b(decime|contame|mandame|avisame|fijate|acordate|dejame|hacete|llevate|ponete|quedate|sentate|pasame|mostrame|guiame|mantenelos|pegalos|guardalos|aceptalo|revisalo|cargalo)\b" <files>
```

## Direction — for a VOSEO participant, invert

Run **A′** below and require zero **tuteo** hits. There is no structural shortcut in that direction: tuteo imperatives are unaccented and indistinguishable by shape alone, so B and C do not apply.

```bash
grep -rinoE "\b(tú|tienes|puedes|sabes|quieres|necesitas|carga|revisa|sube|baja|descarga|elige|corre|mira|deja|fíjate|acuérdate|avísame|haces|consigues|abre|usa|toma|genera|escribe|llena|trabaja|empieza|debes|dime|cuéntame|contigo|ti|instala|prueba|agrega|arma|apunta|chequea|nombra|conecta|verifica|confirma|pega|déjalo|créame)\b" <files>
```

## Rules that apply to every run

- **Quote every path.** Generated file names carry spaces and em dashes (`Next Steps Brief — Ana.md`); pass each one quoted (`"$f"`), or feed them with `find … -print0 | xargs -0`. An unquoted `<files>` word-splits, greps nothing, and looks clean.

- **`-i` is load-bearing.** Without it every sentence-initial capital is missed (`Vos`, `Podés`, `Tú`) — the most common position for a leaked pronoun.
- **Eyeball every hit before fixing.** Impersonal and third-person forms (`se escribe`, `abre el PR`, `la carga`) are correct in *both* registers and are the normal false positives.
- **Never edit a verbatim quotation** to satisfy the sweep. A participant's or the facilitator's own words stay as written, whatever register they used — altering a quote to pass a lint falsifies the record.
- **Scope to the files you generated THIS run, per participant.** A broad glob catches other participants' documents, including voseo participants whose voseo is correct; "fixing" those corrupts correct Spanish.
- **The word lists are hand-maintained and therefore incomplete by construction.** Treat them as a floor, not a solution — that is precisely why B and C exist. Do not respond to a new leak by only appending a word.

## Why three sweeps

- A word list alone misses most real leaks: Spanish imperative morphology cannot be enumerated by hand. Sweep B catches the accented imperatives by shape.
- Sweep B cannot see unaccented enclitics (`decime`, `guiame`); sweep C exists for them.
- Pinning the register up front and writing the rule in prose did not stop leaks on its own; the sweep is the forcing function.
