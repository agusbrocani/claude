"""Dibuja diagramas de casos de uso con un estilo fijo (Larman) y avisa si algo no cumple.

    from casos_de_uso import CasosDeUso
    d = CasosDeUso(1660, 1110)                       # idioma='en' para ingles
    d.limite(300, 40, 1040, 915, 'Nombre del sistema')
    d.actor('so', 130, 645, 'Socio')                 # persona; tipo='sistema' dibuja la caja «actor»
    d.caso('sp', 520, 750, 'Solicitar Préstamo')     # subfuncion=True para los incluidos y los que extienden
    d.comunica('so', 'sp')
    d.incluye('base', 'incluido')
    d.extiende('extension', 'base', 'Punto', 'si pasa tal cosa')
    d.referencias(60, 1005)
    d.guardar('casos.png')                           # deja casos.resumen.json, e imprime AVISO y termina con codigo 1 si hay problemas
"""
import base64, glob, json, math, os, re, shutil, subprocess, sys, tempfile
from html import escape
from pathlib import Path
from PIL import ImageFont

TAM15 = 'font-size="15"'
VERDE, NARANJA, VIOLETA = '#E3F1EC', '#FCEBCB', '#E4E0FB'
TEXTOS = {
    'es': {'puntos': 'Puntos de extensión:', 'persona': 'Actor humano', 'sistema': 'Actor que no es una persona',
           'objetivo': 'Caso de uso de objetivo de usuario', 'sub': 'Caso de uso de subfunción',
           'com': 'Comunicación: el actor participa en el caso de uso',
           'inc': '«include»: para no repetir pasos. El caso base usa los del caso al que apunta',
           'ext': '«extend»: para agregar pasos opcionales al caso al que apunta, si se cumple la condición'},
    'en': {'puntos': 'Extension points:', 'persona': 'Human actor', 'sistema': 'Non-human actor',
           'objetivo': 'User-goal use case', 'sub': 'Subfunction use case',
           'com': 'Communication: the actor takes part in the use case',
           'inc': '«include»: to avoid repeating steps. The base case uses those of the case it points to',
           'ext': '«extend»: to add optional steps to the case it points to, if the condition is met'},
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


_F = {t: _fuente('FiraSans-Regular.ttf', t) for t in (14, 15, 16)}


class CasosDeUso:
    def __init__(self, ancho, alto, idioma='es'):
        self.W, self.H, self.idioma, self.T = ancho, alto, idioma, TEXTOS[idioma]
        self.marco, self.casos, self.actores = None, {}, {}
        self.lineas, self.formas, self.segmentos, self.pendientes = [], [], [], []
        self.textos, self.avisos, self.notas = [], [], []
        self.con, self.inc, self.ext = [], [], []

    # ---------- elementos ----------
    def limite(self, x, y, w, h, nombre):
        self.marco = (x, y, w, h)
        self.lineas.insert(0, f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#FBFBFB" stroke="#333" stroke-width="1.6"/>')
        self._texto(x + w / 2, y + 28, nombre, 'middle', extra='font-size="18" font-weight="600"', tam=16)

    def actor(self, k, x, y, nombre, tipo='persona', rol='principal'):
        """tipo: persona | sistema (caja «actor», para lo que no es una persona). rol: principal | apoyo."""
        if tipo == 'persona':
            self._monigote(x, y, 1)
            self._texto(x, y + 60, nombre, 'middle', extra='font-weight="600"')
            medio = 34
        else:
            w = max(170, _F[16].getlength(nombre) + 50)
            self.formas.append(f'<rect x="{x-w/2}" y="{y-30}" width="{w}" height="60" fill="{VIOLETA}" stroke="#333" stroke-width="1.4"/>'
                               f'<text x="{x}" y="{y-8}" text-anchor="middle" font-size="14">«actor»</text>'
                               f'<text x="{x}" y="{y+15}" text-anchor="middle" font-weight="600">{escape(nombre)}</text>')
            medio = w / 2
        self.actores[k] = (x, y, medio, nombre, rol, tipo)

    def _monigote(self, x, y, e):
        g = lambda v: round(v * e, 1)
        self.formas.append(f'<g fill="none" stroke="#333" stroke-width="1.8"><circle cx="{x}" cy="{y-g(32)}" r="{g(12)}" fill="#fff"/>'
                           f'<path d="M{x} {y-g(20)}V{y+g(12)}M{x-g(20)} {y-g(8)}H{x+g(20)}M{x} {y+g(12)}L{x-g(17)} {y+g(38)}M{x} {y+g(12)}L{x+g(17)} {y+g(38)}"/></g>')

    def caso(self, k, x, y, nombre, subfuncion=False, puntos=()):
        """nombre admite un salto de linea. puntos: etiquetas de los puntos de extension que declara."""
        renglones = nombre.split('\n')
        ancho = max(_F[16].getlength(r) for r in renglones)
        rx = max(135, ancho / 1.6)
        ry = 36
        if puntos:
            rx, ry = max(150, rx, max(_F[14].getlength(p) for p in puntos) / 1.5), 60 + 14 * (len(puntos) - 1)
        self.casos[k] = (x, y, rx, ry, nombre.replace('\n', ' '), tuple(puntos), subfuncion)
        s = f'<ellipse cx="{x}" cy="{y}" rx="{rx:.1f}" ry="{ry}" fill="{NARANJA if subfuncion else VERDE}" stroke="#333" stroke-width="1.4"/>'
        if puntos:
            yl = y - ry + 46
            dx = rx * math.sqrt(1 - ((yl - y) / ry) ** 2)
            s += (f'<line x1="{x-dx:.1f}" x2="{x+dx:.1f}" y1="{yl}" y2="{yl}" stroke="#333" stroke-width="1.2"/>'
                  f'<text x="{x}" y="{yl-11}" text-anchor="middle">{escape(nombre)}</text>'
                  f'<text x="{x}" y="{yl+22}" text-anchor="middle" font-size="14" font-weight="600">{self.T["puntos"]}</text>')
            for i, p in enumerate(puntos):
                s += f'<text x="{x}" y="{yl+42+i*18}" text-anchor="middle" font-size="14">{escape(p)}</text>'
        else:
            for i, r in enumerate(renglones):
                s += f'<text x="{x}" y="{y+5.5+(i-(len(renglones)-1)/2)*20}" text-anchor="middle">{escape(r)}</text>'
        self.formas.append(s)
        if self.idioma == 'es' and not re.search(r'(ar|er|ir|ír)(se)?$', renglones[0].split()[0].lower()):
            self.avisos.append(f'"{nombre}": el nombre debe empezar con un verbo en infinitivo')

    # ---------- relaciones ----------
    def comunica(self, actor, *casos):
        x, y, medio, nombre, rol, _ = self.actores[actor]
        for c in casos:
            s = 1 if self.casos[c][0] > x else -1
            if (rol == 'principal') != (s == 1):
                self.avisos.append(f'{nombre}: los actores principales van a la izquierda y los de apoyo a la derecha')
            p = (x + s * medio, y)
            q = self._borde(c, *p)
            self._linea(p, q, '', (c,), f'{nombre} - {self.casos[c][4]}')
            self.con.append((actor, c))

    def incluye(self, base, incluido):
        self._punteada(base, incluido, [('«include»', True)])
        self.inc.append((base, incluido))

    def extiende(self, extension, base, punto, condicion):
        """La flecha va del que extiende al base. punto es la etiqueta declarada en el base; condicion empieza con 'si'."""
        self._punteada(extension, base, [('«extend»', True), (punto + ',', False), (condicion, False)])
        if punto not in self.casos[base][5]:
            self.avisos.append(f'"{self.casos[base][4]}" no declara el punto de extension "{punto}"')
        if not condicion:
            self.avisos.append(f'"{self.casos[extension][4]}": falta la condicion que activa la extension')
        self.ext.append((extension, base, punto))

    def _borde(self, k, x2, y2):
        x, y, rx, ry = self.casos[k][:4]
        dx, dy = x2 - x, y2 - y
        f = 1 / math.hypot(dx / rx, dy / ry)
        return x + dx * f, y + dy * f

    def _punteada(self, a, b, texto):
        p, q = self._borde(a, *self.casos[b][:2]), self._borde(b, *self.casos[a][:2])
        self._linea(p, q, ' stroke-dasharray="8 5" marker-end="url(#n)"', (a, b), f'{self.casos[a][4]} - {self.casos[b][4]}')
        self.pendientes.append((p, q, texto))

    def _linea(self, p, q, extra, extremos, quien):
        self.lineas.append(f'<path d="M{p[0]:.1f} {p[1]:.1f}L{q[0]:.1f} {q[1]:.1f}" stroke="#333" stroke-width="1.5"{extra}/>')
        self.segmentos.append((p, q, extremos, quien))

    def _texto(self, x, y, t, ancla='start', extra='', tam=15):
        w = _F[tam].getlength(t)
        x0 = x - {'start': 0, 'middle': w / 2, 'end': w}[ancla]
        self.textos.append((x0, y - 13, x0 + w, y + 4))
        self.formas.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{ancla}" {extra or TAM15}>{escape(t)}</text>')

    def _libre(self, c):
        """La caja c no toca casos, lineas ni otros textos y queda dentro del limite."""
        if self.marco:
            x, y, w, h = self.marco
            if c[0] < x + 8 or c[1] < y + 8 or c[2] > x + w - 8 or c[3] > y + h - 8:
                return False
        if any(c[0] < t[2] + 4 and c[2] > t[0] - 4 and c[1] < t[3] + 2 and c[3] > t[1] - 2 for t in self.textos):
            return False
        for x, y, rx, ry, *_ in self.casos.values():
            px, py = min(max(x, c[0]), c[2]), min(max(y, c[1]), c[3])
            if ((px - x) / (rx + 6)) ** 2 + ((py - y) / (ry + 5)) ** 2 < 1:
                return False
        for p, q, *_ in self.segmentos:
            n = int(math.dist(p, q) / 4) + 2
            for i in range(n + 1):
                x, y = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n
                if c[0] - 5 < x < c[2] + 5 and c[1] - 2 < y < c[3] + 2:
                    return False
        return True

    def _rotular(self, p, q, texto):
        w, h = max(_F[15].getlength(t) for t, _ in texto), 19 * len(texto) - 2
        largo = math.dist(p, q)
        nx, ny = (q[1] - p[1]) / largo, -(q[0] - p[0]) / largo
        if ny > 0:
            nx, ny = -nx, -ny                    # primero, arriba de la linea
        for d in range(6, 90, 4):
            for pos in (.5, .44, .56, .38, .62, .32, .68, .26, .74):
                for s in (1, -1):
                    r = d + abs(nx) * w / 2 + abs(ny) * h / 2
                    cx, cy = p[0] + (q[0] - p[0]) * pos + s * nx * r, p[1] + (q[1] - p[1]) * pos + s * ny * r
                    if self._libre((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)):
                        for i, (t, it) in enumerate(texto):
                            self._texto(cx - w / 2 if len(texto) > 1 else cx, cy - h / 2 + 13 + i * 19, t,
                                        'start' if len(texto) > 1 else 'middle', 'font-size="15" font-style="italic"' if it else '')
                        return
        self.avisos.append(f'no hay lugar para el texto "{texto[0][0]}"; separar mas los casos de uso')

    def referencias(self, x, y):
        T, f = self.T, self.formas
        self._monigote(x + 22, y + 4, .55)
        self._texto(x + 60, y + 5, T['persona'])
        f.append(f'<rect x="{x}" y="{y+45}" width="44" height="26" fill="{VIOLETA}" stroke="#333"/>')
        self._texto(x + 60, y + 63, T['sistema'])
        for dy, c, t in ((0, VERDE, T['objetivo']), (58, NARANJA, T['sub'])):
            f.append(f'<ellipse cx="{x+356}" cy="{y+dy}" rx="26" ry="13" fill="{c}" stroke="#333"/>')
            self._texto(x + 396, y + dy + 5, t)
        for dy, m, t in ((0, '', T['com']), (29, 1, T['inc']), (58, 1, T['ext'])):
            g = ' stroke-dasharray="8 5" marker-end="url(#n)"' if m else ''
            f.append(f'<path d="M{x+720} {y+dy}H{x+772}" stroke="#333" stroke-width="1.5"{g}/>')
            self._texto(x + 786, y + dy + 5, t)

    # ---------- control y salida ----------
    def _controlar(self):
        nombre = lambda k: self.casos[k][4]
        for k, a in self.actores.items():
            if k not in [c[0] for c in self.con]:
                self.avisos.append(f'el actor {a[3]} no se comunica con ningun caso de uso')
        for k, (x, y, rx, ry, n, puntos, sub) in self.casos.items():
            bases = [b for b, i in self.inc if i == k]
            if not sub and k not in [c[1] for c in self.con]:
                self.avisos.append(f'"{n}": ningun actor llega a este caso de uso')
            if sub and not bases and k not in [e[0] for e in self.ext]:
                self.avisos.append(f'"{n}": es subfuncion y nadie la incluye ni extiende a otro')
            if len(bases) == 1 and k not in [e[0] for e in self.ext]:
                self.notas.append(f'"{n}": lo incluye un solo caso; include sirve si se repite en dos o mas, o si el base es muy largo')
            for p in puntos:
                if len(p) > 32:
                    self.avisos.append(f'"{p}": el punto de extension es una etiqueta corta, no una frase')
            if self.marco:
                a, b, c, d = self.marco
                if x - rx < a + 10 or x + rx > a + c - 10 or y - ry < b + 36 or y + ry > b + d - 10:
                    self.avisos.append(f'"{n}" se sale del limite del sistema o pisa su nombre')
            for k2, (x2, y2, rx2, ry2, n2, *_) in self.casos.items():
                if k < k2 and abs(x - x2) < rx + rx2 + 10 and abs(y - y2) < ry + ry2 + 8:
                    self.avisos.append(f'"{n}" y "{n2}" se pisan o estan pegados')
            for p, q, ext, quien in self.segmentos:
                if k in ext:
                    continue
                m = int(math.dist(p, q) / 4) + 2
                if any(((p[0] + (q[0] - p[0]) * i / m - x) / (rx + 4)) ** 2 + ((p[1] + (q[1] - p[1]) * i / m - y) / (ry + 4)) ** 2 < 1 for i in range(m + 1)):
                    self.avisos.append(f'la linea {quien} cruza "{n}"')
        for t in self.textos:
            if t[0] < 0 or t[2] > self.W or t[3] > self.H:
                self.avisos.append('hay un texto que se sale del lienzo')

    def resumen(self):
        """Que contiene el diagrama, sin nada del dibujo, para poder compararlo con otros."""
        n = {k: c[4] for k, c in self.casos.items()}
        a = {k: x[3] for k, x in self.actores.items()}
        return {'diagrama': 'casos-de-uso',
                'casos': [{'nombre': c[4], 'subfuncion': c[6], 'puntos': list(c[5])} for c in self.casos.values()],
                'actores': [{'nombre': x[3], 'externo': x[5] != 'persona' and x[4] == 'apoyo'} for x in self.actores.values()],
                'comunica': [[a[x], n[c]] for x, c in self.con],
                'incluye': [[n[b], n[i]] for b, i in self.inc],
                'extiende': [[n[e], n[b], p] for e, b, p in self.ext],
                'avisos': list(dict.fromkeys(self.avisos))}

    def guardar(self, ruta):
        for r in sorted(self.pendientes, key=lambda r: -len(r[2])):
            self._rotular(*r)
        self._controlar()
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.W} {self.H}" width="{self.W}" height="{self.H}" '
               f'font-family="{FAMILIA}, Arial, sans-serif" font-size="16" fill="#111"><defs><marker id="n" markerWidth="14" markerHeight="12" '
               'refX="12" refY="6" orient="auto" markerUnits="userSpaceOnUse"><path d="M1 1L12 6L1 11" fill="none" stroke="#333" stroke-width="1.5"/></marker></defs>'
               f'<rect width="{self.W}" height="{self.H}" fill="#fff"/>' + ''.join(self.lineas) + ''.join(self.formas) + '</svg>')
        ruta = os.path.abspath(ruta)
        self._png(svg, ruta)
        avisos = list(dict.fromkeys(self.avisos))
        with open(os.path.splitext(ruta)[0] + '.resumen.json', 'w', encoding='utf-8') as f:
            json.dump(self.resumen(), f, ensure_ascii=False, indent=1)
        for a in avisos:
            print('AVISO:', a)
        for a in dict.fromkeys(self.notas):
            print('NOTA:', a)
        print('OK' if not avisos else f'{len(avisos)} avisos', '->', ruta)
        if avisos:
            sys.exit(1)

    def _png(self, svg, ruta):
        _a_png(svg, ruta, self.W, self.H)
