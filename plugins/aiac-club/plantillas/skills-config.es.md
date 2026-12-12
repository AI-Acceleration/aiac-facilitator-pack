---
category: reference
name: "Prompt — {{NAME}} Skills and Config Setup"
tags: [aiac, skills, config, prompt]
---

# Skills y config — {{NAME}}

<!-- sec:skills.intro -->
## CÓMO SE USA ESTE ARCHIVO

> **Para ti, {{NAME}} — léelo antes de empezar.**
>
> 1. Este es el **segundo** archivo de la sesión. Va en la **Fase E**, cuando el Setup ya terminó: tu vault y tu repo existen.
> 2. **No copies ni pegues este texto**: es largo y la terminal lo corta. En Obsidian, haz **clic derecho** sobre este archivo → **Copiar ruta** (si te ofrece varias opciones, elige la ruta completa del sistema, no la «URL de Obsidian»).
> 3. Abre una **sesión nueva** de Claude Code en la carpeta de tu vault (`cd "<la ruta de tu vault>"` y después `claude`) y escribe `ejecuta el archivo ` seguido de la ruta que copiaste. Enter.
{{#si os=windows}}
> 4. **Windows:** en Git Bash se pega con **clic derecho → Pegar** (o `Shift+Insert`); `Ctrl+V` no siempre funciona.
{{/si}}
>
> **Lo más importante de este archivo:** las skills y los plugins que instales aquí **se activan en sesiones NUEVAS**, no en la que tienes abierta. Al final abres una ventana nueva y ahí los pruebas.

**Qué instala:**

| | Qué es |
|---|---|
| **Compound Engineering** | Planificar antes de construir, con investigación previa |
| **Superpowers** | Depuración sistemática, brainstorming, revisión de código, TDD |
{{#si correo=google}}
| **Conectores de Google** | Gmail, Drive y Calendar desde claude.ai |
{{/si}}
| **`/meeting-minutes`** | Minutas desde tus reuniones |
| **`/playground`** | Playgrounds interactivos para explorar ideas visualmente |
| **El paquete de skills del Club** (se verifica) | `/session-close`, `/project-create`, `/inbox-clear`, `/retro`, `/skill-create` y cuatro más: los instaló el Setup desde el repo público `AI-Acceleration/cc-starter-pack` (v1.0.1); aquí se comprueban |
| **Registro de lecciones** | Donde se acumula lo que vas aprendiendo |

### Para Claude — qué es esto y cómo lo ejecutas

Acabamos de armar mi vault y mi repo con el documento de Setup. Ahora instalamos los plugins, las skills y la configuración que falta.
{{#si os=windows}}
Trabajo en **Windows**. Los comandos que corres tú van en **Git Bash**: usa barras `/` en todas las rutas, nunca `\`. No me ofrezcas comandos de Mac: si un paso trae una rama por sistema operativo, toma la de Windows sin preguntar.
{{/si}}
{{#si os=mac}}
Trabajo en **Mac** (macOS).
{{/si}}
{{#si os=linux}}
Trabajo en **Linux**.
{{/si}}

**Reglas para todo este archivo:**

- Llévame paso a paso, UNO A LA VEZ. Al terminar cada paso, confirma qué quedó hecho y pregúntame "¿listo para el siguiente?" antes de seguir.
- Si algo falla, ayúdame a resolverlo antes de avanzar. Si no sale, recuérdame pedir ayuda en {{SUPPORT_CHANNEL}}, con el error completo.
- Háblame en español de Venezuela, de **tú** (tienes, crea, revisa, aquí). Nada de voseo.
- Donde este archivo dice `{{VAULT_PATH}}`, pon la ruta real de mi vault. Donde dice `{{TODAY_DATE}}`, pon la fecha de hoy (`date +%Y-%m-%d`). En los archivos que crees no puede quedar ninguno de los dos escrito así.
- **Una skill que este archivo instala desde una fuente — el paquete del Club, que instaló el Setup — nunca la escribes tú de memoria ni la «arreglas» improvisando.** Si falta, repites la instalación de ese paso; si sigue faltando, **PARA** y me lo dices. Una skill inventada parece funcionar y no hace lo que debe. (La única que escribes tú es `/meeting-minutes`, en el paso 2.6, siguiendo lo que ese paso pide.)
- Cuando un paso diga **⚠️ PARA**, detente de verdad: muéstrame el aviso y espera a que yo te diga que sigamos.

Empieza por el paso 1.

---

<!-- sec:skills.paso1 -->
## PASO 1: VERIFICAR EL ROUTER GLOBAL + PRUEBA DE RUTEO

Mi router global `~/.claude/CLAUDE.md` ya se creó en el Setup. Aquí sólo confirmamos que quedó bien y hacemos la prueba en vivo antes de instalar nada.

Verifica el archivo:

```bash
head -20 ~/.claude/CLAUDE.md
{{#si os=windows}}
grep -c '\\' ~/.claude/CLAUDE.md
{{/si}}
```

Confirma{{#si os=windows}} tres{{/si}}{{#no os=windows}} dos{{/no}} cosas: (1) la primera sección es **"Espacio de trabajo por defecto"** (el router), NO "Quién soy"; (2) la ruta del vault quedó resuelta — no queda ningún `{{VAULT_PATH}}` sin sustituir{{#si os=windows}}; y (3) el `grep` imprime `0` — cualquier otro número significa que se coló una ruta con `\`, que rompe el router en silencio{{/si}}.

Después viene la **prueba de ruteo desde fuera del vault**, la que atrapa el fallo clásico de "quedó como perfil, no como router". **Esta prueba la hago yo**, en otra ventana de la terminal — tú no corres `claude` dentro de esta sesión:

```bash
cd ~
claude
```

Cuando arranque, le pregunto: *"¿qué archivos hay en el INBOX de mi vault?"*

- Si lee `00 HUB/00 INBOX/` **sin que le dé la ruta**, el router funciona. Cierro esa ventana y vuelvo aquí.
- Si dice "no sé dónde está tu vault", el archivo quedó como perfil y no como router: **PARA** — hay que rehacer `~/.claude/CLAUDE.md` con el bloque "Espacio de trabajo por defecto" **arriba del todo**, como lo pide el paso 3 del Setup.

Cuando te confirme que las dos pruebas pasan, pasa al paso 2.

---

<!-- sec:skills.paso2 -->
## PASO 2: INSTALAR PLUGINS

Un plugin siempre se instala en dos movimientos: **agregar su marketplace** (el repo de GitHub que lo publica) y después **instalar el plugin desde ese marketplace** como `<plugin>@<marketplace>`. Corre tú estos comandos, aquí mismo:

```bash
# Compound Engineering — el flujo Planificar -> Construir
claude plugin marketplace add EveryInc/compound-engineering-plugin
claude plugin install compound-engineering@compound-engineering-plugin
```

```bash
# Superpowers — depuración, brainstorming, TDD, revisión de código
# Vive en el marketplace oficial de Anthropic (normalmente ya viene configurado;
# si el install dice que no conoce el marketplace, la primera línea lo agrega)
claude plugin marketplace add anthropics/claude-plugins-official
claude plugin install superpowers@claude-plugins-official
```

Confirma con `claude plugin list` que los dos aparecen. Si un comando falla, muéstrame el error exacto y lo resolvemos; si falla sólo dentro de esta sesión, lo corro yo en otra ventana de la terminal. **Ojo:** si una guía vieja te sugiere `/install-plugin` o `plugins add`, no los uses: **esos comandos no existen**.

**Cuando estén instalados, explícame brevemente qué hace cada uno:**

- **Compound Engineering:** planificar antes de construir — un plan con investigación previa (`ce-plan`) y después ejecutarlo paso a paso (`ce-work`). La idea de fondo: *"salvo que sea un cambio de una línea, siempre hay un plan primero."*
- **Superpowers:** flujos estructurados para depurar (`systematic-debugging`), hacer brainstorming (`brainstorming`), pedir revisión de código (`requesting-code-review`) y desarrollar guiado por pruebas (`test-driven-development`).

Se usan en una sesión nueva: escribes `/` y parte del nombre, y el autocompletado te las muestra.

Pasa al paso 2.5.

---

<!-- sec:skills.paso2_5 -->
## PASO 2.5: CORREO Y CALENDARIO

{{#si correo=google}}
Uso **Google** (Gmail / Google Workspace). El camino por defecto son los **Conectores de claude.ai** — integraciones oficiales de Anthropic que funcionan desde la app de Claude y desde Claude Code, sin instalar nada por terminal. Toman unos 5 minutos.

**Antes, revisa mi tipo de cuenta de Claude** (sólo muestra el tipo, nada más): <!-- parche:P8 -->

```bash
grep -o '"organizationType": *"[^"]*"' "$HOME/.claude.json"
```

Si sale `claude_team` o `claude_enterprise`, mi cuenta es **de organización**. En ese caso el administrador de la organización decide qué conectores se ven, así que los de Google pueden no aparecer en **Explorar**. Intenta los pasos de abajo una sola vez. Si no aparecen, **no te trabes**: anota «conectores de Google: los tiene que habilitar el administrador de mi organización» y pasa al paso 2.6, porque se retoman en la Fase 1. Para Google no hay una ruta MCP rápida: la alternativa es `gws`, que toma más de una hora. Si sale otra cosa o nada, la cuenta es personal: sigue normal.

Guíame:

1. Abro la app de Claude (o https://claude.ai en el navegador).
2. Voy a **Configuración → Conectores → Explorar** (en inglés: *Settings → Connectors → Browse*).
3. Instalo estos tres, uno por uno, aceptando el permiso en cada uno:
   - **Gmail** (leer, enviar, buscar)
   - **Google Drive** (buscar, leer, crear archivos)
   - **Google Calendar** (ver eventos, crearlos, responder invitaciones)
4. En cada conector se abre una pantalla de permisos de Google. **Si la pestaña del navegador no se abre sola, copio la URL que muestra la app y la pego yo en el navegador** — ahí es donde más gente se traba, y no es una falla.
5. Una vez instalados, quedan disponibles en las sesiones de Claude Code sin más configuración.

**Verificación:** en esta sesión, prueba con *"lista mis 3 correos más recientes"* y *"lista mis eventos de calendario de hoy"*. Si las dos devuelven datos reales, quedaron conectados. Si la sesión no los ve todavía, la prueba se repite en la sesión nueva del cierre.

> **`gws` (línea de comandos de Google Workspace): hoy no.** Sólo hace falta si tu proyecto va a **escribir** en Google Sheets desde scripts, y su instalación toma más de una hora. Los conectores ya cubren leer Sheets y todo Gmail, Drive y Calendar. Si tu proyecto lo necesita, anótalo y se instala después de la sesión, con el facilitador.
{{/si}}
{{#si correo=microsoft}}
Uso **Microsoft 365** (Outlook). La integración de correo y calendario **queda para la Fase 1**: hoy no se configura nada aquí. **No instales conectores de Google**: no tocan un buzón de Outlook y sólo gastan tiempo de la sesión. Si durante la Fase 0 necesito datos de Outlook, los exporto a mano; la integración de verdad se arma en la Fase 1.
{{/si}}
{{#si correo=otro}}
Mi correo no es Google ni Microsoft 365. La integración de correo **queda para la Fase 1**: pregúntame qué uso (Fastmail, Zoho, Proton…), anótalo y seguimos. Nada de este paso bloquea el resto.
{{/si}}

Confirma. Pasa al paso 2.6.

---

<!-- sec:skills.paso2_6 -->
## PASO 2.6: TRANSCRIPCIONES Y LA SKILL `/meeting-minutes` <!-- parche:#9 -->

{{#si transcripcion=granola}}
Mi herramienta de transcripción es **Granola**. Se conecta de dos maneras que dan las mismas herramientas: el **conector de claude.ai** o un **servidor MCP** que se agrega desde la terminal. <!-- parche:P8 -->

{{#si correo=google}}
**¿Qué ruta?** Usa el tipo de cuenta que revisaste en el paso 2.5.
{{/si}}
{{#no correo=google}}
**¿Qué ruta?** Revisa mi tipo de cuenta de Claude (sólo muestra el tipo, nada más):

```bash
grep -o '"organizationType": *"[^"]*"' "$HOME/.claude.json"
```

Si sale `claude_team` o `claude_enterprise`, mi cuenta es **de organización**: el administrador decide qué conectores se ven y el de Granola puede no aparecer.
{{/no}}

- **Cuenta de organización:** ve directo a la ruta MCP (1b). No pierdas tiempo buscando el conector.
- **Cuenta personal:** el conector (1a). Si en 10 minutos no aparece, usa la ruta MCP (1b).

1a. **Conector.** En la app de Claude (o https://claude.ai): **Configuración → Conectores → Explorar → Granola**, y acepto el permiso. Si la pestaña del navegador no se abre sola, copio la URL y la pego a mano.
1b. **Ruta MCP.** Corre:

```bash
claude mcp add --transport http granola https://mcp.granola.ai/mcp --scope user
```

   Después, en la sesión NUEVA del punto 2, escribe `/mcp`, elige `granola` → **Authenticate** y acepta el permiso de Granola en el navegador (si la pestaña no se abre sola, copio la URL y la pego a mano).
2. **Verifícalo en una sesión NUEVA:** un conector o servidor recién agregado no aparece en la sesión donde lo conectaste. Abre otra ventana, entra al vault, arranca `claude` y pregúntale *"lista mis 3 reuniones más recientes de Granola"*. Si devuelve reuniones de verdad, funciona. (Si prefieres no abrir otra ventana ahora, la prueba queda para la sesión nueva del cierre.)
3. **Si no funciona en 10 minutos, no te trabes:** la skill se instala igual, en modo **transcripción pegada** (abajo), y la conexión con Granola se retoma después. Granola **no** es requisito para seguir.
{{/si}}
{{#si transcripcion=otra-mcp}}
Mi herramienta de transcripción es **{{TRANSCRIPTION_TOOL}}**. El facilitador verificó que tiene conexión con Claude (un conector o un servidor MCP) y que entrega el transcript completo.

1. **Conéctala** como lo indica la documentación oficial de {{TRANSCRIPTION_TOOL}}: un conector en **Configuración → Conectores** de claude.ai, o un servidor MCP que se agrega con `claude mcp add …`. Busca esa documentación; **no inventes un servidor ni una URL**. Si mi cuenta de Claude es de organización (`grep -o '"organizationType": *"[^"]*"' "$HOME/.claude.json"` da `claude_team` o `claude_enterprise`), usa primero el servidor MCP, si la herramienta tiene uno: el administrador decide qué conectores se ven. <!-- parche:P8 -->
2. **Verifícalo** listando mis 3 grabaciones más recientes.
3. **Si no funciona en 10 minutos, no te trabes:** la skill se instala igual, en modo **transcripción pegada** (abajo), y avísale al facilitador. **No conectes Granola** en su lugar: no es mi herramienta.
{{/si}}
{{#si transcripcion=pegado}}
No tengo una herramienta de transcripción conectada a Claude. **No hace falta**: la skill `/meeting-minutes` trabaja con una **transcripción pegada** — la copio de donde la tenga (Meet, Teams, Zoom, una app de notas) y la pego, o se la paso como archivo. No conectes ninguna herramienta de transcripción en este paso.
{{/si}}

**Instala la skill `/meeting-minutes`.** Crea `~/.claude/skills/meeting-minutes/SKILL.md`, con frontmatter `name: meeting-minutes`, una `description:` de una línea y `user-invocable: true`, de forma que la skill:

{{#si transcripcion=granola}}
- Tome el ID de una reunión de Granola (o pregunte por la última) y traiga la transcripción y el resumen vía Granola, por la ruta que quedó conectada: el conector (herramientas `mcp__claude_ai_Granola__*`) o el servidor MCP (`mcp__granola__*`). Son las mismas herramientas con otro nombre: que la skill acepte las dos.
- Si Granola no responde, pida la transcripción pegada o en archivo — nunca invente el contenido de una reunión.
{{/si}}
{{#si transcripcion=otra-mcp}}
- Tome el ID de una grabación de {{TRANSCRIPTION_TOOL}} (o pregunte por la última) y traiga la transcripción completa vía su conector o MCP.
- Si la conexión no responde, pida la transcripción pegada o en archivo — nunca invente el contenido de una reunión.
{{/si}}
{{#si transcripcion=pegado}}
- Reciba la transcripción **pegada en el chat o como ruta a un archivo**. Si la llaman sin transcripción, que la pida; nunca invente el contenido de una reunión.
{{/si}}
- Genere una nota de minuta estructurada en `03 REFERENCE/<área>/`, con la plantilla `Templates/Meeting Minutes Template.md`. Si esa plantilla no existe todavía, créala primero (asistentes, fecha, agenda, decisiones, acciones con responsable, próximos pasos): el Setup sólo dejó la plantilla de brief de proyecto.
- Extraiga Decisiones, Acciones y Próximos Pasos, con wikilinks al brief del proyecto que corresponda.

**Verificación** — en la **sesión nueva** del cierre (la skill recién creada se carga ahí): {{#si transcripcion=pegado}}corro `/meeting-minutes` y pego cualquier transcripción corta, aunque sea inventada para la prueba{{/si}}{{#si transcripcion=granola}}grabo una reunión de prueba de 30 segundos en Granola y corro `/meeting-minutes latest` (o, si Granola no quedó conectado, pego cualquier transcripción corta){{/si}}{{#si transcripcion=otra-mcp}}grabo una prueba de 30 segundos en {{TRANSCRIPTION_TOOL}} y corro `/meeting-minutes latest` (o, si no quedó conectada, pego cualquier transcripción corta){{/si}}. Claude debe generar el archivo de minuta y mostrarme la ruta.

Aquí, ahora, sólo confirma que el archivo existe:

```bash
head -5 ~/.claude/skills/meeting-minutes/SKILL.md
```

Pasa al paso 2.7.

---

<!-- sec:skills.paso2_7 -->
## PASO 2.7: VERIFICAR EL PAQUETE DE SKILLS DEL CLUB + `/playground`

Las skills centrales ya están instaladas: el paso 0 del Setup instaló el paquete público del Club, `AI-Acceleration/cc-starter-pack` fijado en `v1.0.1` — `/session-close`, `/project-create`, `/inbox-clear`, `/retro`, `/skill-create`, `/load-context`, `/deep-research`, `/deep-planning` y `/fermi-decomposition`. **Aquí sólo se verifican**: no se instalan una por una y ninguna se escribe a mano. Del paquete no queda copia local: se clona en una carpeta temporal y se borra.

Corre tú:

```bash
for s in session-close project-create inbox-clear retro skill-create; do
  if [ -f ~/.claude/skills/$s/SKILL.md ]; then echo "✓ $s"; else echo "✗ $s FALTA"; fi
done
```

- Si las cinco salen con `✓`, sigue.
- **Sólo si alguna sale `✗`**, vuelve a correr el mismo bloque del paso 0 del Setup — clona `v1.0.1` en una carpeta temporal, comprueba el commit revisado y corre el instalador — como **un solo** comando, y repite la verificación:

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

  Si sale una línea `STOP:` o sigue faltando alguna, **PARA** y muéstrame la salida: lo resuelve el facilitador. Una línea `SKIP:` es una skill que ya tenía: no la toques sin preguntarme. **No la escribas tú, y no clones nada en `~/dev`.**

Después, `/playground`, que es un plugin oficial de Anthropic y no viene en el paquete:

```bash
claude plugin install playground@claude-plugins-official
```

(Si dice que no conoce el marketplace, corre antes `claude plugin marketplace add anthropics/claude-plugins-official`.)

### Verificación final

```bash
for s in session-close project-create inbox-clear retro skill-create meeting-minutes; do
  if [ -f ~/.claude/skills/$s/SKILL.md ]; then echo "✓ $s"; else echo "✗ $s FALTA"; fi
done
claude plugin list
```

Todas deben salir con `✓`, y `playground` tiene que aparecer en `claude plugin list`. Si falta algo, arréglalo antes de seguir, como se dijo arriba.

Pasa al paso 3.

---

<!-- sec:skills.paso3 -->
## PASO 3: REGISTRO DE LECCIONES

Crea el archivo de lecciones en el vault, en esta ruta exacta:

```
{{VAULT_PATH}}/05 AI/CLAUDE CODE/resources/lessons.md
```

Si ya existe, no lo pises: déjalo como está y sigue. Contenido:

```markdown
# Lecciones aprendidas — Claude Code

> Una línea por lección. Fecha + qué pasó + qué hacer distinto la próxima.
> Este archivo crece con el tiempo. Claude lo lee para no repetir errores.

## Lecciones

| Fecha | Lección |
|---|---|
| {{TODAY_DATE}} | Setup completo. Primera sesión. |
```

Este archivo es el que hace que el sistema mejore solo: cada vez que me corrijas algo, la corrección se anota aquí y deja de repetirse.

Confirma. Pasa al paso 4.

---

<!-- sec:skills.paso4 -->
## PASO 4: LA SKILL `session-close`

`session-close` es la skill más importante que tienes: cierra cada sesión actualizando el brief del proyecto, registra lo que se hizo y deja un **Continuation Prompt** para que la próxima sesión retome exactamente donde quedaste.

**Ya quedó instalada** con el paquete del Club (paso 0 del Setup; la verificaste en el paso 2.7). Aquí sólo miramos que sea la del paquete — **no la escribas ni la reescribas**:

```bash
head -8 ~/.claude/skills/session-close/SKILL.md
```

Tienen que salir `name: session-close` y una línea `description:` que empieza con *Close out a session*. Si no sale eso, pregúntame antes de tocar nada: puede ser una copia mía de antes. Sólo si te digo que la reemplace, corre el bloque del paquete del paso 2.7 cambiando `bash ./install.sh` por `bash ./install.sh force`, y repite la verificación; si sigue mal, **PARA**.

**Cuándo se usa:** al final de **cada** sesión de trabajo, sin excepción — y también cuando el contexto llega al 50%, antes de `/clear`. Hoy no la corres aquí: se estrena al final de la sesión, en la sesión del proyecto.

Pasa al paso 5.

---

<!-- sec:skills.paso5 -->
## PASO 5: MODO PLAN

Explícame el **modo plan** y hazme practicarlo:

1. **Qué es:** un modo en el que Claude arma un plan detallado ANTES de tocar nada. No se escribe ni se cambia un archivo hasta que yo apruebo el plan.
2. **Cómo se activa:** pulso `Shift+Tab` (las dos teclas juntas; `Tab` solo no hace nada) hasta que la barra de abajo diga *plan*. Cada pulsación cambia de modo; el nombre exacto de cada modo depende de la versión.
3. **Cuándo usarlo:** antes de cualquier tarea que toque más de uno o dos archivos, antes de construir algo nuevo, o cuando no tengo claro el enfoque. Regla: *"si no estás seguro, planifica primero."*
4. **El flujo:** entro en modo plan → describo lo que quiero → Claude arma el plan (qué archivos toca, cómo, qué riesgos hay) → lo reviso y ajusto → apruebo, y recién ahí ejecuta.
5. **Práctica ahora:** pídeme que entre en modo plan y escriba un pedido simple sobre mi proyecto **{{PROJECT_NAME}}**, para ver cómo se ve un plan. Después salgo del modo plan **sin ejecutar** — esto es sólo práctica.

Confirma que viste la barra cambiar a *plan*. Pasa al cierre.

---

<!-- sec:skills.cierre -->
## CIERRE

Dame un resumen de qué quedó instalado:

1. **Compound Engineering** y **Superpowers** — planificar, depurar, brainstorming, revisión de código
{{#si correo=google}}
2. **Conectores de Google** — Gmail, Drive, Calendar
{{/si}}
{{#si correo=microsoft}}
2. **Correo** — Microsoft 365 queda para la Fase 1
{{/si}}
{{#si correo=otro}}
2. **Correo** — queda para la Fase 1
{{/si}}
3. **`/meeting-minutes`** — {{#si transcripcion=granola}}minutas desde Granola (o desde una transcripción pegada){{/si}}{{#si transcripcion=otra-mcp}}minutas desde {{TRANSCRIPTION_TOOL}} (o desde una transcripción pegada){{/si}}{{#si transcripcion=pegado}}minutas desde una transcripción pegada{{/si}}
4. **El paquete de skills del Club** (`AI-Acceleration/cc-starter-pack` v1.0.1, verificado) — `/session-close`, `/project-create`, `/inbox-clear`, `/retro`, `/skill-create` y las demás
5. **`/playground`** — playgrounds interactivos
6. **Registro de lecciones** — `05 AI/CLAUDE CODE/resources/lessons.md`
7. **Modo plan** — practicado

Si algo quedó pendiente, dilo aquí, en una lista aparte.

> ⚠️ **PARA — aquí termina la Fase E.** Claude: muéstrame, para que yo lo pegue {{#si formato=grupo}}en el chat de la reunión{{/si}}{{#si formato=solo}}y se lo muestre al facilitador{{/si}}, la salida de la verificación final del paso 2.7. Después espera. Yo escribo «listo Fase E» y no te digo «sigue» hasta que el facilitador lo indique.

Cuando te diga «sigue», **cierra con:** *"Tu configuración quedó completa. La clave ahora es usarla todos los días, aunque sean 10 minutos: cada sesión que cierras con `/session-close` hace mejor a la siguiente."* Y recuérdame **la prueba de verdad, en una sesión nueva:** cierro esta ventana, abro una **sesión nueva** de Claude Code en la carpeta de mi vault y escribo `/` — en la lista tienen que aparecer `/session-close`, `/project-create` y `/meeting-minutes`. Ahí mismo hago la verificación de `/meeting-minutes` del paso 2.6.
