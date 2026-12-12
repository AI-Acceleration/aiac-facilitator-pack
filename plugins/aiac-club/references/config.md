# Configuración del facilitador (`config.json`)

Cada facilitador tiene **su propio** archivo de configuración. Nada de lo que contiene sale de tu máquina: lo leen las skills de este plugin para saber dónde está tu vault, con qué cuenta trabajas y qué hoja de Intake usas.

## Dónde vive

1. La ruta de la variable de entorno `AIAC_CLUB_CONFIG`, si la definiste.
2. Si no, `~/.config/aiac-club/config.json`.

Para crearlo:

```bash
mkdir -p ~/.config/aiac-club
cp "${CLAUDE_PLUGIN_ROOT}/config.example.json" ~/.config/aiac-club/config.json
```

y llena los valores. Para comprobarlo:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/tools/config.py" check --need vault.root facilitator.name facilitator.email
python3 "${CLAUDE_PLUGIN_ROOT}/tools/config.py" pin
```

`config.py get vault.root` funciona aunque todavía no tengas `config.json` (usa `AIAC_VAULT_ROOT` o la carpeta actual) y sale con 1, sin imprimir nada, cuando no encuentra un vault: entonces la skill pregunta.

Para leer un valor desde una skill: `python3 "${CLAUDE_PLUGIN_ROOT}/tools/config.py" get <clave>`. Salida 0 = valor impreso (vacío = sin valor); 1 = falta un valor que pediste con `--need`; **2 = no pudo leer la configuración** (archivo ausente o JSON roto). Un 2 nunca se trata como «sin valor»: la skill para y lo dice.

## Claves

| Clave | Qué es | Defecto | Quién la usa |
|---|---|---|---|
| `vault.root` | Ruta absoluta de **tu** vault de Obsidian (el del facilitador, donde viven las fichas y las cohortes). Si está vacía: la variable `AIAC_VAULT_ROOT`; si tampoco, la carpeta donde abriste Claude Code cuando contiene `00 HUB/` o `.obsidian/`; si nada de eso, la skill para y pregunta. **Nunca se deduce de un router `~/CLAUDE.md`.** | — (recomendada) | todas |
| `vault.projects` | Carpeta de proyectos dentro del vault. | `01 PROJECTS` | todas |
| `vault.inbox` | Carpeta de entrada del vault (dossiers de Phase 1, borradores). | `00 HUB/00 INBOX` | prep, close |
| `program.name` | Nombre del programa en los materiales y correos. | `AI Acceleration Club` | todas |
| `program.brief_path` | Ruta (relativa al vault) del brief del programa con las tablas Stage 1–4. **Opcional**: vacío = no hay tablas de programa; la posición se lee sólo de la ficha del participante. | vacío | club, track-create, prep, close |
| `program.participant_root` | Carpeta (relativa al vault) donde nacen las carpetas de los participantes cuando la cohorte no declara `participant_root:`. | `01 PROJECTS/AI Acceleration/AI Acceleration Phase0` | track-create, prep, post-condition |
| `facilitator.name` | Tu nombre, tal como firma los correos y aparece como facilitador en los materiales. | — (obligatoria) | prep, close |
| `facilitator.email` | Tu correo (remitente de los borradores; colaborador de GitHub cuando aplica). | — (obligatoria) | prep, close |
| `facilitator.signature` | Firma al pie de los correos (texto libre, varias líneas con `\n`). | vacío = sólo tu nombre | prep, close |
| `google.config_dir` | Carpeta de configuración de la CLI `gws` para la cuenta con la que lees Intake, Gmail y Calendar (`GOOGLE_WORKSPACE_CLI_CONFIG_DIR`). Vacío = la configuración por defecto de `gws`. | vacío | track-create, prep, close |
| `google.gws_bin` | Comando o ruta de la CLI `gws`. | `gws` | track-create, prep, close |
| `intake.sheet_id` | ID de **tu** hoja de Intake (ver `references/phase0-intake-config.md`). Vacío = no hay Intake: las skills usan la entrada manual (`--manual`). | vacío | track-create, prep |
| `intake.range` | Rango A1 de la pestaña de respuestas. | `Intake!A:U` | track-create, prep |
| `feedback.form_url.es` | URL de tu formulario de feedback post-sesión en español. Vacío = el correo de cierre no lleva formulario y la skill lo dice. | vacío | close |
| `decks.es` | Lista de URLs de tus presentaciones, en el orden Deck 1 → Deck 8 de `references/decks-outline.md` (cada una va junto a su fase en la agenda; el post-condition exige todas las que pongas). Vacía = la agenda nombra las fases sin enlaces y el post-condition no exige enlaces. | `[]` | prep, session, post-condition |
| `starter_pack.repo` | Repo público del paquete de skills de inicio. | `AI-Acceleration/cc-starter-pack` | prep (pre-vuelo) |
| `starter_pack.tag` | Etiqueta fijada. | `v1.0.1` | prep (pre-vuelo) |
| `starter_pack.sha` | Commit revisado de esa etiqueta (40 caracteres). | `a85d906849f1fbd200d0e44a59b0d1f24b450135` | prep (pre-vuelo) |
| `recorder.default` | Herramienta de transcripción por defecto: `granola`, `otra-mcp` o `pegado`. | `granola` | prep, close |
| `minutes.root` | Carpeta (relativa al vault) donde se guardan las minutas cuando la cohorte o el participante no tienen una propia. | `03 REFERENCE/AIAC Minutes` | close |
| `mail.send_command` | **Opcional.** Comando que envía un correo ya aprobado (recibe la ruta de un archivo `.eml` como único argumento). Vacío = **sólo borradores**: la skill escribe el borrador y tú lo envías desde tu cliente de correo. | vacío | prep, close |

## Reglas que no cambian con la configuración

- **Correo: borrador → revisión → envío explícito.** Ninguna skill envía un correo que no hayas aprobado en su texto exacto. Con `mail.send_command` vacío, ni siquiera con aprobación: sólo deja el borrador.
- **El pin del paquete de inicio lo fijan las plantillas.** `starter_pack.*` sirve para comprobar (`config.py pin`) que lo que vas a enviar es lo que revisaste; cambiar la configuración no cambia las plantillas. Si no coinciden, para y actualiza el plugin.
- **Una clave vacía nunca se adivina.** Si una skill necesita un valor que está vacío, lo dice y te pide el dato o salta ese paso diciendo cuál.
