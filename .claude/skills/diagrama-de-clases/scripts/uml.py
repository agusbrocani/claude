"""Dibuja diagramas de clases de diseno (UML) con un estilo fijo y avisa si algo no cumple.

Uso minimo:
    from uml import Diagrama
    d = Diagrama(2270, 1660)                      # idioma='en' para ingles, lenguaje='java' para tipos de un lenguaje
    d.clase('SO', 40, 690, 'Socio', ['- dni: Texto'], ['+ dias(): Entero'], abstracta=True)
    d.relacion('SO', 'PR', 'Realiza', '1', '0..*', [('der', 960), (485, None), ('izq', 1180)])
    d.herencia('SO', ['AL', 'PF'])
    d.referencias(1720, 1375)
    d.verificar_casos(['Registrar Devolución'], {'Gestionar Socios': ['registrarAlumno']})   # si hay DCU
    d.guardar('diagrama.png')                     # deja diagrama.resumen.json, e imprime AVISO y termina con codigo 1 si hay problemas
"""
import base64, glob, json, os, re, shutil, subprocess, sys, tempfile
from html import escape
from pathlib import Path
from PIL import ImageFont

FILA = 22
MEDIO_ROMBO = 8   # el marcador del rombo mide 16 de alto: mas cerca de la esquina sobresale
CARDINALIDAD = re.compile(r'(\d+)(?:\.\.(\d+|\*))?(?:\s*\{[^{}]+\})?')   # n, n..m o n..*, y al final una restriccion
COLOR = {'controlador': '#E4E0FB', 'dominio': '#E3F1EC', 'fabricacion': '#FCEBCB', 'enumeracion': '#EEEEEE'}
TEXTOS = {
    'es': {'interfaz': 'interfaz', 'enumeracion': 'enumeración',
           'colores': ['Controlador', 'Dominio: Experto, Creador, Polimorfismo',
                       'Fabricación Pura, Indirección, Variaciones Protegidas', 'Enumeración'],
           'lineas': ['Composición: la parte depende del todo', 'Agregación: la parte existe por su cuenta',
                      'Asociación navegable'],
           'activa': 'Clase activa: corre en su propio hilo',
           'omitidos': 'No se muestran constructores, getters ni setters'},
    'en': {'interfaz': 'interface', 'enumeracion': 'enumeration',
           'colores': ['Controller', 'Domain: Information Expert, Creator, Polymorphism',
                       'Pure Fabrication, Indirection, Protected Variations', 'Enumeration'],
           'lineas': ['Composition: the part depends on the whole', 'Aggregation: the part exists on its own',
                      'Navigable association'],
           'activa': 'Active class: runs on its own thread',
           'omitidos': 'Constructors, getters and setters are not shown'},
}


FUENTES = Path(__file__).resolve().parent.parent / 'assets' / 'fuentes'
FAMILIA = 'Fira Sans'
_ARCHIVOS = {('400', 'normal'): 'FiraSans-Regular.ttf', ('400', 'italic'): 'FiraSans-Italic.ttf',
             ('600', 'normal'): 'FiraSans-SemiBold.ttf', ('600', 'italic'): 'FiraSans-SemiBoldItalic.ttf'}


def _fuente(archivo, tam):
    if not (FUENTES / archivo).exists():
        raise SystemExit(f'Falta {FUENTES / archivo}. Este archivo se importa desde la carpeta de la skill, sin copiarlo.')
    return ImageFont.truetype(str(FUENTES / archivo), tam)


def _estilo_fuentes():
    """Las fuentes van dentro de la pagina, para que el dibujo salga igual en cualquier sistema."""
    return ''.join(f"@font-face{{font-family:'{FAMILIA}';font-weight:{p};font-style:{e};src:url(data:font/ttf;base64,"
                   f"{base64.b64encode((FUENTES / a).read_bytes()).decode()})}}" for (p, e), a in _ARCHIVOS.items())


def _navegador():
    """Chrome, Edge o Chromium en Linux, Windows o Mac. La variable de entorno CHROME tiene prioridad."""
    if os.environ.get('CHROME'):
        return os.environ['CHROME']
    for n in ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'chrome', 'microsoft-edge', 'msedge'):
        if shutil.which(n):
            return shutil.which(n)
    win = [Path(os.environ[v]) / r for v in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA') if os.environ.get(v)
           for r in ('Google/Chrome/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe', 'Chromium/Application/chrome.exe')]
    mac = [Path(f'/Applications/{n}.app/Contents/MacOS/{n}') for n in ('Google Chrome', 'Microsoft Edge', 'Chromium')]
    otros = [Path(p) for g in ('/opt/pw-browsers', os.path.expanduser('~/.cache/ms-playwright')) for p in glob.glob(g + '/chromium*/chrome-linux*/chrome')]
    return next((str(p) for p in win + mac + otros if p.exists()), None)


def _a_png(svg, ruta, ancho, alto):
    nav = _navegador()
    if not nav:
        raise SystemExit('Para dibujar hace falta Chrome, Edge o Chromium. Si esta en otra carpeta, indicarla en la variable de entorno CHROME.')
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        h = Path(t) / 'd.html'
        h.write_text(f'<meta charset="utf-8"><style>{_estilo_fuentes()}</style><body style="margin:0">{svg}</body>', encoding='utf-8')
        subprocess.run([nav, '--headless=new', '--no-sandbox', '--hide-scrollbars', '--force-device-scale-factor=1.5', f'--user-data-dir={Path(t) / "perfil"}',
                        f'--window-size={ancho},{alto}', f'--screenshot={ruta}', h.as_uri()], check=True, capture_output=True, timeout=120)


_F = {'n': _fuente('FiraSans-Regular.ttf', 16), 'b': _fuente('FiraSans-SemiBold.ttf', 17), 'r': _fuente('FiraSans-Regular.ttf', 15)}


class Diagrama:
    def __init__(self, ancho, alto, idioma='es', lenguaje=None):
        self.W, self.H, self.idioma, self.lenguaje = ancho, alto, idioma, lenguaje
        self.cajas, self.nombres, self.lineas, self.formas = {}, {}, [], []
        self.segmentos, self.rotulos, self.avisos, self.notas = [], [], [], []
        self.enumeraciones, self.interfaces, self.abstractas = set(), set(), set()
        self.conectadas, self.con_hijas, self.composiciones = set(), set(), {}
        self.roles, self.tipos, self.lugar_referencias = set(), set(), None
        self.controladores, self.miembros, self.casos, self.gestionar, self.pasos = {}, {}, None, {}, {}
        self.rol_de, self.relaciones, self.hereda, self.activas = {}, [], [], []

    # ---------- posiciones utiles para ubicar lo que sigue ----------
    def izq(self, k): return self.cajas[k][0]
    def der(self, k): return self.cajas[k][0] + self.cajas[k][2]
    def arriba(self, k): return self.cajas[k][1]
    def abajo(self, k): return self.cajas[k][1] + self.cajas[k][3]
    def centro(self, k): return self.cajas[k][0] + self.cajas[k][2] / 2

    # ---------- clases ----------
    def clase(self, k, x, y, nombre, atributos=(), metodos=(), rol='dominio', estereotipo=None,
              abstracta=False, metodos_abstractos=(), ancho=None, de_clase=(), activa=False):
        """rol: controlador | dominio | fabricacion. El ancho se calcula solo si no se pasa.
        activa: sus objetos corren en su propio hilo. Lleva doble linea a los costados.
        de_clase: miembros que son de la clase y no de cada objeto (static). Van subrayados.
        """
        atributos, metodos = list(atributos), list(metodos)
        if rol == 'controlador':
            self.controladores[nombre] = [m[1] for m in (re.match(r'^[+\-#~] (\w+)\(', t) for t in metodos) if m]
        for t in atributos + metodos:
            if not re.match(r'^([+\-#~] |\s|\{|\.\.\.)', t):
                self.avisos.append(f'{nombre}: "{t}" no tiene simbolo de acceso (+ - # ~)')
            if re.search(r'\[\*\]', t):
                self.avisos.append(f'{nombre}: "{t}" usa * solo; poner 0..* o 1..*')
            if re.match(r'^\w+ (public|private|protected)|^(public|private|protected)\b', t):
                self.avisos.append(f'{nombre}: "{t}" escribe el modificador con palabra; va el simbolo')
            if self.lenguaje:
                plano = re.sub(r'<[^()]*?>+', '', t)      # sin genericos, que tienen comas propias
                m = re.match(r'^[+\-#~] (\w+)\((.*)\)(.*)$', plano)
                if m:
                    if m[2].strip() and any(':' not in p for p in m[2].split(',')):
                        self.avisos.append(f'{nombre}: "{t}" tiene parametros sin tipo')
                    if ':' not in m[3] and m[1] != nombre:
                        self.avisos.append(f'{nombre}: "{t}" no indica el tipo de retorno')
                elif re.match(r'^[+\-#~] ', t) and ':' not in t:
                    self.avisos.append(f'{nombre}: "{t}" no indica el tipo')
        if abstracta:
            self.abstractas.add(k)
        self._caja(k, x, y, nombre, atributos, metodos, rol, estereotipo, abstracta, metodos_abstractos, ancho, de_clase)
        if activa:
            self.activas.append(nombre)
            x, y, w, h = self.cajas[k]
            self.formas.append(f'<path d="M{x + 5} {y}V{y + h}M{x + w - 5} {y}V{y + h}" stroke="#333" stroke-width="1.4"/>')

    def interfaz(self, k, x, y, nombre, metodos, ancho=None, rol='fabricacion'):
        self.interfaces.add(k)
        self.clase(k, x, y, nombre, [], metodos, rol, TEXTOS[self.idioma]['interfaz'], ancho=ancho)

    def enumeracion(self, k, x, y, nombre, valores, ancho=240):
        self.enumeraciones.add(k)
        self._caja(k, x, y, nombre, list(valores), [], 'enumeracion', TEXTOS[self.idioma]['enumeracion'],
                   False, (), ancho)

    def _caja(self, k, x, y, nombre, atr, met, rol, est, abstracta, met_abs, ancho, de_clase=()):
        for t in [nombre] + atr + met:
            if self.lenguaje and re.search('[ñÑáéíóúÁÉÍÓÚüÜ]', t):
                self.avisos.append(f'{nombre}: "{t}" tiene ñ o tilde y el diagrama es segun un lenguaje')
        nec = max([_F['n'].getlength(t) for t in atr + met] + [_F['b'].getlength(nombre)]) + 24
        w = ancho or max(180, int(nec / 10 + 1) * 10)
        if nec > w:
            self.avisos.append(f'{nombre}: el texto necesita {nec:.0f} de ancho y la caja tiene {w}')
        hh = 50 if est else 34
        ha = len(atr) * FILA + (12 if atr else 10)
        hm = len(met) * FILA + 12 if met else (0 if rol == 'enumeracion' else 10)
        h = hh + ha + hm
        self.cajas[k], self.nombres[k] = (x, y, w, h), nombre
        self.miembros[nombre] = atr + met
        self.rol_de[nombre] = rol
        self.roles.add(rol)
        borde = 'stroke="#333" stroke-width="1.4"'
        s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" {borde}/>'
        s += f'<rect x="{x}" y="{y}" width="{w}" height="{hh}" fill="{COLOR[rol]}" {borde}/>'
        cx, ty = x + w / 2, y + 23
        if est:
            s += f'<text x="{cx}" y="{y+18}" text-anchor="middle" font-size="14">«{est}»</text>'
            ty = y + 39
        it = ' font-style="italic"'
        sub = ' text-decoration="underline"'
        s += f'<text x="{cx}" y="{ty}" text-anchor="middle" font-size="17" font-weight="600"{it if abstracta else ""}>{escape(nombre)}</text>'
        yy = y + hh + 6
        for t in atr:
            s += f'<text x="{x+11}" y="{yy+16}" xml:space="preserve"{sub if t in de_clase else ""}>{escape(t)}</text>'
            yy += FILA
        if hm:
            s += f'<line x1="{x}" x2="{x+w}" y1="{y+hh+ha}" y2="{y+hh+ha}" {borde}/>'
            yy = y + hh + ha + 6
            for t in met:
                s += f'<text x="{x+11}" y="{yy+16}" xml:space="preserve"{it if t in met_abs else ""}{sub if t in de_clase else ""}>{escape(t)}</text>'
                yy += FILA
        self.formas.append(s)

    # ---------- relaciones ----------
    def relacion(self, a, b, nombre, card_a, card_b, camino, tipo='asociacion', nombre_en=None, lado='der'):
        """La flecha va de a hacia b y el nombre se lee en ese sentido. En composicion y agregacion, a es el todo.

        camino: lista de puntos. El primero sale de a y el ultimo llega a b, como ('der'|'izq', y) o
        ('arriba'|'abajo', x). Los del medio son (x, y); con None se copia la coordenada del punto anterior.
        nombre_en=(x, y, 'start'|'middle'|'end') fija el nombre a mano. lado='izq' lo pone a la izquierda
        de un tramo vertical (o arriba de uno horizontal).
        """
        quien = f'{self.nombres[a]} - {self.nombres[b]}'
        if not nombre:
            self.avisos.append(f'{quien}: falta el nombre de la relacion')
        card_a, card_b = card_a or '', card_b or ''
        for c in (card_a, card_b):
            m = CARDINALIDAD.fullmatch(c.strip())
            if not m or (m[2] or '*') != '*' and int(m[1]) > int(m[2]):
                self.avisos.append(f'{quien}: cardinalidad "{c}" invalida; usar 1, 0..1, 0..*, 1..* o n..m, de menor a mayor')
        if re.search('[▶◀▲▼►◄]', nombre or ''):
            self.avisos.append(f'{quien}: el nombre no lleva triangulos')
        self.tipos.add(tipo)
        self.relaciones.append([self.nombres[a], self.nombres[b]])
        self.conectadas |= {a, b}
        if tipo == 'composicion':
            todo = card_a.strip()
            if todo not in ('1', '0..1'):
                self.avisos.append(f'{quien}: en una composicion la parte es de un solo todo; del lado de '
                                   f'{self.nombres[a]} va 1 o 0..1, no "{card_a}"')
            if todo == '1':
                self.composiciones.setdefault(b, set()).add(a)
        pts = self._puntos(a, b, camino)
        marca = {'composicion': ' marker-start="url(#comp)"', 'agregacion': ' marker-start="url(#agr)"', 'asociacion': ''}[tipo]
        self._linea(pts, marca + ' marker-end="url(#nav)"', (a, b), quien)
        self._cardinalidad(pts[0], pts[1], card_a, 8, tipo != 'asociacion')
        self._cardinalidad(pts[-1], pts[-2], card_b, 13, False)
        if nombre_en:
            self._rotulo(*nombre_en[:2], nombre, nombre_en[2], True)
            return
        (x1, y1), (x2, y2) = max(zip(pts, pts[1:]), key=lambda s: abs(s[0][0] - s[1][0]) + abs(s[0][1] - s[1][1]))
        if y1 == y2:
            self._rotulo((x1 + x2) / 2, y1 + (23 if lado == 'der' else -8), nombre, 'middle', True)
        else:
            self._rotulo(x1 + (10 if lado == 'der' else -10), (y1 + y2) / 2 + 5, nombre, 'start' if lado == 'der' else 'end', True)

    def _puntos(self, a, b, camino):
        def borde(k, p):
            lado, v = p
            ini, fin = (self.arriba(k), self.abajo(k)) if lado in ('der', 'izq') else (self.izq(k), self.der(k))
            if not ini + MEDIO_ROMBO <= v <= fin - MEDIO_ROMBO:
                self.avisos.append(f'{self.nombres[a]} - {self.nombres[b]}: la linea no toca a {self.nombres[k]}; '
                                   f'en el lado {lado} va entre {ini + MEDIO_ROMBO:.0f} y {fin - MEDIO_ROMBO:.0f}, no en {v:.0f}')
            return {'der': (self.der(k), v), 'izq': (self.izq(k), v), 'arriba': (v, self.arriba(k)), 'abajo': (v, self.abajo(k))}[lado]
        fin = borde(b, camino[-1])
        pts = [borde(a, camino[0])]
        for x, y in camino[1:-1]:
            pts.append((pts[-1][0] if x is None else x, pts[-1][1] if y is None else y))
        u = pts[-1]
        if u[0] != fin[0] and u[1] != fin[1]:   # cierra con un codo segun el lado de llegada
            pts.append((u[0], fin[1]) if camino[-1][0] in ('der', 'izq') else (fin[0], u[1]))
        return pts + [fin]

    def _linea(self, pts, marcas, extremos, quien, guion=False):
        d = 'M' + 'L'.join(f'{x} {y}' for x, y in pts)
        self.lineas.append(f'<path d="{d}" fill="none" stroke="#333" stroke-width="1.5"{" stroke-dasharray=" + chr(34) + "8 5" + chr(34) if guion else ""}{marcas}/>')
        for p, q in zip(pts, pts[1:]):
            self.segmentos.append((p, q, quien))

    def _cardinalidad(self, p, q, t, sep, rombo):
        (x, y), (x2, y2) = p, q
        if y == y2:
            s = 1 if x2 > x else -1
            self._rotulo(x + s * sep, y - (13 if rombo else 8), t, 'start' if s > 0 else 'end')
        else:
            self._rotulo(x + (14 if rombo else 8), y + 20 if y2 > y else y - 10, t)

    def _rotulo(self, x, y, t, ancla='start', cursiva=False):
        w = _F['r'].getlength(t)
        x0 = x - {'start': 0, 'middle': w / 2, 'end': w}[ancla]
        self.rotulos.append((x0, y - 12, x0 + w, y + 3, t))
        self.formas.append(f'<text x="{x}" y="{y}" text-anchor="{ancla}" font-size="15"{" font-style=" + chr(34) + "italic" + chr(34) if cursiva else ""}>{escape(t)}</text>')

    def herencia(self, padre, hijas, y_barra=None):
        """Generalizacion con una barra comun. Las hijas van debajo de la clase padre."""
        self._con_barra(padre, hijas, y_barra, f'herencia de {self.nombres[padre]}')

    def _con_barra(self, padre, hijas, y_barra, quien, guion=False):
        yb = y_barra or min(self.arriba(h) for h in hijas) - 45
        xs = [self.centro(h) for h in hijas] + [self.centro(padre)]
        self.conectadas |= {padre, *hijas}
        self.con_hijas.add(padre)
        self.hereda += [[self.nombres[h], self.nombres[padre]] for h in hijas]
        self._linea([(self.centro(padre), yb), (self.centro(padre), self.abajo(padre))], ' marker-end="url(#gen)"', (), quien, guion)
        self._linea([(min(xs), yb), (max(xs), yb)], '', (), quien, guion)
        for h in hijas:
            self._linea([(self.centro(h), yb), (self.centro(h), self.arriba(h))], '', (), quien, guion)

    def implementa(self, clase, interfaz, y_barra=None):
        """Linea punteada con triangulo; la clase va debajo de la interfaz. Si son varias, una lista: van con una barra comun."""
        if not isinstance(clase, str):
            return self._con_barra(interfaz, clase, y_barra, f'implementaciones de {self.nombres[interfaz]}', True)
        self.conectadas |= {clase, interfaz}
        self.con_hijas.add(interfaz)
        self.hereda.append([self.nombres[clase], self.nombres[interfaz]])
        x = self.centro(interfaz)
        if not self.izq(clase) <= x <= self.der(clase):
            self.avisos.append(f'{self.nombres[clase]} no esta debajo de {self.nombres[interfaz]}: la linea no la toca')
        self._linea([(x, self.arriba(clase)), (x, self.abajo(interfaz))], ' marker-end="url(#gen)"', (), 'implementa', True)

    def referencias(self, x, y):
        """Reserva el lugar. Se dibujan al guardar, solo con los roles y las lineas que el diagrama usa."""
        self.lugar_referencias = (x, y)

    def _dibujar_referencias(self):
        x, y = self.lugar_referencias
        t = TEXTOS[self.idioma]
        colores = [(c, s) for c, s in zip(COLOR_ORDEN, t['colores']) if c in self.roles]
        tipos = (('composicion', 'comp'), ('agregacion', 'agr'), ('asociacion', None))
        lineas = [(m, s) for (tipo, m), s in zip(tipos, t['lineas']) if tipo in self.tipos]
        for i, (c, s) in enumerate(colores):
            self.formas.append(f'<rect x="{x}" y="{y+i*30}" width="26" height="18" fill="{COLOR[c]}" stroke="#333"/>')
            self._rotulo(x + 56, y + 14 + i * 30, s)
        if self.activas:
            yy = y + len(colores) * 30
            self.formas.append(f'<path d="M{x} {yy}h26v18h-26zM{x+4} {yy}v18M{x+22} {yy}v18" fill="none" stroke="#333"/>')
            self._rotulo(x + 56, yy + 14, t['activa'])
            y += 30
        for i, (m, s) in enumerate(lineas):
            yy = y + len(colores) * 30 + 15 + i * 30
            ini = f' marker-start="url(#{m})"' if m else ''
            self.lineas.append(f'<path d="M{x-8} {yy}L{x+44} {yy}" fill="none" stroke="#333" stroke-width="1.5"{ini} marker-end="url(#nav)"/>')
            self._rotulo(x + 56, yy + 5, s)
        if any(re.match(r'- /?\w+:', m) for ms in self.miembros.values() for m in ms):
            self._rotulo(x, y + (len(colores) + len(lineas)) * 30 + 20, t['omitidos'])

    # ---------- consistencia con el diagrama de casos de uso ----------
    def verificar_casos(self, casos, gestionar=None, pasos=None):
        """Compara los metodos de los controladores con el DCU. Llamarla antes de guardar.

        casos: nombres de los casos que inicia un actor, escritos como en el DCU, salvo los Gestionar X.
        gestionar: {'Gestionar Socios': ['registrarAlumno', ...]}, las operaciones de cada Gestionar X.
        pasos: {'Responder Presupuesto': ['consultarPresupuesto']}, los demas metodos que necesita algun paso de un caso.
        Los casos de subfuncion (include o extend) no van: los resuelven los objetos en los que se delega.
        """
        self.casos, self.gestionar, self.pasos = list(casos), dict(gestionar or {}), dict(pasos or {})

        def plano(t):
            t = t.lower().replace('ñ', 'ni').translate(str.maketrans('áéíóúü', 'aeiouu'))
            return re.sub(r'[\W_]', '', t)
        donde = {}
        for c, ms in self.controladores.items():
            for m in ms:
                donde.setdefault(plano(m), []).append((m, c))
        usados = set()
        for caso in casos:
            if plano(caso) not in donde:
                self.avisos.append(f'DCU: ningun controlador tiene un metodo con el nombre del caso "{caso}"')
            usados.add(plano(caso))
        for caso, ops in (gestionar or {}).items():
            cs = set()
            for o in ops:
                usados.add(plano(o))
                cs |= {c for _, c in donde.get(plano(o), [])}
                if plano(o) not in donde:
                    self.avisos.append(f'DCU: falta el metodo "{o}" del caso "{caso}"')
            if not ops:
                self.avisos.append(f'DCU: "{caso}" no tiene operaciones')
            if len(cs) > 1:
                self.avisos.append(f'DCU: "{caso}" esta repartido entre {", ".join(sorted(cs))}; va en un solo controlador')
        for caso, ms in self.pasos.items():
            if caso not in self.casos and caso not in self.gestionar:
                self.avisos.append(f'DCU: "{caso}" tiene metodos de sus pasos y no es un caso indicado')
            suyos = {c for n in [caso, *self.gestionar.get(caso, ())] for _, c in donde.get(plano(n), [])}
            for m in ms:
                usados.add(plano(m))
                if plano(m) not in donde:
                    self.avisos.append(f'DCU: falta el metodo "{m}", de un paso de "{caso}"')
                elif suyos and not suyos & {c for _, c in donde[plano(m)]}:
                    self.avisos.append(f'DCU: "{m}" es de "{caso}"; va en {", ".join(sorted(suyos))}')
        for p, ms in donde.items():
            for m, c in ms:
                if p not in usados:
                    self.avisos.append(f'DCU: {c}.{m} no corresponde a ningun caso de uso')
            if len(ms) > 1:
                self.avisos.append(f'DCU: "{ms[0][0]}" esta en mas de un controlador')

    # ---------- control y salida ----------
    def _controlar_modelo(self):
        """Lo que no depende del dibujo: que cada elemento tenga sentido en el conjunto."""
        propias = {self.nombres[k] for k in self.cajas if k not in self.enumeraciones}
        for k in self.cajas:
            n = self.nombres[k]
            if k in self.enumeraciones:
                usada = any(re.search(rf'\b{re.escape(n)}\b', t) for c, ms in self.miembros.items() if c != n for t in ms)
                if not usada and k not in self.conectadas:
                    self.avisos.append(f'{n}: ningun atributo ni metodo usa esta enumeracion')
                continue
            if k not in self.conectadas and len(self.cajas) > 1:
                self.avisos.append(f'{n}: no se relaciona con ninguna clase')
            if k in self.abstractas and k not in self.con_hijas:
                self.notas.append(f'{n} es abstracta y no tiene subclases')
            if k in self.interfaces and k not in self.con_hijas:
                self.notas.append(f'{n} es una interfaz y nadie la implementa')
            for t in self.miembros[n]:
                m = re.match(r'^[+\-#~] /?\w+: (.+)$', t)
                repetidas = propias & set(re.findall(r'\w+', re.sub(r'\{.*?\}|=.*', '', m[1]))) if m else ()
                for c in sorted(repetidas):
                    self.avisos.append(f'{n}: "{t}" ya es una clase del diagrama; va como relacion con {c}, no como atributo')
        for parte, todos in self.composiciones.items():
            if len(todos) > 1:
                self.avisos.append(f'{self.nombres[parte]}: es parte obligatoria de {" y de ".join(sorted(self.nombres[t] for t in todos))}; '
                                   'una parte es de un solo todo. Usar 0..1 en cada uno, o que una sea agregacion')

    def _controlar_cruces(self):
        for i, ((x1, y1), (x2, y2), q) in enumerate(self.segmentos):
            for (x3, y3), (x4, y4), q2 in self.segmentos[i + 1:]:
                if q == q2:
                    continue
                if x1 == x2 == x3 == x4 and min(max(y1, y2), max(y3, y4)) > max(min(y1, y2), min(y3, y4)) or \
                        y1 == y2 == y3 == y4 and min(max(x1, x2), max(x3, x4)) > max(min(x1, x2), min(x3, x4)):
                    self.avisos.append(f'las lineas {q} y {q2} van una encima de la otra')
                elif (x1 == x2) != (x3 == x4):
                    (vx, a, b), (hy, c, d) = ((x1, y1, y2), (y3, x3, x4)) if x1 == x2 else ((x3, y3, y4), (y1, x1, x2))
                    if min(c, d) < vx < max(c, d) and min(a, b) < hy < max(a, b):
                        self.notas.append(f'las lineas {q} y {q2} se cruzan; si se puede, reubicar')

    def _controlar(self):
        ks = list(self.cajas)
        for i, a in enumerate(ks):
            ax, ay, aw, ah = self.cajas[a]
            if ax < 10 or ay < 10 or ax + aw > self.W - 10 or ay + ah > self.H - 10:
                self.avisos.append(f'{self.nombres[a]} se sale del lienzo')
            for b in ks[i + 1:]:
                bx, by, bw, bh = self.cajas[b]
                if ax < bx + bw + 15 and bx < ax + aw + 15 and ay < by + bh + 15 and by < ay + ah + 15:
                    self.avisos.append(f'{self.nombres[a]} y {self.nombres[b]} se pisan o estan pegadas')
        for (x1, y1), (x2, y2), q in self.segmentos:
            if x1 != x2 and y1 != y2:
                self.avisos.append(f'{q}: tramo en diagonal')
            for k in ks:
                x, y, w, h = self.cajas[k]
                if max(x1, x2) > x + 1 and min(x1, x2) < x + w - 1 and max(y1, y2) > y + 1 and min(y1, y2) < y + h - 1:
                    self.avisos.append(f'{q}: la linea cruza la clase {self.nombres[k]}')
        for i, (a, b, c, d, t) in enumerate(self.rotulos):
            if a < 0 or b < 0 or c > self.W or d > self.H:
                self.avisos.append(f'el texto "{t}" se sale del lienzo')
            for k in ks:
                x, y, w, h = self.cajas[k]
                if a < x + w and c > x and b < y + h and d > y:
                    self.avisos.append(f'el texto "{t}" pisa la clase {self.nombres[k]}')
            for (x1, y1), (x2, y2), q in self.segmentos:
                if min(x1, x2) < c and max(x1, x2) > a and min(y1, y2) < d and max(y1, y2) > b:
                    self.avisos.append(f'el texto "{t}" pisa la linea {q}')
            for a2, b2, c2, d2, t2 in self.rotulos[i + 1:]:
                if a < c2 and c > a2 and b < d2 and d > b2:
                    self.avisos.append(f'los textos "{t}" y "{t2}" se pisan')

    def resumen(self):
        """Que contiene el diagrama, sin nada del dibujo, para poder compararlo con otros."""
        return {'diagrama': 'clases', 'clases': self.miembros, 'controladores': self.controladores,
                'casos': self.casos, 'gestionar': self.gestionar, 'pasos': self.pasos,
                'relaciones': self.relaciones, 'hereda': self.hereda, 'roles': self.rol_de, 'activas': self.activas,
                'abstractas': [self.nombres[k] for k in self.cajas if k in self.abstractas | self.interfaces], 'avisos': list(dict.fromkeys(self.avisos))}

    def guardar(self, ruta):
        if self.lugar_referencias:
            self._dibujar_referencias()
        self._controlar()
        self._controlar_modelo()
        self._controlar_cruces()
        marcas = ('<marker id="nav" markerWidth="14" markerHeight="12" refX="12" refY="6" orient="auto" markerUnits="userSpaceOnUse"><path d="M1 1L12 6L1 11" fill="none" stroke="#333" stroke-width="1.5"/></marker>'
                  '<marker id="gen" markerWidth="20" markerHeight="18" refX="18" refY="9" orient="auto" markerUnits="userSpaceOnUse"><path d="M1 1L18 9L1 17Z" fill="#fff" stroke="#333" stroke-width="1.4"/></marker>')
        for i, f in (('comp', '#333'), ('agr', '#fff')):
            marcas += f'<marker id="{i}" markerWidth="26" markerHeight="16" refX="1" refY="8" orient="auto" markerUnits="userSpaceOnUse"><path d="M1 8L12 2L23 8L12 14Z" fill="{f}" stroke="#333" stroke-width="1.4"/></marker>'
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.W} {self.H}" width="{self.W}" height="{self.H}" '
               f'font-family="{FAMILIA}, Arial, sans-serif" font-size="16" fill="#111"><defs>{marcas}</defs>'
               f'<rect width="{self.W}" height="{self.H}" fill="#fff"/>' + ''.join(self.lineas) + ''.join(self.formas) + '</svg>')
        ruta = os.path.abspath(ruta)
        self._png(svg, ruta)
        with open(os.path.splitext(ruta)[0] + '.resumen.json', 'w', encoding='utf-8') as f:
            json.dump(self.resumen(), f, ensure_ascii=False, indent=1)
        for a in dict.fromkeys(self.avisos):
            print('AVISO:', a)
        for n in dict.fromkeys(self.notas):
            print('NOTA:', n)
        print('OK' if not self.avisos else f'{len(set(self.avisos))} avisos', '->', ruta)
        if self.avisos:
            sys.exit(1)

    def _png(self, svg, ruta):
        _a_png(svg, ruta, self.W, self.H)


COLOR_ORDEN = ('controlador', 'dominio', 'fabricacion', 'enumeracion')
