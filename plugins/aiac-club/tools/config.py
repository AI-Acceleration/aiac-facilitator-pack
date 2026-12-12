#!/usr/bin/env python3
"""Configuración del facilitador para el plugin aiac-club.

Un solo archivo JSON por facilitador. Ruta, en este orden:
  1. la variable de entorno AIAC_CLUB_CONFIG
  2. ~/.config/aiac-club/config.json

Subcomandos (salida en stdout, errores en stderr):
  path                 imprime la ruta que se usaría y si existe
  get <clave>          imprime un valor (clave con puntos: vault.root, decks.es)
                       listas y objetos salen como JSON; cadena vacía = sin valor.
                       vault.root se resuelve así (nunca a través de un router
                       ~/CLAUDE.md): la clave de la config; si está vacía, la
                       variable AIAC_VAULT_ROOT; si no, la carpeta actual (donde se
                       abrió Claude Code) cuando contiene `00 HUB/` o `.obsidian/`.
                       Si nada de eso aplica imprime vacío y sale con 1: la skill
                       para y pregunta. Funciona aunque no exista el archivo.
  check [--need k ...] valida el archivo; con --need exige que esas claves
                       tengan valor
  pin                  compara starter_pack.{repo,tag,sha} con el pin escrito en
                       plantillas/ (deben coincidir)

Códigos de salida: 0 ok · 1 falta un valor o hay un desajuste · 2 no pudo correr
(archivo ausente, JSON roto, clave desconocida). Un 2 nunca es «sin valor».

Sólo biblioteca estándar; Python 3.9+.
"""
import json
import os
import re
import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1]
EXAMPLE = PLUGIN / "config.example.json"

# Claves conocidas y su valor por defecto (None = sin defecto: hay que llenarla).
DEFAULTS = {
    "vault.root": None,
    "vault.projects": "01 PROJECTS",
    "vault.inbox": "00 HUB/00 INBOX",
    "program.name": "AI Acceleration Club",
    "program.brief_path": "",
    "program.participant_root": "01 PROJECTS/AI Acceleration/AI Acceleration Phase0",
    "facilitator.name": None,
    "facilitator.email": None,
    "facilitator.signature": "",
    "google.config_dir": "",
    "google.gws_bin": "gws",
    "intake.sheet_id": "",
    "intake.range": "Intake!A:U",
    "feedback.form_url.es": "",
    "decks.es": [],
    "starter_pack.repo": "AI-Acceleration/cc-starter-pack",
    "starter_pack.tag": "v1.0.1",
    "starter_pack.sha": "a85d906849f1fbd200d0e44a59b0d1f24b450135",
    "recorder.default": "granola",
    "minutes.root": "03 REFERENCE/AIAC Minutes",
    "mail.send_command": "",
}


class NoPudo(Exception):
    pass


def ruta():
    env = os.environ.get("AIAC_CLUB_CONFIG", "").strip()
    if env:
        return Path(env).expanduser()
    return Path.home() / ".config" / "aiac-club" / "config.json"


def cargar(p=None):
    p = p or ruta()
    if not p.is_file():
        raise NoPudo(f"no existe {p}. Copia {EXAMPLE} ahí y llénalo (references/config.md).")
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise NoPudo(f"{p} no es JSON válido en UTF-8: {e}")


def valor(cfg, clave):
    if clave not in DEFAULTS:
        raise NoPudo(f"clave desconocida: {clave} (ver references/config.md)")
    d = DEFAULTS[clave]
    defecto = "" if d is None else d
    nodo = cfg
    for parte in clave.split("."):
        if not isinstance(nodo, dict) or parte not in nodo:
            return defecto
        nodo = nodo[parte]
    return defecto if vacio(nodo) else nodo


def es_vault(carpeta):
    return (carpeta / "00 HUB").is_dir() or (carpeta / ".obsidian").is_dir()


def vault_root(cfg):
    """vault.root: config → AIAC_VAULT_ROOT → cwd si parece un vault → '' (preguntar).
    Nunca se lee un router ~/CLAUDE.md para adivinarlo."""
    v = valor(cfg, "vault.root")
    if v:
        return v
    env = os.environ.get("AIAC_VAULT_ROOT", "").strip()
    if env:
        return env
    cwd = Path.cwd()
    return str(cwd) if es_vault(cwd) else ""


def vacio(v):
    return v in ("", None, []) or (isinstance(v, str) and not v.strip())


def pin_plantillas():
    """(repo, tag, sha) tal como aparecen en plantillas/setup.es.md."""
    texto = (PLUGIN / "plantillas" / "setup.es.md").read_text(encoding="utf-8")
    m_tag = re.search(r"git clone --depth 1 --branch (\S+) https://github\.com/([^\s]+?)\.git", texto)
    m_sha = re.search(r'git rev-parse HEAD\)" != "([0-9a-f]{40})"', texto)
    if not (m_tag and m_sha):
        raise NoPudo("no encontré el pin del paquete de inicio en plantillas/setup.es.md")
    return m_tag.group(2), m_tag.group(1), m_sha.group(1)


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    try:
        if cmd == "path":
            p = ruta()
            print(f"{p} ({'existe' if p.is_file() else 'NO existe'})")
            return 0 if p.is_file() else 1
        if cmd == "get" and rest == ["vault.root"]:
            try:
                cfg = cargar()
            except NoPudo:
                if ruta().is_file():
                    raise          # existe pero está roto: eso es exit 2, nunca un respaldo
                cfg = {}
            v = vault_root(cfg)
            print(v)
            return 0 if v else 1
        cfg = cargar()
        if cmd == "get":
            if len(rest) != 1:
                raise NoPudo("uso: config.py get <clave>")
            v = valor(cfg, rest[0])
            print(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
            return 0
        if cmd == "check":
            need = rest[1:] if rest[:1] == ["--need"] else []
            faltan = [k for k in need if vacio(vault_root(cfg) if k == "vault.root" else valor(cfg, k))]
            raiz = vault_root(cfg)
            if raiz and not Path(raiz).expanduser().is_dir():
                print(f"FALTA: vault.root apunta a {raiz}, que no es una carpeta", file=sys.stderr)
                return 1
            for k in faltan:
                print(f"FALTA: {k} (ver references/config.md)", file=sys.stderr)
            if faltan:
                return 1
            print(f"config ok: {ruta()}")
            return 0
        if cmd == "pin":
            repo, tag, sha = pin_plantillas()
            conf = (valor(cfg, "starter_pack.repo"), valor(cfg, "starter_pack.tag"),
                    valor(cfg, "starter_pack.sha"))
            if conf != (repo, tag, sha):
                print(f"DESAJUSTE: config {conf} ≠ plantillas {(repo, tag, sha)}. "
                      "Las plantillas son las que se envían: o vuelves la config al pin de "
                      "las plantillas, o actualizas el plugin.", file=sys.stderr)
                return 1
            print(f"pin ok: {repo}@{tag} = {sha[:7]}")
            return 0
        raise NoPudo(f"subcomando desconocido: {cmd}")
    except NoPudo as e:
        print(f"NO PUDO CORRER: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
