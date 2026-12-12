---
category: reference
name: "Vocabulario — {{NAME}}"
tags: [aiac, vocabulario, glosario]
---

# Vocabulario — {{NAME}}

<!-- sec:vocabulario.intro -->
## ANTES DE LA SESIÓN (5 MINUTOS)

> **Por qué:** en la sesión vamos rápido y vas a oír varias palabras técnicas. Si ya las conoces, todo fluye. No tienes que memorizar nada: léelas una vez, 24 horas antes.

---

<!-- sec:vocabulario.mapa -->
## EL MAPA, ANTES DEL GLOSARIO — CÓMO ENCAJAN LAS 3 PIEZAS

Antes de los términos sueltos, la foto completa. Todo lo que vamos a usar son **3 piezas**, y cada una tiene **un** trabajo. Con esta imagen clara, el resto de las palabras cae solo: casi toda la confusión al arrancar no viene de no saber qué significa una palabra, sino de no ver cómo se conectan las herramientas.

```
  ┌────────────────┐    ┌────────────────┐    ┌────────────────┐
  │  CLAUDE CODE   │    │ OBSIDIAN/VAULT │    │  GIT + GITHUB  │
  │  el que ACTÚA  │    │ donde VIVE tu  │    │  HISTORIAL +   │
  │                │    │  conocimiento  │    │    RESPALDO    │
  ├────────────────┤    ├────────────────┤    ├────────────────┤
  │ La IA en tu    │    │ Tus notas,     │    │ Guarda cada    │
  │ terminal: lee, │    │ proyectos y    │    │ versión de tu  │
  │ escribe y      │    │ briefs. La     │    │ código (en     │
  │ ejecuta sobre  │    │ fuente de la   │    │ ~/dev) y lo    │
  │ tus archivos.  │    │ verdad.        │    │ respalda.      │
  └────────────────┘    └────────────────┘    └────────────────┘
     trabajas CON   →   ...guarda lo que  →   ...y el CÓDIGO va
     Claude Code...      sabes en el vault     en ~/dev, con Git
```

**En una frase:** trabajas **con** Claude Code; lo que sabes y decides vive en tu **vault** (Obsidian); y el **código** vive aparte, en `~/dev/`, donde **Git** le guarda el historial y **GitHub** lo respalda en la nube. Claude *actúa* · el vault *guarda el conocimiento* · Git y GitHub son la *red de seguridad* del código.

**Dos lugares, una regla:** si una carpeta tiene su propio `.git/`, es un repo y va en `~/dev/`. Tu repo de este proyecto va a ser `~/dev/{{REPO_NAME}}`: fuera del vault, con un enlace desde tu brief.

---

<!-- sec:vocabulario.glosario -->
## GLOSARIO — LOS TÉRMINOS, UNO POR UNO

| Término | Qué es, en una línea |
|---|---|
| **Terminal** (o consola) | La ventana donde escribes comandos en texto, en vez de hacer clic. En Mac, «Terminal» o Ghostty; en Windows, Git Bash o PowerShell. |
| **Shell** | El programa que interpreta lo que escribes en la terminal (bash, zsh y PowerShell son shells). «Terminal» y «shell» se usan casi como sinónimos. |
| **CLI** | *Command-Line Interface*: una herramienta que se usa escribiendo comandos en la terminal. Claude Code es una CLI; `gh` también. |
| **Claude Code** | Claude corriendo en tu terminal, con acceso a tus archivos: lee, escribe, ejecuta comandos y construye cosas, no sólo conversa. |
| **Vault** | Tu carpeta de Obsidian, tu «segundo cerebro»: notas, proyectos, conocimiento. Es la fuente de la verdad de lo que sabes y de lo que estás haciendo. |
| **Repo** (repositorio) | Una carpeta de **código** con historial de Git. Vive en `~/dev/`, **fuera** del vault; el brief del proyecto, en el vault, apunta a él. Vault = conocimiento; repo = código. |
| **Git** | El sistema que guarda el historial de cambios de tu código: un «deshacer» infinito. |
| **GitHub** | El servicio en la nube donde se respaldan y se comparten los repos de Git. |
| **`gh`** | El programa de GitHub para la terminal. Con él Claude crea tu repo en GitHub. |
| **commit** | Guardar una «foto» de tus cambios en el historial de Git, con un mensaje que dice qué cambiaste. |
| **push** | Subir tus commits a GitHub. **pull** = bajar a tu computadora los cambios de la nube. |
| **branch** (rama) / **PR** | Una *branch* es una línea de trabajo paralela; un *PR* (pull request) propone juntar esa rama con la principal. En la Fase 0 casi no los tocamos: es sólo para que el término no te suene raro. |
| **CLAUDE.md** | El archivo de **instrucciones** que Claude lee solo al arrancar: quién eres, cómo trabajas y las reglas del proyecto. Cada corrección que le haces se guarda aquí, y así mejora con el tiempo. |
| **Skill** / **SKILL.md** | Un procedimiento empaquetado que Claude sigue paso a paso (por ejemplo, cerrar bien una sesión). Su archivo es el `SKILL.md`. CLAUDE.md = reglas; SKILL.md = un procedimiento. |
| **Comando con barra** | Lo que escribes con `/` al principio para llamar una skill, como `/session-close`. Se escribe dentro de Claude Code. |
| **MCP** | *Model Context Protocol*: el «enchufe» estándar que conecta a Claude con servicios externos (correo, calendario, grabador de reuniones) para que pueda usarlos. |
| **Modo plan** | Un modo en el que Claude primero te propone un plan y espera tu OK antes de tocar nada. Sirve para cualquier tarea que no sea trivial. |
| **Ventana de contexto** | La «memoria de trabajo» de Claude en una sesión. Es limitada: cuando se llena, conviene cerrar y compactar. Vas a ver una barra con el porcentaje. |
| **Brief** | La nota de un proyecto en tu vault: qué quieres lograr, las próximas acciones, lo que esperas de otros y la bitácora. Claude lo lee primero cada vez que retomas ese proyecto. |

> Eso es todo. Si alguno no te quedó claro, no importa: lo vemos en vivo.
