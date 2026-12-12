import json, re, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import generar as g  # noqa: E402

DICC = {
    "NAME": {"requerido": True, "origen": "ficha", "descripcion": "nombre"},
    "PROJECT_BRIEF": {"requerido": True, "origen": "perfil", "descripcion": "brief"},
    "OPCIONAL": {"requerido": False, "origen": "perfil", "descripcion": "opcional"},
    "VAULT_PATH": {"requerido": False, "origen": "runtime", "descripcion": "lo llena el participante"},
}

PERFIL = """---
os: windows
formato: grupo
mentores: no
transcripcion: pegado
correo: google
destino: participante
idioma: es
registro: tuteo
NAME: Ana
---

## PROJECT_BRIEF
Línea con: dos puntos
# un título con almohadilla
---
```bash
echo hola
```
"""

def P(txt=PERFIL):
    return g.parse_perfil(txt)

def R(src, perfil=None, dicc=DICC):
    return g.render(src, perfil or P(), dicc, "prueba.es.md", "9.9.9")

class Render(unittest.TestCase):
    def test_sustituye_y_marca(self):
        out = R("Hola {{NAME}}\n")
        self.assertTrue(out.startswith(f"{g.MARCA_PREFIJO} plantillas/prueba.es.md v9.9.9"))
        self.assertIn("Hola Ana\n", out)

    def test_seccion_con_markdown_dificil_es_literal(self):
        out = R("{{PROJECT_BRIEF}}\n")
        self.assertIn("Línea con: dos puntos\n# un título con almohadilla\n---\n```bash\necho hola\n```", out)

    def test_runtime_sobrevive_y_obsidian_sobrevive(self):
        out = R("cd {{VAULT_PATH}} · # {{title}} · {{date}}\n")
        self.assertIn("cd {{VAULT_PATH}} · # {{title}} · {{date}}", out)

    def test_si_y_no(self):
        src = "{{#si os=windows}}WIN{{/si}}{{#no os=windows}}MAC{{/no}}\n"
        self.assertIn("WIN", R(src)); self.assertNotIn("MAC", R(src))

    def test_anidado_dos_niveles(self):
        src = "{{#si formato=grupo}}G{{#si mentores=no}}SM{{/si}}{{/si}}\n"
        self.assertIn("GSM", R(src))

    def test_anidado_tres_niveles_falla(self):
        src = "{{#si os=windows}}{{#si formato=grupo}}{{#si mentores=no}}x{{/si}}{{/si}}{{/si}}\n"
        with self.assertRaises(g.DefectoContenido): R(src)

    def test_clave_o_valor_desconocido_falla(self):
        for src in ("{{#si color=rojo}}x{{/si}}\n", "{{#si os=beos}}x{{/si}}\n"):
            with self.assertRaises(g.DefectoContenido): R(src)

    def test_bloque_desbalanceado_falla(self):
        for src in ("{{#si os=mac}}x\n", "x{{/si}}\n", "{{#si os=mac}}x{{/no}}\n"):
            with self.assertRaises(g.DefectoContenido): R(src)

    def test_bloque_malformado_falla(self):
        for src in ("{{#si OS=mac}}x{{/si}}\n", "{{#si os = mac}}x{{/si}}\n"):
            with self.assertRaises(g.DefectoContenido): R(src)

    def test_marcador_no_declarado_falla(self):
        with self.assertRaises(g.DefectoContenido): R("{{NO_EXISTE}}\n")

    def test_requerido_ausente_falla_y_opcional_vacio(self):
        perfil = P(PERFIL.replace("NAME: Ana\n", ""))
        with self.assertRaises(g.DefectoContenido): R("{{NAME}}\n", perfil)
        self.assertIn("[]", R("[{{OPCIONAL}}]\n"))

    def test_requerido_vacio_falla_y_nombra_el_marcador(self):  # T7 round 1/5: C2
        for vacio in ('NAME: ""', "NAME:", 'NAME: "   "'):
            perfil = P(PERFIL.replace("NAME: Ana", vacio))
            with self.assertRaises(g.DefectoContenido) as cm: R("gh repo create {{NAME}}/repo\n", perfil)
            self.assertIn("NAME", str(cm.exception))

    def test_requerido_vacio_fuera_de_la_salida_no_falla(self):  # C2: sólo si aparece en el texto
        perfil = P(PERFIL.replace("NAME: Ana", 'NAME: ""'))
        out = R("{{#si os=mac}}{{NAME}}{{/si}}fin\n", perfil)
        self.assertIn("fin", out)

    def test_opcional_vacio_explicito_pasa(self):  # C2: requerido false admite ""
        perfil = P(PERFIL.replace("NAME: Ana", 'NAME: Ana\nOPCIONAL: ""'))
        self.assertIn("[]", R("[{{OPCIONAL}}]\n", perfil))

    def test_identidad_git_rechaza_caracteres_de_shell(self):
        for nombre in ("NAME_FULL", "EMAIL"):
            for valor in ('Ana $(id)', 'Ana `id`', 'Ana "Pérez"', 'Ana \\ Pérez',
                          'Ana\nPérez', 'Ana\rPérez'):
                with self.subTest(marcador=nombre, valor=valor):
                    perfil = P()
                    perfil.valores[nombre] = valor
                    with self.assertRaisesRegex(g.DefectoContenido, nombre):
                        R('{{' + nombre + '}}\n', perfil, g._dicc())

    def test_name_rechaza_caracteres_de_shell_y_control(self):
        valores = ['$(printf X)', 'Ana `printf X`', 'Ana "Pérez"', "Ana 'Pérez'",
                   'Ana \\ Pérez', 'Ana; printf X', 'Ana | cat', 'Ana & cat',
                   'Ana < archivo', 'Ana > archivo']
        valores += ['Ana' + chr(c) + 'Pérez' for c in (*range(32), *range(127, 160))]
        for valor in valores:
            with self.subTest(valor=valor):
                perfil = P()
                perfil.valores['NAME'] = valor
                with self.assertRaisesRegex(g.DefectoContenido, 'NAME'):
                    R('grep -F -- "Claude Code Setup Prompt — {{NAME}}"\n', perfil)

    def test_identificadores_github_rechazan_shell_y_rutas(self):
        for nombre in ("REPO_NAME", "GITHUB_OWNER"):
            for valor in ('x; rm -rf ~', '../x', '.', '..', 'owner/repo', 'repo\n'):
                with self.subTest(marcador=nombre, valor=valor):
                    perfil = P()
                    perfil.valores[nombre] = valor
                    with self.assertRaisesRegex(g.DefectoContenido, nombre):
                        R('{{' + nombre + '}}\n', perfil, g._dicc())

    def test_valores_shell_validos_rinden(self):
        for nombre_completo in ('Ana María Pérez', "Ana O'Neill"):
            with self.subTest(nombre=nombre_completo):
                perfil = P()
                perfil.valores.update(NAME_FULL=nombre_completo, EMAIL='ana.perez@localhost',
                                      GITHUB_OWNER='ana-prueba', REPO_NAME='conciliacion-facturas')
                out = R('git config --global user.name "{{NAME_FULL}}"\n'
                        'git config --global user.email "{{EMAIL}}"\n'
                        'gh repo create {{GITHUB_OWNER}}/{{REPO_NAME}}\n', perfil, g._dicc())
                self.assertIn(f'git config --global user.name "{nombre_completo}"', out)
                self.assertIn('git config --global user.email "ana.perez@localhost"', out)
                self.assertIn('gh repo create ana-prueba/conciliacion-facturas', out)
        for valor in ('repo.v1', 'repo_name', '.repo', '-repo'):
            with self.subTest(identificador=valor):
                perfil = P()
                perfil.valores.update(REPO_NAME=valor, GITHUB_OWNER=valor)
                self.assertIn(f'{valor}/{valor}', R('{{GITHUB_OWNER}}/{{REPO_NAME}}\n', perfil, g._dicc()))

    def test_seccion_mayuscula_no_declarada_falla(self):  # T7 round 1/5: M7
        perfil = P(PERFIL.replace("echo hola\n```\n", "echo hola\n```\n## OVERVIEW\nesto truncaba el brief\n"))
        with self.assertRaises(g.DefectoContenido) as cm: R("{{PROJECT_BRIEF}}\n", perfil)
        self.assertIn("OVERVIEW", str(cm.exception))

    def test_marcador_dentro_de_un_valor_es_residuo(self):
        perfil = P(PERFIL.replace("echo hola", "echo {{OTRO}}"))
        with self.assertRaises(g.DefectoContenido) as cm: R("{{PROJECT_BRIEF}}\n", perfil)
        self.assertIn("OTRO", str(cm.exception))

    def test_voseo_en_salida_tuteo_falla(self):
        with self.assertRaises(g.DefectoContenido): R("Instalá Obsidian\n")
        R("Instala Obsidian y abre la carpeta\n")  # tuteo pasa

    def test_voseo_en_valor_del_perfil_nombra_el_marcador(self):
        perfil = P(PERFIL.replace("echo hola", "instalá esto"))
        with self.assertRaises(g.DefectoContenido) as cm:
            R("{{PROJECT_BRIEF}}\n", perfil)
        self.assertIn("voseo en el valor del perfil PROJECT_BRIEF", str(cm.exception))

    def test_voseo_en_plantilla_no_nombra_marcador(self):
        with self.assertRaises(g.DefectoContenido) as cm:
            R("Instalá Obsidian\n")
        self.assertIn("voseo en salida tuteo", str(cm.exception))

    def test_frontmatter_de_salida_va_primero(self):
        out = R("---\ncategory: x\n---\n# Hola {{NAME}}\n")
        self.assertTrue(out.startswith("---\ncategory: x\n---\n<!-- GENERADO"))

    def test_frontmatter_de_salida_sin_cierre_falla(self):
        with self.assertRaises(g.DefectoContenido): R("---\nsin cierre\n")

    def test_quita_anclas_y_parches(self):
        out = R("<!-- sec:x.uno -->\n## Uno <!-- parche:#1 -->\ntexto\n")
        self.assertNotIn("sec:", out); self.assertNotIn("parche:", out)

    def test_tag_o_ancla_solo_en_su_linea_no_deja_linea_vacia(self):
        src = "<!-- sec:x -->\n{{#si os=mac}}\nMac\n{{/si}}\n{{#si os=windows}}\nWin\n{{/si}}\nfin"
        out = R(src, P(PERFIL.replace("os: windows", "os: mac")))
        cuerpo = out[out.index("-->\n") + 4:]
        self.assertEqual(cuerpo, "Mac\nfin\n")

    def test_bytes_lf_y_determinismo(self):
        a = R("a\r\nb {{NAME}}\n"); b = R("a\r\nb {{NAME}}\n")
        self.assertEqual(a, b); self.assertNotIn("\r", a); self.assertTrue(a.endswith("\n") and not a.endswith("\n\n"))

class MarcadoresDeRuta(unittest.TestCase):
    """M15: los marcadores que se vuelven carpetas o archivos no admiten rutas ni saltos de línea."""

    def test_rechaza_separadores_puntos_y_saltos(self):
        for nombre in ("PROJECT_NAME", "AREA_NAME", "PROGRAM_BRIEF_TITLE"):
            for malo in ("a/b", "a\\b", "../x", "..", ".", "a\nb", "a\tb"):
                with self.subTest(nombre=nombre, valor=malo):
                    with self.assertRaisesRegex(g.DefectoContenido, nombre):
                        g._validar_marcador_shell(nombre, malo)
        with self.assertRaisesRegex(g.DefectoContenido, "SUPPORT_CHANNEL"):
            g._validar_marcador_shell("SUPPORT_CHANNEL", "el grupo\nde WhatsApp")

    def test_acepta_valores_normales(self):
        for nombre, ok in (("PROJECT_NAME", "Conciliación de Facturas"), ("AREA_NAME", "Finanzas"),
                           ("PROGRAM_BRIEF_TITLE", "AI Acceleration Club - Ana Journey"),
                           ("SUPPORT_CHANNEL", "el grupo de WhatsApp/Telegram del Club")):
            g._validar_marcador_shell(nombre, ok)


class Perfil(unittest.TestCase):
    def test_clave_minuscula_desconocida_falla(self):
        with self.assertRaises(g.DefectoContenido): P(PERFIL.replace("os: windows", "os: windows\ncolor: rojo"))

    def test_h2_que_no_es_marcador_falla(self):
        with self.assertRaises(g.NoPudoCorrer): P(PERFIL + "\n## Esto no es un marcador\n")

    def test_sin_frontmatter_falla(self):
        with self.assertRaises(g.NoPudoCorrer): P("## NAME\nAna\n")

    def test_clave_de_frontmatter_duplicada_falla(self):
        with self.assertRaises(g.DefectoContenido):
            P(PERFIL.replace("os: windows\n", "os: windows\nos: mac\n"))

    def test_seccion_duplicada_falla(self):
        with self.assertRaises(g.DefectoContenido):
            P(PERFIL + "\n## PROJECT_BRIEF\notra vez\n")

    def test_clave_de_frontmatter_repetida_como_seccion_falla(self):
        with self.assertRaises(g.DefectoContenido):
            P(PERFIL + "\n## NAME\nOtro\n")

    def test_bom_no_rompe_perfil(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "perfil-aiac.md"
            p.write_bytes(b"\xef\xbb\xbf" + PERFIL.encode("utf-8"))
            perfil = g.parse_perfil(g._leer(p))
            self.assertEqual(perfil.valores.get("NAME"), "Ana")

class Validar(unittest.TestCase):
    def _plantillas(self, d, parametros=None, parches=None, archivos=None):
        tmp = Path(d)
        tmp.joinpath("_parametros.json").write_text(
            json.dumps(parametros if parametros is not None else {}), encoding="utf-8")
        tmp.joinpath("_parches.json").write_text(
            json.dumps(parches if parches is not None else {}), encoding="utf-8")
        for nombre, contenido in (archivos or {}).items():
            tmp.joinpath(nombre).write_text(contenido, encoding="utf-8")
        return tmp

    def test_parametros_faltante_es_nopudocorrer(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            tmp.joinpath("_parches.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(g.NoPudoCorrer): g.validar(tmp)

    def test_parches_invalido_es_nopudocorrer(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = self._plantillas(d, parametros={})
            tmp.joinpath("_parches.json").write_text("{no valido", encoding="utf-8")
            with self.assertRaises(g.NoPudoCorrer): g.validar(tmp)

    def test_marcador_no_declarado(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = self._plantillas(d, archivos={"foo.es.md": "{{NO_DECLARADO}}\n"})
            defectos = g.validar(tmp)
            self.assertTrue(any("no declarado" in x for x in defectos))

    def test_declarado_y_no_usado(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = self._plantillas(
                d,
                parametros={"X": {"requerido": False, "origen": "perfil", "descripcion": "x"}},
                archivos={"foo.es.md": "sin marcadores\n"},
            )
            defectos = g.validar(tmp)
            self.assertTrue(any("declarado y no usado" in x for x in defectos))

    def test_bloque_invalido_clave_desconocida(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = self._plantillas(d, archivos={"foo.es.md": "{{#si color=rojo}}x{{/si}}\n"})
            self.assertTrue(g.validar(tmp))

    def test_bloque_desbalanceado(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = self._plantillas(d, archivos={"foo.es.md": "{{#si os=mac}}x\n"})
            self.assertTrue(g.validar(tmp))

    def test_bloque_malformado(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = self._plantillas(d, archivos={"foo.es.md": "{{#si OS=mac}}x{{/si}}\n"})
            defectos = g.validar(tmp)
            self.assertTrue(any("malformado" in x for x in defectos))

    def test_paridad_marcadores_reordenados_en_la_misma_seccion_pasa(self):
        with tempfile.TemporaryDirectory() as d:
            parametros = {
                "NAME": {"requerido": True, "origen": "ficha", "descripcion": "n"},
                "PROJECT_BRIEF": {"requerido": True, "origen": "perfil", "descripcion": "b"},
            }
            es = "<!-- sec:a -->\n{{NAME}} y {{PROJECT_BRIEF}}\n"
            en = "<!-- sec:a -->\n{{PROJECT_BRIEF}} and {{NAME}}\n"
            tmp = self._plantillas(d, parametros=parametros, archivos={"foo.es.md": es, "foo.en.md": en})
            defectos = g.validar(tmp)
            self.assertFalse(any("paridad" in x for x in defectos))

    def test_paridad_marcador_movido_de_seccion_falla(self):
        with tempfile.TemporaryDirectory() as d:
            parametros = {
                "NAME": {"requerido": True, "origen": "ficha", "descripcion": "n"},
                "PROJECT_BRIEF": {"requerido": True, "origen": "perfil", "descripcion": "b"},
            }
            es = "<!-- sec:a -->\n{{NAME}}\n<!-- sec:b -->\n{{PROJECT_BRIEF}}\n"
            en = "<!-- sec:a -->\n{{NAME}} {{PROJECT_BRIEF}}\n<!-- sec:b -->\n\n"
            tmp = self._plantillas(d, parametros=parametros, archivos={"foo.es.md": es, "foo.en.md": en})
            defectos = g.validar(tmp)
            self.assertTrue(any("paridad" in x and "marcadores" in x for x in defectos))

    def test_parche_fuente_inexistente(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = self._plantillas(d, parches={"p1": {"fuentes": ["no-existe"]}})
            defectos = g.validar(tmp)
            self.assertTrue(any("no-existe" in x for x in defectos))

    def test_parche_marca_no_declarada_en_template(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = self._plantillas(d, archivos={"foo.es.md": "<!-- parche:#nope -->\ntexto\n"})
            defectos = g.validar(tmp)
            self.assertTrue(any("no declarado en _parches.json" in x for x in defectos))

class CLI(unittest.TestCase):
    def test_nombres_json(self):
        r = subprocess.run([sys.executable, str(ROOT / "tools/generar.py"), "nombres"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        d = json.loads(r.stdout)
        self.assertEqual(d["setup"], "Claude Code Setup Prompt — {NAME}.md")

    def test_participante_idioma_en_sale_1(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            (tmp / "perfil-aiac.md").write_text(PERFIL.replace("idioma: es", "idioma: en"), encoding="utf-8")
            r = subprocess.run(
                [sys.executable, str(ROOT / "tools/generar.py"), "participante",
                 "--perfil", str(tmp / "perfil-aiac.md"), "--out", str(tmp)],
                capture_output=True, text=True,
            )
            self.assertEqual(r.returncode, 1); self.assertIn("sólo trae el camino en español", r.stderr)

    def test_participante_name_rechaza_shell_sin_escribir(self):
        texto = g._leer(ROOT / "tests/fixtures/generar/perfil-beto-mac-solo.md")
        for nombre in ('$(printf X)', 'Ana `printf X`', 'Ana\nPérez', 'Ana\x00Pérez'):
            with self.subTest(nombre=nombre), tempfile.TemporaryDirectory() as d:
                tmp = Path(d)
                perfil = tmp / "perfil-aiac.md"
                perfil.write_text(texto.replace("NAME: Beto\n", "") + '\n## NAME\n' + nombre + '\n',
                                  encoding="utf-8")
                with self.assertRaisesRegex(g.DefectoContenido, 'NAME'):
                    g.participante(perfil, tmp / "salida")
                self.assertFalse((tmp / "salida").exists())

    def test_participante_name_con_acentos_rinde(self):
        texto = g._leer(ROOT / "tests/fixtures/generar/perfil-beto-mac-solo.md")
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            perfil = tmp / "perfil-aiac.md"
            perfil.write_text(texto.replace("NAME: Beto\n", "NAME: José Pérez\n"), encoding="utf-8")
            archivos = g.participante(perfil, tmp / "salida")
            self.assertEqual(len(archivos), len(g.ORDEN_PARTICIPANTE))
            for archivo in archivos:
                self.assertIn('José Pérez', archivo.name)
                self.assertTrue(archivo.is_file())
            self.assertIn('Claude Code Setup Prompt — José Pérez.md', g._leer(archivos[0]))

    def test_archivo_inexistente_sale_2(self):
        r = subprocess.run([sys.executable, str(ROOT / "tools/generar.py"), "render", "no-existe.es.md", "--perfil", "no.md", "--out", "/tmp/x.md"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)

    def test_perfil_no_utf8_sale_2(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            perfil = tmp / "perfil-aiac.md"
            perfil.write_bytes(b"---\nNAME: A\xffna\n---\n")
            fuente = ROOT / "plantillas" / "_parametros.json"
            r = subprocess.run(
                [sys.executable, str(ROOT / "tools/generar.py"), "render", str(fuente),
                 "--perfil", str(perfil), "--out", str(tmp / "out.md")],
                capture_output=True, text=True,
            )
            self.assertEqual(r.returncode, 2)

    def test_out_no_escribible_sale_2(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            bloqueador = tmp / "bloqueador"
            bloqueador.write_text("no soy un directorio", encoding="utf-8")
            perfil = tmp / "perfil-aiac.md"
            perfil.write_text(PERFIL, encoding="utf-8")
            out = bloqueador / "sub" / "out.md"
            fuente = ROOT / "plantillas" / "_parametros.json"
            r = subprocess.run(
                [sys.executable, str(ROOT / "tools/generar.py"), "render", str(fuente),
                 "--perfil", str(perfil), "--out", str(out)],
                capture_output=True, text=True,
            )
            self.assertEqual(r.returncode, 2)

class FuenteSetup(unittest.TestCase):
    """plantillas/setup.es.md rendida con los dos perfiles de fixture (Tarea 4)."""

    @classmethod
    def setUpClass(cls):
        fx = ROOT / "tests" / "fixtures" / "generar"
        src = g._leer(g.PLANTILLAS / "setup.es.md")
        dicc = g._dicc()
        cls.ana = g.render(src, g.parse_perfil(g._leer(fx / "perfil-ana-windows-grupo.md")), dicc, "setup.es.md", "9.9.9")
        cls.beto = g.render(src, g.parse_perfil(g._leer(fx / "perfil-beto-mac-solo.md")), dicc, "setup.es.md", "9.9.9")

    def test_windows_normaliza_rutas_y_no_ofrece_mac(self):  # parche #2
        self.assertIn('"$(cd "$(git rev-parse --show-toplevel)" && pwd -P)"', self.ana)
        self.assertIn('"$(cd ~/dev/conciliacion-facturas && pwd -P)"', self.ana)
        self.assertIn("pwd -W", self.ana)
        self.assertIn("winget", self.ana)
        for mac in ("brew", "afplay", "xcode-select"):
            self.assertNotIn(mac, self.ana)

    def test_mac_usa_brew_y_no_powershell(self):
        self.assertIn("brew", self.beto)
        self.assertIn("afplay", self.beto)
        self.assertNotIn("powershell.exe", self.beto)
        self.assertNotIn("winget", self.beto)

    def test_skills_sin_prefijo(self):  # parches #5, #8
        for out in (self.ana, self.beto):
            self.assertNotIn("marketplace update", out)
            self.assertIn("/project-create", out)
            self.assertNotIn(":project-create", out)

    def test_contenido_comun(self):  # #1 #3 #7 #10 #11 #12 #14 #16 D1 D8
        for nombre, out in (("ana", self.ana), ("beto", self.beto)):
            for frase in ("gh repo create", "nameWithOwner", "claude agents", "Mostrar todos los tipos de archivo",
                          "NO reinicies", "⚠️ PARA", "Copiar ruta", "# {{title}}", "{{date}}", "## Next Actions",
                          "## Waiting For", "## Log"):
                with self.subTest(perfil=nombre, frase=frase):
                    self.assertIn(frase, out)

    def test_repo_se_crea_no_solo_local(self):  # parche #1
        for out in (self.ana, self.beto):
            self.assertNotIn("sólo local, está bien", out)
            self.assertNotIn("OPCIONAL", out)
        self.assertIn("gh repo create ana-prueba/conciliacion-facturas --private", self.ana)
        self.assertIn("gh repo create beto-ensayo/inventario-repuestos --private", self.beto)

    def test_brief_del_programa_por_programa(self):  # parche #3
        self.assertIn("01 PROJECTS/AI Acceleration/Ana/AI Acceleration Club - Ana Journey.md", self.ana)
        self.assertIn("01 PROJECTS/AI Acceleration/Beto/AI Acceleration Club - Beto Journey.md", self.beto)

    def test_python_en_la_verificacion(self):  # D8
        self.assertIn("py --version", self.ana)
        self.assertIn("python3 --version", self.beto)

    def test_brief_del_proyecto_sale_de_project_create_en_los_dos_programas(self):  # Ruling 8
        for out in (self.ana, self.beto):
            self.assertIn("Material del proyecto — ", out)
            self.assertNotIn("Aquí sí reemplazas", out)
            fase_d = out[out.index("## FASE D"):out.index("## PASO 13")]
            self.assertIn("listo Fase D", fase_d)
            self.assertIn("Material del proyecto — ", fase_d)
        self.assertNotIn("Proyecto del caso creado", self.ana)
        self.assertNotIn("hoy sólo se lee", self.ana)

    def test_paso0_instala_el_pack_fijado(self):  # #5
        for out in (self.ana, self.beto):
            self.assertIn("project-create/SKILL.md", out)
            self.assertIn(PACK_CLONE, out)
            self.assertIn(PACK_PIN, out)
            self.assertIn('(cd "$PACK_TMP/cc-starter-pack" && bash ./install.sh)', out)
        for out in (self.ana, self.beto):  # en ~/dev vive sólo el repo del participante
            self.assertNotIn("git clone https://github.com/AI-Acceleration/cc-starter-pack ~/", out)
            self.assertNotIn("~/dev/cc-starter-pack", out)
            self.assertEqual(set(re.findall(r"~/dev/([A-Za-z0-9._-]+)", out)) - {"<nombre>", "<repo-name>"},
                             {"conciliacion-facturas"} if out is self.ana else {"inventario-repuestos"})
        for out in (self.ana, self.beto):
            self.assertIn("## PASO 0:", out)
            self.assertIn("Empieza por el paso 0.", out)

    def test_paradas_duras(self):  # #1, regla de PARA
        for out in (self.ana, self.beto):
            self.assertIn("**Sin `nameWithOwner`, PARA**", out)
            self.assertIn("**PARA** (con o sin ⚠️)", out)

    def test_puente_y_barra(self):  # puente que busca session-close; barra sin tr multibyte
        for out in (self.ana, self.beto):
            self.assertIn("**Vault Project Brief:**", out)
            self.assertNotIn("tr ' '", out)
            self.assertIn("02 AREAS/Aprendizaje/Aprendizaje.md", out)

    def test_git_bash_mintty_windows_y_mac(self):  # revisión final M1, M2, M4
        self.assertIn("clic derecho → Pegar** (o `Shift+Insert`)", self.ana)
        self.assertIn("otra ventana de Git Bash", self.ana)
        self.assertNotIn("pestaña nueva de la terminal", self.ana)
        self.assertNotIn("en PowerShell el `&&`", self.ana)
        self.assertIn("pestaña nueva de la terminal", self.beto)
        self.assertNotIn("Shift+Insert", self.beto)
        for out in (self.ana, self.beto):
            self.assertIn("cambia de modo con **Shift+Tab**", out)
            self.assertNotIn("escribe `/model`", out)

    def test_solo_runtime_queda_sin_llenar(self):
        for out in (self.ana, self.beto):
            self.assertEqual(set(g.RE_MARCADOR.findall(out)), {"VAULT_PATH", "TODAY_DATE"})


PACK_CLONE = "git clone --depth 1 --branch v1.0.1 https://github.com/AI-Acceleration/cc-starter-pack.git"
PACK_PIN = '!= "a85d906849f1fbd200d0e44a59b0d1f24b450135" ]'

class FuenteSkills(unittest.TestCase):
    """plantillas/skills-config.es.md rendida con los dos perfiles de fixture (Tarea 5)."""

    @classmethod
    def setUpClass(cls):
        fx = ROOT / "tests" / "fixtures" / "generar"
        cls.src = g._leer(g.PLANTILLAS / "skills-config.es.md")
        cls.dicc = g._dicc()
        cls.txt_ana = g._leer(fx / "perfil-ana-windows-grupo.md")
        cls.ana = cls.R(cls.txt_ana)
        cls.beto = cls.R(g._leer(fx / "perfil-beto-mac-solo.md"))

    @classmethod
    def R(cls, texto_perfil):
        return g.render(cls.src, g.parse_perfil(texto_perfil), cls.dicc, "skills-config.es.md", "9.9.9")

    def test_microsoft_y_pegado(self):  # correo=microsoft · parche #9/D3
        self.assertIn("Microsoft 365", self.ana)
        self.assertIn("/meeting-minutes", self.ana)
        self.assertIn("transcripción pegada", self.ana)
        for fuera in ("gws", "Granola", "Gmail"):
            with self.subTest(fuera=fuera):
                self.assertNotIn(fuera, self.ana)

    def test_google_y_granola(self):  # correo=google · transcripcion=granola
        for dentro in ("Gmail", "Google Drive", "Google Calendar", "Granola", "gws", "/meeting-minutes"):
            with self.subTest(dentro=dentro):
                self.assertIn(dentro, self.beto)
        self.assertNotIn("Microsoft 365", self.beto)

    def test_otra_mcp_nombra_la_herramienta_y_cae_a_pegado(self):  # D3
        txt = self.txt_ana.replace("transcripcion: pegado", "transcripcion: otra-mcp")
        with self.assertRaises(g.DefectoContenido):  # sin TRANSCRIPTION_TOOL no rinde
            self.R(txt)
        out = self.R(txt.replace("NAME: Ana\n", "NAME: Ana\nTRANSCRIPTION_TOOL: SpeakUp\n"))
        self.assertIn("SpeakUp", out)
        self.assertIn("transcripción pegada", out)

    def test_cuenta_de_organizacion_ruta_mcp(self):  # P8
        self.assertEqual(self.beto.count("organizationType"), 1)  # se revisa una vez, en el paso 2.5
        self.assertIn("claude mcp add --transport http granola https://mcp.granola.ai/mcp --scope user", self.beto)
        self.assertIn("mcp__granola__*", self.beto)  # la skill acepta las dos rutas
        self.assertIn("mcp__claude_ai_Granola__*", self.beto)
        self.assertNotIn("organizationType", self.ana)  # sin conectores, no hay nada que revisar
        sin_google = self.R(self.txt_ana.replace("transcripcion: pegado", "transcripcion: granola"))
        self.assertEqual(sin_google.count("organizationType"), 1)  # sin paso 2.5 de Google, se revisa en el 2.6
        self.assertNotIn("revisaste en el paso 2.5", sin_google)

    def test_git_bash_mintty_pegar(self):  # revisión final M1
        self.assertIn("clic derecho → Pegar** (o `Shift+Insert`)", self.ana)
        self.assertNotIn("Shift+Insert", self.beto)

    def test_verifica_el_paquete_publico_sin_bloques_en_linea(self):
        # el Setup (paso 0) instala el paquete; aquí sólo se verifica y, si falta algo, se reinstala
        for out in (self.ana, self.beto):
            self.assertIn(PACK_CLONE, out)  # el respaldo es el mismo bloque fijado, nunca un pull
            self.assertIn(PACK_PIN, out)
            self.assertNotIn("git pull", out)
            self.assertNotIn("~/dev/cc-starter-pack", out)
            self.assertNotIn("ported-from", out)
            self.assertNotIn(":session-close", out)

    def test_por_sistema_operativo(self):
        self.assertIn("grep -c '\\\\' ~/.claude/CLAUDE.md", self.ana)
        self.assertIn("clic derecho", self.ana)
        self.assertNotIn("Trabajo en **Mac**", self.ana)
        self.assertNotIn("winget", self.beto)
        self.assertNotIn("Git Bash", self.beto)

    def test_contenido_comun(self):
        for nombre, out in (("ana", self.ana), ("beto", self.beto)):
            for frase in ("Espacio de trabajo por defecto", "compound-engineering@compound-engineering-plugin",
                          "superpowers@claude-plugins-official", "playground@claude-plugins-official",
                          "05 AI/CLAUDE CODE/resources/lessons.md", "⚠️ PARA", "sesión nueva"):
                with self.subTest(perfil=nombre, frase=frase):
                    self.assertIn(frase, out)
            with self.subTest(perfil=nombre, frase="sin /install-plugin"):
                self.assertNotIn("claude /install-plugin", out)

    def test_solo_runtime_queda_sin_llenar(self):
        for out in (self.ana, self.beto):
            self.assertLessEqual(set(g.RE_MARCADOR.findall(out)), {"VAULT_PATH", "TODAY_DATE"})


class FuentesRestantes(unittest.TestCase):
    """next-steps, prerrequisitos, prevuelo, kit-supervivencia y vocabulario (Tarea 6)."""

    FUENTES = ("next-steps", "prerrequisitos", "prevuelo", "kit-supervivencia", "vocabulario")

    @classmethod
    def setUpClass(cls):
        fx = ROOT / "tests" / "fixtures" / "generar"
        dicc = g._dicc()
        ana_txt = g._leer(fx / "perfil-ana-windows-grupo.md")
        beto_txt = g._leer(fx / "perfil-beto-mac-solo.md")
        # Variantes por string-replace del frontmatter de los fixtures existentes — sin datos reales
        # nuevos: sólo cambia la clave `mentores` (club/Ana) y `os` (Círculos/Beto).
        mentor_txt = ana_txt.replace("mentores: no", "mentores: si", 1)
        assert mentor_txt != ana_txt, "el fixture de Ana no tiene 'mentores: no'"
        linux_txt = beto_txt.replace("os: mac", "os: linux", 1)
        assert linux_txt != beto_txt, "el fixture de Beto no tiene 'os: mac'"
        perfiles = {"ana": g.parse_perfil(ana_txt),
                    "beto": g.parse_perfil(beto_txt),
                    "mentor": g.parse_perfil(mentor_txt),
                    "linux": g.parse_perfil(linux_txt)}
        cls.out = {}
        for f in cls.FUENTES:
            src = g._leer(g.PLANTILLAS / f"{f}.es.md")
            for quien, perfil in perfiles.items():
                cls.out[f, quien] = g.render(src, perfil, dicc, f"{f}.es.md", "9.9.9")

    def test_rinden_sin_residuo_ni_voseo(self):
        voseo = g._voseo_regex()
        for (f, quien), out in self.out.items():
            with self.subTest(fuente=f, perfil=quien):
                self.assertFalse(set(g.RE_MARCADOR.findall(out)) - {"VAULT_PATH", "TODAY_DATE"})
                self.assertEqual(voseo.findall(out), [])
                self.assertNotRegex(out, r"(?i)\bacá\b")

    def test_prerrequisitos_por_os(self):
        ana, beto = self.out["prerrequisitos", "ana"], self.out["prerrequisitos", "beto"]
        self.assertIn("winget", ana); self.assertIn("py --version", ana)
        self.assertNotIn("brew", ana); self.assertNotIn("Ghostty", ana)
        self.assertIn("brew", beto); self.assertIn("python3 --version", beto)
        self.assertNotIn("winget", beto); self.assertNotIn("PowerShell", beto)

    def test_gh_es_obligatorio(self):  # parche #1
        for quien in ("ana", "beto"):
            out = self.out["prerrequisitos", quien]
            with self.subTest(perfil=quien):
                self.assertIn("gh auth login", out)
                for m in re.finditer(r"`gh\b|\bgh\b", out):
                    ventana = out[max(0, m.start() - 200):m.end() + 200].lower()
                    self.assertNotIn("opcional", ventana)

    def test_prerrequisitos_por_transcripcion(self):  # Ana pega, Beto usa Granola
        self.assertNotIn("Granola", self.out["prerrequisitos", "ana"])
        self.assertIn("/meeting-minutes", self.out["prerrequisitos", "ana"])
        self.assertIn("Granola", self.out["prerrequisitos", "beto"])
        self.assertIn("Continue with Google", self.out["prerrequisitos", "beto"])

    def test_prevuelo_detecta_cuenta_de_organizacion(self):  # P8
        for quien in ("ana", "beto", "linux"):
            out = self.out["prevuelo", quien]
            with self.subTest(perfil=quien):
                self.assertIn("grep -o '\"organizationType\": *\"[^\"]*\"' \"$HOME/.claude.json\"", out)
                self.assertIn("claude_team o claude_enterprise", out)
                self.assertIn("PREVUELO: LISTO · CUENTA: organización", out)

    def test_prevuelo_d1(self):
        for quien, nombre in (("ana", "Ana"), ("beto", "Beto")):
            out = self.out["prevuelo", quien]
            with self.subTest(perfil=quien):
                for frase in ("PREVUELO: LISTO", "PREVUELO: FALTA", "Abrir carpeta como bóveda",
                              "00 HUB/00 INBOX", f"Claude Code Setup Prompt — {nombre}.md",
                              "gh auth status", "jq --version", "git --version", "Copiar ruta"):
                    self.assertIn(frase, out)
        self.assertIn("py --version", self.out["prevuelo", "ana"])
        self.assertIn("pwd -W", self.out["prevuelo", "ana"])
        self.assertIn("python3 --version", self.out["prevuelo", "beto"])
        self.assertNotIn("pwd -W", self.out["prevuelo", "beto"])

    def test_prevuelo_busca_nombre_literal(self):
        for quien, nombre in (("ana", "Ana"), ("beto", "Beto")):
            with self.subTest(perfil=quien):
                self.assertIn(f'grep -F -- "Claude Code Setup Prompt — {nombre}"',
                              self.out["prevuelo", quien])

    def test_next_steps(self):
        for quien in ("ana", "beto"):
            out = self.out["next-steps", quien]
            with self.subTest(perfil=quien):
                self.assertIn("~/dev", out)
                self.assertNotRegex(out.lower(), r"dentro del vault")
                self.assertIn("claude agents", out)  # parche #7
                self.assertIn("Chuleta — Cheat Sheet.md", out)
                self.assertIn("## Next Actions", out)
                self.assertNotIn("arrástralo", out.lower())
        ana, beto = self.out["next-steps", "ana"], self.out["next-steps", "beto"]
        self.assertIn("el grupo de WhatsApp del Club", ana)
        self.assertIn("el grupo de WhatsApp del Club", beto)
        self.assertIn("AI Acceleration Club - Ana Journey", ana)  # apéndice de cierre manual
        self.assertIn("01 PROJECTS/AI Acceleration/Ana/", ana)
        self.assertIn("01 PROJECTS/AI Acceleration/Beto/", beto)
        self.assertIn("/project-create", ana); self.assertNotIn(":project-create", ana)
        self.assertIn("/session-close", beto); self.assertNotIn(":session-close", beto)
        fx = ROOT / "tests" / "fixtures" / "generar"
        valores = g.parse_perfil(g._leer(fx / "perfil-ana-windows-grupo.md")).valores
        for clave in [f"HOMEWORK_{n}" for n in range(1, 6)] + [
                "CASE_SPECIFIC_WEEK1", "CASE_SPECIFIC_WORKFLOWS", "CASE_SPECIFIC_CORRECTIONS",
                "CASE_SPECIFIC_MILESTONES"]:
            with self.subTest(clave=clave):
                self.assertIn(valores[clave], ana)

    def test_kit_y_vocabulario(self):
        for quien in ("ana", "beto"):
            with self.subTest(perfil=quien):
                self.assertIn("/context", self.out["kit-supervivencia", quien])
                voc = self.out["vocabulario", quien]
                self.assertIn("~/dev", voc)
                self.assertNotRegex(voc.lower(), r"dentro del vault")
        self.assertNotIn(":session-close", self.out["kit-supervivencia", "beto"])

    def test_mentores_si_variantes(self):  # round 1/5: M8
        prereq = self.out["prerrequisitos", "mentor"]
        self.assertIn("Lo haces con tu mentor, en una reunión corta antes de la sesión.", prereq)
        self.assertNotIn("Lo haces tú solo, apenas recibas los materiales", prereq)
        prevuelo = self.out["prevuelo", "mentor"]
        self.assertIn("en la reunión corta con tu mentor", prevuelo)
        self.assertNotIn("apenas recibas tus materiales, unos días antes de la sesión. Lo haces tú solo", prevuelo)
        next_steps = self.out["next-steps", "mentor"]
        self.assertIn("**Tu mentor; después, pide ayuda en el grupo de WhatsApp del Club.**", next_steps)

    def test_os_linux_variante(self):  # round 1/5: M8
        prereq = self.out["prerrequisitos", "linux"]
        self.assertIn("sudo apt install jq", prereq)
        self.assertIn("sudo apt install git", prereq)
        self.assertNotIn("winget", prereq)
        self.assertNotIn("brew install gh", prereq)
        prevuelo = self.out["prevuelo", "linux"]
        self.assertIn("Ctrl+Shift+V", prevuelo)
        self.assertIn("PREVUELO: LISTO", prevuelo)

    def test_lessons_md_no_es_falta(self):  # round 1/5: I1
        for quien in ("ana", "beto"):
            out = self.out["next-steps", quien]
            with self.subTest(perfil=quien):
                self.assertIn("no es una FALTA", out)
                self.assertNotIn(
                    "El registro de lecciones: 05 AI/CLAUDE CODE/resources/lessons.md", out)
                self.assertIn(
                    "`lessons.md` se crea ahí con tu primera lección", out)

    def test_prevuelo_sin_powershell_en_apertura(self):  # round 1/5: M4 · revisión final M1
        # La apertura es Git Bash; PowerShell sólo aparece en la línea de respaldo si `claude` no arranca.
        ana = self.out["prevuelo", "ana"]
        self.assertIn("2. **Abre Git Bash** y escribe `claude`.", ana)
        lineas_ps = [l for l in ana.splitlines() if "PowerShell" in l]
        self.assertEqual(len(lineas_ps), 1)
        self.assertTrue(lineas_ps[0].startswith("   Si `claude` no arranca en Git Bash, ábrelo en PowerShell"))
        self.assertNotIn("PowerShell", self.out["prevuelo", "beto"])

    def test_git_bash_mintty_pegar_y_ventanas(self):  # revisión final M1: Git Bash (mintty)
        ana_ns, beto_ns = self.out["next-steps", "ana"], self.out["next-steps", "beto"]
        self.assertIn("Shift+Insert", self.out["prevuelo", "ana"])
        self.assertIn("Shift+Insert", ana_ns)
        self.assertIn("otra ventana de Git Bash", ana_ns)
        self.assertNotIn("pestaña nueva de la terminal", ana_ns)
        self.assertIn("pestaña nueva de la terminal", beto_ns)
        self.assertNotIn("Shift+Insert", beto_ns)
        self.assertNotIn("Shift+Insert", self.out["prevuelo", "beto"])

    def test_prevuelo_chequeo_gh_de_la_cuenta_propia(self):  # M5
        for quien, login in (("ana", "ana-prueba"), ("beto", "beto-ensayo")):
            out = self.out["prevuelo", quien]
            self.assertIn(f"gh api user --jq .login` tiene que imprimir `{login}`", out)
            self.assertNotIn("user/memberships/orgs", out)

    def test_validar_plantillas_reales(self):
        self.assertEqual(g.validar(), [])


if __name__ == "__main__":
    unittest.main()
