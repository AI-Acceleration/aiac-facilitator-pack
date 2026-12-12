---
category: reference
name: "Prerrequisitos — {{NAME}}"
tags: [aiac, prerrequisitos, instalacion]
---

# Prerrequisitos — {{NAME}}

<!-- sec:prerrequisitos.intro -->
## ANTES DE EMPEZAR

Hola, {{NAME}}. Antes de la sesión hay que instalar unas cuantas herramientas. Cada una cumple un papel en el sistema que vamos a montar juntos: abajo tienes para qué sirve cada una y, para cada paso, un prompt listo para pegar en Claude (claude.ai), que te guía en la instalación y te ayuda si algo falla.

**Hazlo en orden y con tiempo** — unos días antes de la sesión, no la noche anterior. Todo lo que quede instalado ahora es tiempo de sesión que usamos para construir.

> **Si te trabas en un comando:** copia **todo** lo que aparece en la terminal (el comando que escribiste, la respuesta y el error completo) y pégalo en la misma conversación de Claude. Claude lee la salida y te da el siguiente paso hasta que funcione. Tú eres los ojos y las manos; Claude es el cerebro.
{{#si os=windows}}

> **Es normal que Windows (SmartScreen) o el navegador te avisen** que una descarga es de un «editor desconocido» o un posible riesgo. Con estas aplicaciones es esperado: elige «Más información → Ejecutar de todas formas» o «Conservar». Si dudas, pégale el aviso a Claude y te confirma.
{{/si}}
{{#si os=mac}}

> **Es normal que macOS (Gatekeeper) o el navegador te avisen** que una descarga es de un «desarrollador no verificado». Con estas aplicaciones es esperado: clic derecho sobre la app → **Abrir**, o permítela en **Ajustes del Sistema → Privacidad y seguridad**. Si dudas, pégale el aviso a Claude y te confirma.
{{/si}}

**¿Tu computadora de trabajo la administra el departamento de TI?** Confirma con TI, antes de la sesión, que se puede instalar Claude Code, que `git push` a github.com está permitido y que nada bloquea las conexiones a `api.anthropic.com`. Si algo de eso está bloqueado, usa tu computadora personal: el vault y los proyectos son tuyos, y una máquina corporativa te la pueden borrar o quitar sin aviso.

**Red de la empresa:** si la red de tu empresa bloquea `claude.ai`, `github.com` u `obsidian.md`, pídele a TI que los permita.

{{#si os=windows}}
### Sólo Windows — cuatro cosas que ahorran horas

Esto es para leerlo, no para pegarlo en la terminal.

1. **Ten claro en qué ventana escribes.** Windows tiene tres y no son intercambiables:

   | Ventana | Para qué |
   |---|---|
   | **PowerShell** | Sólo para instalar Claude Code (paso 5) |
   | **Git Bash** | Todo lo demás. Viene con Git (paso 3) y se abre desde el menú Inicio |
   | **CMD** (la ventana `C:\>`) | Nada de esto. Si tus errores empiezan con `C:\>`, estás en la ventana equivocada |

2. **Para pegar en la terminal usa clic derecho** (o el clic de la rueda del mouse): `Ctrl+V` muchas veces no funciona con textos largos.
3. **En las rutas usa siempre `/`, nunca `\`**: `C:/Users/tu-usuario/...`. En Git Bash una `\` sin comillas desaparece y el comando falla sin avisar.
4. **Permisos de administrador:** los necesitas para instalar. Si Windows te pide una contraseña de administrador que no tienes, avísalo hoy en {{SUPPORT_CHANNEL}}, no el día de la sesión.

{{/si}}
---

<!-- sec:prerrequisitos.para_que -->
## PARA QUÉ SIRVE CADA COSA

| Herramienta | Para qué te sirve |
|---|---|
| **Claude** (plan de pago) | El asistente de IA. Es el cerebro de todo lo demás: Claude Code no funciona con el plan gratuito. |
| **Obsidian** | Tu «segundo cerebro»: la app donde viven tus notas, proyectos y todo lo que generes con IA, conectado entre sí. |
| **Git** | Registra cada cambio de tus archivos de código, para que nunca pierdas trabajo y puedas volver atrás. |
| **Cuenta de GitHub** | La nube donde se respalda ese código. Claude Code sube ahí tu proyecto. |
| **`gh`** (GitHub CLI) | El programa de GitHub para la terminal. Con él Claude **crea tu repo en GitHub** durante la sesión: sin `gh` con tu sesión iniciada, ese paso no se puede hacer. |
{{#si os=mac}}
| **Ghostty** | Una terminal moderna y limpia: la ventana donde vas a trabajar con Claude Code. |
{{/si}}
| **Claude Code** | Claude en tu terminal: lee tus archivos, escribe código, genera reportes y automatiza tareas. |
| **Python 3** | Varias skills lo usan por dentro para procesar archivos. Tú no vas a programar en Python. |
| **`jq`** | Una herramienta chiquita para leer JSON. La barra de contexto que montamos en la sesión depende de ella: sin `jq` la barra nunca aparece y no hay mensaje de error. |

---

<!-- sec:prerrequisitos.pasos -->
## LOS PASOS, EN ORDEN <!-- parche:#1 --> <!-- parche:D8 --> <!-- parche:#15 -->

{{#si os=windows}}
### Paso 1 — Tu plan de Claude

El mínimo es **Pro ($20/mes)**; si le vas a dar uso intenso, **Max ($100/mes)** te da mucho más margen y no te quedas corto a mitad de la sesión. Puedes empezar en Pro y subir después. **El plan gratuito no incluye Claude Code**: si te saltas este paso, nada de lo demás funciona.

Es manual: entra a claude.ai → **Settings → Billing** → elige **Pro** o **Max** → completa el pago.

### Paso 2 — Obsidian

Pega esto en claude.ai:

```
Necesito instalar Obsidian en mi PC con Windows. Guíame paso a paso:
1. Dime a qué página ir para descargarlo (obsidian.md).
2. Explícame cómo instalarlo.
3. Cuando esté instalado, sólo verifica que abre.
4. NO crees ningún vault: lo crea el pre-vuelo, más adelante.
Si algo falla, ayúdame a resolverlo.
```

### Paso 3 — Cuenta de GitHub y Git

**Primero la cuenta** (manual, 2 minutos): entra a https://github.com → **Sign up** → crea tu cuenta (es gratis) → confirma tu correo → anota tu nombre de usuario.
Pásale tu usuario al facilitador antes de la sesión.

**Después Git.** Trae también **Git Bash**, la ventana que vas a usar para todo. Pega esto en claude.ai:

```
Necesito instalar Git en mi PC con Windows. Guíame paso a paso:
1. Primero dime cómo verificar si ya lo tengo (git --version).
2. Si no lo tengo, el comando es: winget install --id Git.Git -e
   (acepta las opciones por defecto: así se instala Git Bash).
3. Después verifica en una ventana NUEVA de Git Bash con git --version.
Si algo falla, ayúdame a resolverlo.
```

### Paso 4 — `gh` y tu sesión en GitHub

Esto es **obligatorio**: con `gh` Claude crea tu repo en GitHub durante la sesión. Pega esto en claude.ai:

```
Necesito instalar GitHub CLI (gh) en mi PC con Windows e iniciar sesión. Guíame paso a paso:
1. El comando es: winget install --id GitHub.cli -e
   Si winget no funciona, dime cómo usar el instalador .msi de https://cli.github.com
2. Abre una ventana NUEVA de Git Bash y verifica con: gh --version
3. Inicia sesión con: gh auth login --hostname github.com --git-protocol https --web
   Me va a mostrar un código de un solo uso y abrir el navegador: explícame dónde pego el código y qué autorizo.
4. Verifica con: gh auth status
   Tiene que decir que hay sesión iniciada en github.com con mi usuario.
Si algo falla, ayúdame a resolverlo.
```

Si en tu computadora no se puede instalar `gh` (máquina corporativa sin permisos), pide ayuda en {{SUPPORT_CHANNEL}} **antes** de la sesión: sin `gh` no se puede crear tu repo.

### Paso 5 — Claude Code

Se instala en **PowerShell** (no en Git Bash ni en CMD). Pega esto en claude.ai:

```
Necesito instalar Claude Code (la herramienta de Anthropic para la terminal) en mi PC con Windows. Guíame paso a paso:
1. En PowerShell, el comando es: irm https://claude.ai/install.ps1 | iex
2. IMPORTANTE: lee conmigo lo que dice el instalador antes de cerrar la ventana. Puede terminar bien y aun así avisar que NO agregó C:\Users\<mi usuario>\.local\bin al PATH. Si lo dice, guíame para agregarlo y abrir una ventana NUEVA.
3. En una ventana nueva, verifica con: claude --version
   Si sale "'claude' no se reconoce", casi seguro es el PATH del punto 2: arréglalo antes que nada.
4. Guíame en el inicio de sesión con mi cuenta de Claude.
Si algo falla, ayúdame a diagnosticarlo.
```

### Paso 6 — Python 3

Pega esto en claude.ai:

```
Necesito instalar Python 3 en mi PC con Windows. Guíame paso a paso:
1. Primero dime cómo verificar si ya lo tengo: en Git Bash, py --version
2. Si no lo tengo, el comando es: winget install --id Python.Python.3.12 -e
3. Abre una ventana NUEVA y verifica con: py --version
   En Windows Python se llama con py. Si python3 abre la Microsoft Store, ignóralo: es un atajo de Windows, no Python.
Si algo falla, ayúdame a resolverlo.
```

### Paso 7 — jq

Pega esto en claude.ai:

```
Necesito instalar jq en mi PC con Windows. Guíame paso a paso:
1. El comando es: winget install --id jqlang.jq -e
2. Abre una ventana NUEVA para que se actualice el PATH.
3. Verifica con: jq --version
Si algo falla, ayúdame a resolverlo.
```

### Paso 8 — Tu herramienta de transcripción

Sigue la sección **«Transcripción de reuniones»**, más abajo.

### Paso 9 — Verificación final

Abre Git Bash, escribe `claude` y pega esto:

```
Verifica que tengo todo listo para la sesión. Corre cada comando y dime qué salió:
1. git --version
2. gh --version
3. gh auth status (tiene que decir que hay sesión iniciada en github.com)
4. py --version
5. jq --version
6. claude --version
Pregúntame si Obsidian abre (eso no lo puedes comprobar tú).
Al final dame una lista corta, una línea por herramienta, con LISTO o FALTA.
```

**Pega esa lista en {{SUPPORT_CHANNEL}}.** Es la señal de que llegaste: sin ella no sabemos dónde estás.
{{/si}}
{{#si os=mac}}
### Paso 1 — Tu plan de Claude

El mínimo es **Pro ($20/mes)**; si le vas a dar uso intenso, **Max ($100/mes)** te da mucho más margen y no te quedas corto a mitad de la sesión. Puedes empezar en Pro y subir después. **El plan gratuito no incluye Claude Code**: si te saltas este paso, nada de lo demás funciona.

Es manual: entra a claude.ai → **Settings → Billing** → elige **Pro** o **Max** → completa el pago.

### Paso 2 — Obsidian

Pega esto en claude.ai:

```
Necesito instalar Obsidian en mi Mac. Guíame paso a paso:
1. Dime a qué página ir para descargarlo (obsidian.md).
2. Explícame cómo instalarlo.
3. Cuando esté instalado, sólo verifica que abre.
4. NO crees ningún vault: lo crea el pre-vuelo, más adelante.
Si algo falla, ayúdame a resolverlo.
```

### Paso 3 — Ghostty (la terminal)

Pega esto en claude.ai:

```
Necesito instalar Ghostty en mi Mac. Es una aplicación de terminal. Guíame paso a paso:
1. Dime cómo descargarla (ghostty.org).
2. Instálala como cualquier app de Mac.
3. Ábrela y verifica que funciona.
Si algo falla, ayúdame a resolverlo.
```

Desde aquí, todo lo que diga «terminal» es Ghostty.

### Paso 4 — Cuenta de GitHub y Git

**Primero la cuenta** (manual, 2 minutos): entra a https://github.com → **Sign up** → crea tu cuenta (es gratis) → confirma tu correo → anota tu nombre de usuario.
Pásale tu usuario al facilitador antes de la sesión.

**Después Git.** Pega esto en claude.ai:

```
Necesito instalar Git en mi Mac. Guíame paso a paso:
1. Primero dime cómo verificar si ya lo tengo (git --version en la terminal).
2. Si no lo tengo, el comando es: xcode-select --install
   (instala las herramientas de línea de comandos de Apple; trae Git y también Python 3).
3. Verifica con git --version.
Si algo falla, ayúdame a resolverlo.
```

### Paso 5 — `gh` y tu sesión en GitHub

Esto es **obligatorio**: con `gh` Claude crea tu repo en GitHub durante la sesión. Pega esto en claude.ai:

```
Necesito instalar GitHub CLI (gh) en mi Mac e iniciar sesión. Guíame paso a paso:
1. Si tengo Homebrew (brew --version responde), el comando es: brew install gh
   Si no tengo Homebrew, dime cómo usar el instalador para macOS (.pkg) de https://cli.github.com
2. Verifica con: gh --version
3. Inicia sesión con: gh auth login --hostname github.com --git-protocol https --web
   Me va a mostrar un código de un solo uso y abrir el navegador: explícame dónde pego el código y qué autorizo.
4. Verifica con: gh auth status
   Tiene que decir que hay sesión iniciada en github.com con mi usuario.
Si algo falla, ayúdame a resolverlo.
```

Si en tu computadora no se puede instalar `gh` (máquina corporativa sin permisos), pide ayuda en {{SUPPORT_CHANNEL}} **antes** de la sesión: sin `gh` no se puede crear tu repo.

### Paso 6 — Claude Code

Abre Ghostty y pega esto en claude.ai:

```
Necesito instalar Claude Code (la herramienta de Anthropic para la terminal) en mi Mac. Guíame paso a paso:
1. Usa el instalador de Anthropic: curl -fsSL https://claude.ai/install.sh | bash
   (no necesita Homebrew ni sudo, y se actualiza solo).
2. Verifica con: claude --version
   Si dice que no encuentra el comando, ayúdame a confirmar que ~/.local/bin está en mi PATH.
3. Guíame en el inicio de sesión con mi cuenta de Claude.
Si algo falla, ayúdame a diagnosticarlo.
```

### Paso 7 — Python 3

Casi siempre ya quedó instalado con el paso 4. Pega esto en claude.ai:

```
Necesito comprobar que tengo Python 3 en mi Mac. Guíame:
1. En la terminal: python3 --version
2. Si responde con una versión 3.x, listo.
3. Si no responde, o me pide instalar las herramientas de desarrollo, acéptalo; si aun así no aparece, instálalo con brew install python (si tengo Homebrew) o con el instalador de https://www.python.org/downloads/
4. Vuelve a verificar con python3 --version
Si algo falla, ayúdame a resolverlo.
```

### Paso 8 — jq

Pega esto en claude.ai:

```
Necesito instalar jq en mi Mac. Guíame paso a paso:
1. Si tengo Homebrew (brew --version responde), el comando es: brew install jq
2. Si no tengo Homebrew: dime qué chip tengo (uname -m: arm64 = Apple Silicon, x86_64 = Intel), crea ~/.local/bin si no existe, descarga el binario que corresponda de https://github.com/jqlang/jq/releases/latest (jq-macos-arm64 o jq-macos-amd64) a ~/.local/bin/jq, hazlo ejecutable (chmod +x) y asegúrate de que ~/.local/bin está en mi PATH para siempre.
3. Verifica con: jq --version
Si algo falla, ayúdame a resolverlo.
```

### Paso 9 — Tu herramienta de transcripción

Sigue la sección **«Transcripción de reuniones»**, más abajo.

### Paso 10 — Verificación final

Abre Ghostty, escribe `claude` y pega esto:

```
Verifica que tengo todo listo para la sesión. Corre cada comando y dime qué salió:
1. git --version
2. gh --version
3. gh auth status (tiene que decir que hay sesión iniciada en github.com)
4. python3 --version
5. jq --version
6. claude --version
Pregúntame si Obsidian abre (eso no lo puedes comprobar tú).
Al final dame una lista corta, una línea por herramienta, con LISTO o FALTA.
```

**Pega esa lista en {{SUPPORT_CHANNEL}}.** Es la señal de que llegaste: sin ella no sabemos dónde estás.
{{/si}}
{{#si os=linux}}
### Paso 1 — Tu plan de Claude

El mínimo es **Pro ($20/mes)**; si le vas a dar uso intenso, **Max ($100/mes)** te da mucho más margen. **El plan gratuito no incluye Claude Code.** Es manual: claude.ai → **Settings → Billing** → **Pro** o **Max** → pago.

### Paso 2 — Obsidian

Descárgalo de https://obsidian.md (AppImage, .deb o Flatpak) y verifica que abre. **No crees ningún vault**: lo crea el pre-vuelo.

### Paso 3 — Cuenta de GitHub y Git

Crea tu cuenta en https://github.com (**Sign up**, gratis) y anota tu usuario. Después: `sudo apt install git` y verifica con `git --version`.

### Paso 4 — `gh` y tu sesión en GitHub

**Obligatorio.** `sudo apt install gh` (si tu distribución no lo trae, sigue https://github.com/cli/cli/blob/trunk/docs/install_linux.md). Después `gh auth login --hostname github.com --git-protocol https --web` y verifica con `gh auth status`.

### Paso 5 — Claude Code

`curl -fsSL https://claude.ai/install.sh | bash`, verifica con `claude --version` e inicia sesión.

### Paso 6 — Python 3

`sudo apt install python3` y verifica con `python3 --version`.

### Paso 7 — jq

`sudo apt install jq` y verifica con `jq --version`.

### Paso 8 — Tu herramienta de transcripción

Sigue la sección **«Transcripción de reuniones»**, más abajo.

### Paso 9 — Verificación final

En la terminal, `claude`, y pídele que corra `git --version`, `gh --version`, `gh auth status`, `python3 --version`, `jq --version` y `claude --version`, y que te dé una lista con LISTO o FALTA por herramienta. **Pega esa lista en {{SUPPORT_CHANNEL}}.**
{{/si}}

---

<!-- sec:prerrequisitos.transcripcion -->
## TRANSCRIPCIÓN DE REUNIONES

{{#si transcripcion=granola}}
**Granola** graba tus reuniones y genera transcripción y resumen. Para qué te sirve: que tus reuniones queden listas para procesar con Claude Code (con `/meeting-minutes`), sin tomar notas a mano.

Sirve cualquier correo: Gmail personal, Google Workspace o Microsoft. En la pantalla de entrada usa **«Continue with Google»** (o la de Microsoft), **no** el botón de SSO: ése es sólo para empresas y no lleva a ningún lado. Pega esto en claude.ai:

```
Necesito instalar Granola (granola.ai), un grabador de reuniones con IA. Guíame paso a paso:
1. Dime a qué página ir y cómo instalarlo en mi computadora.
2. Ayúdame a crear la cuenta con «Continue with Google» (no con SSO).
3. Conecta mi calendario y verifica que aparecen mis reuniones.
4. Probemos grabar 30 segundos y confirma que genera transcripción y resumen.
Si algo falla, ayúdame a diagnosticarlo.
```

Déjalo abierto durante la sesión para que la grabe.

Si ya usas otro grabador, avísame: sirve igual siempre que tenga conexión MCP que le entregue a Claude la transcripción completa (no sólo el resumen). Sin MCP también funciona, pero tendrías que copiar y pegar cada transcripción a mano cada vez que armes una minuta.
{{/si}}
{{#si transcripcion=otra-mcp}}
**Tu herramienta de transcripción** (la que ya usas) tiene conexión con Claude (MCP). Antes de la sesión comprueba que: (1) tienes la app instalada y con sesión iniciada, (2) tienes al menos una grabación de prueba, y (3) puedes ver la transcripción completa, no sólo el resumen. En la sesión la conectamos con Claude Code para usar `/meeting-minutes`.
{{/si}}
{{#si transcripcion=pegado}}
**No tienes que instalar nada.** Después de cada reunión copias la transcripción (la de Meet, Teams, Zoom o la herramienta que uses) y se la pegas a `/meeting-minutes`, que arma la minuta. Lo configuramos en la sesión.

Funciona, pero tiene un costo: ese copiar y pegar lo haces a mano cada vez, y con varias reuniones por semana se vuelve pesado. Si en algún momento quieres que Claude traiga las transcripciones solo, cualquier grabador con conexión MCP lo resuelve.
{{/si}}

---

<!-- sec:prerrequisitos.siguiente -->
## LO QUE SIGUE: EL PRE-VUELO <!-- parche:D1 --> <!-- parche:#14 -->

Cuando termines y mandes tu lista, te llegan tus materiales de la sesión. Con ellos viene el **pre-vuelo**: un prompt corto que pegas una sola vez en Claude Code. Claude crea tu vault, lo abres en Obsidian con **«Abrir carpeta como bóveda»**, mueve tu archivo del Setup a `00 HUB/00 INBOX` y comprueba todo lo de esta lista.
{{#si mentores=si}}
Lo haces con tu mentor, en una reunión corta antes de la sesión.
{{/si}}
{{#no mentores=si}}
Lo haces tú solo, apenas recibas los materiales; el facilitador revisa el resultado al comienzo de la sesión.
{{/no}}

Por eso **no crees tú ningún vault en Obsidian** ni muevas archivos a mano. Y en la sesión los prompts largos no se pegan: en Obsidian, clic derecho sobre el archivo → **Copiar ruta**, y en Claude Code: `ejecuta el archivo <ruta>`.

Si te trabas en cualquier paso, pide ayuda en {{SUPPORT_CHANNEL}} con el error completo. No quemes un día en una instalación: eso se destraba en minutos.
