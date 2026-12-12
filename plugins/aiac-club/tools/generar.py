#!/usr/bin/env python3
"""Generador determinista de materiales AIAC (camino en español) desde plantillas/.

Exit: 0 ok · 1 defecto de contenido · 2 no pudo correr. Sólo stdlib, Python 3.9+.
Subcomandos: render · participante · nombres · validar. Ver references/prep-phase0.md Step 5.0.
"""
from __future__ import annotations

import argparse, json, re, sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLANTILLAS = ROOT / "plantillas"

CLAVES = {
    "os": {"mac", "windows", "linux"},
    "formato": {"solo", "grupo"},
    "mentores": {"si", "no"},
    "transcripcion": {"granola", "otra-mcp", "pegado"},
    "correo": {"google", "microsoft", "otro"},
    "destino": {"participante", "kit"},
}
META = {"idioma": {"es", "en"}, "registro": {"tuteo", "voseo"}}

NOMBRES = {
    "setup": "Claude Code Setup Prompt — {NAME}.md",
    "skills-config": "Prompt — {NAME} Skills and Config Setup.md",
    "next-steps": "Next Steps Brief — {NAME}.md",
    "prevuelo": "Prompt de pre-vuelo — {NAME}.md",
    "prerrequisitos": "Prerrequisitos — {NAME}.md",
    "kit-supervivencia": "Kit de supervivencia — {NAME}.md",
    "vocabulario": "Vocabulario — {NAME}.md",
    "perfil": "perfil-aiac.md",
}
ORDEN_PARTICIPANTE = ["prevuelo", "setup", "skills-config", "next-steps", "kit-supervivencia", "vocabulario"]

# Lista A de references/register-sweep.md (se lee de ahí; esta copia es el respaldo SÓLO si el
# archivo no existe — si existe pero no se puede parsear, eso es NoPudoCorrer, nunca un respaldo silencioso).
VOSEO_FALLBACK = ("vos|tenés|podés|sabés|querés|necesitás|cargá|revisá|subí|bajá|mantenelos|pegalos|guardalos|"
                  "descargá|aceptalo|elegí|corré|mirá|dejá|fijate|acordate|decímelo|avisame|hacés|tendés|conseguís|"
                  "abrí|usá|tomá|generá|escribí|llená|trabajá|empezá|instalá|probá|agregá|armá|apuntá|chequeá|"
                  "nombrá|conectá|verificá|confirmá|pegá|dejalo|creame")

# Marca que render() estampa en cada archivo rendido. El post-condition (artifacts/) y los tests
# la importan de aquí: una sola constante, nunca una copia escrita a mano.
MARCA_PREFIJO = "<!-- GENERADO por aiac-club"

RE_MARCADOR = re.compile(r"\{\{([A-Z0-9_]+)\}\}")
RE_BLOQUE = re.compile(r"\{\{(#si|#no) ([a-z_]+)=([a-z-]+)\}\}|\{\{/(si|no)\}\}")
RE_BLOQUE_SUELTO = re.compile(r"\{\{[#/](si|no)\b")
RE_BLOQUE_LOOSE = re.compile(r"\{\{[#/][^{}]*\}\}")
RE_BLOQUE_OK = re.compile(r"^\{\{(?:#(?:si|no) [a-z_]+=[a-z-]+|/(?:si|no))\}\}$")
RE_ANCLA = re.compile(r"[ \t]*<!-- (sec|parche):[^>]*-->")
RE_SECCION_PERFIL = re.compile(r"^## ([A-Z0-9_]+)\s*$")
RE_SEC_ID = re.compile(r"<!-- sec:([^ \n>]+) -->")
RE_PARCHE_ID = re.compile(r"<!-- parche:([^ \n>]+) -->")
# Una línea que contiene ÚNICAMENTE un tag de bloque o un ancla se come su propio salto de línea
# (y la indentación que la precede) — no deja líneas en blanco huérfanas en la salida.
RE_LINEA_TAG = re.compile(
    r"^[ \t]*(\{\{#(?:si|no) [a-z_]+=[a-z-]+\}\}|\{\{/(?:si|no)\}\}|<!-- (?:sec|parche):[^\n>]*-->)[ \t]*\n",
    re.M,
)


class DefectoContenido(Exception):
    pass


class NoPudoCorrer(Exception):
    pass


@dataclass
class Perfil:
    meta: dict = field(default_factory=dict)
    valores: dict = field(default_factory=dict)
    secciones: list = field(default_factory=list)  # nombres de las secciones «## MARCADOR», en orden


def _voseo_regex() -> re.Pattern:
    sweep = ROOT / "references" / "register-sweep.md"
    if not sweep.exists():
        lista = VOSEO_FALLBACK
    else:
        m = re.search(r'### A\..*?grep -rinoE "\\b\(([^)]*)\)\\b"', _leer(sweep), re.S)
        if not m:
            raise NoPudoCorrer("no pude extraer la lista A (voseo) de references/register-sweep.md")
        lista = m.group(1)
    return re.compile(r"\b(" + lista + r")\b", re.I)


def _comer_lineas_de_tags(src: str) -> str:
    return RE_LINEA_TAG.sub(r"\1", src)


def _chequear_bloques_malformados(src: str) -> None:
    for m in RE_BLOQUE_LOOSE.finditer(src):
        if not RE_BLOQUE_OK.match(m.group(0)):
            raise DefectoContenido(f"bloque condicional malformado: {m.group(0)}")


def _validar_marcador_shell(nombre: str, valor: str) -> None:
    if nombre in {"NAME", "NAME_FULL", "EMAIL"} and re.search(r'[$`"\\\r\n]', valor):
        raise DefectoContenido(f"{nombre} inválido: no admite $, acento grave, comillas dobles, "
                               "barra inversa ni saltos de línea en comandos de shell")
    # M15: these become folder and file names in the participant's vault (01 PROJECTS/<X>/,
    # 02 AREAS/<X>/<X>.md): no path separators, no «..», no line breaks or control characters.
    if nombre in {"PROJECT_NAME", "AREA_NAME", "PROGRAM_BRIEF_TITLE"} and (
            re.search(r'[/\\\x00-\x1f\x7f-\x9f]', valor) or ".." in valor or valor.strip() == "."):
        raise DefectoContenido(f"{nombre} inválido: se usa como nombre de carpeta y de archivo; no admite «/», "
                               "«\\», «..» ni saltos de línea o caracteres de control")
    if nombre == "SUPPORT_CHANNEL" and re.search(r"[\x00-\x1f\x7f-\x9f]", valor):
        raise DefectoContenido("SUPPORT_CHANNEL inválido: va en una sola línea, sin saltos de línea ni caracteres de control")
    if nombre == "NAME" and re.search(r"[';|&<>\x00-\x1f\x7f-\x9f]", valor):
        raise DefectoContenido("NAME inválido: no admite comillas simples, ;, |, &, <, > "
                               "ni caracteres de control en comandos de shell")


def parse_perfil(texto: str) -> Perfil:
    texto = texto.replace("\r\n", "\n")
    lineas = texto.split("\n")
    if not lineas or lineas[0].strip() != "---":
        raise NoPudoCorrer("el perfil no empieza con frontmatter (---)")
    try:
        fin = lineas.index("---", 1)
    except ValueError:
        raise NoPudoCorrer("frontmatter del perfil sin cierre (---)")
    p = Perfil()
    meta_vistas, valor_vistas = set(), set()
    for n, ln in enumerate(lineas[1:fin], start=2):
        if not ln.strip() or ln.lstrip().startswith("#"):
            continue
        if ":" not in ln:
            raise NoPudoCorrer(f"perfil línea {n}: se esperaba 'clave: valor'")
        k, v = ln.split(":", 1)
        k, v = k.strip(), v.strip()
        if len(v) >= 2 and v[0] == v[-1] == '"':
            v = v[1:-1]
        if re.fullmatch(r"[A-Z0-9_]+", k):
            if k in valor_vistas:
                raise DefectoContenido(f"perfil: clave duplicada '{k}'")
            valor_vistas.add(k)
            p.valores[k] = v
        elif k in CLAVES or k in META:
            if k in meta_vistas:
                raise DefectoContenido(f"perfil: clave duplicada '{k}'")
            meta_vistas.add(k)
            permitidos = CLAVES.get(k) or META[k]
            if v and v not in permitidos:
                raise DefectoContenido(f"perfil: '{k}: {v}' no es uno de {sorted(permitidos)}")
            p.meta[k] = v
        else:
            raise DefectoContenido(f"perfil: clave desconocida '{k}'")
    actual, buf = None, []
    for ln in lineas[fin + 1:]:
        m = RE_SECCION_PERFIL.match(ln)
        if m:
            if actual:
                p.valores[actual] = "\n".join(buf).strip("\n")
            nombre_seccion = m.group(1)
            if nombre_seccion in valor_vistas:
                raise DefectoContenido(f"perfil: clave duplicada '{nombre_seccion}'")
            valor_vistas.add(nombre_seccion)
            p.secciones.append(nombre_seccion)
            actual, buf = nombre_seccion, []
            continue
        if ln.startswith("## "):
            raise NoPudoCorrer(f"perfil: '{ln.strip()}' no es un marcador; dentro de una sección usa ###")
        if actual is None:
            if ln.strip() and not ln.startswith("# "):
                raise NoPudoCorrer("perfil: texto antes de la primera sección ## MARCADOR")
            continue
        buf.append(ln)
    if actual:
        p.valores[actual] = "\n".join(buf).strip("\n")
    return p


def _resolver_bloques(src: str, meta: dict) -> str:
    _chequear_bloques_malformados(src)
    out, pila, pos = [], [], 0  # pila: (tipo, activo_del_padre, activo)
    activo = True
    for m in RE_BLOQUE.finditer(src):
        if activo:
            out.append(src[pos:m.start()])
        pos = m.end()
        if m.group(1):
            tipo, clave, valor = m.group(1)[1:], m.group(2), m.group(3)
            if clave not in CLAVES:
                raise DefectoContenido(f"clave condicional desconocida '{clave}'")
            if valor not in CLAVES[clave]:
                raise DefectoContenido(f"valor '{valor}' no admitido para '{clave}'")
            if len(pila) >= 2:
                raise DefectoContenido("anidación de bloques mayor que 2")
            if clave not in meta or not meta[clave]:
                raise DefectoContenido(f"el perfil no define '{clave}', que usa un bloque condicional")
            cumple = meta[clave] == valor
            pila.append((tipo, activo))
            activo = activo and (cumple if tipo == "si" else not cumple)
        else:
            cierre = m.group(4)
            if not pila:
                raise DefectoContenido(f"{{{{/{cierre}}}}} sin apertura")
            tipo, padre = pila.pop()
            if tipo != cierre:
                raise DefectoContenido(f"bloque #{tipo} cerrado con /{cierre}")
            activo = padre
    if pila:
        raise DefectoContenido(f"bloque #{pila[-1][0]} sin cierre")
    out.append(src[pos:])
    return "".join(out)


def render(texto_fuente: str, perfil: Perfil, dicc: dict, fuente: str, version: str) -> str:
    src = texto_fuente.replace("\r\n", "\n")
    src = _comer_lineas_de_tags(src)
    for nombre in RE_MARCADOR.findall(src):
        if nombre not in dicc:
            raise DefectoContenido(f"marcador no declarado en _parametros.json: {nombre}")
    # T7 fix round 1/5 (M7): un «## MAYÚSCULAS» dentro de una sección abre una sección nueva y
    # trunca la anterior en silencio; si no es un marcador declarado, es un defecto del perfil.
    for nombre in perfil.secciones:
        if nombre not in dicc:
            raise DefectoContenido(f"perfil: la sección '## {nombre}' no es un marcador declarado en "
                                   "_parametros.json; dentro de una sección usa ###")
    src = _resolver_bloques(src, perfil.meta)
    runtime = {k for k, v in dicc.items() if v.get("origen") == "runtime"}
    aplica_voseo = perfil.meta.get("idioma", "es") == "es" and perfil.meta.get("registro", "tuteo") == "tuteo"
    patron_voseo = _voseo_regex() if aplica_voseo else None

    def sustituir(m: re.Match) -> str:
        nombre = m.group(1)
        if nombre in runtime and nombre not in perfil.valores:
            return m.group(0)
        if nombre in perfil.valores:
            valor = perfil.valores[nombre]
            # T7 fix round 1/5 (C2): un requerido vacío rendía exit 0 («gh repo create /repo»).
            # Sólo cuenta si el marcador sobrevive a los bloques (llegamos acá = está en la salida).
            if not valor.strip() and dicc[nombre].get("requerido") and nombre not in runtime:
                raise DefectoContenido(f"marcador requerido vacío en el perfil: {nombre}")
            if nombre in {"REPO_NAME", "GITHUB_OWNER"}:
                if valor in {".", ".."} or not re.fullmatch(r"[A-Za-z0-9._-]+", valor):
                    raise DefectoContenido(f"{nombre} inválido: usa sólo letras ASCII, números, '.', '_' o '-'; "
                                           "no puede ser '.' ni '..'")
            _validar_marcador_shell(nombre, valor)
            if patron_voseo is not None:
                hits = sorted({h.lower() for h in patron_voseo.findall(valor)})
                if hits:
                    raise DefectoContenido(f"voseo en el valor del perfil {nombre}: {hits}")
            return valor
        if dicc[nombre].get("requerido"):
            raise DefectoContenido(f"marcador requerido sin valor en el perfil: {nombre}")
        return ""

    out = RE_MARCADOR.sub(sustituir, src)
    residuo = [n for n in RE_MARCADOR.findall(out) if n not in runtime]
    if residuo or RE_BLOQUE_SUELTO.search(out):
        raise DefectoContenido(f"residuo sin llenar en la salida: {sorted(set(residuo)) or 'bloque condicional'}")
    out = RE_ANCLA.sub("", out)
    if patron_voseo is not None:
        hits = sorted({h.lower() for h in patron_voseo.findall(out)})
        if hits:
            raise DefectoContenido(f"voseo en salida tuteo: {hits}")
    marca = (f"{MARCA_PREFIJO} plantillas/{fuente} v{version} — "
             f"no se edita a mano; se corrige la plantilla o el perfil -->\n")
    if out.startswith("---\n"):
        idx = out.find("\n---\n", 3)
        if idx == -1:
            raise DefectoContenido("frontmatter de salida sin cierre (---)")
        cierre = idx + 5
        out = out[:cierre] + marca + out[cierre:]
    else:
        out = marca + out
    return out.rstrip("\n") + "\n"


def _version() -> str:
    try:
        return json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
    except (OSError, KeyError, ValueError) as e:
        raise NoPudoCorrer(f"no pude leer la versión de plugin.json: {e}")


def _dicc(raiz: Path = PLANTILLAS) -> dict:
    try:
        return json.loads(_leer(raiz / "_parametros.json"))
    except ValueError as e:
        raise NoPudoCorrer(f"_parametros.json inválido: {e}")


def _parches(raiz: Path = PLANTILLAS) -> dict:
    try:
        return json.loads(_leer(raiz / "_parches.json"))
    except ValueError as e:
        raise NoPudoCorrer(f"_parches.json inválido: {e}")


def _leer(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as e:
        raise NoPudoCorrer(f"no pude leer {path}: {e}")


def _escribir(path: Path, texto: str) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(texto.encode("utf-8"))
    except OSError as e:
        raise NoPudoCorrer(f"no pude escribir {path}: {e}")


def participante(perfil_path: Path, out_dir: Path, con_prerrequisitos: bool = False) -> list:
    perfil = parse_perfil(_leer(perfil_path))
    idioma = perfil.meta.get("idioma", "")
    if idioma != "es":
        raise DefectoContenido(f"idioma '{idioma}': aiac-club sólo trae el camino en español "
                               "(idioma: es). El inglés no está en este pack: prepara esos materiales a mano.")
    if not perfil.meta.get("os"):
        raise DefectoContenido("el perfil no tiene 'os' (confírmalo con el participante antes de rendir)")
    nombre = perfil.valores.get("NAME")
    if not nombre:
        raise DefectoContenido("el perfil no tiene NAME")
    if re.search(r"[/\\:]", nombre) or nombre.startswith("."):
        raise DefectoContenido(f"NAME inválido para nombre de archivo: '{nombre}'")
    _validar_marcador_shell("NAME", nombre)
    dicc, version = _dicc(), _version()
    fuentes = (["prerrequisitos"] if con_prerrequisitos else []) + ORDEN_PARTICIPANTE
    rendidos = {}
    for f in fuentes:
        src = PLANTILLAS / f"{f}.es.md"
        rendidos[out_dir / NOMBRES[f].format(NAME=nombre)] = render(_leer(src), perfil, dicc, src.name, version)
    for path, texto in rendidos.items():  # sólo se escribe si todo rindió
        _escribir(path, texto)
    return list(rendidos)


def _secciones_por_id(txt: str) -> tuple:
    ms = list(RE_SEC_ID.finditer(txt))
    limites = [0] + [m.end() for m in ms]
    fines = [m.start() for m in ms] + [len(txt)]
    ids = [""] + [m.group(1) for m in ms]
    secciones = [txt[limites[i]:fines[i]] for i in range(len(ids))]
    return ids, secciones


def validar(raiz: Path = PLANTILLAS) -> list:
    defectos = []
    dicc = _dicc(raiz)
    parches = _parches(raiz)
    usados, fuentes = set(), sorted(raiz.glob("*.??.md"))
    for f in fuentes:
        txt = _leer(f)
        for n in RE_MARCADOR.findall(txt):
            usados.add(n)
            if n not in dicc:
                defectos.append(f"{f.name}: marcador no declarado {n}")
        try:
            meta_total = {k: sorted(v)[0] for k, v in CLAVES.items()}
            _resolver_bloques(txt, meta_total)
        except DefectoContenido as e:
            defectos.append(f"{f.name}: {e}")
        for pid in RE_PARCHE_ID.findall(txt):
            if pid not in parches:
                defectos.append(f"{f.name}: parche {pid} no declarado en _parches.json")
    for n in sorted(set(dicc) - usados):
        defectos.append(f"_parametros.json: {n} declarado y no usado")
    pares = {}
    for f in fuentes:
        pares.setdefault(f.name[:-6], {})[f.name[-5:-3]] = f
    for base, langs in pares.items():
        if len(langs) == 2:
            es_txt, en_txt = (_leer(langs[x]) for x in ("es", "en"))
            ids_es, secs_es = _secciones_por_id(es_txt)
            ids_en, secs_en = _secciones_por_id(en_txt)
            if ids_es != ids_en:
                defectos.append(f"{base}: paridad ES/EN de secciones rota")
                continue
            for sid, se, sn in zip(ids_es, secs_es, secs_en):
                etiqueta = f"sec:{sid}" if sid else "preámbulo"
                for patron, que in ((RE_MARCADOR.pattern, "marcadores"), (RE_BLOQUE.pattern, "bloques"),
                                    (RE_PARCHE_ID.pattern, "parches")):
                    ce, cn = Counter(re.findall(patron, se)), Counter(re.findall(patron, sn))
                    if ce != cn:
                        defectos.append(f"{base}: paridad ES/EN de {que} rota en {etiqueta}")
    for pid, info in parches.items():
        for fuente in info.get("fuentes", []):
            if fuente not in pares:
                defectos.append(f"_parches.json: parche {pid} referencia fuente inexistente '{fuente}'")
                continue
            for lang, f in pares[fuente].items():
                if f"<!-- parche:{pid} -->" not in _leer(f):
                    defectos.append(f"{f.name}: falta la marca del parche {pid}")
    return defectos


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Generador de materiales AIAC (español)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("render"); r.add_argument("fuente"); r.add_argument("--perfil", required=True); r.add_argument("--out", required=True)
    pa = sub.add_parser("participante"); pa.add_argument("--perfil", required=True); pa.add_argument("--out", required=True)
    pa.add_argument("--con-prerrequisitos", action="store_true")
    sub.add_parser("nombres"); sub.add_parser("validar")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "nombres":
            print(json.dumps(NOMBRES, ensure_ascii=False, indent=1))
        elif a.cmd == "validar":
            d = validar()
            for x in d:
                print(x, file=sys.stderr)
            return 1 if d else 0
        elif a.cmd == "render":
            src = Path(a.fuente) if Path(a.fuente).exists() else PLANTILLAS / a.fuente
            perfil = parse_perfil(_leer(Path(a.perfil)))
            if perfil.meta.get("idioma", "es") != "es":
                raise DefectoContenido("aiac-club sólo trae el camino en español (idioma: es). "
                                       "El inglés no está en este pack: prepara esos materiales a mano.")
            texto = render(_leer(src), perfil, _dicc(), src.name, _version())
            _escribir(Path(a.out), texto)
        elif a.cmd == "participante":
            for p in participante(Path(a.perfil), Path(a.out), a.con_prerrequisitos):
                print(p)
    except DefectoContenido as e:
        print(f"DEFECTO: {e}", file=sys.stderr); return 1
    except NoPudoCorrer as e:
        print(f"NO PUDO CORRER: {e}", file=sys.stderr); return 2
    except Exception as e:
        print(f"NO PUDO CORRER: {type(e).__name__}: {e}", file=sys.stderr); return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
