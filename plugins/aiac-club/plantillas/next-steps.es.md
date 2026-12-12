---
category: reference
name: "Next Steps Brief — {{NAME}}"
tags: [aiac, next-steps]
---

# Next Steps Brief — {{NAME}}

**Tu proyecto:** {{PROJECT_NAME}} · **Área:** {{AREA_NAME}} · **Repo:** `~/dev/{{REPO_NAME}}` (en GitHub: `{{GITHUB_OWNER}}/{{REPO_NAME}}`)

<!-- sec:next-steps.intro -->
## CÓMO SE USA ESTE BRIEF

> **Qué es:** tu hoja de ruta desde el setup hasta usar Claude Code todos los días. Va en orden de prioridad: primero la PARTE 0, después la semana 1, después lo demás. Cada sección trae prompts listos para usar.

- **Prompts cortos** (los bloques de este documento): cópialos y pégalos en Claude Code.{{#si os=windows}} En Git Bash se pega con **clic derecho → Pegar** (o `Shift+Insert`), no con `Ctrl+V`.{{/si}}
- **Prompts largos o archivos enteros:** no los pegues — la terminal los corta. En Obsidian, clic derecho sobre el archivo → **Copiar ruta** (la ruta completa del sistema), y en Claude Code escribe `ejecuta el archivo ` o `lee el archivo ` seguido de la ruta. Es la misma vía que usaste para el Setup.
- **Junto a este brief** tienes `Kit de supervivencia — {{NAME}}.md` (léelo si tu plan de Claude es Pro) y `Vocabulario — {{NAME}}.md` (los términos, en una página).

---

<!-- sec:next-steps.parte0 -->
## PARTE 0 — CIERRA LA FASE 0 (HAZLO PRIMERO, ESTA SEMANA)

### 0.1 Comprueba lo que dejó el Setup

Abre una sesión en tu vault (`cd "<ruta de tu vault>"` y después `claude`) y pega esto:

````
Revisa qué dejó armado mi Setup. No cambies nada: sólo mira y dime LISTO o FALTA en cada punto.
1. ~/.claude/CLAUDE.md (el router global) y el CLAUDE.md de la raíz de mi vault.
2. El umbral de auto-compactación en 75%, sin imprimir ~/.claude/settings.json (puede guardar llaves). Corre exactamente esto, que sólo imprime OK o NOT OK: jq -e '(.env.CLAUDE_AUTOCOMPACT_PCT_OVERRIDE | tostring) == "75"' ~/.claude/settings.json >/dev/null 2>&1 && echo OK || echo "NOT OK" — LISTO si dice OK.
3. La chuleta: 00 HUB/00 INBOX/Chuleta — Cheat Sheet.md
4. La plantilla: Templates/Project Brief Template.md
5. El mapa de mi área: 02 AREAS/{{AREA_NAME}}/{{AREA_NAME}}.md
6. El brief de mi programa: 01 PROJECTS/AI Acceleration/{{NAME}}/{{PROGRAM_BRIEF_TITLE}}.md
7. El brief de mi proyecto: 01 PROJECTS/{{PROJECT_NAME}}/{{PROJECT_NAME}}.md
8. Mi repo, fuera del vault y en GitHub: ls ~/dev/{{REPO_NAME}} y gh repo view {{GITHUB_OWNER}}/{{REPO_NAME}} --json nameWithOwner
9. La carpeta 05 AI/CLAUDE CODE/resources/ (dentro se crea `lessons.md` con tu primera lección; que todavía no exista no es una FALTA).
Si algo falta, dime qué paso del Setup lo crea. No lo rehagas por tu cuenta.
````

Si falta algo del Setup, carga el archivo del Setup por ruta y pide sólo ese paso: `ejecuta el archivo <ruta del Setup> sólo el paso N`. Si falta el brief de tu proyecto (punto 7), significa que se saltó la Fase D del Setup: complétala ahora mismo, en la 0.2.

### 0.2 El brief de tu proyecto, con `project-create`

El brief de **{{PROJECT_NAME}}** se crea con la skill `/project-create`, que te entrevista: es el recorrido que vas a repetir cada vez que arranques algo nuevo. **Si la 0.1 dijo que ya existe, sáltate esto** — no crees otro.

1. **Abre una ventana NUEVA de Claude Code** en tu vault. Las skills se cargan en sesiones nuevas.
2. **Escribe exacto:**

   ```
   /project-create
   ```

   Si al escribir `/` no aparece en la lista, no está instalada: pide ayuda en {{SUPPORT_CHANNEL}}. Escribir sólo el nombre del proyecto **no** llama a la skill.
3. Si te pregunta si el proyecto es individual o de equipo, elige **INDIVIDUAL**. Como nombre usa **{{PROJECT_NAME}}**.
4. Tu material está en `00 HUB/00 INBOX/Material del proyecto — {{PROJECT_NAME}}.md`: cópialo de ahí, no hace falta contestar de memoria.
5. **Si Claude empieza a escribir código o te pide instalar Python, NO estás en la skill.** Pulsa `Esc` y vuelve al punto 2.
6. Cuando termine, el brief queda en `00 HUB/00 INBOX/`. Dile a Claude: `Muévelo a 01 PROJECTS/ en su propia carpeta, con el mismo nombre.`
7. Abre Obsidian, busca el brief en `01 PROJECTS/{{PROJECT_NAME}}/` y léelo completo. Si falta el repo en `## Key Resources`, pídele a Claude que agregue `~/dev/{{REPO_NAME}}`.

### 0.3 Cierra la sesión del Setup

La sesión donde corriste el Setup instaló `/session-close` por primera vez (paso 0): esa skill sólo carga en sesiones que arrancan después de instalarla, así que en esa misma sesión todavía no funciona. Ciérrala a mano con el prompt del **APÉNDICE — CIERRE MANUAL**, al final de este brief.

Cuando termines la PARTE 0, cierra con `/session-close`.

---

<!-- sec:next-steps.conceptos -->
## PARTE 0.5 — CONCEPTOS E INVENTARIO (LÉELO UNA VEZ)

> **Por qué existe:** en la sesión pasamos rápido por mucha plomería. Ésta es la página de «teoría + inventario»: a la que vuelves cuando quieres entender *por qué* algo está conectado así, o *qué* quedó instalado. Léela completa una vez antes de la semana 1.

### Los 4 conceptos clave

#### 1. CLAUDE.md — el cerebro del sistema

No hay UN `CLAUDE.md`: hay una **cadena** que Claude lee solo al arrancar.

| Dónde | Para qué | Cuándo lo lee Claude |
|---|---|---|
| `~/.claude/CLAUDE.md` | **Router global + tu perfil.** Dónde está tu vault, quién eres, tus reglas por defecto. | En toda sesión, arranques donde arranques |
| `<vault>/CLAUDE.md` | **Reglas del vault.** Estructura PARA, seguridad, idioma. | En toda sesión que arranca en el vault |
| `~/dev/{{REPO_NAME}}/CLAUDE.md` | **Reglas del proyecto.** Qué datos maneja, qué se puede tocar, y el puente de vuelta a tu brief. | En toda sesión que arranca en el repo |

**La idea central:** cada vez que corriges a Claude, la regla va al `CLAUDE.md` que corresponde, y en la próxima sesión se queda. Al mes, Claude trabaja de verdad mejor para TI. **Regla de especificidad:** la corrección va en el `CLAUDE.md` MÁS específico que aplique — del proyecto, al del repo; de cómo tomas notas, al del vault; para todo (por ejemplo «háblame siempre de tú»), a `~/.claude/CLAUDE.md`.

#### 2. La ventana de contexto — tu memoria de trabajo

La ventana de contexto de Claude es limitada. Cuando se llena, **la calidad baja**: olvida lo del principio, confunde detalles, se contradice.

- **Hasta 50%:** trabaja tranquilo.
- **50%:** el punto ideal para cerrar. La barra de estado se pone ⚠ amarilla y suena un aviso.
- **70%:** de aquí no pases a mitad de una tarea. El umbral quedó en **75%** y la **compactación automática está apagada**: al 75% la barra se pone roja y compactas tú (`/session-close` y después `/clear`, o `/compact`).

Al llegar al umbral: `/session-close` y después `/clear` (lo más seguro), o `/compact` para resumir y seguir (más rápido, pero pierde detalle). Si no ves la barra, escribe `/context`.

#### 3. Skills — procedimientos reutilizables

Una skill es un procedimiento que Claude sigue cuando escribes `/nombre`. Escribe `/` en Claude Code y elige del autocompletado (basta parte del nombre, por ejemplo `/session`). **Cuándo crear una:** si le das a Claude las mismas instrucciones 3 veces o más, merece una skill: `/skill-create`.

#### 4. MCP — conectores con sistemas externos

MCP es la forma en que Claude Code habla con sistemas de afuera, más allá de tus archivos. Lo que tienes hoy:

{{#si correo=google}}
- **Correo, Drive y calendario:** en *Skills y config* conectaste los **Conectores de claude.ai** de Gmail, Google Drive y Google Calendar. Si alguno no quedó activo: claude.ai → **Configuración → Conectores**, ábrelo y completa el permiso; si la pestaña del navegador no se abre sola, copia la URL que te muestra Claude y pégala tú. Verifica con *«lista mis 3 correos más recientes»*.
{{/si}}
{{#si correo=microsoft}}
- **Correo y calendario:** son de Microsoft 365, y esa conexión queda para más adelante (todavía no hay un conector propio para Outlook). Por ahora, exporta a mano lo que necesites.
{{/si}}
{{#si correo=otro}}
- **Correo y calendario:** esa conexión queda para más adelante; dile al facilitador qué servicio usas y lo evaluamos.
{{/si}}
{{#si transcripcion=granola}}
- **Reuniones:** conectaste **Granola**; `/meeting-minutes` lee de ahí la transcripción.
{{/si}}
{{#si transcripcion=otra-mcp}}
- **Reuniones:** `/meeting-minutes` lee la transcripción desde tu herramienta, por su conexión MCP.
{{/si}}
{{#si transcripcion=pegado}}
- **Reuniones:** no hay conector; copias la transcripción y se la pegas a `/meeting-minutes`.
{{/si}}

Para agregar más conectores después, pídeselo a Claude y consúltalo antes en {{SUPPORT_CHANNEL}} si toca datos de tu trabajo. Acceso a bases de datos: siempre de sólo lectura por defecto.

### Dos lugares, dos tipos de sesión

- **Sesión de vault** (`cd "<ruta de tu vault>"` y `claude`): notas, briefs, gestión del proyecto, pensar, investigar.
- **Sesión de repo** (`cd ~/dev/{{REPO_NAME}}` y `claude`): datos, código, construir.

El repo vive en `~/dev/`, **fuera** del vault: si una carpeta tiene su propio `.git/`, va en `~/dev/`. Y tienes dos briefs que no se mezclan: el de tu **programa** (tu avance en el Club) y el de tu **proyecto** ({{PROJECT_NAME}}). Para abrir cualquiera, desde cualquier carpeta, en una ventana nueva: *«trabajemos en mi proyecto {{PROJECT_NAME}}»* — el router lo resuelve sin `cd`.

### Buenas prácticas — los 7 hábitos

1. **Cierra siempre con `/session-close`.** Sin excepciones: es el hábito que hace que el sistema se acumule.
2. **Planifica antes de construir.** Cualquier tarea que toque 2 archivos o más: modo plan (`Shift+Tab` hasta que la barra de abajo diga *plan*).
3. **Corrige a Claude en voz alta y guarda la corrección** en el `CLAUDE.md` que corresponde.
4. **Vigila el contexto.** Al 50%, cierra o compacta.
5. **Anota las lecciones.** Cada tropiezo o truco → una línea en `05 AI/CLAUDE CODE/resources/lessons.md`.
6. **Abre Claude Code todos los días, aunque sean 10 minutos.** En la semana 1 el hábito importa más que el resultado.
7. **Confía en la cadena de `CLAUDE.md`.** Si Claude está confundido, casi siempre falta o está mal un `CLAUDE.md`.

### Qué quedó instalado

**Archivos globales:**

| Ruta | Qué es |
|---|---|
| `~/.claude/CLAUDE.md` | Router global + tu perfil |
| `~/.claude/settings.json` | Permisos, sonido al terminar, auto-compactación al 75%, barra de estado y hooks |
| `~/.claude/statusline.sh` | La barra de estado con el % de contexto |
| `~/.claude/hooks/context-warn-prompt.sh` · `context-warn-precompact.sh` | El aviso desde el 50% y el hook que apaga la compactación automática |

**Archivos del vault:**

| Ruta | Qué es |
|---|---|
| `CLAUDE.md` | Las reglas del vault |
| `00 HUB/00 INBOX/Chuleta — Cheat Sheet.md` | Tu chuleta de referencia rápida |
| `Templates/Project Brief Template.md` | La plantilla de brief |
| `01 PROJECTS/AI Acceleration/{{NAME}}/` | El brief de tu programa |
| `01 PROJECTS/{{PROJECT_NAME}}/` | El brief de tu proyecto |
| `02 AREAS/{{AREA_NAME}}/` | Tu área y su mapa (MOC) |
| `05 AI/CLAUDE CODE/resources/` | Carpeta de lecciones — `lessons.md` se crea ahí con tu primera lección |

**Archivos del repo** (en `~/dev/{{REPO_NAME}}/`, fuera del vault):

| Ruta | Qué es |
|---|---|
| `CLAUDE.md` | Reglas del proyecto + el puente de vuelta a tu brief |
| `README.md` | La presentación del proyecto para personas |
| `.gitignore` | Evita subir datos crudos y secretos a GitHub |
| `data/raw/` · `data/working/` · `data/processed/` | Zonas de datos: crudos y de trabajo NO se suben; procesados sí |

### Qué hacer cuando algo se siente raro

- **Claude no sabe de tu proyecto** → el router de `~/.claude/CLAUDE.md` puede estar roto. En una ventana nueva, desde `cd ~`, pregúntale qué hay en tu INBOX: si no lo encuentra, pide ayuda en {{SUPPORT_CHANNEL}}.
- **Claude repite el mismo error** → la corrección no quedó guardada. Abre el `CLAUDE.md` que corresponde y verifica que la regla esté.
- **La sesión va lenta o Claude olvida cosas** → contexto lleno: `/session-close` y después `/clear`.
- **No aparece una skill** → abre una ventana nueva (las skills cargan en sesiones nuevas). Para ver los plugins: `claude plugin list` en la terminal.
- **Sale un error en la terminal** → cópialo completo, pégaselo a Claude y pregúntale *«¿qué es este error?»*.

---

<!-- sec:next-steps.obsidian -->
## PARTE 0.8 — SÁCALE MÁS A OBSIDIAN (CUANDO QUIERAS)

> **No es obligatorio.** Los cuatro ajustes que importan ya quedaron en el Setup. Esto es para cuando quieras la capacidad.

Todos se instalan igual: **Configuración → Complementos de la comunidad → Activar → Explorar → busca el nombre → Instalar → Habilitar.** Uno a la vez: pruébalo y vuelve por el siguiente.

| Complemento | Para qué sirve |
|---|---|
| **Dataview** | Consultas en vivo sobre el frontmatter de tus notas: «todos mis proyectos activos» en una tabla. El de mayor impacto. |
| **Tasks** | Tareas de verdad sobre las casillas `- [ ]`: fechas, prioridades y consultas como «lo que vence esta semana». |
| **Templater** | Plantillas que se llenan solas. En su configuración, «Template folder location» = `Templates/`. |
| **Calendar** + **Periodic Notes** | Notas diarias y semanales con plantilla, desde un calendario en la barra lateral. |

---

<!-- sec:next-steps.guia -->
## PARTE 0.9 — TU GUÍA DE USUARIO

> **Hazlo una vez, cuando termines la PARTE 0.** Genera un solo archivo con el mapa de *qué tienes y cómo encaja*. Complementa tu chuleta; no la reemplaza.

Pégalo en Claude Code, en tu vault:

```
Genera mi Guía de Usuario en `Guía de Usuario — {{NAME}}.md`, en la raíz de mi vault. Lee lo que REALMENTE está instalado y configurado — no inventes. Tres secciones cortas:
- A — Mi vault: la estructura PARA, la cadena de CLAUDE.md (global → vault → repo) y dónde vive cada cosa (vault = conocimiento, ~/dev/ = repos de código).
- B — Claude Code: las skills y plugins que tengo, el monitor de contexto y el modo plan. Para los comandos, apunta a mi chuleta (00 HUB/00 INBOX/Chuleta — Cheat Sheet.md) en vez de copiarla.
- C — Mi proyecto (~/dev/{{REPO_NAME}}): sus 2 o 3 flujos y sus prompts de arranque.
Es un mapa, no un manual: mantenlo breve.
```

---

<!-- sec:next-steps.parte1 -->
## PARTE 1 — DESPUÉS DE LA SESIÓN: HOY, ESTA SEMANA, CHULETA, AYUDA <!-- parche:#7 -->

> **Meta:** meter datos reales en el repo, armar tu primer análisis y arrancar el ciclo de mejora.

### 1. Hoy (3 acciones chiquitas)

- [ ] **Abre tu vault y prueba el router.** `cd "<ruta de tu vault>"`, `claude`, y pregúntale *«¿qué archivos hay en mi INBOX?»*. Si responde sin que le des la ruta, el router funciona. Si no → pide ayuda en {{SUPPORT_CHANNEL}}.
- [ ] **Cierra la sesión del Setup** con el apéndice de cierre manual (PARTE 0.3). El hábito de cerrar empieza hoy.
- [ ] **Escribe la intención de mañana** en `## Next Actions` del brief de tu proyecto, una línea: «Mañana quiero ___».

### 2. Esta semana (5 cosas, en orden)

Una rampa hacia el uso real. No te saltes pasos: cada uno se apoya en el anterior.

1. {{HOMEWORK_1}}
2. {{HOMEWORK_2}}
3. {{HOMEWORK_3}}
4. {{HOMEWORK_4}}
5. {{HOMEWORK_5}}

> **Para tu PRÓXIMO proyecto** (uno nuevo, no éste): `/project-create` en una ventana nueva, igual que en la 0.2. No hace falta otro Setup: desde aquí el flujo es tuyo.

### 3. La chuleta — siempre en el mismo sitio

Tu chuleta vive exactamente aquí:

```
00 HUB/00 INBOX/Chuleta — Cheat Sheet.md
```

Ni en `05 AI/` ni en `03 REFERENCE/`. Fíjala en Obsidian. La creó el paso 12.5 del Setup; si no está, carga el Setup por ruta y pide sólo ese paso: `ejecuta el archivo <ruta del Setup> sólo el paso 12.5`. Tiene cómo arrancar una sesión, la frase del router, los comandos esenciales, los umbrales de contexto y el contrato de tarea.

### 4. Varias sesiones a la vez — `claude agents`

Vas a tener a menudo dos o más sesiones abiertas (una en el vault, otra en el repo). `claude agents` te las muestra todas y te deja saltar entre ellas:

- Escribe `claude agents` en la terminal: aparece la lista de tus sesiones.
- `↑` `↓` para elegir una; `→` para entrar.
- `←` vuelve a la lista — **sólo con el campo de texto vacío**. Si escribiste algo, bórralo primero: con texto en el campo, `←` no hace nada.
- ¿No sabes en qué sesión estás? Vuelve con `←` y mira la lista. Para volver a entrar otro día: `claude agents`.

Si prefieres algo más simple: {{#si os=windows}}otra ventana de Git Bash{{/si}}{{#no os=windows}}una pestaña nueva de la terminal{{/no}} por sesión, con `claude` en cada una. Las dos formas sirven; lo importante es no mezclar el trabajo del vault y el del repo en la misma sesión.

### 5. ¿Te trabaste? — dónde pedir ayuda

La ayuda va **por niveles**: empieza arriba y sube sólo si hace falta.

1. **Primero Claude.** Pégale el error completo, prueba `/systematic-debugging` y revisa la cadena de `CLAUDE.md`. Casi todo se resuelve aquí.
{{#si mentores=si}}
2. **Tu mentor; después, pide ayuda en {{SUPPORT_CHANNEL}}.** Para dudas del día a día, instalación o un rápido «¿esto es normal?». Muchas veces alguien ya pasó por lo mismo.
{{/si}}
{{#no mentores=si}}
2. **Pide ayuda en {{SUPPORT_CHANNEL}}.** Para dudas del día a día, instalación o un rápido «¿esto es normal?». Muchas veces alguien ya pasó por lo mismo, y una duda compartida se resuelve más rápido.
{{/no}}
3. **El facilitador, para bloqueos de infraestructura.** Una instalación que falla, un problema de acceso, un conector que no conecta o un router que no pasa la prueba: escribe de una vez, no quemes un día en plomería.

**Cuando pidas ayuda:** incluye el prompt que usaste, el error completo y lo que ya probaste. «No sirve» no es un mensaje de ayuda.

### 6. Al final de la semana 1 — cierra bien

```
/session-close
```

---

<!-- sec:next-steps.semana1 -->
## PARTE 1.5 — TU SEMANA 1

{{CASE_SPECIFIC_WEEK1}}

---

<!-- sec:next-steps.parte2 -->
## PARTE 2 — SEMANA 2: TUS HÁBITOS DIARIOS

### En la mañana: arranca el día

En una ventana nueva, desde cualquier carpeta:

```
Trabajemos en mi proyecto {{PROJECT_NAME}}. ¿Cuáles son mis Next Actions abiertas y qué es lo más importante para hoy? Si hay un Continuation Prompt, resúmeme dónde me quedé.
```

Y una vez al día, `/inbox-clear` para dejar el INBOX en cero.

### Durante el trabajo: modo plan

Para cualquier tarea que no sea trivial: `Shift+Tab` hasta que la barra de abajo diga *plan* → describe lo que quieres → revisa el plan → apruébalo.

### Antes de terminar: cierra siempre

```
/session-close
```

Actualiza el brief, registra lo que hiciste y deja el punto de retome para la próxima sesión. **Es el hábito más importante de todos.**

### Cada semana: revisa tu avance

```
Lee el brief de mi proyecto {{PROJECT_NAME}} y dame el avance de la semana:
1. ¿Qué hitos se completaron?
2. ¿Qué está en curso?
3. ¿Qué está bloqueado y por quién?
4. ¿En qué me enfoco la semana que viene?
5. ¿Vamos a tiempo con las fechas de los hitos?
```

---

<!-- sec:next-steps.parte3 -->
## PARTE 3 — FLUJOS Y PROMPTS DE TU PROYECTO

{{CASE_SPECIFIC_WORKFLOWS}}

---

<!-- sec:next-steps.parte4 -->
## PARTE 4 — PROMPTS GENERALES

### Investigar un tema

```
Investiga [tema] con búsqueda web. Dame un resumen estructurado con las fuentes (enlaces), qué tan confiable es cada una y 3 recomendaciones para mi área. Guárdalo en 00 HUB/00 INBOX/.
```

### Tomar una decisión

```
Tengo que decidir: [DESCRIBE LA DECISIÓN]
Ayúdame a pensarlo con orden:
1. ¿Cuáles son las opciones? (al menos 3)
2. ¿Pros y contras de cada una?
3. ¿Cuál es el riesgo si elijo mal?
4. ¿Qué información me falta?
5. ¿Qué recomiendas y por qué?
Guárdalo como memo de decisión en 00 HUB/00 INBOX/.
```

### Analizar una hoja de cálculo

En una sesión de repo (`cd ~/dev/{{REPO_NAME}}` y `claude`), con el archivo copiado en `data/raw/`:

```
Lee el archivo [NOMBRE] en data/raw/. No lo modifiques: trabaja sobre una copia. Dime:
1. ¿Qué tiene? (columnas, cantidad de filas, rango de fechas)
2. Estadísticas de las columnas numéricas
3. Patrones, tendencias o anomalías
4. 3 preguntas que estos datos pueden responder
5. ¿Qué otros datos necesitaría cruzar con éste?
```

### Guardar tu trabajo en GitHub

En una sesión de repo, al terminar:

```
Haz commit de mis cambios con un mensaje claro en español y súbelos a GitHub (push). Antes, muéstrame qué archivos van y confirma que nada de data/raw/ ni data/working/ se sube.
```

### Crear una skill propia

```
/skill-create

Hago una y otra vez [DESCRIBE LA TAREA]. Ayúdame a crear una skill que la haga.
```

---

<!-- sec:next-steps.parte5 -->
## PARTE 5 — LAS SKILLS QUE YA TIENES

> Para ver todo lo que tienes: escribe `/` en Claude Code y recorre la lista.

### Esenciales (semana 1)

| Skill | Qué hace | Cómo se usa |
|---|---|---|
| **session-close** | Cierra la sesión: actualiza el brief, registra el trabajo y deja el punto de retome | `/session-close` |
| **project-create** | Crea un brief de proyecto con preguntas guiadas | `/project-create` |
| **inbox-clear** | Ordena tu INBOX; ejecuta sólo con tu aprobación | `/inbox-clear` |
| **retro** | Retrospectiva: qué funcionó, qué no y qué cambiar | `/retro` |
| **skill-create** | Crea tus propias skills con una conversación guiada | `/skill-create` |
| **meeting-minutes** | Minuta de una reunión{{#si transcripcion=granola}}, desde Granola{{/si}}{{#si transcripcion=otra-mcp}}, desde tu herramienta de transcripción{{/si}}{{#si transcripcion=pegado}}, desde la transcripción que pegas{{/si}} | `/meeting-minutes` |
| **context** (comando integrado de Claude Code, no es una skill) | Cuánto contexto llevas usado | `/context` |

### Planificar y construir (semana 2)

| Skill | Qué hace | Cómo se usa |
|---|---|---|
| **ce-plan** / **ce-work** | Arma un plan con investigación previa y lo ejecuta paso a paso | `/ce-plan [lo que quieres construir]` |
| **ce-brainstorm** | Explora y aterriza una idea antes de planificarla | `/ce-brainstorm` |
| **systematic-debugging** | Depuración ordenada cuando algo falla | `/systematic-debugging` |
| **verification-before-completion** | Verificar de verdad antes de dar algo por terminado | `/verification-before-completion` |
| **playground** | Visualizaciones HTML interactivas para explorar ideas | `/playground` |

**Cómo se instala un plugin nuevo** (siempre `<plugin>@<marketplace>`), en la terminal:

```bash
claude plugin marketplace add anthropics/claude-plugins-official   # sólo si no está configurado
claude plugin install feature-dev@claude-plugins-official
```

Dentro de Claude Code es igual con `/plugin install <plugin>@<marketplace>` y después `/reload-plugins`. `claude /install-plugin …` y `claude plugins add …` **no existen**: si los ves en una guía vieja, ignóralos.

---

<!-- sec:next-steps.parte6 -->
## PARTE 6 — EL CICLO DE MEJORA

Es el concepto más importante: lo que separa a quien usa Claude Code de verdad del resto.

```
1. Trabajas con Claude Code
2. Claude se equivoca → lo corriges
3. Le dices: "Actualiza el CLAUDE.md para que esto no vuelva a pasar"
4. La próxima sesión lee el CLAUDE.md actualizado
5. El error no se repite
6. Semanas después, el CLAUDE.md acumula lo que sabes
```

Cada vez que Claude haga algo mal:

```
Eso no está bien. [Qué estuvo mal y cuál es la forma correcta.]
Ahora actualiza el CLAUDE.md con una regla que evite este error en el futuro.
```

### Ejemplos de correcciones para tu proyecto

{{CASE_SPECIFIC_CORRECTIONS}}

---

<!-- sec:next-steps.parte7 -->
## PARTE 7 — MAPA DE PROGRESO

{{CASE_SPECIFIC_MILESTONES}}

---

<!-- sec:next-steps.anexo -->
## ANEXO — TARJETA DE REFERENCIA RÁPIDA

> **Dos lugares, una regla.** El **conocimiento** (notas, briefs, gestión del proyecto) vive en el vault. El **código** vive en `~/dev/{{REPO_NAME}}`, **fuera del vault**. La prueba es mecánica: si tiene su propio `.git/`, va en `~/dev/`.

{{#si os=windows}}
```bash
# Notas, proyectos, pensar (en Git Bash, una línea a la vez):
cd "<ruta de tu vault>"
claude

# Código y datos:
cd ~/dev/{{REPO_NAME}}
claude
```

En el Explorador de archivos, la carpeta del repo es `C:\Users\<tu usuario>\dev\{{REPO_NAME}}`.
{{/si}}
{{#no os=windows}}
```bash
cd "<ruta de tu vault>" && claude     # notas, proyectos, pensar
cd ~/dev/{{REPO_NAME}} && claude       # código y datos
```
{{/no}}

En GitHub: `github.com/{{GITHUB_OWNER}}/{{REPO_NAME}}`.

**El flujo de una sesión:**

```
1. Arranque: Claude lee los CLAUDE.md solo
2. Retome: "Trabajemos en mi proyecto {{PROJECT_NAME}}. ¿Dónde me quedé?"
3. Plan: Shift+Tab hasta modo plan → describe la tarea → revisa el plan → apruébalo
4. Trabajo: ejecuta el plan
5. Cierre: /session-close
```

**Cuando te trabes:**

```
/systematic-debugging

Estoy trabado en: [el problema]
Lo que ya probé: [lo que intentaste]
Lo que esperaba: [lo que debió pasar]
```

---

<!-- sec:next-steps.cierre_manual -->
## APÉNDICE — CIERRE MANUAL DE LA SESIÓN DEL SETUP

> **Cuándo se usa:** en la sesión donde corriste el Setup: ahí se instaló `/session-close` por primera vez (paso 0), y la skill sólo carga en sesiones que arrancan después de instalarla, así que esa misma sesión se cierra a mano. Pega esto **en esa misma sesión**:

```
Cierra esta sesión a mano. No invoques /session-close: está instalada, pero en esta sesión todavía no carga. Haz los cambios directo:
1. Abre 01 PROJECTS/AI Acceleration/{{NAME}}/{{PROGRAM_BRIEF_TITLE}}.md
2. Al principio de la sección ## Next Actions, agrega (o reemplaza) un bloque ### Continuation Prompt con:
   - la fecha de hoy
   - qué hicimos: el Setup de {{NAME}} (vault, configuración de Claude Code, repo ~/dev/{{REPO_NAME}} en GitHub, briefs)
   - por dónde sigo: la PARTE 0 de mi Next Steps Brief — {{NAME}}
   - los archivos que tocamos en esta sesión
3. Agrega una fila a ## Log: «Setup de la Fase 0 completo: vault, Claude Code y repo en GitHub».
4. Muéstrame el bloque y la fila antes de guardar.
```

---

<!-- sec:next-steps.ultimo -->
## ÚLTIMO PASO — GUARDA ESTE BRIEF DONDE LO ENCUENTRES

> Hazlo apenas recibas este documento.

1. Déjalo en tu vault como `00 HUB/00 INBOX/Next Steps Brief — {{NAME}}.md` (si lo tienes en Descargas, pídele a Claude que lo mueva ahí).
2. En Obsidian, abre `00 HUB/00 INBOX/` y confirma que ves los dos: `Next Steps Brief — {{NAME}}.md` y `Chuleta — Cheat Sheet.md`.
3. Fíjalos los dos.

Si la chuleta no está, regenérala con el paso 12.5 del Setup. Cuando corras `/inbox-clear`, este brief puede quedarse fijado o moverse junto al brief de tu programa: lo importante es que sepas dónde está.
