---
# Perfil FICTICIO de prueba (Club, Windows, grupo sin mentores). Nunca datos reales en tests/.
os: windows
formato: grupo
mentores: no
transcripcion: pegado
correo: microsoft
destino: participante
idioma: es
registro: tuteo
NAME: Ana
NAME_FULL: Ana Prueba
EMAIL: ana.prueba@localhost
GITHUB_OWNER: ana-prueba
PROGRAM_BRIEF_TITLE: AI Acceleration Club - Ana Journey
PROJECT_NAME: Conciliacion de Facturas
PROJECT_DESCRIPTION: Estoy armando una conciliación automática entre las facturas de proveedores y los pagos del banco.
REPO_NAME: conciliacion-facturas
AREA_NAME: Finanzas
SUPPORT_CHANNEL: el grupo de WhatsApp del Club
---

## HOMEWORK_1
Haz la PARTE 0 completa (arriba) y cierra con `/session-close`.

## HOMEWORK_2
Copia a `data/raw/` el extracto del banco y el listado de facturas de UNA semana, y en una sesión de repo (`cd ~/dev/conciliacion-facturas && claude`) pídele a Claude un inventario de columnas de los dos archivos. No le pidas la conciliación todavía.

## HOMEWORK_3
Pídele a Claude que te haga 5 preguntas sobre cómo concilias hoy: qué columna usas para cruzar, qué haces con los pagos parciales y quién aprueba las diferencias. Guarda las respuestas en `## Working Notes` del brief de tu proyecto.

## HOMEWORK_4
Pídele una primera conciliación de esa semana en `data/working/`, con tres estados: pagada, pendiente y con diferencia. Revisa a mano cinco facturas contra el banco.

## HOMEWORK_5
Cada error que encuentres, corrígelo en voz alta y pídele a Claude que agregue la regla al `CLAUDE.md` del repo. Cierra la semana con `/session-close`.

## CASE_SPECIFIC_WEEK1
### Lo que necesitas reunir
| Insumo | Dónde está | Formato |
|---|---|---|
| Extracto del banco de una semana | banca en línea | CSV |
| Listado de facturas por pagar | tu Excel de proveedores | Excel |

### Día a día
- Día 1: copiar los dos archivos a `data/raw/`.
- Día 2: inventario de columnas.
- Día 3: primera conciliación en `data/working/`.
- Día 4: revisar cinco facturas a mano.
- Día 5: guardar las reglas nuevas en el `CLAUDE.md` del repo.

## CASE_SPECIFIC_WORKFLOWS
### Flujo 1: Conciliación de la semana
Cuándo: cada lunes, con el extracto nuevo. Se corre en `~/dev/conciliacion-facturas`.

```
Lee el extracto y el listado de facturas más recientes de data/raw/. Crúzalos por número de factura y monto. Deja el resultado en data/working/ con tres estados: pagada, pendiente y con diferencia.
```

### Flujo 2: Resumen para el jefe de finanzas
Cuándo: después de la conciliación. Se corre en el vault.

```
Resume la conciliación de esta semana en cinco líneas para el jefe de finanzas: cuántas facturas pagadas, pendientes y con diferencia, y las tres diferencias más grandes.
```

## CASE_SPECIFIC_CORRECTIONS
> «Eso no está bien porque un pago parcial no es una diferencia: es una factura pendiente con saldo. Agrega esta regla al CLAUDE.md del repo.»

> «Eso no está bien porque los montos del banco vienen con coma decimal. Agrega esta regla al CLAUDE.md del repo.»

## CASE_SPECIFIC_MILESTONES
### Semana 1
- [ ] Datos de una semana en `data/raw/`
- [ ] Primera conciliación revisada a mano

### Mes 1
- [ ] Conciliación semanal en menos de 30 minutos

### Meses 2-3
- [ ] Conciliación de cuatro semanas seguidas sin diferencias sin explicar

## PERSON_CONTEXT
Ana Prueba, analista de finanzas en una distribuidora ficticia. Lleva la conciliación
de proveedores cada semana, a mano, en Excel. Su caso en el Club es automatizar esa
conciliación.

## VAULT_AREA_FOLDERS
02 AREAS/Finanzas/
02 AREAS/Salud/

## VAULT_CLAUDE_MD_CAPABILITIES
- Revisar y clasificar lo que entra al buzón (`00 HUB/00 INBOX/`).
- Convertir ideas en briefs de proyecto con resultado y próximas acciones.
- Analizar archivos de datos (CSV, Excel) de mi área de finanzas.
- Ayudarme a construir la conciliación de facturas, paso a paso.

## REPO_SUBFOLDERS
data/raw/         — extractos del banco y listados de facturas, tal como llegan (no se suben)
data/working/     — archivos intermedios (no se suben)
data/processed/   — conciliaciones limpias y finales (sí se suben)
scripts/          — scripts de lectura y cruce
reports/          — reportes generados
docs/             — documentación del proyecto

## README_CONTENT
# Conciliacion de Facturas

Cruce semanal entre las facturas de proveedores y los pagos del banco.

### Qué problema resuelve
Hoy la conciliación se hace a mano en Excel y toma medio día por semana.

### Cómo se usa
Se deja el extracto del banco y el listado de facturas en `data/raw/` y se pide a Claude la conciliación.

## PROJECT_CLAUDE_MD
# CLAUDE.md — Conciliacion de Facturas

### Proyecto
Cruce semanal entre facturas de proveedores y pagos del banco.

### Fuentes de datos
| Fuente | Qué trae | Formato |
|---|---|---|
| Extracto del banco | pagos de la semana | CSV |
| Listado de facturas | facturas por pagar | Excel |

### Reglas del proyecto
- Montos siempre con dos decimales.

## PROJECT_BRIEF
### Outcome
Una conciliación semanal que marca cada factura como pagada, pendiente o con diferencia, en menos de 30 minutos.

### Why This Matters
- Si sale bien: medio día por semana liberado.
- Si se estanca: sigo conciliando a mano y los errores se repiten.

### Next Actions
- [ ] Juntar el extracto del banco y el listado de facturas de una semana en `data/raw/`
- [ ] Pedirle a Claude un inventario de columnas de ambos archivos

### Key Resources
- Repo: `~/dev/conciliacion-facturas`

### Plan (Milestones)
| # | Milestone | Target | Status |
|---|---|---|---|
| 1 | Inventario de datos | Semana 1 | Pending |

## AREA_MOC
### Área
Finanzas: pagos, conciliaciones y reportes de la distribuidora.

### Key Systems
| System | Function |
|---|---|
| Banco en línea | extractos de pagos |

### Key People
- Jefe de finanzas — aprueba los pagos
