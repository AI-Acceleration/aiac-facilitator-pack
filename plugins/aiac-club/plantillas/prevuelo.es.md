---
category: reference
name: "Prompt de pre-vuelo — {{NAME}}"
tags: [aiac, prevuelo, prompt]
---

# Prompt de pre-vuelo — {{NAME}}

<!-- sec:prevuelo.intro -->
## CUÁNDO Y CÓMO SE USA <!-- parche:D1 --> <!-- parche:#15 -->

> **Para ti, {{NAME}}.** Esto deja lista tu computadora para la sesión: crea tu vault de Obsidian, pone tu archivo del Setup dentro y comprueba tus herramientas. Toma unos 10 minutos.

{{#si mentores=si}}
**Cuándo:** en la reunión corta con tu mentor, unos días antes de la sesión. Tu mentor lo mira contigo.
{{/si}}
{{#no mentores=si}}
**Cuándo:** apenas recibas tus materiales, unos días antes de la sesión. Lo haces tú solo; el facilitador revisa el resultado al comienzo de la sesión.
{{/no}}

**Antes de empezar** tienes que haber terminado los prerrequisitos (Claude Code, Obsidian, Git, `gh`, Python y `jq` instalados). Si Claude Code te pregunta si confías en la carpeta («Do you trust the files in this folder?»), elige **Yes**{{#si os=windows}} (en Windows la opción resaltada por defecto es «No, exit»: muévete primero a **Yes**){{/si}}.

1. **Descarga** el adjunto `Claude Code Setup Prompt — {{NAME}}.md` a tu carpeta de Descargas. No lo abras ni lo muevas tú: el pre-vuelo lo mueve.
{{#si os=windows}}
2. **Abre Git Bash** y escribe `claude`.
   Si `claude` no arranca en Git Bash, ábrelo en PowerShell o Windows Terminal y avisa en {{SUPPORT_CHANNEL}}.
3. **Copia el bloque de abajo completo** y pégalo en Claude con **clic derecho → Pegar** (o `Shift+Insert`; en Git Bash `Ctrl+V` no siempre funciona). Enter.
{{/si}}
{{#si os=mac}}
2. **Abre la terminal** (Ghostty o Terminal) y escribe `claude`.
3. **Copia el bloque de abajo completo** y pégalo en Claude (`Cmd+V`). Enter.
{{/si}}
{{#si os=linux}}
2. **Abre la terminal** y escribe `claude`.
3. **Copia el bloque de abajo completo** y pégalo en Claude (`Ctrl+Shift+V`). Enter.
{{/si}}
4. **Contesta lo que Claude te pregunte.** La última línea de Claude dice `PREVUELO: LISTO` o `PREVUELO: FALTA …`.

Este es **el único texto que vas a copiar y pegar**. **No crees tú el vault en Obsidian**: lo crea Claude aquí, y tú sólo lo abres. Desde aquí en adelante los prompts largos no se pegan: se cargan por ruta (lo practicas en el punto 3 del prompt).

---

<!-- sec:prevuelo.prompt -->
## EL PROMPT — CÓPIALO COMPLETO <!-- parche:#1 --> <!-- parche:#14 --> <!-- parche:D8 --> <!-- parche:P8 -->

````
Hola, Claude. Soy {{NAME}} y me estoy preparando para mi sesión de Claude Code. Vamos a hacer un pre-vuelo: dejar listo mi vault de Obsidian y comprobar mis herramientas. Háblame en español de Venezuela, de tú. Ve en orden, un punto a la vez, y espérame cuando un punto me necesite. No instales nada ni cambies ninguna configuración sin preguntarme antes. Nunca leas, muestres ni me pidas una contraseña, un token o una llave.
{{#si os=windows}}
Estoy en Windows. Los comandos van en Git Bash, con barras / en las rutas (nunca \). Para mostrarme una ruta usa `pwd -W`, que la da con la forma C:/Users/...
{{/si}}
{{#si os=mac}}
Estoy en Mac.
{{/si}}
{{#si os=linux}}
Estoy en Linux.
{{/si}}

1. MI VAULT (la carpeta que se convierte en mi segundo cerebro)
   - Pregúntame si ya tengo un vault de Obsidian que quiera usar. Si sí, pídeme su ruta completa y usa esa carpeta: no crees otra (la regla dura de abajo vale igual).
{{#si os=windows}}
   - Si no tengo, créalo como AIAC-Vault directamente dentro de mi carpeta de usuario: C:/Users/USUARIO/AIAC-Vault (en Git Bash, $HOME/AIAC-Vault). Pregúntame sólo si quiero otro nombre; uno sin espacios es lo más fácil.
{{/si}}
{{#no os=windows}}
   - Si no tengo, créalo como AIAC-Vault directamente dentro de mi carpeta de usuario: $HOME/AIAC-Vault. Pregúntame sólo si quiero otro nombre; uno sin espacios es lo más fácil.
{{/no}}
   - REGLA DURA: el vault nunca puede vivir dentro de una carpeta sincronizada con la nube. Si la ruta completa contiene OneDrive, Dropbox, Google Drive, GoogleDrive, My Drive, iCloud o Mobile Documents, no la uses: dime por qué y propón $HOME/AIAC-Vault. Tampoco lo pongas en Documentos (Documents) ni en el Escritorio (Desktop): en Windows muchas veces están redirigidos a OneDrive, y en Mac pueden estar sincronizados con iCloud. Evita también Descargas.
   - Crea sólo la carpeta del vault y, dentro, "00 HUB/00 INBOX". Nada más: el resto lo arma el Setup en la sesión. Si alguna ya existe, déjala como está.
{{#si os=windows}}
     mkdir -p "$HOME/AIAC-Vault/00 HUB/00 INBOX" && cd "$HOME/AIAC-Vault" && pwd -W
{{/si}}
{{#no os=windows}}
     mkdir -p "$HOME/AIAC-Vault/00 HUB/00 INBOX" && cd "$HOME/AIAC-Vault" && pwd
{{/no}}
     (Si te pedí otra ruta u otro nombre, usa ésos.)
   - Muéstrame la ruta completa del vault. La voy a necesitar en la sesión.

2. OBSIDIAN
   - Dime que abra Obsidian y elija «Abrir carpeta como bóveda» (en inglés, «Open folder as vault»), y que seleccione la carpeta del punto 1. Si Obsidian ya tiene otra bóveda abierta, se llega por el ícono de bóvedas abajo a la izquierda → «Administrar bóvedas» → «Abrir carpeta como bóveda». NUNCA «Crear nueva bóveda»: eso haría un segundo vault.
   - Espera a que te diga «listo». Después comprueba que dentro de la carpeta del vault apareció la carpeta oculta .obsidian (ls -a). Si no aparece, Obsidian abrió otra carpeta: repitamos.

3. MI ARCHIVO DEL SETUP
   - Búscalo en mi carpeta de Descargas: ls -t "$HOME/Downloads/" | grep -F -- "Claude Code Setup Prompt — {{NAME}}"
   - Si hay más de uno (por ejemplo con «(1)» en el nombre), usa el más reciente y dime cuál tomaste.
   - Muévelo a la carpeta "00 HUB/00 INBOX" del vault con este nombre exacto, sin «(1)» ni nada extra: Claude Code Setup Prompt — {{NAME}}.md
   - Si no está en Descargas, pregúntame dónde lo guardé. Si no lo tengo, anótalo como falta.
   - Si en Descargas también está alguno de estos, muévelos a la misma carpeta; si no están, sigue sin preguntar: Prompt — {{NAME}} Skills and Config Setup.md · Next Steps Brief — {{NAME}}.md · Kit de supervivencia — {{NAME}}.md · Vocabulario — {{NAME}}.md
   - Muéstrame lo que quedó en "00 HUB/00 INBOX".
   - Ahora practiquemos cómo se cargan los prompts en la sesión: dime que en Obsidian abra "00 HUB/00 INBOX", haga clic derecho sobre el archivo del Setup → «Copiar ruta» (si le da varias opciones, la ruta completa del sistema, no la «URL de Obsidian») y que la pegue aquí. Comprueba que esa ruta es la del archivo (test -f).{{#si os=windows}} Si viene con barras \, cámbialas por / antes de probarla.{{/si}} NO ejecutes el archivo ahora: sólo comprobamos que la ruta sirve.

4. MIS HERRAMIENTAS
   Corre esto y muéstrame qué salió en cada línea:
{{#si os=windows}}
     git --version
     gh --version
     gh auth status
     py --version
     jq --version
     claude --version
{{/si}}
{{#no os=windows}}
     git --version
     gh --version
     gh auth status
     python3 --version
     jq --version
     claude --version
{{/no}}
   - gh auth status tiene que decir que hay sesión iniciada en github.com. Si dice que no, NO corras tú el login (hace preguntas en pantalla que desde aquí no puedes contestar): dime que en OTRA ventana de terminal corra gh auth login --hostname github.com --git-protocol https --web, que siga lo que pide el navegador y que te avise. Después vuelve a correr gh auth status.
   - Si gh auth status ya dijo que hay sesión iniciada, comprueba también:
     `gh api user --jq .login` tiene que imprimir `{{GITHUB_OWNER}}`. Si imprime otra cuenta, anótalo como falta.
{{#si os=windows}}
   - En Windows Python se llama con py. Si python3 abre la Microsoft Store, ignóralo: es un atajo de Windows, no Python.
{{/si}}
   - Si algo no está instalado, dime el comando para instalarlo (está en mi documento de Prerrequisitos) y espera. Cuando te diga que terminé, vuelve a comprobarlo; lo recién instalado a veces necesita una terminal nueva. Si sigue sin aparecer, anótalo como falta.
   - Mi cuenta de Claude. Corre esto, que muestra sólo el tipo de cuenta:
       grep -o '"organizationType": *"[^"]*"' "$HOME/.claude.json"
     Si sale claude_team o claude_enterprise, mi cuenta es de organización (Team o Enterprise). En ese tipo de cuenta, el administrador decide qué conectores de claude.ai se ven, así que en la sesión vamos a conectar por MCP. Si sale otra cosa o no sale nada, la cuenta es personal. Esto no es una falta.

5. RESUMEN
   - Dame una tabla con cada punto (vault fuera de carpetas sincronizadas, Obsidian abrió la misma carpeta (.obsidian encontrada), Setup en el INBOX, «Copiar ruta» funciona, git, gh con sesión iniciada, tu cuenta de GitHub, Python, jq, Claude Code) y LISTO o FALTA en cada uno. Agrega una fila «cuenta de Claude» con personal u organización.
   - Debajo, la línea que voy a usar en la sesión para entrar al vault: cd "<la ruta completa del vault>"
   - Termina con UNA línea exacta, sin nada después:
     PREVUELO: LISTO
     si todo está listo, o
     PREVUELO: FALTA <lo que falta, separado por comas>
     por ejemplo: PREVUELO: FALTA jq, gh auth
     Si mi cuenta es de organización, agrega al final de esa misma línea: · CUENTA: organización
     por ejemplo: PREVUELO: LISTO · CUENTA: organización
````

---

<!-- sec:prevuelo.despues -->
## DESPUÉS DEL PRE-VUELO

- **Pega la última línea** (`PREVUELO: LISTO` o `PREVUELO: FALTA …`, con `· CUENTA: organización` si la trae) en {{SUPPORT_CHANNEL}}. Si dice `FALTA`, pide ayuda ahí mismo **antes** de la sesión: lo que falta se arregla en minutos ahora y en media hora en vivo.
- **Guarda la línea `cd "…"`** que te dio Claude: en la sesión la usas para entrar a tu vault.
- **En la sesión no copias ni pegas el Setup.** En Obsidian: clic derecho sobre `Claude Code Setup Prompt — {{NAME}}.md` → **Copiar ruta**; en la terminal: `cd` a tu vault, `claude`, y escribe `ejecuta el archivo ` seguido de la ruta.
- **No crees otro vault.** Si Obsidian no muestra el tuyo, ábrelo otra vez con **Abrir carpeta como bóveda**.

### Si el facilitador te pide el chequeo de estado

Te puede mandar `aiac-status-check.sh.txt` (las apps de chat y el correo bloquean los archivos `.sh`). Es un script de **sólo lectura**: no instala, no cambia y no envía nada. Guárdalo en Descargas y dile a Claude, con el **nombre exacto del archivo que recibiste**:

```
Corre `bash ~/Downloads/aiac-status-check.sh.txt --share` y muéstrame su salida tal cual como se imprime.
```

**`--share` importa:** con esa opción el script imprime sólo el bloque que empieza con `----- AIAC STATUS (safe to share) -----` y termina con `----- END -----` — nombres de chequeos, `DONE` (hecho) / `NOT DONE` (falta) / `SKIPPED (optional)` y una línea de veredicto, en inglés a propósito y sin nada personal. Ese bloque es lo único que compartes, en {{SUPPORT_CHANNEL}}. ¿Quieres el reporte completo? Córrelo **tú** en una ventana de terminal{{#si os=windows}} (Git Bash){{/si}}, no a través de Claude: `bash ~/Downloads/aiac-status-check.sh.txt`. Ese detalle es sólo para tus ojos: no se lo pegues a Claude ni a nadie, y nunca compartas la salida de `--details`.
