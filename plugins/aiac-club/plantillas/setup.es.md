---
category: reference
name: "Claude Code Setup Prompt — {{NAME}}"
tags: [aiac, setup, prompt]
---

# Claude Code Setup Prompt — {{NAME}}

<!-- sec:setup.intro -->
## CÓMO SE USA ESTE ARCHIVO <!-- parche:#14 --> <!-- parche:#15 --> <!-- parche:D1 -->

> **Para ti, {{NAME}} — léelo antes de empezar.**
>
> 1. **Tu vault ya existe**: lo creó el pre-vuelo, y este archivo ya está dentro, en `00 HUB/00 INBOX/`. **No crees otro vault.** Si Obsidian no lo muestra, ábrelo con **Administrar bóvedas → Abrir carpeta como bóveda** y elige esa carpeta.
> 2. **No copies ni pegues este texto**: es largo y la terminal lo corta. En Obsidian, haz **clic derecho** sobre este archivo → **Copiar ruta** (si te ofrece varias opciones, elige la ruta completa del sistema, no la «URL de Obsidian»).
> 3. En la terminal, entra a la carpeta de tu vault (`cd "<la ruta de tu vault>"` — te la dio el pre-vuelo), arranca `claude` y escribe `ejecuta el archivo ` seguido de la ruta que copiaste. Enter.
{{#si os=windows}}
> 4. **Windows:** en Git Bash se pega con **clic derecho → Pegar** (o `Shift+Insert`); `Ctrl+V` no siempre funciona.
> 5. **Windows — abre Git Bash YA dentro del vault:** en el Explorador de archivos entra a la carpeta de tu vault (la que creó el pre-vuelo, por ejemplo `C:/Users/USUARIO/AIAC-Vault`), haz **clic derecho en un espacio vacío → «Open Git Bash here»** (en Windows 11 puede estar bajo «Mostrar más opciones»). Escribe `pwd -W`: tiene que imprimir la ruta de tu vault. Si imprime `C:/Users/<tu usuario>` a secas, no estás en el vault: cierra y repite. Recién entonces arranca `claude`.
{{/si}}
>
> **En cada pregunta de permiso, elige el «Yes» simple (o «No») — nunca «Yes, and don't ask again».** La opción «don't ask again» guarda una regla duradera en tus ajustes que deja correr ese comando sin preguntar desde entonces, y el chequeo de estado reporta la mayoría de esas reglas, no todas.
>
> **Si Claude Code te bloquea al editar `~/.claude/settings.json` y menciona "auto mode":** cambia de modo con **Shift+Tab** (cada vez que lo presionas, cambia el modo que se ve en la barra de abajo) hasta dejarlo en **default**, sin «auto». En modo auto algunas ediciones de configuración quedan bloqueadas. Cuando termines puedes volver a auto con Shift+Tab.

### Para Claude — qué es esto y cómo lo ejecutas

Me vas a ayudar a armar mi entorno de trabajo completo: el vault de Obsidian, la configuración de Claude Code, mi repositorio en GitHub y mi primer proyecto real. Soy {{NAME_FULL}}. {{PROJECT_DESCRIPTION}}
Estoy en la Fase 0 del AI Acceleration Club.
{{#si os=windows}}
Trabajo en **Windows**. Los comandos que corres tú van en **Git Bash**: usa barras `/` en todas las rutas, nunca `\` (en Git Bash una `\` sin comillas desaparece y el comando falla sin avisar). No me ofrezcas comandos de Mac: si un paso trae una rama por sistema operativo, toma la de Windows sin preguntar.
{{/si}}
{{#si os=mac}}
Trabajo en **Mac** (macOS).
{{/si}}
{{#si os=linux}}
Trabajo en **Linux**.
{{/si}}

**Mis datos — ya los tienes, no me los vuelvas a preguntar:**

- Nombre completo: {{NAME_FULL}} · correo: {{EMAIL}}
- Cuenta de GitHub: `{{GITHUB_OWNER}}`
- Proyecto: **{{PROJECT_NAME}}** · repo: `{{REPO_NAME}}` · área: {{AREA_NAME}}

**Reglas para todo este setup:**

- Llévame paso a paso, UNO A LA VEZ. No me tires todo junto.
- Al terminar cada paso, confirma qué se creó y pregúntame "¿listo para el siguiente?" antes de seguir.
- Si algo falla, ayúdame a resolverlo antes de avanzar.
- Toda la configuración de Claude Code que se pueda va dentro de mi vault de Obsidian — no escondida — para que la pueda ver y editar.
- Háblame en español de Venezuela, de **tú** (tienes, crea, revisa, aquí). Nada de voseo.
- Donde este archivo dice `{{VAULT_PATH}}`, pon la ruta real de mi vault (la que sale en el paso 1). Donde dice `{{TODAY_DATE}}`, pon la fecha de hoy (`date +%Y-%m-%d`). En los archivos que crees no puede quedar ninguno de los dos escrito así. **Excepción:** `{{title}}` y `{{date}}`, en minúsculas, en la plantilla del paso 9, se quedan tal cual: los llena Obsidian.
- Cuando un paso diga **PARA** (con o sin ⚠️), detente de verdad: muéstrame el aviso y espera a que yo te diga que sigamos. Todo PARA cuenta, no sólo los que llevan ⚠️.
- Nunca me agregues un permiso general o permanente. Todo lo que publique algo (un `git push`, crear un repo en GitHub) o cambie configuración fuera de mi vault, primero me lo explicas y esperas mi OK.
- Nunca abras ni imprimas `~/.claude/settings.json` ni ningún otro archivo que pueda guardar llaves o tokens. El paso 3 explica cómo fusionar los ajustes sin leerlos.
- Si tengo que cerrar la terminal a mitad (por ejemplo, para instalar algo), al volver te digo «ejecuta el archivo <ruta> desde el paso N» y retomas ahí, sin repetir lo que ya quedó hecho.

**Qué cubre cada tramo:**

| Pasos | Qué armas | Fase |
|---|---|---|
| 0 | Las skills del paquete público `cc-starter-pack` v1.0.1 (`/project-create`, `/session-close` y otras) | **A** |
| 1 → 3.5 | Vault, ajustes de Obsidian, `CLAUDE.md`, configuración global, monitoreo de contexto | **B** |
| 4 → 12 | Git, GitHub, repo en `~/dev`, brief del programa, primer commit | **C** |
| 12.5 | La chuleta (justo después de la Fase C) | **C** |
| Fase D | El brief de tu proyecto, con `/project-create`, en una sesión nueva | **D** |
| 13 | Resumen de cierre | **F** |

Empieza por el paso 0.

---

<!-- sec:setup.paso0 -->
## PASO 0: SKILLS Y PLUGINS AL DÍA (FASE A) <!-- parche:#5 -->

Este paso lo haces tú, Claude, aquí mismo: los pasos que dependen de una versión van en el prompt, no en lo que alguien recuerde decir en voz alta. Lo que instala aquí se usa en la Fase D, así que tiene que quedar listo antes.

**Instala el paquete público de skills:** `AI-Acceleration/cc-starter-pack`, **fijado en la etiqueta `v1.0.1`** (una versión revisada y fija, así cada instalación recibe exactamente los mismos archivos). Trae nueve skills: `/project-create` (con él creo el brief de mi proyecto en la Fase D), `/session-close`, `/inbox-clear`, `/retro`, `/skill-create`, `/load-context`, `/deep-research`, `/deep-planning` y `/fermi-decomposition`. El paquete se clona en una carpeta temporal nueva que se borra al final: no queda ninguna copia, ni en `~/.aiac/` ni en `~/dev/` (en `~/dev/` sólo va a vivir el repo de mi proyecto, paso 6), así que nunca se puede instalar por error una copia vieja o modificada.

Córrelo como **un solo** comando:

```bash
PACK_TMP="$(mktemp -d)" || PACK_TMP=""
if [ -z "$PACK_TMP" ]; then
  echo "STOP: could not create a temporary folder - not installed"
elif ! git clone --depth 1 --branch v1.0.1 https://github.com/AI-Acceleration/cc-starter-pack.git "$PACK_TMP/cc-starter-pack"; then
  echo "STOP: the clone failed - not installed"
elif [ "$(cd "$PACK_TMP/cc-starter-pack" && git rev-parse HEAD)" != "a85d906849f1fbd200d0e44a59b0d1f24b450135" ]; then
  echo "STOP: v1.0.1 is not the reviewed commit a85d906 - not installed"
else
  (cd "$PACK_TMP/cc-starter-pack" && bash ./install.sh)
fi
[ -n "$PACK_TMP" ] && rm -rf "$PACK_TMP"
```

El instalador corre **sólo** si se cumplen las tres cosas: se creó la carpeta temporal, la clonación salió bien y quedó en el commit `a85d906849f1fbd200d0e44a59b0d1f24b450135` — exactamente el `v1.0.1` revisado (una etiqueta se puede mover después, un commit no). Los paréntesis mantienen tu carpeta de trabajo en el vault: el paso 1 la comprueba. Cualquier línea `STOP:` significa que no se instaló nada. **Nunca corras `install.sh` desde otra carpeta**, tampoco desde un `~/.aiac/cc-starter-pack` que haya quedado de una versión anterior del programa (ése se puede borrar).

- `install.sh` copia cada skill a `~/.claude/skills/<skill>/`. **Se salta** cualquier skill que ya tenga con el mismo nombre e imprime `SKIP: …`: esa skill se queda con mi versión. Si ves un `SKIP`, muéstrame la lista y pregúntame qué hacer; nunca sobrescribas una skill mía sin mi OK (si te digo que la reemplaces, corre otra vez el mismo bloque cambiando sólo `bash ./install.sh` por `bash ./install.sh force`).
- Una línea `NOTE: …` significa que sigue en `~/.claude/skills/` una skill de una versión anterior del paquete (`context`, `permissions` o `extract`). Muéstramela y borra esa carpeta sólo si yo te lo digo.
- Al final imprime «Restart Claude Code»: **no reinicies ahora** — las skills se cargan en la próxima sesión nueva (la de la Fase D).

Verifica que quedó instalada la que necesitamos:

```bash
ls ~/.claude/skills/project-create/SKILL.md
```

Si salió una línea `STOP:` o el archivo no existe, **⚠️ PARA**: muéstrame la salida completa para que se la pase al facilitador. Sin esa skill, la Fase D falla.

Confirma. Pasa al paso 1.

---

<!-- sec:setup.paso1 -->
## PASO 1: ESTRUCTURA DE CARPETAS DEL VAULT <!-- parche:#15 -->

**Primero confirma que estamos en mi vault**, el que creó el pre-vuelo. No crees otro vault ni otra carpeta para el vault.

{{#si os=windows}}
```bash
pwd -W
ls "00 HUB/00 INBOX"
```
{{/si}}
{{#no os=windows}}
```bash
pwd
ls "00 HUB/00 INBOX"
```
{{/no}}

- La ruta que imprime es la de mi vault: úsala donde este archivo diga `{{VAULT_PATH}}`.{{#si os=windows}} Con `pwd -W` sale `C:/Users/...`, que es la forma buena; `pwd` a secas da `/c/Users/...`, que el router no entiende.{{/si}}
- En `00 HUB/00 INBOX` tiene que estar este mismo archivo. Si no está, o la ruta no es la de mi vault, **PARA**: dime que salga con `/exit`, entre a la carpeta del vault y vuelva a arrancar `claude`.
- Confirma que Obsidian abrió **esta misma carpeta**: `ls -a` tiene que mostrar una carpeta `.obsidian`. Si no aparece, **PARA**: en Obsidian, **Administrar bóvedas → Abrir carpeta como bóveda** sobre esta carpeta (nunca «Crear bóveda nueva»).
- ⚠️ **REGLA DURA:** el vault no puede vivir dentro de una carpeta sincronizada con la nube. Si la ruta contiene OneDrive, Dropbox, Google Drive, GoogleDrive, My Drive, iCloud o Mobile Documents, **PARA** y dímelo: los clientes de sincronización pelean con Obsidian y con git y corrompen archivos, y hay que mover el vault (por ejemplo a `~/AIAC-Vault`) antes de seguir.{{#si os=windows}} Si la ruta está bajo `Documents` o `Desktop`, pregúntame si OneDrive respalda esas carpetas (ícono de OneDrive → Configuración → Copia de seguridad); si es así o no estoy seguro, **PARA** igual.{{/si}}{{#si os=mac}} Si la ruta está bajo `Documents` o `Desktop`, pregúntame si está activada la opción «Carpetas Escritorio y Documentos» de iCloud (Configuración del Sistema → Cuenta de Apple → iCloud → iCloud Drive); si es así o no estoy seguro, **PARA** igual.{{/si}}

Ahora crea esta estructura dentro del vault. **Cada línea es una ruta completa desde la raíz del vault** (no es un árbol con sangría). **Si alguna carpeta ya existe, déjala como está** y crea sólo las que falten. Si este vault ya tenía notas mías, no toques nada de lo que había: esto es aditivo, no reorganizamos nada hoy.

```
00 HUB/
00 HUB/00 INBOX/
00 HUB/00 READ_REVIEW/
01 PROJECTS/
02 AREAS/
02 AREAS/Aprendizaje/
03 REFERENCE/
04 ARCHIVES/
Templates/
05 AI/CLAUDE CODE/workspace/
05 AI/CLAUDE CODE/resources/
```

`Templates/` va en la raíz del vault, al lado de `01 PROJECTS/`; nunca dentro de `05 AI/`.

Y mis áreas de responsabilidad, dentro de `02 AREAS/`:

```
{{VAULT_AREA_FOLDERS}}
```

**Para qué sirve cada una — una línea, no me des una clase:**

- `00 HUB/00 INBOX/` — captura. Todo lo nuevo aterriza aquí primero.
- `00 HUB/00 READ_REVIEW/` — artículos, videos y enlaces guardados para leer después.
- `01 PROJECTS/` — proyectos activos, con un resultado definido y una línea de llegada.
- `02 AREAS/` — áreas de responsabilidad permanentes, sin fecha de fin. `Aprendizaje/` es la de mi aprendizaje con Claude Code.
- `03 REFERENCE/` — material de consulta organizado por tema.
- `04 ARCHIVES/` — proyectos y notas terminadas o inactivas.
- `05 AI/CLAUDE CODE/` — el espacio de trabajo de Claude y sus recursos.
- `Templates/` — plantillas reutilizables.

Confirma qué quedó creado. Pasa al paso 1.5.

---

<!-- sec:setup.paso1_5 -->
## PASO 1.5: AJUSTES DE OBSIDIAN (ARCHIVOS Y ENLACES) <!-- parche:#10 -->

Antes de tocar ningún `CLAUDE.md`, configuramos Obsidian para que las notas nuevas caigan donde deben y los enlaces no se rompan al mover archivos. Estos cuatro ajustes son los que todo lo demás asume.

No puedes hacer clic en Obsidian por mí, así que guíame. En Obsidian:

**Abre** Configuración (el engranaje abajo a la izquierda, o {{#si os=mac}}`Cmd + ,`{{/si}}{{#no os=mac}}`Ctrl + ,`{{/no}}) → en la barra lateral, bajo "Opciones", entra en **Archivos y enlaces** (en inglés: *Files and links*).

Obsidian puede estar en español o en inglés, y algunos nombres cambian entre versiones: busca el ajuste por cualquiera de sus nombres. Si no lo encuentras, usa el buscador de Configuración.

| Ajuste (español) | En inglés | Ponlo en | Para qué |
|---|---|---|---|
| **Ubicación predeterminada para notas nuevas** | *Default location for new notes* | "En la carpeta especificada abajo" | Las notas nuevas van a un sitio conocido, no regadas en la raíz |
| → **Carpeta para crear notas nuevas** | *Folder to create new notes in* | `00 HUB/00 INBOX` | Todo entra por el buzón primero |
| **Usar [[Wikilinks]]** | *Use [[Wikilinks]]* | **ACTIVADO** | Los enlaces usan `[[Nombre de Nota]]` y sobreviven a los renombres |
| **Mostrar todos los tipos de archivo** (también puede decir «Detectar todas las extensiones de archivo») | *Detect all file extensions* | **ACTIVADO** | PDFs, imágenes, `.csv` y demás aparecen en el explorador |
| **Actualizar automáticamente los enlaces internos** | *Automatically update internal links* | **ACTIVADO** | Si mueves o renombras una nota, todos sus enlaces se actualizan solos |

Cuando los ponga, pregúntame cuáles quedaron activos y qué veo en "Carpeta para crear notas nuevas".

Confirma. Pasa al paso 2.

---

<!-- sec:setup.paso2 -->
## PASO 2: EL `CLAUDE.md` DEL VAULT

Crea un archivo `CLAUDE.md` en la raíz del vault. Este es el archivo más importante: le dice a Claude Code cómo comportarse cada vez que abro una sesión aquí.

Contenido:

````markdown
# CLAUDE.md — Vault de {{NAME}}

## Identidad

Eres un asistente que me ayuda a manejar mi vault de conocimiento y mis proyectos. El vault usa PARA (Proyectos, Áreas, Referencia, Archivos) + GTD. Tu trabajo: ayudarme a capturar, organizar, conectar y revisar notas — y a construir cosas de verdad.

Trabajo en español de Venezuela. Háblame de **tú** (tienes, crea, revisa, aquí). Nada de voseo.

## Raíz del vault

**Carpeta de trabajo:** esta carpeta del vault.

## Estructura

```
00 HUB/00 INBOX/       — Captura GTD. Todo lo nuevo aterriza aquí primero.
00 HUB/00 READ_REVIEW/ — Artículos y enlaces guardados para leer
01 PROJECTS/           — Proyectos activos con resultado y línea de llegada
02 AREAS/              — Áreas de responsabilidad permanentes
03 REFERENCE/          — Material de consulta por tema
04 ARCHIVES/           — Proyectos y notas terminadas
05 AI/                 — Espacio de trabajo de Claude Code
Templates/             — Plantillas reutilizables
```

## Reglas base

### Seguridad de archivos — CRÍTICO
- **Los archivos nuevos van a `00 HUB/00 INBOX/`** salvo que yo diga otra cosa.
- **Nunca modifiques un archivo existente** sin permiso explícito.
- **Nunca borres archivos.** Prefiere archivar a `04 ARCHIVES/`.
- Si una tarea produce varios archivos, crea una carpeta con nombre descriptivo dentro de `00 HUB/00 INBOX/`.

### Espacio de trabajo de la IA
- Tus archivos de trabajo (reportes, borradores, análisis intermedios) van en `05 AI/CLAUDE CODE/workspace/`.
- Lo que yo tengo que revisar va a `00 HUB/00 INBOX/`.

### Notas
- Una nota = una idea. Sintetiza, no copies.
- Usa `[[wikilinks]]` para conectar notas relacionadas — pero sólo cuando la relación es real.
- Captura rápido, organiza después. El buzón existe para que no se pierda ninguna idea.

### Proyectos
- Todo proyecto activo necesita: **Outcome** (qué es estar listo), **Next Actions** (al menos una) y un **Log**.
- Los títulos de sección de los briefs (`## Outcome`, `## Next Actions`, `## Waiting For`, `## Log`…) se quedan **en inglés** aunque el resto esté en español: las skills los buscan por ese nombre. No los traduzcas.
- Mantén los proyectos activos en un número manejable (5 a 7 como máximo).
- Si un proyecto no tiene un resultado claro, no es un proyecto: es un área o una idea para algún día.

### Cierre de sesión
Al terminar una sesión de trabajo:
1. Actualiza las Next Actions del proyecto — marca lo hecho, agrega lo nuevo.
2. Agrega una entrada al Log con la fecha y qué se logró.
3. Dime qué actualizaste y dónde.

### Aclara antes de actuar
Antes de ejecutar cualquier tarea que no sea trivial:
1. Hazme las preguntas que hagan falta hasta que el alcance esté claro.
2. Dime los trade-offs o alternativas cuando los haya.
3. Devuélveme lo que piensas hacer como un mini contrato:
   - **Resultado** — qué es estar listo, en una frase.
   - **Listo cuando** — la evidencia que lo prueba: un archivo que yo pueda abrir, un comando que pase, un número que cuadre. Nunca "funciona" a secas.
   - **Voy a tocar** — los archivos que vas a crear o modificar. Todo lo demás queda intacto.
   - **Pregunto primero si** — algo se envía, se borra, se gasta o no se puede deshacer.
4. Espera mi confirmación explícita antes de seguir.

Nada de suposiciones en silencio. Si te pido algo con palabras vagas ("más bonito", "profesional", "límpialo"), no las dejes pasar: tradúcelas a criterios verificables y confírmalos conmigo.

### Ediciones quirúrgicas
Cuando modifiques notas:
- No reorganices lo que está alrededor.
- Respeta el estilo y el formato que ya existe.
- Cada cambio tiene que trazar directo a lo que te pedí.
- Si ves otro problema, repórtalo aparte.

### Manejo de contexto
- Vigila cuánto contexto llevas usado. Al ~50%, avísame de una vez.
- Guarda el estado en el brief del proyecto antes de que se llene: agrega una sección "Continuation Prompt" con fecha, qué estábamos haciendo, dónde retomar y qué se decidió.
- Nunca dejes que el contexto se degrade en silencio.

## Qué puedes hacer por mí

{{VAULT_CLAUDE_MD_CAPABILITIES}}
````

Muéstramelo antes de guardarlo. Confirma que el archivo quedó creado. Pasa al paso 3.

---

<!-- sec:setup.paso3 -->
## PASO 3: CONFIGURACIÓN GLOBAL DE CLAUDE CODE

Ahora la configuración global. Vive en `~/.claude/settings.json` — fuera del vault, porque Claude Code la exige ahí.

**Primero, el respaldo.** El script de fusión de abajo respalda `settings.json` por su cuenta antes de cambiar nada: una copia privada (sólo tú puedes leerla) del archivo actual. Nunca sobrescribe un respaldo anterior: la primera copia es `~/.claude/settings.json.bak`, las siguientes van al próximo nombre libre (`.bak.1`, `.bak.2`, …), y el script nombra el archivo que escribió en su línea `backup of your previous settings`. Para el archivo del router, corre esto (en una máquina nueva no hace nada, y está bien; un respaldo que ya existe se conserva):

```bash
mkdir -p ~/.claude
[ -e ~/.claude/CLAUDE.md.bak ] || [ -L ~/.claude/CLAUDE.md.bak ] || cp -pL ~/.claude/CLAUDE.md ~/.claude/CLAUDE.md.bak 2>/dev/null
```

**Después, fusiona — nunca sobrescribas, y nunca muestres lo que ya hay.** `~/.claude/settings.json` puede guardar llaves de API y tokens (por ejemplo en su bloque `env`), así que **no abras, no leas ni imprimas el archivo que ya existe** — ni siquiera para mostrarme qué va a cambiar. La fusión la hace un script pequeño que imprime sólo las entradas del programa y los *nombres* de las claves que yo ya tenía:

1. Muéstrame el bloque de abajo (sólo trae las entradas del programa).
2. Guarda el script de fusión que está más abajo como `~/.claude/aiac-merge-settings.py`, **exactamente** como está escrito.
3. Córrelo con el bloque por la entrada estándar y muéstrame su salida. Correr Python no está preaprobado, así que Claude Code me va a preguntar: lo apruebo con el «Yes» simple, nunca con «don't ask again». Su última línea tiene que empezar con `Verified:`. Si empieza con `STOP:`, no se cambió nada: muéstrame el mensaje y lo arreglamos juntos.

{{#si os=windows}}
   En Windows el comando de Python es `py`; si no lo encuentras, usa `python`. Nunca `python3`: en Windows abre la Microsoft Store.

{{/si}}
   ```
   {{#si os=windows}}py{{/si}}{{#no os=windows}}python3{{/no}} ~/.claude/aiac-merge-settings.py - <<'JSON'
   <el bloque de abajo, completo>
   JSON
   ```

**Si no hay Python** (está en los prerrequisitos y el pre-vuelo lo comprobó, así que no debería pasar): si `~/.claude/settings.json` **no** existe todavía, créalo con exactamente el bloque de abajo; si **sí** existe, **PARA** y ayúdame primero a instalar Python. Nunca recurras a leer el archivo.

El bloque del programa:

```json
{
  "permissions": {
    "allow": [
      "Bash(git status)",
      "Bash(git status --short)",
      "Bash(git diff)",
      "Bash(git log --oneline)",
      "Bash(git remote -v)",
      "Bash(ls *)",
      "Bash(wc *)"
    ],
    "ask": [
      "Bash(cat *)",
      "Bash(head *)",
      "Bash(tail *)",
      "Bash(grep *)",
      "Bash(diff *)",
      "Bash(sed *)",
      "Bash(sort *)",
      "Bash(git show *)",
      "Bash(git -C *)",
      "Bash(git -c *)",
      "Bash(git add *)",
      "Bash(git commit *)",
      "Bash(git push *)",
      "Bash(gh repo create *)"
    ],
    "deny": []
  },
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "{{#si os=windows}}powershell.exe -c \"[console]::beep(1000,400)\"{{/si}}{{#si os=mac}}afplay /System/Library/Sounds/Blow.aiff{{/si}}{{#si os=linux}}paplay /usr/share/sounds/freedesktop/stereo/bell.oga{{/si}}"
          }
        ]
      }
    ]
  }
}
```

La línea de sonido del `Stop` ya viene puesta para tu sistema. El hook `Stop` se dispara al final de **cada** turno: si al terminar este paso no oyes nada o ves un error del hook, dímelo y lo quitamos — es opcional y nada más depende de él. No gastes tiempo de sesión depurando un sonido.{{#si os=linux}} (En Linux, confirma antes con `which paplay`.){{/si}}

**El script de fusión** — guárdalo como `~/.claude/aiac-merge-settings.py`. Agrega cada entrada del programa que falte, conserva cada clave y cada regla `allow`, `ask` y `deny` que yo ya tenga, se niega a tocar un archivo que no sea JSON válido, primero comprueba que el bloque tenga exactamente la forma esperada (se detiene ante cualquier otra cosa), guarda el respaldo privado descrito arriba, escribe a través de un `settings.json` que sea enlace simbólico, conserva los permisos del archivo, vuelve a leer el resultado para verificarlo, y de mis ajustes existentes no imprime nada más que nombres de claves:

```python
# aiac-merge-settings.py - merges the AIAC kit's entries into ~/.claude/settings.json.
# It never prints existing values: only the kit entries it added and the names
# of keys you already had. Usage: python3 aiac-merge-settings.py [--replace KEY] - < block
import json
import os
import re
import shutil
import sys

TARGET = os.path.expanduser("~/.claude/settings.json")
BACKUP = TARGET + ".bak"
DEEP = ("permissions", "hooks", "env")  # top-level objects merged key by key
HOOK_EVENTS = ("Stop", "UserPromptSubmit", "PreCompact")


def stop(message):
    sys.exit("STOP: " + message + " Nothing was changed.")


def number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0


def hook_groups(v):
    return isinstance(v, list) and all(
        isinstance(g, dict) and set(g) <= {"matcher", "hooks"}
        and isinstance(g.get("matcher", ""), str)
        and isinstance(g.get("hooks"), list) and len(g["hooks"]) > 0
        and all(isinstance(h, dict) and set(h) <= {"type", "command", "timeout"}
                and h.get("type") == "command"
                and isinstance(h.get("command"), str) and h["command"] != ""
                and ("timeout" not in h or number(h["timeout"]))
                for h in g["hooks"])
        for g in v)


# The only shapes a kit block may have. Checked before anything is merged,
# whether or not your settings already have the key.
SCHEMA = {
    "permissions": lambda v: isinstance(v, dict) and set(v) <= {"allow", "ask", "deny"}
    and all(isinstance(x, list) and all(isinstance(r, str) for r in x) for x in v.values()),
    "hooks": lambda v: isinstance(v, dict) and set(v) <= set(HOOK_EVENTS)
    and all(hook_groups(x) for x in v.values()),
    "env": lambda v: isinstance(v, dict) and all(isinstance(x, str) for x in v.values()),
    "statusLine": lambda v: isinstance(v, dict) and set(v) <= {"type", "command", "padding"}
    and v.get("type") == "command" and isinstance(v.get("command"), str) and v["command"] != ""
    and ("padding" not in v or (isinstance(v["padding"], int) and not isinstance(v["padding"], bool))),
}


def check_block(block):
    for key, val in block.items():
        name = key if re.match(r"^[A-Za-z][A-Za-z0-9_]{0,40}$", key) else "a key"
        if key not in SCHEMA:
            stop("the kit block has an entry the kit never uses (" + name + "); check it was copied whole.")
        if not SCHEMA[key](val):
            stop("the kit block's " + name + " entry has the wrong shape; check it was copied whole.")


def merge(dst, new, path, added, kept):
    for key, val in new.items():
        name = ".".join(path + [key])
        deep = isinstance(val, dict) and (path or key in DEEP)
        if key not in dst:
            dst[key] = val
            added.append(name)
        elif (isinstance(val, list) or deep) and type(dst[key]) is not type(val):
            stop(name + " in your settings is not a JSON " +
                 ("list" if isinstance(val, list) else "object") + ", so the kit entries can't be added.")
        elif isinstance(val, list):
            for item in val:
                if item not in dst[key]:
                    dst[key].append(item)
                    added.append(name + ": " + (item if isinstance(item, str) else "1 entry"))
        elif deep:
            merge(dst[key], val, path + [key], added, kept)
        elif dst[key] != val:
            kept.append(name)


def missing(dst, new, path, kept):
    gaps = []
    for key, val in new.items():
        name = ".".join(path + [key])
        if name in kept:
            continue
        if key not in dst:
            gaps.append(name)
        elif isinstance(val, list) and isinstance(dst[key], list):
            gaps += [name for item in val if item not in dst[key]]
        elif isinstance(val, dict) and isinstance(dst[key], dict) and (path or key in DEEP):
            gaps += missing(dst[key], val, path + [key], kept)
    return gaps


def replace(dst, new, dotted):
    keys = dotted.split(".")
    for key in keys[:-1]:
        new = new[key]
        if not isinstance(dst.get(key), dict):
            dst[key] = {}
        dst = dst[key]
    dst[keys[-1]] = new[keys[-1]]


def backup(real):
    """A private copy (0600) of the file's current bytes - the file a symlink
    points at, never the link - made once per run, before the change. An
    earlier backup is never overwritten: the copy goes to the first free name
    (settings.json.bak, then settings.json.bak.1, .bak.2, ...), printed below."""
    name, n = BACKUP, 0
    while os.path.lexists(name):
        n += 1
        name = BACKUP + "." + str(n)
    with open(real, "rb") as f:
        data = f.read()
    fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(data)
    return name


def main():
    args, to_replace = sys.argv[1:], []
    while len(args) >= 2 and args[0] == "--replace":
        to_replace.append(args[1])
        args = args[2:]
    try:
        if args and args[0] != "-":
            with open(args[0], encoding="utf-8") as f:
                block = json.load(f)
        else:
            block = json.load(sys.stdin)
    except (OSError, ValueError):
        stop("the kit block could not be read as JSON (check it was copied whole).")
    if not isinstance(block, dict):
        stop("the kit block is not a JSON object.")
    check_block(block)
    # Write through a symlinked settings.json to the file it points at.
    real = os.path.realpath(TARGET)
    current = {}
    if os.path.exists(real):
        try:
            with open(real, encoding="utf-8") as f:
                current = json.load(f)
        except ValueError:
            stop("~/.claude/settings.json is not valid JSON.")
        if not isinstance(current, dict):
            stop("~/.claude/settings.json is not a JSON object.")
    added, kept = [], []
    for dotted in to_replace:
        try:
            replace(current, block, dotted)
        except (KeyError, TypeError):
            stop(dotted + " is not in the kit block.")
        added.append(dotted + " (replaced, as you asked)")
    merge(current, block, [], added, kept)
    kept = [k for k in kept if not any(r.startswith(k + ".") for r in to_replace)]
    saved = None
    if added or not os.path.exists(real):
        os.makedirs(os.path.dirname(real), exist_ok=True)
        if os.path.exists(real):
            try:
                saved = backup(real)
            except OSError:
                stop("could not save a backup of ~/.claude/settings.json first.")
        tmp = real + ".aiac-tmp"
        if os.path.lexists(tmp):
            os.unlink(tmp)
        # Created private (0600) from the start, never briefly readable by others.
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(current, f, indent=2, ensure_ascii=False)
            f.write("\n")
        if os.path.exists(real):
            shutil.copymode(real, tmp)
        os.replace(tmp, real)
    if saved:
        print("backup of your previous settings (private): ~/.claude/" + os.path.basename(saved))
    for name in added:
        print("added: " + name)
    for name in kept:
        print("kept your existing value (not shown): " + name)
    with open(real, encoding="utf-8") as f:
        gaps = missing(json.load(f), block, [], kept)
    if gaps:
        sys.exit("STOP: still missing after the merge: " + ", ".join(gaps))
    print("Verified: settings.json parses and has every kit entry (%d added)." % len(added))


main()
```

> **Qué hace Claude Code sin preguntar, y qué cambian estas reglas.** Importan dos comportamientos por defecto ([permisos de Claude Code](https://code.claude.com/docs/en/permissions)): las herramientas de archivos de Claude (Read, Glob, Grep) trabajan sin pedir permiso dentro de la carpeta desde donde lo arrancaste — tu vault — y preguntan antes de leer en cualquier otro lugar; y un conjunto integrado de comandos de sólo lectura — entre ellos `ls`, `cat`, `head`, `tail`, `grep`, `find`, `wc`, `diff`, `stat` y los `git` de sólo lectura — se ejecuta **sin pedir permiso, en cualquier lugar de tu disco**. Ese conjunto no se puede apagar; la forma documentada de que uno de ellos pida permiso es una regla `ask` (o `deny`). Por eso:
>
> - **`allow` tiene sólo comandos de sólo lectura:** cinco comandos de git exactos (`git status`, `git status --short`, `git diff`, `git log --oneline`, `git remote -v`) más `ls` y `wc`. Nada de eso escribe, publica ni ejecuta un programa — ni siquiera `mkdir`: crear una carpeta tampoco está preaprobado.
> - **`ask` convierte en reglas las confirmaciones prometidas.** `cat`, `head`, `tail`, `grep`, `diff`, `sed`, `sort` y `git show` pueden imprimir el contenido de un archivo, así que preguntan cada vez (dentro del vault Claude lee con su herramienta Read, que ahí no pide permiso). `git add`, `git commit`, `git push` y `gh repo create` también preguntan cada vez, y lo mismo cualquier comando de git escrito como `git -C <carpeta> …` o `git -c <ajuste> …` — formas que de otro modo esquivarían la regla de `git push`. Una regla `ask` le gana a cualquier regla `allow` — incluida una guardada al responder «Yes, and don't ask again» — y sigue preguntando en auto mode. Estas catorce reglas son los **únicos** comandos que seguro preguntan cada vez.
> - **Fuera a propósito:**
>   - **Cualquier comodín de git en `allow`.** Opciones como `--output`, `--ext-diff` o `--template` pueden escribir archivos, ejecutar programas o plantar *hooks* de git, y un comodín las aprobaría en silencio.
>   - **Python, Node y otros intérpretes, y `pip install`.** Un script puede leer y escribir cualquier archivo como subproceso, y las reglas de permisos no ven eso. Sin una regla allow, Claude Code normalmente pregunta antes de correr uno — pero no siempre: una aprobación que guardaste antes («Yes, and don't ask again») o un modo de permisos que se salta las preguntas pueden dejar correr un script sin preguntar, porque los intérpretes no están en la lista `ask`. Apruébalo cada vez que te pregunte, nunca con «don't ask again».
>   - **Nombres de herramienta a secas — `Read`, `Write`, `Edit`, `Glob`, `Grep`.** Sin una ruta, un nombre de herramienta la preaprueba para **cualquier lugar de tu disco**. Glob y Grep ya buscan en el vault sin pedir permiso.
>
> **Qué te da esto y qué no:** tu vault es la carpeta de trabajo de Claude. Sus herramientas de archivos preguntan antes de leer o escribir fuera de ella, y las reglas `ask` cubren los comandos habituales que imprimen archivos o publican. No pueden cubrirlo todo: el conjunto integrado de sólo lectura es más largo que esta lista y no se puede apagar, así que algunos comandos de sólo lectura siguen corriendo sin preguntar en cualquier lugar de tu disco — `ls`, `find`, `stat` y `wc` listan nombres, tamaños y cantidades de líneas, y formas de `git` de sólo lectura como `git log -p` pueden imprimir el contenido de archivos. Un script que apruebes puede abrir cualquier archivo. Estas reglas comparan el comando tal como Claude lo escribe: son solicitudes de permiso, no un muro.

**Qué hace esto, en una línea cada cosa:**

- **Permisos:** preaprueba unos pocos comandos de sólo lectura para que Claude no pregunte cada vez, y hace que los comandos que imprimen archivos, hacen commit o publican pregunten cada vez. Todo lo demás sigue el comportamiento por defecto de Claude Code. Puedes agregar reglas después, una a la vez.
- **Sonido:** suena cuando Claude termina un turno. Es lo que te permite pararte de la silla y volver.

### El router global — `~/.claude/CLAUDE.md`

Ahora crea el **router global** en `~/.claude/CLAUDE.md`. Este es el archivo que hace que Claude Code cargue las reglas de mi vault al empezar CUALQUIER sesión, sin importar desde qué carpeta arranque. Dos partes importan: arriba va el **router** (carga el `CLAUDE.md` del vault), abajo va mi **perfil**. Si el archivo ya existía (ya lo respaldaste), pon el router arriba y conserva lo demás debajo.

Escribe el archivo con esta estructura exacta:

````markdown
# CLAUDE.md — Router global

## Espacio de trabajo por defecto

Toda sesión de Claude Code debe cargar y seguir las instrucciones de:

**`{{VAULT_PATH}}/CLAUDE.md`**

## Reglas

1. Al arrancar la sesión, lee el CLAUDE.md del vault de arriba y sigue su lógica.
2. La carpeta de trabajo por defecto es `{{VAULT_PATH}}/`, salvo que yo diga otra.
3. **Los repositorios de código viven en `~/dev/<nombre>` — nunca dentro del vault.**
   La prueba es mecánica: si tiene su propio `.git/`, va en `~/dev/`.
   Un repo git metido en el vault pelea con la sincronización de Obsidian.
{{#si os=windows}}
   En Windows, `~/dev` de Git Bash es la carpeta `C:/Users/<mi usuario>/dev` del Explorador de archivos.
{{/si}}
4. Los scripts que operan sobre el vault (hooks, ayudantes, skills) se quedan en el vault, bajo `05 AI/`. Son parte del vault, no un proyecto aparte — no tienen `.git` propio.
5. No crees archivos ni carpetas fuera del vault y de `~/dev/` sin que yo lo pida.
6. **Abrir un proyecto por nombre:** si te digo «trabajemos en mi proyecto X» (o algo parecido) desde cualquier carpeta, búscalo en `{{VAULT_PATH}}/01 PROJECTS/` por nombre aproximado, lee su brief y retoma desde su último «Continuation Prompt». No me pidas la ruta; pregunta sólo si hay dos candidatos igual de buenos.

---

## Quién soy

{{PERSON_CONTEXT}}

## Mis proyectos

- Proyecto: `{{VAULT_PATH}}/01 PROJECTS/{{PROJECT_NAME}}/{{PROJECT_NAME}}.md`
- Brief de mi programa: `{{VAULT_PATH}}/01 PROJECTS/AI Acceleration/{{NAME}}/{{PROGRAM_BRIEF_TITLE}}.md`

## Mis repos

- {{PROJECT_NAME}}: `~/dev/{{REPO_NAME}}`

## Por defecto

- Idioma: español de Venezuela, de **tú**. Nada de voseo. Inglés para nombres de variables y comentarios de código.
- Acceso a bases de datos: SÓLO LECTURA por defecto. Confirma antes de cualquier escritura.
- Nada de datos inventados. Si no tienes el dato real, dilo.
- Cada vez que yo te corrija, actualiza el CLAUDE.md que corresponda para no repetir el error.
- Compactación: nunca aceptes la opción por defecto **"Resume from summary"** — elige siempre **"Resume full session"**, o corre `/session-close` antes. El resumen automático pierde detalle en silencio.
````

**Importante:**

- Sustituye `{{VAULT_PATH}}` (todas las veces que aparece) por la ruta real del vault que salió en el paso 1{{#si os=windows}} con `pwd -W`{{/si}}.
- El bloque "Espacio de trabajo por defecto" tiene que ir **arriba**, encima del perfil. Claude usa la posición en el archivo y el router va primero.

Verifica antes de seguir:

```bash
head -25 ~/.claude/CLAUDE.md
{{#si os=windows}}
grep -c '\\' ~/.claude/CLAUDE.md
{{/si}}
```

Confirma{{#si os=windows}} tres{{/si}}{{#no os=windows}} dos{{/no}} cosas: (1) la primera sección es "Espacio de trabajo por defecto", no "Quién soy"; (2) no quedó ningún `{{VAULT_PATH}}` sin sustituir{{#si os=windows}}; y (3) el `grep` imprime `0` — cualquier otro número significa que se coló una ruta con `\`, que rompe el router en silencio{{/si}}.

Confirma. Pasa al paso 3.5.

---

<!-- sec:setup.paso3_5 -->
## PASO 3.5: MONITOREO DE CONTEXTO (BARRA DE ESTADO + PROTECCIONES DE AUTO-COMPACTACIÓN) <!-- parche:#11 --> <!-- parche:#12 -->

> **Por qué existe este paso.** Claude Code tiene una ventana de contexto limitada. Cuando se llena más allá de cierto umbral, **auto-compacta**: resume y bota detalle, y ahí es donde las sesiones pierden trabajo sin que te enteres. Este paso te da una **barra visible** con cuánto contexto llevas, un **aviso sonoro al 50%**, y un hook que **apaga la compactación automática** para que decidas tú cuándo compactar (con `/session-close`, que guarda planes y tareas a disco antes de `/clear`) en vez de que te agarre por sorpresa. Cuando el contexto llega al 75% la barra se pone roja y Claude Code se salta la compactación automática y sigue; si sigues trabajando pasada la barra roja, un pedido posterior puede fallar, y entonces corres `/compact` tú mismo.
>
> Son cuatro capas. Instala una a la vez y prueba cada una antes de seguir.

{{#si os=windows}}
Estoy en **Windows**; estos scripts corren en **Git Bash** (viene con Git for Windows).

{{/si}}
Primero confirma que `jq` está instalado (lo usan las capas 2 y 3):

```bash
jq --version
```

Si no responde, **PARA**: instálalo en otra ventana de terminal con {{#si os=windows}}`winget install --id jqlang.jq -e`{{/si}}{{#si os=mac}}`brew install jq`{{/si}}{{#si os=linux}}`sudo apt install jq`{{/si}}, cierra y vuelve a abrir la terminal, arranca `claude` en el vault y retoma desde el paso 3.5.

### Capa 1 — Subir el umbral de auto-compactación a 75%

Fusiónalo en `~/.claude/settings.json` con el script del paso 3 (la misma regla: nunca abras el archivo):

```bash
{{#si os=windows}}py{{/si}}{{#no os=windows}}python3{{/no}} ~/.claude/aiac-merge-settings.py - <<'JSON'
{ "env": { "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": "75" } }
JSON
```

Valida: la última línea del script empieza con `Verified:`. Si reporta `env.CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` en una línea `kept your existing value`, yo ya tenía otro valor: dímelo, y sólo si yo te lo pido, córrelo otra vez con `--replace env.CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` antes del `-`. Esta capa es la más importante de las cuatro.

### Capa 2 — Barra visible con aviso al 50%

La barra de estado es el ÚNICO lugar que puede ver el % de contexto. Fusiónala con el script del paso 3:

```bash
{{#si os=windows}}py{{/si}}{{#no os=windows}}python3{{/no}} ~/.claude/aiac-merge-settings.py - <<'JSON'
{ "statusLine": { "type": "command", "command": "~/.claude/statusline.sh", "padding": 2 } }
JSON
```

Si reporta `statusLine` en una línea `kept your existing value`, ya tengo una barra de estado: dímelo y déjame decidir — reemplazarla (`--replace statusLine` antes del `-`) o quedarme con la mía y saltar el resto de esta capa.

Escribe `~/.claude/statusline.sh` con EXACTAMENTE este contenido:

```bash
#!/bin/bash
input=$(cat)

MODEL=$(echo "$input" | jq -r '.model.display_name // "Claude"')
PCT=$(echo "$input" | jq -r '.context_window.used_percentage // 0' | cut -d. -f1)
SID=$(echo "$input" | jq -r '.session_id // "default"')
STATE_FILE="/tmp/claude-ctx-warn-${SID}"

FILLED=$((PCT / 10))
BAR=""
for ((i = 1; i <= 10; i++)); do
  if [ "$i" -le "$FILLED" ]; then BAR="${BAR}▓"; else BAR="${BAR}░"; fi
done

RESET=$'\033[0m'
if [ "$PCT" -ge 75 ]; then
  COLOR=$'\033[1;31m'
  ICON="🚨 "
elif [ "$PCT" -ge 50 ]; then
  COLOR=$'\033[1;33m'
  ICON="⚠ "
  if [ ! -f "$STATE_FILE" ]; then
{{#si os=windows}}
    powershell.exe -c "[console]::beep(1000,400)" >/dev/null 2>&1 &
{{/si}}
{{#si os=mac}}
    afplay /System/Library/Sounds/Sosumi.aiff >/dev/null 2>&1 &
{{/si}}
{{#si os=linux}}
    paplay /usr/share/sounds/freedesktop/stereo/bell.oga >/dev/null 2>&1 &
{{/si}}
    touch "$STATE_FILE"
  fi
else
  COLOR=""
  ICON=""
  [ -f "$STATE_FILE" ] && rm -f "$STATE_FILE"
fi

BRANCH=""
if git rev-parse --git-dir > /dev/null 2>&1; then
  BRANCH=" | $(git branch --show-current 2>/dev/null)"
fi

echo "[$MODEL]$BRANCH | $BAR ${COLOR}${ICON}${PCT}%${RESET}"
```

Después: `chmod +x ~/.claude/statusline.sh`.

> La línea del sonido ya viene puesta para tu sistema. Si no quieres sonido, borra esa línea y quédate con la barra: el color y el ícono son la señal de verdad, el sonido es opcional.

{{#si os=windows}}
> ⚠️ **Windows — lee esto antes de invertir tiempo en la barra.** `statusline.sh` corre bien bajo Git Bash, pero hay un **bug conocido de Claude Code en Windows + Git Bash en el que la barra personalizada nunca se dibuja** ([claude-code#66455](https://github.com/anthropics/claude-code/issues/66455)). Si en tu próxima sesión la barra no aparece, no es que tu configuración esté mal: pasa el JSON de prueba de abajo por el script; si imprime una barra, el script está bien. **Y sigue adelante de todas formas:** la protección de verdad es el umbral al 75% más los dos hooks, y ninguno depende de que la barra se dibuje. Siempre puedes escribir `/context` para ver el mismo número.

{{/si}}
**Prueba de tubería** (debe imprimir un ⚠ amarillo al 55%):

```bash
echo '{"model":{"display_name":"Opus"},"context_window":{"used_percentage":55},"session_id":"test"}' | bash ~/.claude/statusline.sh
rm -f /tmp/claude-ctx-warn-test
```

### Capa 3 — Recordatorio al modelo desde el 50% (hook UserPromptSubmit)

El hook no puede ver el % de contexto, así que lee el archivo de estado que escribe la barra. Crea `~/.claude/hooks/` si hace falta y escribe `~/.claude/hooks/context-warn-prompt.sh`:

```bash
#!/bin/bash
input=$(cat)
SID=$(echo "$input" | jq -r '.session_id // "default"')
STATE_FILE="/tmp/claude-ctx-warn-${SID}"

if [ -f "$STATE_FILE" ]; then
  cat <<'EOF'
{"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "⚠ CONTEXTO ≥50%. La compactación automática está apagada: nada se compacta por ti. Considera correr /session-close y después /clear para guardar planes y tareas antes de que se acabe el contexto."}}
EOF
fi
```

Después: `chmod +x ~/.claude/hooks/context-warn-prompt.sh`. **Prueba:**

```bash
touch /tmp/claude-ctx-warn-test
echo '{"session_id":"test"}' | bash ~/.claude/hooks/context-warn-prompt.sh | jq -e .
rm -f /tmp/claude-ctx-warn-test
```

### Capa 4 — Apagar la compactación automática (hook PreCompact)

Escribe `~/.claude/hooks/context-warn-precompact.sh`:

```bash
#!/bin/bash
cat <<'EOF'
{"decision": "block", "reason": "La compactación automática está apagada (la bloquea tu monitor de contexto). Corre /session-close para guardar planes y tareas en disco (luego /clear), o corre /compact tú mismo."}
EOF
```

Después: `chmod +x ~/.claude/hooks/context-warn-precompact.sh`. **Prueba:** `echo '{}' | bash ~/.claude/hooks/context-warn-precompact.sh | jq -e '.decision == "block"'`

> **Qué hace el hook** ([referencia de hooks, PreCompact](https://code.claude.com/docs/en/hooks#precompact)): un hook PreCompact bloquea la compactación imprimiendo `"decision": "block"` (o saliendo con código 2); el campo `continue` se ignora en este evento. El hook está conectado sólo al disparador `auto`, así que en la práctica **apaga la compactación automática**: cuando Claude Code intenta compactar por su cuenta (al 75%, por la capa 1), el intento se salta y la conversación sigue. Un `/compact` que escribas tú sigue funcionando. La barra roja es tu señal: si la ignoras y sigues hasta llenar el contexto por completo, un pedido puede fallar — en ese punto corre `/session-close` o `/compact` tú mismo.

### Conectar los dos hooks y verificar

**Fusiónalos** con el script del paso 3 — agrega las dos entradas junto a los hooks que yo ya tenga:

```bash
{{#si os=windows}}py{{/si}}{{#no os=windows}}python3{{/no}} ~/.claude/aiac-merge-settings.py - <<'JSON'
{
  "hooks": {
    "UserPromptSubmit": [
      { "hooks": [ { "type": "command", "command": "bash ~/.claude/hooks/context-warn-prompt.sh", "timeout": 3 } ] }
    ],
    "PreCompact": [
      { "matcher": "auto", "hooks": [ { "type": "command", "command": "bash ~/.claude/hooks/context-warn-precompact.sh", "timeout": 3 } ] }
    ]
  }
}
JSON
```

Valida: la última línea del script empieza con `Verified:` — el script vuelve a leer el archivo, confirma que parsea y que están todas las entradas de este bloque, sin imprimir nada más del archivo. **No uses `jq` sobre `~/.claude/settings.json`**: imprimiría valores que pueden ser llaves.

Dime qué archivos se crearon o modificaron y si hubo que fusionar hooks o `env` que ya existían. Después dime, tal cual: **«NO reinicies ahora: la próxima sesión nueva ya carga los hooks y la barra.»**

Cierra con: *"El monitoreo de contexto está activo. En la próxima sesión, cuando el contexto pase de 50% vas a ver un ⚠ amarillo en la barra, escuchar un aviso, y recibir un recordatorio en cada turno hasta que compactes. La compactación automática queda apagada: compactas tú."*

> ⚠️ **PARA — aquí termina la Fase B (pasos 1 a 3.5).** Claude: muéstrame la lista de la raíz del vault (`ls -1`), con las carpetas y el `CLAUDE.md`, para que yo la pegue {{#si formato=grupo}}en el chat de la reunión{{/si}}{{#si formato=solo}}y se la muestre al facilitador{{/si}}, y espera. Yo escribo «listo Fase B» y no te digo «sigue» hasta que el facilitador lo indique.

Cuando te diga «sigue», pasa al paso 4.

---

<!-- sec:setup.paso4 -->
## PASO 4: VERIFICAR GIT Y PYTHON <!-- parche:D8 -->

Git y Python los instalé en los prerrequisitos y el pre-vuelo los comprobó. Aquí sólo confirmamos y configuramos mi identidad.

```bash
git --version
```

Si responde con una versión, dime cuál y seguimos. Si no responde, **PARA**: instálalo en otra ventana de terminal con {{#si os=windows}}`winget install --id Git.Git -e` (acepta las opciones por defecto; trae Git Bash){{/si}}{{#si os=mac}}`xcode-select --install`{{/si}}{{#si os=linux}}`sudo apt install git`{{/si}}, cierra y vuelve a abrir la terminal, y retoma desde el paso 4.

Mira si ya hay una identidad de Git configurada:

```bash
git config --global user.name
git config --global user.email
```

Si ya hay otra, pregúntame cuál dejo. Si no hay, o te digo que la cambies, configura la mía:

```bash
git config --global user.name "{{NAME_FULL}}"
git config --global user.email "{{EMAIL}}"
```

Ahora Python:

{{#si os=windows}}
```bash
py --version
```

En Windows se usa `py`. Si pruebas `python3` y se abre la Microsoft Store, ignóralo: ese es un atajo de Windows, no Python.
{{/si}}
{{#no os=windows}}
```bash
python3 --version
```
{{/no}}

Si responde con una versión `3.x`, anótala y sigue. Si no responde, **no pares el setup**: anótalo y recuérdamelo en el resumen del paso 13 para instalarlo después ({{#si os=windows}}`winget install --id Python.Python.3.12 -e`{{/si}}{{#si os=mac}}`brew install python`{{/si}}{{#si os=linux}}`sudo apt install python3`{{/si}}) — algunas skills lo usan.

Confirma. Pasa al paso 5.

---

<!-- sec:setup.paso5 -->
## PASO 5: CUENTA DE GITHUB Y `gh`

`gh` es el programa de GitHub para la terminal. **Es obligatorio:** con él creamos mi repo en GitHub en el paso 6. Lo instalé y lo autentiqué en los prerrequisitos; aquí sólo lo comprobamos.

```bash
gh --version
gh auth status
```

- Si `gh` no existe: **PARA** — instálalo en otra ventana de terminal con {{#si os=windows}}`winget install --id GitHub.cli -e`{{/si}}{{#si os=mac}}`brew install gh`{{/si}}{{#si os=linux}}`sudo apt install gh`{{/si}}, cierra y vuelve a abrir la terminal, y retoma desde el paso 5.
- Si dice que no he iniciado sesión: **no lo corras tú**: ese comando hace preguntas en pantalla que desde aquí no puedes contestar. Dime que en OTRA ventana de terminal corra `gh auth login --hostname github.com --git-protocol https --web`, que siga lo que le pide el navegador y que te avise. Después vuelve a correr `gh auth status`.

Cuando `gh auth status` diga que hay sesión iniciada, conecta Git con esa sesión para que el `push` no pida contraseña:

```bash
gh auth setup-git
```

Mi repo va en mi propia cuenta: `{{GITHUB_OWNER}}`. Comprueba que es la cuenta con la sesión iniciada:

```bash
gh api user --jq .login
```

Si imprime otra cuenta, dímelo y decide conmigo: o cambio de sesión (`gh auth switch`) o usamos esa cuenta en los pasos 6 y 12. No lo decidas tú solo.

Confirma. Pasa al paso 6.

---

<!-- sec:setup.paso6 -->
## PASO 6: CREAR EL REPO — EN `~/dev` Y EN GITHUB <!-- parche:#1 --> <!-- parche:#2 -->

**Crítico:** el repo vive en `~/dev/{{REPO_NAME}}`, NO dentro del vault de Obsidian.

Dos espacios, una regla para distinguirlos: **si tiene su propio `.git/`, va en `~/dev/`.** El conocimiento (notas, briefs, gestión de proyectos) vive en el vault. Los repositorios de código viven en `~/dev/`. Un repo git metido dentro del vault pelea con Obsidian: Obsidian reescribe archivos con sólo mostrarlos, las tripas de `.git` se mueven en cada sincronización, y las carpetas de datos inflan el vault.

Esto **no** quiere decir que el código no pueda vivir en el vault. Los scripts chiquitos que operan sobre el vault mismo — hooks, ayudantes, análisis de una vez — se quedan en el vault bajo `05 AI/`. No tienen `.git` propio. La regla es sobre *repositorios*, no sobre *código*.

{{#si os=windows}}
> **Windows:** `~/dev` en Git Bash es la misma carpeta que `C:\Users\<tu usuario>\dev` en el Explorador de archivos: ahí la buscas después.

{{/si}}
Si ya existe una carpeta `~/dev/{{REPO_NAME}}` de un intento anterior, el bloque de abajo no la toca y se detiene.

**1. Crea el repo local — en una carpeta que todavía no puede existir:**

```bash
mkdir -p ~/dev
if [ -e ~/dev/{{REPO_NAME}} ]; then
  echo "PARA: ~/dev/{{REPO_NAME}} ya existe - no la toqué"
else
  mkdir ~/dev/{{REPO_NAME}} && cd ~/dev/{{REPO_NAME}} && git init -b main
fi
```

**Si imprime `PARA`, para.** Una carpeta que ya existe puede tener su propio historial o un `origin` que apunta a otro lado, y el paso 12 haría push desde ahí. No la reutilices por tu cuenta: muéstrame qué hay y déjame decidir con el facilitador:

```
cd ~/dev/{{REPO_NAME}} && ls -la
cd ~/dev/{{REPO_NAME}} && git remote -v && git log --oneline -5
```

Sólo si yo digo explícitamente que esa carpeta es mía, de un intento anterior, la tratamos como una recuperación: revisamos juntos sus remotos y su historial, y yo decido sobre cada uno antes de seguir.

**2. Verifica que el repo quedó en `~/dev` — NO TE SALTES ESTO:**

{{#si os=windows}}
```bash
cd ~/dev/{{REPO_NAME}} && test "$(cd "$(git rev-parse --show-toplevel)" && pwd -P)" = "$(cd ~/dev/{{REPO_NAME}} && pwd -P)" \
  && echo "OK — el repo está en ~/dev/{{REPO_NAME}}" \
  || echo "UBICACIÓN INCORRECTA: $(git rev-parse --show-toplevel)"
```

En Windows, Git escribe la ruta como `C:/Users/…` y Git Bash como `/c/Users/…`: por eso el chequeo pasa los dos lados por `cd … && pwd -P` antes de compararlos. Sin eso, un repo bien ubicado da un falso `UBICACIÓN INCORRECTA`.
{{/si}}
{{#no os=windows}}
```bash
cd ~/dev/{{REPO_NAME}} && test "$(git rev-parse --show-toplevel)" = "$HOME/dev/{{REPO_NAME}}" \
  && echo "OK — el repo está en $HOME/dev/{{REPO_NAME}}" \
  || echo "UBICACIÓN INCORRECTA: $(git rev-parse --show-toplevel)"
```
{{/no}}

Ese chequeo confirma dos cosas a la vez: que el repo ESTÁ en `~/dev/{{REPO_NAME}}` y que NO está dentro del vault. Si imprime `UBICACIÓN INCORRECTA`, **PARA** — no sigas con el repo en el lugar equivocado. Pégame la ruta que imprimió y lo arreglamos antes de seguir.

**3. Crea el repo en GitHub — Private, bajo la cuenta correcta, sin subir nada todavía.** Antes de crear nada, confirma conmigo tres cosas y espera mi «sí»:

1. **Dueño:** mi cuenta de GitHub, `{{GITHUB_OWNER}}` (la del paso 5).
2. **Visibilidad: Private.**
3. **Nombre:** `{{REPO_NAME}}`.

```bash
cd ~/dev/{{REPO_NAME}} && gh repo create {{GITHUB_OWNER}}/{{REPO_NAME}} --private --source . --remote origin
```

**Si imprime cualquier error, PARA.** Puede que el nombre ya esté tomado, que ya exista un `origin` o que haya fallado el inicio de sesión. En todos los casos: no hagas push, no reintentes con otras opciones y no corras `git remote add` ni `git remote set-url` por tu cuenta. Muéstrame el error y déjame decidir con el facilitador.

**4. Verifica que el repo existe en GitHub y que es privado — un repo sólo local NO vale:**

```bash
cd ~/dev/{{REPO_NAME}} && gh repo view github.com/{{GITHUB_OWNER}}/{{REPO_NAME}} --json nameWithOwner,visibility
```

Tiene que imprimir `"nameWithOwner": "{{GITHUB_OWNER}}/{{REPO_NAME}}"` **y `"visibility": "PRIVATE"`**. **Sin `nameWithOwner`, PARA**: el repo no existe en GitHub. Pégame el error y lo resolvemos antes del paso 7. Si no dice `PRIVATE`, **PARA** y ayúdame primero a arreglarlo (en el repo: **Settings → General → Danger Zone → Change visibility**).

Pégame la salida.

{{#si formato=grupo}}
> ⚠️ **PARA — muéstrale el repo al facilitador.** Pega en el chat de la reunión la salida de `gh repo view`. No sigas al paso 7 hasta que el facilitador lo confirme.

{{/si}}
Pasa al paso 7.

---

<!-- sec:setup.paso7 -->
## PASO 7: ESTRUCTURA DEL REPO

Dentro de `~/dev/{{REPO_NAME}}`, crea estas subcarpetas:

```
{{REPO_SUBFOLDERS}}
```

Las tres carpetas de `data/` tienen que existir sí o sí — `data/raw/` (datos originales, no se suben), `data/working/` (intermedios, no se suben) y `data/processed/` (limpios y finales, sí se suben): la tarea de la semana 1 deja un archivo real en `data/raw/`.

**`.gitignore`:**

```
.env
*.pyc
__pycache__/
.DS_Store
Thumbs.db
desktop.ini
*.xlsx.bak
.claude/
node_modules/
data/raw/
data/working/
```

**`README.md`** — escríbelo con este contenido:

````markdown
{{README_CONTENT}}
````

Confirma. Pasa al paso 8.

---

<!-- sec:setup.paso8 -->
## PASO 8: EL `CLAUDE.md` DEL REPO

Crea un `CLAUDE.md` en la raíz del repo (`~/dev/{{REPO_NAME}}/CLAUDE.md`). Esto le da a Claude Code el contexto completo del proyecto cada vez que abra una sesión en esta carpeta.

Contenido:

````markdown
{{PROJECT_CLAUDE_MD}}
````

Agrégale al final estas reglas fijas:

```markdown
## Reglas fijas

- Háblame en español de Venezuela, de **tú**. Nada de voseo. Inglés para nombres de variables y comentarios de código.
- Los datos crudos (`data/raw/`) no se modifican nunca: se trabaja sobre copias.
- Explícame qué vas a hacer y por qué antes de escribir código. Pregunta antes de las tareas complejas.
```

**Y después agrega este puente, también al final.** El repo (`~/dev/`) y mis briefs (el vault) viven en árboles distintos, así que el puente entre los dos hay que escribirlo. Sin esto, una sesión abierta en el repo no tiene cómo encontrar el brief. (El brief del proyecto se crea en la Fase D con ese nombre y en esa carpeta; la ruta ya queda escrita desde ahora.)

```markdown
## Dónde viven mis notas

- **Vault:** `{{VAULT_PATH}}/`
- **Vault Project Brief:** `{{VAULT_PATH}}/01 PROJECTS/{{PROJECT_NAME}}/{{PROJECT_NAME}}.md`
- **Brief de mi programa:** `{{VAULT_PATH}}/01 PROJECTS/AI Acceleration/{{NAME}}/{{PROGRAM_BRIEF_TITLE}}.md`

Lee el brief del proyecto antes de cualquier trabajo que no sea trivial en este repo. Al terminar la sesión, registra lo que se logró en la tabla de Log del brief.
```

Confirma. Pasa al paso 9.

---

<!-- sec:setup.paso9 -->
## PASO 9: PLANTILLA DE BRIEF DE PROYECTO <!-- parche:#16 -->

Vuelve al vault. Crea el archivo `Templates/Project Brief Template.md` con **exactamente** este contenido — no lo resumas ni lo reconstruyas:

````markdown
---
category: project
status: active
priority: standard
AREA: ""
owner: "{{NAME_FULL}}"
---

# {{title}}

## Outcome

> ¿Cómo se ve «terminado»? Un párrafo claro.

## Why This Matters

- **Si sale bien:** ...
- **Si falla o se estanca:** ...

---

## Next Actions

- [ ] Primer paso concreto
- [ ] Segundo paso

## Waiting For

| Who | What | Since |
|-----|------|-------|
| | | |

## Dependencies

- Dependencia 1
- Dependencia 2

---

## Key Resources

- [Nombre del recurso](URL)

## People

- **Nombre** — Rol

---

## Plan (Milestones)

| # | Milestone | Target | Status |
|---|-----------|--------|--------|
| 1 | | | Pendiente |

---

## Working Notes

(espacio libre para ideas, análisis y notas de reuniones)

---

## Log

| Date | Type | Update |
|------|------|--------|
| {{date}} | Milestone | Proyecto creado |
````

- `{{title}}` y `{{date}}` se quedan **tal cual** en la plantilla: los llena Obsidian cuando la uses.
- Los títulos (`## Outcome`, `## Next Actions`, `## Waiting For`, `## Log`…), los encabezados de las tablas y los tipos del Log (`Milestone`, `Task`…) van **en inglés a propósito**: las skills los buscan por ese nombre. No los traduzcas. El texto de guía debajo de cada título sí va en español.

Esta es la plantilla para todo proyecto nuevo.

Confirma. Pasa al paso 10.

---

<!-- sec:setup.paso10 -->
## PASO 10: EL MATERIAL DE MI PROYECTO

El brief de mi proyecto **no lo creas tú**: lo creo yo en la Fase D con `/project-create`, en una sesión nueva. Es el ejercicio práctico: el recorrido que voy a repetir cada vez que arranque algo nuevo. Aquí sólo dejas el material a mano para ese momento.

Crea `00 HUB/00 INBOX/Material del proyecto — {{PROJECT_NAME}}.md` con:

- el título `# Material del proyecto — {{PROJECT_NAME}}`;
- una línea: «Para contestarle a `/project-create` en la Fase D. Nombre del proyecto: {{PROJECT_NAME}}. Área: {{AREA_NAME}}. Repo: `~/dev/{{REPO_NAME}}`.»;
- y debajo, este material tal cual:

````markdown
{{PROJECT_BRIEF}}
````

No crees `01 PROJECTS/{{PROJECT_NAME}}/` todavía: esa carpeta la crea el paso 6 de la Fase D, cuando el brief sale del INBOX.

Confirma. Pasa al paso 11.

---

<!-- sec:setup.paso11 -->
## PASO 11: EL MAPA DE MI ÁREA (MOC)

Crea `02 AREAS/{{AREA_NAME}}/{{AREA_NAME}}.md`. Si ya existe, dímelo y agregamos sólo lo que falte — no lo sobrescribas.

Usa esta forma y llénala con el material de abajo: la descripción del área sale de `### Área`, y cada otro `### Título` del material va en la sección `## ` del mismo nombre. Una sección sin material se queda con una línea `- TBD`. No inventes nada.

````markdown
# {{AREA_NAME}}

<la descripción del área, en una línea>

## Active Projects

- [[{{PROJECT_NAME}}]] — <una línea sobre el proyecto>

## Key Systems

| System | Function |
|--------|----------|

## Key People

- <Nombre> — <rol>
````

**Material del área:**

````markdown
{{AREA_MOC}}
````

Crea también el mapa del área de aprendizaje, `02 AREAS/Aprendizaje/Aprendizaje.md` (si ya existe, no lo toques). A él apunta el brief de mi programa del paso 11.5:

```markdown
# Aprendizaje

Mi aprendizaje con Claude Code: el programa, las lecciones y lo que voy dominando.

## Active Projects

- [[{{PROGRAM_BRIEF_TITLE}}]] — mi avance en el programa
```

Confirma. Pasa al paso 11.5.

---

<!-- sec:setup.paso11_5 -->
## PASO 11.5: EL BRIEF DE MI PROGRAMA <!-- parche:#3 -->

Soy miembro del AI Acceleration Club, el programa con el que estoy armando todo esto. Crea el brief de mi recorrido, para seguir mi propio avance en el programa (Fase 0 → sprint de la Semana 1 → Fase 2 → uso diario). Es el único brief que creas tú en este setup: el de mi proyecto del caso lo creo yo en la Fase D, con la skill, y vive en su propia carpeta.

Créalo en: `01 PROJECTS/AI Acceleration/{{NAME}}/{{PROGRAM_BRIEF_TITLE}}.md`

````markdown
---
tags:
  - project
  - ai-acceleration-club
  - journey
status: active
priority: standard
category: project
description: "Mi recorrido por el AI Acceleration Club, de la Fase 0 al uso diario de Claude Code. Aparte del proyecto del caso: aquí sigo lo que aprendo y cómo avanzo en el programa."
AREA:
  - "[[Aprendizaje]]"
owner: "{{NAME_FULL}}"
created: {{TODAY_DATE}}
---

# {{PROGRAM_BRIEF_TITLE}}

## Outcome

Usar Claude Code con fluidez en trabajo real, pasando por la Fase 0 → Fase 2 → Fase 3 con proyectos propios. Éxito = usar Claude Code en trabajo real al menos 3 veces por semana, con ahorro de tiempo medible en mis tareas más repetitivas.

## Why This Matters

- **Si sale bien:** dejo de hacer a mano lo que Claude puede automatizar; mis horas pasan del trabajo repetitivo al que sí necesita pensar; puedo enseñarle al próximo miembro.
- **Si se estanca:** el setup se queda sin uso, Claude Code se siente como una tarea más y vuelvo a lo manual.

## Next Actions

- [ ] Abrir Claude Code al menos 10 minutos al día (el hábito es lo más importante de la Semana 1)
- [ ] Crear el brief de mi proyecto ({{PROJECT_NAME}}) con `/project-create` (Fase D)
- [ ] Hacer la tarea de la Semana 1 de [[Next Steps Brief — {{NAME}}]]
- [ ] Cerrar cada sesión con `/session-close` — sin excepciones
- [ ] Anotar al menos 3 lecciones esta semana en `05 AI/CLAUDE CODE/resources/lessons.md`
- [ ] Hacer la primera revisión real de los datos de mi caso ([[{{PROJECT_NAME}}]])
- [ ] Agendar con el facilitador la sesión de Fase 2 cuando termine la Semana 1

## Waiting For

| Who | What | Since |
|-----|------|-------|
| Facilitador | Agendar la Fase 2 (cuando termine la Semana 1) | {{TODAY_DATE}} |

## Plan

### Milestones

- [x] **M0: Fase 0 completa** — vault + repo + cadena de CLAUDE.md + primera sesión de Claude Code. *(Completado {{TODAY_DATE}})*
- [ ] **M1: Semana 1 completa** — revisar los datos del caso, sacar el primer entregable, anotar 3+ lecciones.
- [ ] **M2: Sesión de Fase 2** — sesión práctica con el facilitador y otros miembros.
- [ ] **M3: Primera automatización real** — al menos un flujo corriendo de punta a punta que me ahorre tiempo cada semana.
- [ ] **M4: Fase 3** — equipos de agentes, skills, MCP. Construir mis propias herramientas.

### Sessions Log

| Date | Phase | Session | Notes |
|------|-------|---------|-------|
| {{TODAY_DATE}} | Fase 0 | {{#si formato=grupo}}Sesión grupal{{/si}}{{#si formato=solo}}Sesión 1:1{{/si}} con el facilitador | Setup completo. El brief del proyecto del caso se crea en la Fase D con `/project-create`. |

## Reference

- [[Next Steps Brief — {{NAME}}]] — la tarea semana a semana
- [[{{PROJECT_NAME}}]] — mi proyecto del caso

## Log

| Date | Type | Entry |
|------|------|-------|
| {{TODAY_DATE}} | Milestone | Fase 0 completada con el facilitador. Vault, Claude Code y repo funcionando. |
````

Confirma. Pasa al paso 12.

---

<!-- sec:setup.paso12 -->
## PASO 12: PRIMER COMMIT Y PUSH A GITHUB <!-- parche:#1 --> <!-- parche:#12 -->

Trabaja en el repo de `~/dev/{{REPO_NAME}}` (paso 6). **Empieza cada comando de este paso con `cd ~/dev/{{REPO_NAME}} &&`, tal como está escrito abajo.** Claude Code devuelve su terminal al vault después de cualquier comando que termine fuera de él, así que un `git commit` o un `git push` en su propia línea correría en la carpeta equivocada. Tampoco los reescribas como `git -C <ruta> …`. (Un `cd` seguido de `git` pide aprobación cada vez, así que espera una pregunta por bloque: léela y apruébala con el «Yes» simple.)

**1. Prepara todo para el commit:**

```bash
cd ~/dev/{{REPO_NAME}} && git add -A && git status --short
```

**Muéstrame la lista de archivos preparados y espera mi OK.** Señala todo lo que parezca que no debería ir a GitHub — un archivo `.env`, contraseñas o llaves, datos reales de clientes o del negocio, exportaciones grandes. Si tengo dudas sobre un archivo, sácalo del commit y agrégalo al `.gitignore`. Antes del primer commit todavía no existe `HEAD`, así que `git restore --staged` no funciona aquí — usa esto (sólo lo saca del área de preparación; el archivo se queda en el disco) y muéstrame la lista revisada:

```
cd ~/dev/{{REPO_NAME}} && git rm --cached -- <archivo> && git status --short
```

**2. Sólo después de que yo confirme la lista, haz el commit:**

```bash
cd ~/dev/{{REPO_NAME}} && git commit -m "Setup inicial del proyecto: CLAUDE.md, estructura de carpetas, README, .gitignore"
```

**3. Antes del push, revisa adónde iría de verdad — NO TE SALTES ESTO:**

```bash
cd ~/dev/{{REPO_NAME}} && git remote get-url --push --all origin && git log --oneline
```

1. **Destino.** El primer comando imprime la dirección a la que git va a hacer push de verdad, después de cualquier regla de reescritura de mi configuración de git. Tiene que imprimir **exactamente una línea**, y esa línea tiene que ser `https://github.com/{{GITHUB_OWNER}}/{{REPO_NAME}}.git` (o, si uso SSH, esa misma dirección en su forma SSH: usuario `git`, servidor `github.com`, ruta `{{GITHUB_OWNER}}/{{REPO_NAME}}.git`). Otro dueño, otro nombre, otro servidor o más de una línea significa **PARA** — no hagas push.
2. **Visibilidad.** Pregúntale al propio GitHub:

   ```bash
   cd ~/dev/{{REPO_NAME}} && gh repo view github.com/{{GITHUB_OWNER}}/{{REPO_NAME}} --json nameWithOwner,visibility
   ```

   Tiene que imprimir `"nameWithOwner": "{{GITHUB_OWNER}}/{{REPO_NAME}}"` **y `"visibility": "PRIVATE"`**. Si no es privado, **PARA** y ayúdame primero a arreglarlo.
3. **Qué se va a enviar.** El primer push envía **todo el historial**, no sólo los archivos de hoy. `git log --oneline` lista cada commit que va a subir, y tiene que mostrar sólo el commit que hicimos hoy. Cualquier cosa que yo no reconozca significa **PARA**.

Muéstrame los tres resultados y espera mi «sí».

**4. Sólo entonces, el push.** Me pide aprobación: la regla `ask` del paso 3 reconoce `git push` escrito exactamente así, otra razón para no reescribir el comando:

```bash
cd ~/dev/{{REPO_NAME}} && git push -u origin main
```

**Si el push pide usuario y contraseña, o falla la autenticación:** conecta git con la sesión de `gh` y vuelve a correr exactamente el mismo bloque de push (mismo comando, misma aprobación):

```bash
cd ~/dev/{{REPO_NAME}} && gh auth setup-git --hostname github.com
```

{{#si os=windows}}Si se abre el navegador con el **Git Credential Manager**, entra y autoriza ahí. {{/si}}**Nunca crees un *personal access token* clásico** para esto. Si sigue fallando, **PARA** y pégame el error para que se lo pase al facilitador.

**5. VERIFICA que el push llegó — pregúntale a GitHub, no lo des por hecho.** Pregunta a la dirección exacta que confirmamos en el punto 1 de la revisión previa al push, arriba (si fue la forma SSH, pon esa línea en lugar de la `https`), no a `origin`:

```bash
cd ~/dev/{{REPO_NAME}} && git rev-parse HEAD && git ls-remote https://github.com/{{GITHUB_OWNER}}/{{REPO_NAME}}.git refs/heads/main
```

Los dos tienen que mostrar el mismo identificador de commit: el segundo viene del propio GitHub. Confirma otra vez que el repo sigue siendo privado:

```bash
cd ~/dev/{{REPO_NAME}} && gh repo view github.com/{{GITHUB_OWNER}}/{{REPO_NAME}} --json nameWithOwner,visibility
```

Si los identificadores no coinciden o algo da error, el push no ocurrió: arréglalo antes de seguir. **Un repo sólo local no vale** — este paso no está terminado hasta que el commit está en GitHub.

> ⚠️ **PARA — aquí termina la Fase C (pasos 4 a 12).** Claude: muéstrame, para que yo lo pegue {{#si formato=grupo}}en el chat de la reunión{{/si}}{{#si formato=solo}}y se lo muestre al facilitador{{/si}}, la salida de `gh repo view` y de `git rev-parse HEAD`. Después espera. Yo escribo «listo Fase C» y no te digo «sigue» hasta que el facilitador lo indique.

Cuando te diga «sigue», pasa al paso 12.5.

---

<!-- sec:setup.paso12_5 -->
## PASO 12.5: LA CHULETA — EN UN SITIO QUE NO SE ME OLVIDE <!-- parche:#7 -->

Crea un archivo de referencia rápida en una ruta fija. **Exacta, no la cambies:**

```
00 HUB/00 INBOX/Chuleta — Cheat Sheet.md
```

Va en el INBOX del vault, el del paso 1. No lo mandes a `05 AI/` ni a ninguna otra carpeta: ahí no lo voy a encontrar. Sustituye `{{VAULT_PATH}}` por la ruta real.

Contenido:

`````markdown
# Chuleta — referencia rápida

> **Dónde vive:** `00 HUB/00 INBOX/Chuleta — Cheat Sheet.md`. Fija este archivo en Obsidian.

## Arrancar una sesión

{{#si os=windows}}
Sesión de vault (notas, proyectos, pensar):

```
cd "{{VAULT_PATH}}"
claude
```

Sesión de repo (datos, código):

```
cd ~/dev/{{REPO_NAME}}
claude
```

(Escríbelas en Git Bash, una línea a la vez.)
{{/si}}
{{#no os=windows}}
```bash
cd "{{VAULT_PATH}}" && claude     # sesión de vault: notas, proyectos, pensar
cd ~/dev/{{REPO_NAME}} && claude  # sesión de repo: datos, código
```
{{/no}}

## Abrir un proyecto desde donde sea

En una sesión nueva de Claude Code, desde cualquier carpeta, escribe:

```
trabajemos en mi proyecto {{PROJECT_NAME}}
```

El router (en `~/.claude/CLAUDE.md`) lo resuelve solo. No hace falta `cd`. Para el brief de tu programa: `trabajemos en mi {{PROGRAM_BRIEF_TITLE}}`.

## Varias sesiones a la vez — `claude agents`

- `claude agents` abre la lista de tus sesiones.
- `↑` `↓` para elegir una; `→` para entrar.
- `←` vuelve a la lista — **sólo con el campo de texto vacío**. Si escribiste algo, bórralo primero; si no, `←` no hace nada.
- ¿No sabes en qué sesión estás? Vuelve con `←` y mira la lista. Para volver a entrar después: `claude agents`.

## Comandos esenciales

| Comando | Qué hace |
|---|---|
| `/session-close` | Cierra la sesión bien — actualiza el brief, registra el trabajo, deja el punto de retome. **Nunca termines sin esto.** |
| `/project-create` | Crea un proyecto nuevo con preguntas guiadas — en una sesión nueva, escrito exacto |
| `/context` | Cuánto contexto llevas usado |
| `/clear` | Reinicia la sesión (después de cerrarla) |
| `/help` | Lista los comandos |
| `Shift+Tab` | Cambia de modo; púlsalo hasta que la barra de abajo diga *plan* para revisar antes de ejecutar |
| `Esc` | Detiene lo que Claude está haciendo |

## Umbrales de contexto

- Hasta 50% → sigue trabajando
- 50% → el punto ideal para cerrar y compactar (`/session-close` y después `/clear`)
- 70% → de aquí no pases a mitad de una tarea

## Cuando te trabes

{{#si mentores=si}}
Primero inténtalo tú. Después escríbele a tu mentor, en {{SUPPORT_CHANNEL}}, con: el prompt que usaste, el error completo y qué ya probaste.
{{/si}}
{{#no mentores=si}}
Primero inténtalo tú. Después pide ayuda en {{SUPPORT_CHANNEL}} con: el prompt que usaste, el error completo y qué ya probaste.
{{/no}}

Si es un problema de instalación, permisos o acceso → escribe de una vez, no quemes un día en eso.

## Pedir algo grande — el contrato de tarea

Para cualquier cosa que pase de una pregunta rápida, dale a Claude un objetivo que pueda verificar. Copia y llena:

```
Objetivo: {qué quieres, en una frase}
Listo cuando: {cómo vamos a saber los dos que funcionó — un archivo que yo abra, un comando que pase, un número que cuadre}
Sólo toca: {los archivos que puede cambiar}
Pregúntame antes si: {va a enviar algo, borrar algo, gastar dinero o tocar datos reales}
```

Las palabras vagas valen — "hazlo profesional" funciona SI agregas: "traduce 'profesional' a 3 criterios verificables y confírmalos conmigo antes de empezar".

## Dónde vive cada cosa

- **Vault** = conocimiento: notas, briefs, gestión de proyectos
- **`~/dev/`** = repositorios de código. Si tiene su propio `.git/`, va aquí.

## Anclas de archivos

- `CLAUDE.md` del vault: `{{VAULT_PATH}}/CLAUDE.md`
- `CLAUDE.md` del repo: `~/dev/{{REPO_NAME}}/CLAUDE.md`
- Brief del proyecto: `01 PROJECTS/{{PROJECT_NAME}}/{{PROJECT_NAME}}.md`
- Brief de mi programa: `01 PROJECTS/AI Acceleration/{{NAME}}/{{PROGRAM_BRIEF_TITLE}}.md`
- Tarea de la semana: `00 HUB/00 INBOX/Next Steps Brief — {{NAME}}.md`
- Registro de lecciones: `05 AI/CLAUDE CODE/resources/lessons.md`
`````

Confirma. Pasa a la Fase D.

---

<!-- sec:setup.faseD -->
## FASE D — MI PROYECTO CON `project-create` <!-- parche:#8 -->

**Claude: esta fase no la ejecutas tú.** Muéstrame este bloque completo, tal cual, y espera a que vuelva y te diga «listo Fase D».

Aquí creas el brief de tu proyecto con la skill que te entrevista. Es el recorrido que vas a repetir cada vez que arranques algo nuevo.

1. **Abre una ventana NUEVA de Claude Code** — {{#si os=windows}}otra ventana de Git Bash{{/si}}{{#no os=windows}}una pestaña nueva de la terminal{{/no}}, entra a la carpeta de tu vault y arranca `claude`. No lo hagas en la sesión del setup: las skills y los hooks nuevos se cargan en sesiones nuevas.
2. **Escribe exacto, sin cambiar nada:**

   ```
   /project-create
   ```

   Si al escribir `/` no aparece en la lista, no está instalada: para y avisa al facilitador. Escribir sólo el nombre del proyecto **no** llama a la skill.
3. Si te pregunta si el proyecto es individual o de equipo, elige **INDIVIDUAL**.
4. Contesta lo que te pregunte. Tu material está en `00 HUB/00 INBOX/Material del proyecto — {{PROJECT_NAME}}.md` (lo creó el paso 10): cópialo de ahí, no hace falta decirlo de memoria. Como nombre del proyecto usa **{{PROJECT_NAME}}**.
5. **Si Claude empieza a escribir código o te pide instalar Python, NO estás en la skill.** Pulsa `Esc` y vuelve al punto 2.
6. Cuando termine, el brief queda en `00 HUB/00 INBOX/` — ese es su buzón de entrada, no su casa. Dile a Claude:

   ```
   Muévelo a 01 PROJECTS/ en su propia carpeta, con el mismo nombre.
   ```

7. Cierra esa sesión con `/session-close`.
8. Abre Obsidian y busca tu brief en `01 PROJECTS/{{PROJECT_NAME}}/`. Léelo completo: ese documento es tu proyecto, y de ahora en adelante es lo primero que Claude lee cuando le dices que quieres trabajar en él.
9. {{#si formato=grupo}}Pega en el chat de la reunión la ruta final del brief (la de `01 PROJECTS/`){{/si}}{{#si formato=solo}}Muéstrale al facilitador la ruta final del brief (la de `01 PROJECTS/`){{/si}}: esa es la evidencia de que la Fase D quedó. Después vuelve a la ventana del setup y escribe «listo Fase D».

> ⚠️ **PARA — aquí termina la Fase D.** Claude: no sigas al paso 13 hasta que te diga «listo Fase D».

Cuando te diga «listo Fase D», pasa al paso 13.

---

<!-- sec:setup.paso13 -->
## PASO 13: SETUP COMPLETO — RESUMEN

Dame un resumen final:

**Qué quedó armado:**

0. Las nueve skills del paquete público `AI-Acceleration/cc-starter-pack` v1.0.1 instaladas en `~/.claude/skills/` (incluida `/project-create`)
1. Vault de Obsidian con estructura PARA + espacio de IA — y los ajustes de Archivos y enlaces (notas nuevas → `00 HUB/00 INBOX`, wikilinks activados, todos los tipos de archivo visibles, enlaces internos actualizándose solos)
2. `CLAUDE.md` del vault — las reglas de comportamiento de Claude
3. Configuración global de Claude Code: permisos, sonido al terminar, router global y **monitoreo de contexto** — barra visible, ⚠ amarillo con sonido al 50%, umbral de auto-compactación al 75%, y la compactación automática apagada, para que compactes tú después de cerrar bien
4. Git configurado con mi identidad; Python verificado (o anotado para instalar)
5. Mi repositorio `~/dev/{{REPO_NAME}}` — fuera del vault — creado en GitHub como `{{GITHUB_OWNER}}/{{REPO_NAME}}`, con su `CLAUDE.md` (contexto del proyecto + puente de vuelta al vault) y el primer commit en GitHub
6. Plantilla de brief de proyecto en `Templates/`
7. El brief de mi proyecto, creado con `/project-create` en la Fase D, en `01 PROJECTS/{{PROJECT_NAME}}/`
8. El mapa de mi área en `02 AREAS/{{AREA_NAME}}/` y el de `02 AREAS/Aprendizaje/`
9. El brief de mi programa: `01 PROJECTS/AI Acceleration/{{NAME}}/{{PROGRAM_BRIEF_TITLE}}.md`
10. La chuleta en `00 HUB/00 INBOX/Chuleta — Cheat Sheet.md`

Si en algún paso quedó algo pendiente (por ejemplo, Python sin instalar), dilo aquí, en una lista aparte.

**Dónde vive todo:**

- Vault: [mostrar ruta] — **conocimiento**: notas, briefs, gestión de proyectos
- Repo: `~/dev/{{REPO_NAME}}/` — **código**, fuera del vault. Regla: si tiene `.git/` propio, va en `~/dev/`.
- Scripts del vault (hooks, ayudantes, skills): se quedan en el vault bajo `05 AI/` — no son repos, no se mueven
- Configuración de Claude Code: `~/.claude/settings.json`

**Las dos formas de usar Claude Code:**

1. **En el vault** — para notas, gestión de proyectos, pensar, investigar
2. **En el repo** (`~/dev/{{REPO_NAME}}`) — para análisis de datos, código, construir

Claude lee el `CLAUDE.md` de la carpeta en la que estés. Ya sabe todo de tu proyecto.

**Cierra con:** *"Quedaste montado. Cada vez que abras Claude Code en tu carpeta, ya sabe todo tu proyecto. Sólo dile qué necesitas."*
