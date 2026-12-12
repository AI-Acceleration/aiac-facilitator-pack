---
# Perfil FICTICIO de prueba (Club, Mac, 1:1). Nunca datos reales en tests/.
os: mac
formato: solo
mentores: no
transcripcion: granola
correo: google
destino: participante
idioma: es
registro: tuteo
NAME: Beto
NAME_FULL: Beto Ensayo
EMAIL: beto.ensayo@localhost
GITHUB_OWNER: beto-ensayo
PROGRAM_BRIEF_TITLE: AI Acceleration Club - Beto Journey
PROJECT_NAME: Inventario de Repuestos
PROJECT_DESCRIPTION: Quiero saber qué repuestos del taller están por agotarse antes de que se acaben.
REPO_NAME: inventario-repuestos
AREA_NAME: Mantenimiento
SUPPORT_CHANNEL: el grupo de WhatsApp del Club
---

## HOMEWORK_1
Haz la PARTE 0 completa (arriba) y cierra con `/session-close`.

## HOMEWORK_2
Exporta el inventario actual a `data/raw/` y, en una sesión de repo (`cd ~/dev/inventario-repuestos && claude`), pídele a Claude un inventario de columnas. No le pidas alertas todavía.

## HOMEWORK_3
Pídele a Claude que te haga 5 preguntas sobre cómo se piden hoy los repuestos: quién pide, cada cuánto y cuánto tarda el proveedor.

## HOMEWORK_4
Pídele una primera lista de repuestos que se agotan en menos de 15 días, en `data/working/`, y compárala con lo que sabe el encargado de compras.

## HOMEWORK_5
Cada corrección, guárdala en el `CLAUDE.md` del repo. Cierra la semana con `/session-close`.

## CASE_SPECIFIC_WEEK1
### Lo que necesitas reunir
| Insumo | Dónde está | Formato |
|---|---|---|
| Inventario actual | la hoja de cálculo del taller | Excel |

### Día a día
- Día 1: exportar el inventario a `data/raw/`.
- Día 2: inventario de columnas.
- Día 3: primera lista de repuestos por agotarse.

## CASE_SPECIFIC_WORKFLOWS
### Flujo 1: Alerta semanal de repuestos
Cuándo: cada lunes. Se corre en `~/dev/inventario-repuestos`.

```
Lee el inventario más reciente de data/raw/ y dame los repuestos que se agotan en menos de 15 días, con su consumo semanal.
```

## CASE_SPECIFIC_CORRECTIONS
> «Eso no está bien porque el consumo se mide por semana, no por mes. Agrega esta regla al CLAUDE.md del repo.»

## CASE_SPECIFIC_MILESTONES
### Semana 1
- [ ] Inventario en `data/raw/`
- [ ] Primera lista de repuestos por agotarse

### Mes 1
- [ ] Alerta semanal corriendo cada lunes

## PERSON_CONTEXT
Beto Ensayo, jefe de mantenimiento en una organización ficticia. Controla el
inventario de repuestos del taller en una hoja de cálculo que nadie actualiza a tiempo.

## VAULT_AREA_FOLDERS
02 AREAS/Mantenimiento/

## VAULT_CLAUDE_MD_CAPABILITIES
- Analizar el inventario de repuestos y avisarme lo que está por agotarse.
- Redactar y revisar reportes del taller.

## REPO_SUBFOLDERS
data/raw/         — exportaciones del inventario (no se suben)
data/working/     — archivos intermedios (no se suben)
data/processed/   — inventario limpio (sí se sube)
scripts/          — scripts
docs/             — documentación

## README_CONTENT
# Inventario de Repuestos

Alerta temprana de repuestos por agotarse en el taller.

## PROJECT_CLAUDE_MD
# CLAUDE.md — Inventario de Repuestos

### Proyecto
Alerta temprana de repuestos por agotarse.

## PROJECT_BRIEF
### Outcome
Una lista semanal de los repuestos que se agotan en menos de 15 días.

### Why This Matters
- Si sale bien: menos paradas del taller por falta de piezas.
- Si se estanca: seguimos comprando de emergencia.

### Next Actions
- [ ] Exportar el inventario actual a `data/raw/`

### Lo que NO debe hacer
- No tocar el inventario maestro: trabajar sobre una copia.

## AREA_MOC
### Área
Mantenimiento del taller.

### Key People
- Encargado de compras — hace los pedidos
