"""Dibuja el diagrama de estados (UML) de un objeto o de un caso de uso, y avisa si algo no cumple.

Uso minimo:
    from estados import Estados
    d = Estados(900, 400, 'Reserva', clases='diagrama-clases-x.resumen.json')   # sin clases, no compara. idioma='en' para ingles
    d.inicio('I', 60, 200)                        # centro del circulo
    d.estado('PE', 140, 175, 'Pendiente')         # esquina de arriba a la izquierda
    d.estado('CA', 520, 175, 'Cancelada')
    d.fin('F', 800, 200)
    d.transicion('I', 'PE')
    d.transicion('PE', 'CA', 'cancelar()', si='no se retiro', accion='avisar al siguiente')
    d.transicion('CA', 'F')
    d.guardar('diagrama.png')                     # deja diagrama.resumen.json, e imprime AVISO y termina con codigo 1 si hay problemas
"""
import base64, glob, json, os, re, shutil, subprocess, sys, tempfile
from html import escape
from pathlib import Path
from PIL import ImageFont

CAMPOS = {'clases', 'controladores', 'casos', 'gestionar', 'pasos', 'relaciones', 'hereda', 'roles', 'abstractas'}
FIRMA = re.compile(r'^[+\-#~] (\w+)\((.*?)\)\s*(?::\s*([^{]+?))?\s*(?:\{.*\})?$')
LLAMADA = re.compile(r'^(\w+)\((.*)\)$')
TIEMPO = {'es': re.compile(r'^(después de|cuando) .+'), 'en': re.compile(r'^(after|when) .+')}
DE = ('objeto', 'caso')
DE_ESTADO = re.compile(r'estado|state|status', re.I)     # asi se reconoce el atributo, la enumeracion o la clase base del estado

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


_F = {'n': _fuente('FiraSans-Regular.ttf', 15), 'b': _fuente('FiraSans-SemiBold.ttf', 16)}
ALTO, TITULO, FILA = 50, 32, 18          # alto de un estado, de la franja con el nombre de uno compuesto, y de un renglon
RADIO_INICIO, RADIO_FIN = 9, 13
MARGEN = 14                              # el radio de la esquina: mas cerca, la linea queda en el aire
ANCHO_TEXTO = 240                        # a partir de aca, el texto de una transicion se parte en renglones
BORDE = 'stroke="#333" stroke-width="1.4"'


def _ancho(t, f='n'):
    return _F[f].getlength(t)


def plano(t):
    """Para comparar nombres sin importar mayusculas, tildes, espacios ni guiones bajos."""
    t = t.lower().replace('ñ', 'ni').translate(str.maketrans('áéíóúü', 'aeiouu'))
    return re.sub(r'[\W_]', '', t)


def nombres(parametros):
    """Los nombres de los parametros, sin tipo ni valor por defecto. No corta en las comas de adentro de un generico."""
    r, nivel, actual = [], 0, ''
    for c in parametros + ',':
        nivel += (c in '<([{') - (c in '>)]}')
        if c == ',' and not nivel:
            r.append(re.split(r'[:=\s]', actual.strip())[0])
            actual = ''
        else:
            actual += c
    return [x for x in r if x]


class Estados:
    def __init__(self, ancho, alto, sujeto, de='objeto', clases=None, idioma='es'):
        """sujeto: la clase, o el nombre del caso de uso si de='caso'. clases: el .resumen.json del diagrama de clases, si hay."""
        self.W, self.H, self.sujeto, self.de, self.idioma = ancho, alto, sujeto, de, idioma
        self.cajas, self.nombres, self.tipo = {}, {}, {}
        self.trans, self.segmentos, self.rotulos, self.avisos, self.notas = [], [], [], [], []
        self.usa = {'clases': bool(clases), 'enumeracion': None, 'base': None, 'miembros': [], 'hereda': []}
        if de not in DE:
            raise SystemExit(f'de="{de}" no existe; va {" o ".join(DE)}')
        self.c = None
        if clases:
            ruta = Path(clases)
            if not ruta.exists():
                raise SystemExit(f'No existe {ruta}. El resumen del diagrama de clases queda junto a su imagen.')
            self.c = json.loads(ruta.read_text(encoding='utf-8'))
            if self.c.get('diagrama') != 'clases' or CAMPOS - set(self.c):
                raise SystemExit(f'{ruta.name} no es de un diagrama de clases o esta incompleto; volver a correr el script que lo dibuja')

    # ---------- posiciones utiles para ubicar lo que sigue ----------
    def izq(self, k): return self.cajas[k][0]
    def der(self, k): return self.cajas[k][0] + self.cajas[k][2]
    def arriba(self, k): return self.cajas[k][1]
    def abajo(self, k): return self.cajas[k][1] + self.cajas[k][3]
    def centro(self, k): return self.cajas[k][0] + self.cajas[k][2] / 2
    def medio(self, k): return self.cajas[k][1] + self.cajas[k][3] / 2

    # ---------- que contiene ----------
    def _poner(self, k, tipo, caja, nombre):
        if k in self.cajas:
            raise SystemExit(f'el identificador "{k}" esta repetido')
        self.cajas[k], self.tipo[k], self.nombres[k] = caja, tipo, nombre

    def inicio(self, k, x, y):
        """Donde empieza. x, y es el centro. Tambien va uno adentro de un compuesto al que llega una transicion."""
        r = RADIO_INICIO
        self._poner(k, 'inicio', (x - r, y - r, 2 * r, 2 * r), 'el inicio')

    def fin(self, k, x, y):
        r = RADIO_FIN
        self._poner(k, 'fin', (x - r, y - r, 2 * r, 2 * r), 'el fin')

    def estado(self, k, x, y, nombre, ancho=None):
        """El ancho se calcula solo."""
        necesita = _ancho(nombre, 'b') + 32
        w = ancho or max(120, int(necesita / 10 + 1) * 10)
        if necesita > w:
            self.avisos.append(f'{nombre}: el texto necesita {necesita:.0f} de ancho y el estado tiene {w}')
        self._poner(k, 'estado', (x, y, w, ALTO), nombre)

    def compuesto(self, k, x, y, ancho, alto, nombre):
        """Un estado que agrupa a otros: los que se ubiquen adentro. Lo que sale de su borde vale para todos ellos."""
        self._poner(k, 'compuesto', (x, y, ancho, alto), nombre)

    def transicion(self, a, b, evento='', si=None, accion=None, camino=None, lado=None, en=None):
        """De a hacia b, con el texto 'evento [si] / accion'.

        camino: sin indicarlo, una linea recta si quedan enfrentados. Si no, una lista: el primero sale de a y el ultimo
        llega a b, como ('der'|'izq', y) o ('arriba'|'abajo', x); los del medio son (x, y), con None para no cambiar esa coordenada.
        Una transicion de un estado a si mismo lleva solo el lado: camino='arriba'|'abajo'|'der'|'izq'.
        La de un compuesto a si mismo se escribe adentro, sin flecha: no lleva camino.
        lado: 'arriba'|'abajo' o 'izq'|'der' de la linea, para el texto. en=(x, y, 'start'|'middle'|'end') lo fija a mano.
        """
        for k in (a, b):
            if k not in self.cajas:
                raise SystemExit(f'transicion {a} -> {b}: "{k}" no existe; ponerlo antes')
        partes = [p for p in (evento, f'[{si}]' if si else '', f'/ {accion}' if accion else '') if p]
        texto = ' '.join(partes)
        t = {'a': a, 'b': b, 'evento': evento, 'si': si, 'accion': accion, 'texto': texto}
        t['quien'] = f'{self.nombres[a]} -> {self.nombres[b]}' + (f' ({texto})' if texto else '')
        self.trans.append(t)
        if a == b and self.tipo[a] == 'compuesto':
            self._adentro_del_compuesto(t)
            return
        t['pts'] = self._bucle(a, camino or 'arriba') if a == b else self._puntos(t, camino or self._recto(t))
        self.segmentos += [(p, q, t) for p, q in zip(t['pts'], t['pts'][1:])]
        if not texto:
            return
        lineas = [texto]
        if _ancho(texto) > ANCHO_TEXTO:
            lineas = [' '.join(partes[:-1]), partes[-1]] if len(partes) > 1 and _ancho(' '.join(partes[:-1])) <= ANCHO_TEXTO else partes
        self._rotular(t, lineas, lado, en)

    def _adentro_del_compuesto(self, t):
        """Una flecha que volviera al borde no diria en cual de los de adentro queda: va escrita, un renglon por evento."""
        k, t['pts'] = t['a'], []
        y = self.arriba(k) + TITULO + 20 + FILA * sum(1 for o in self.trans if o is not t and o['a'] == o['b'] == k)
        t['rotulo'] = (self.izq(k) + 14, y, 'start', [t['texto']])
        self.rotulos.append((self.izq(k) + 14, y - 12, self.izq(k) + 14 + _ancho(t['texto']), y + 4, t['texto'], t))

    def _adentro(self, k, c):
        """Si k esta dentro del compuesto c."""
        (x, y, w, h), (cx, cy, cw, ch) = self.cajas[k], self.cajas[c]
        return k != c and self.tipo[c] == 'compuesto' and cx <= x + w / 2 <= cx + cw and cy <= y + h / 2 <= cy + ch and w * h < cw * ch

    def _grupos(self, k):
        """Los compuestos que lo contienen, del mas chico al mas grande."""
        return sorted((c for c in self.cajas if self._adentro(k, c)), key=lambda c: self.cajas[c][2] * self.cajas[c][3])

    # ---------- caminos ----------
    def _recto(self, t):
        a, b = t['a'], t['b']
        arr, aba = max(self.arriba(a), self.arriba(b)), min(self.abajo(a), self.abajo(b))
        iz, de = max(self.izq(a), self.izq(b)), min(self.der(a), self.der(b))
        if aba - arr > 0 and not (self._adentro(a, b) or self._adentro(b, a)):
            y = (arr + aba) / 2
            return [('der', y), ('izq', y)] if self.izq(b) >= self.der(a) else [('izq', y), ('der', y)]
        if de - iz > 0 and not (self._adentro(a, b) or self._adentro(b, a)):
            x = (iz + de) / 2
            return [('abajo', x), ('arriba', x)] if self.arriba(b) >= self.abajo(a) else [('arriba', x), ('abajo', x)]
        raise SystemExit(f'{t["quien"]}: no quedan enfrentados; indicar el camino')

    def _puntos(self, t, camino):
        def borde(k, p):
            lado, v = p
            if self.tipo[k] in ('inicio', 'fin'):                      # en un circulo la linea sale del medio
                v = self.medio(k) if lado in ('der', 'izq') else self.centro(k)
            else:
                ini, fin = (self.arriba(k), self.abajo(k)) if lado in ('der', 'izq') else (self.izq(k), self.der(k))
                if not ini + MARGEN <= v <= fin - MARGEN:
                    self.avisos.append(f'{t["quien"]}: la linea no toca bien a {self.nombres[k]}; en el lado {lado} va entre '
                                       f'{ini + MARGEN:.0f} y {fin - MARGEN:.0f}, no en {v:.0f}')
            return {'der': (self.der(k), v), 'izq': (self.izq(k), v), 'arriba': (v, self.arriba(k)), 'abajo': (v, self.abajo(k))}[lado]
        fin, pts = borde(t['b'], camino[-1]), [borde(t['a'], camino[0])]
        for x, y in camino[1:-1]:
            pts.append((pts[-1][0] if x is None else x, pts[-1][1] if y is None else y))
        u = pts[-1]
        if u[0] != fin[0] and u[1] != fin[1]:                          # cierra con un codo segun el lado de llegada
            pts.append((u[0], fin[1]) if camino[-1][0] in ('der', 'izq') else (fin[0], u[1]))
        return [p for i, p in enumerate(pts + [fin]) if i == 0 or p != pts[i - 1]]

    def _bucle(self, k, lado):
        if lado not in ('arriba', 'abajo', 'der', 'izq'):
            raise SystemExit(f'{self.nombres[k]}: una transicion a si mismo lleva en camino solo el lado')
        s, x, y = 34, self.centro(k), self.medio(k)
        if lado in ('arriba', 'abajo'):
            y0 = self.arriba(k) if lado == 'arriba' else self.abajo(k)
            y1 = y0 - s if lado == 'arriba' else y0 + s
            return [(x - 28, y0), (x - 28, y1), (x + 28, y1), (x + 28, y0)]
        x0 = self.izq(k) if lado == 'izq' else self.der(k)
        x1 = x0 - s if lado == 'izq' else x0 + s
        return [(x0, y - 14), (x1, y - 14), (x1, y + 14), (x0, y + 14)]

    def _rotular(self, t, lineas, lado, en):
        n = len(lineas)
        if en:
            x, y, ancla = en
        else:
            p, q = max(zip(t['pts'], t['pts'][1:]), key=lambda s: abs(s[0][0] - s[1][0]) + abs(s[0][1] - s[1][1]))
            if t['a'] == t['b']:                                       # en un bucle, del lado de afuera
                p, q = t['pts'][1], t['pts'][2]
                if p[1] == q[1]:
                    lado = lado or ('arriba' if p[1] < self.medio(t['a']) else 'abajo')
                else:
                    lado = lado or ('izq' if p[0] < self.centro(t['a']) else 'der')
            if p[1] == q[1]:
                x, ancla = (p[0] + q[0]) / 2, 'middle'
                y = p[1] + 19 if lado == 'abajo' else p[1] - 8 - FILA * (n - 1)
            else:
                x, ancla = (p[0] - 9, 'end') if lado == 'izq' else (p[0] + 9, 'start')
                y = (p[1] + q[1]) / 2 + 5 - FILA * (n - 1) / 2
        t['rotulo'] = (x, y, ancla, lineas)
        for i, l in enumerate(lineas):
            w, yy = _ancho(l), y + i * FILA
            x0 = x - {'start': 0, 'middle': w / 2, 'end': w}[ancla]
            self.rotulos.append((x0, yy - 12, x0 + w, yy + 4, l, t))

    # ---------- que tenga sentido ----------
    def _salidas(self, k):
        """Las transiciones que valen en un estado: las suyas y las de los compuestos que lo contienen."""
        return [t for o in [k, *self._grupos(k)] for t in self.trans if t['a'] == o]

    def _llega(self, k):
        """Donde se entra al llegar a k: a un compuesto, por su inicio."""
        if self.tipo[k] != 'compuesto':
            return [k]
        dentro = [i for i in self.cajas if self.tipo[i] == 'inicio' and self._grupos(i)[:1] == [k]]
        return [x for i in dentro for t in self.trans if t['a'] == i for x in self._llega(t['b'])]

    def _controlar_modelo(self):
        a, n = self.avisos, self.nombres
        por = lambda tipo: [k for k in self.cajas if self.tipo[k] == tipo]
        simples, compuestos = por('estado'), por('compuesto')
        if len(simples) < 2:
            a.append('tiene menos de dos estados: no hay nada que mostrar en este diagrama')
        vistos = {}
        for k in simples + compuestos:
            if plano(n[k]) in vistos:
                a.append(f'el estado "{n[k]}" esta repetido')
            vistos[plano(n[k])] = k
            if self.idioma == 'es' and re.fullmatch(r'\w+(ar|er|ir)', re.match(r'\w[^\WA-Z]*', n[k])[0]):
                self.notas.append(f'"{n[k]}" parece una accion; un estado es una condicion en la que el objeto permanece')
        inicios = [k for k in por('inicio') if not self._grupos(k)]
        if len(inicios) != 1:
            a.append(f'tiene que haber un inicio fuera de los compuestos, y hay {len(inicios)}')
        for k in por('inicio'):
            if len([t for t in self.trans if t['a'] == k]) != 1:
                a.append('del inicio sale una sola transicion')
            if any(t['b'] == k for t in self.trans):
                a.append('al inicio no llega ninguna transicion')
            for t in (t for t in self.trans if t['a'] == k and t['si']):
                a.append(f'{t["quien"]}: la transicion del inicio no lleva condicion')
        if any(self.tipo[t['a']] == 'fin' for t in self.trans):
            a.append('del fin no sale ninguna transicion')
        for c in compuestos:
            dentro = [k for k in simples if c in self._grupos(k)]
            if len(dentro) < 2:
                a.append(f'{n[c]}: un compuesto agrupa dos estados o mas')
            if not any(t['a'] == c != t['b'] for t in self.trans):
                a.append(f'{n[c]}: no sale ninguna transicion de su borde; si no ahorra lineas, sobra')
            if any(t['b'] == c != t['a'] for t in self.trans) and not self._llega(c):
                a.append(f'{n[c]}: le llega una transicion y no se sabe en que estado entra; ponerle un inicio adentro')
        for t in self.trans:
            if not t['evento'] and self.tipo[t['a']] != 'inicio' and self.tipo[t['b']] != 'fin':
                a.append(f'{t["quien"]}: falta el evento')
        # el mismo evento tiene que llevar a un solo lugar
        for k in simples + compuestos:
            suyas = {}
            for t in self.trans:
                if t['a'] == k and t['evento']:
                    suyas.setdefault(plano(t['evento']), []).append(t)
            for ts in suyas.values():
                if len(ts) > 1 and (any(not t['si'] for t in ts) or len({plano(t['si']) for t in ts}) < len(ts)):
                    a.append(f'{n[k]}: "{ts[0]["evento"]}" sale mas de una vez; cada salida necesita una condicion distinta')
        # que se llegue a todos y que se pueda salir
        cola = [x for i in inicios for t in self.trans if t['a'] == i for x in self._llega(t['b'])]
        alcanza = set(cola)
        while cola:
            for x in (x for t in self._salidas(cola.pop()) for x in self._llega(t['b'])):
                if x not in alcanza:
                    alcanza.add(x)
                    cola.append(x)
        for k in simples:
            if inicios and k not in alcanza:
                a.append(f'{n[k]}: no se llega nunca desde el inicio')
            if not [t for t in self._salidas(k) if t['b'] != k]:
                self.notas.append(f'de {n[k]} no se sale; si ahi termina, unirlo al fin')
        self.eventos = list(dict.fromkeys(t['evento'] for t in self.trans if t['evento']))
        if self.c:
            self._con_metodos()
        if not self.c:
            self.notas.append('sin diagrama de clases: si existe, pasarlo en clases, porque los eventos son sus metodos')
        else:
            (self._con_controladores if self.de == 'caso' else self._con_clase)([n[k] for k in simples])

    # ---------- consistencia con el diagrama de clases ----------
    def _camino(self, clase):
        """La clase y sus antecesores, cada uno con las herencias que lo unen a ella."""
        r, cola = {clase: []}, [clase]
        while cola:
            c = cola.pop(0)
            for h, p in self.c['hereda']:
                if h == c and p not in r:
                    r[p] = r[c] + [[h, p]]
                    cola.append(p)
        return r

    def _evento_es(self, evento, firmas, de_quien):
        """firmas: {nombre: (clase, texto)}. Un evento de tiempo no es un metodo."""
        if TIEMPO[self.idioma].match(evento):
            return
        m = LLAMADA.match(evento)
        if not m:
            self.avisos.append(f'"{evento}": hay diagrama de clases, asi que va como metodo(parametros), igual que ahi')
        elif m[1] not in firmas:
            self.avisos.append(f'"{evento}": {de_quien} no tiene "{m[1]}" en el diagrama de clases')
        else:
            clase, texto = firmas[m[1]]
            van = nombres(FIRMA.match(texto)[2])
            if nombres(m[2]) != van:
                self.avisos.append(f'"{evento}": en el diagrama de clases los parametros son ({", ".join(van)})')
            if [clase, texto] not in self.usa['miembros']:
                self.usa['miembros'].append([clase, texto])

    def _con_metodos(self):
        """Los metodos que se nombran en una condicion o una accion tambien salen del diagrama de clases."""
        todos = {}
        for x, ts in self.c['clases'].items():
            for t in ts:
                if f := FIRMA.match(t):
                    todos.setdefault(f[1], []).append(nombres(f[2]))
        for t in self.trans:
            for m, args in re.findall(r'(\w+)\(([^()]*)\)', f'{t["si"] or ""} {t["accion"] or ""}'):
                if nombres(args) not in todos.get(m, ()):
                    self.avisos.append(f'{t["quien"]}: ninguna clase tiene "{m}({args})" en el diagrama de clases')

    def _con_clase(self, estados):
        a, c = self.avisos, self.c
        if self.sujeto not in c['clases'] or c['roles'].get(self.sujeto) == 'enumeracion':
            a.append(f'{self.sujeto}: no es una clase del diagrama de clases')
            return
        camino, firmas, enum = self._camino(self.sujeto), {}, None
        for x in camino:
            for t in c['clases'].get(x, ()):
                m, f = re.match(r'^[+\-#~] /?(\w+)\s*:\s*(\w+)', t), FIRMA.match(t)
                if f:
                    firmas.setdefault(f[1], (x, t))
                elif m and not enum and c['roles'].get(m[2]) == 'enumeracion' and DE_ESTADO.search(m[1] + m[2]):
                    enum = m[2]
                    self.usa['miembros'].append([x, t])
                    self.usa['hereda'] += [h for h in camino[x] if h not in self.usa['hereda']]
        for e in self.eventos:
            self._evento_es(e, firmas, self.sujeto)
        for x, _ in self.usa['miembros']:
            self.usa['hereda'] += [h for h in camino[x] if h not in self.usa['hereda']]
        base = next((y for x, y in c['relaciones'] if x in camino and y in c['abstractas'] and DE_ESTADO.search(y) and any(p == y for _, p in c['hereda'])), None)
        if base:
            if enum:
                a.append(f'{self.sujeto}: su estado esta dos veces en el diagrama de clases, en {enum} y en las subclases de {base}')
            self._con_patron_state(base)
        elif enum:
            self.usa['enumeracion'] = enum
            valores = c['clases'][enum]
            a += [f'"{v}" es un valor de {enum} y no esta en el diagrama' for v in valores if v not in estados]
            a += [f'"{e}" no es un valor de {enum}; tiene que ser igual, letra por letra' for e in estados if e not in valores]
            a += [f'"{n}" es un valor de {enum}: va como estado, y el compuesto lleva otro nombre'
                  for k, n in self.nombres.items() if self.tipo[k] == 'compuesto' and n in valores]
        else:
            self.notas.append(f'{self.sujeto} no tiene un atributo con su estado en el diagrama de clases; ver de donde se deduce')
        usados = {m[1] for e in self.eventos if (m := LLAMADA.match(e))} | {m for t in self.trans for m in re.findall(r'(\w+)\(', t['accion'] or '')}
        delega = {f[1] for t in c['clases'].get(base, ()) if (f := FIRMA.match(t))}      # con State, lo que no delega no cambia el estado
        for f, (_, t) in firmas.items():
            if (not base or f in delega) and f not in usados and t.startswith('+') and not FIRMA.match(t)[3] and f != self.sujeto:
                self.notas.append(f'{self.sujeto} "{t}" no devuelve nada y no esta en el diagrama; si cambia el estado, falta')

    def _con_patron_state(self, base):
        """Cada estado es una subclase de base, y cada compuesto, una abstracta que agrupa a otras.

        La base rechaza todo, y cada una redefine lo que acepta: son los eventos que salen de ese estado.
        """
        a, c, u = self.avisos, self.c, self.usa
        u['base'] = base
        metodos = lambda x: {f[1]: t for t in c['clases'].get(x, ()) if (f := FIRMA.match(t))}
        subclases = [x for x in c['clases'] if x != base and base in self._camino(x)]
        concretas, grupos = [x for x in subclases if x not in c['abstractas']], [x for x in subclases if x in c['abstractas']]
        for x in subclases:
            u['hereda'] += [h for h in self._camino(x)[base] if h not in u['hereda']]
        for tipo, que, van in (('estado', 'estado', concretas), ('compuesto', 'estado compuesto', grupos)):
            hay = [self.nombres[k] for k in self.cajas if self.tipo[k] == tipo]
            a += [f'{x}: es una subclase {"abstracta " if van is grupos else ""}de {base} y no esta como {que}' for x in van if x not in hay]
            a += [f'"{x}" no es una subclase {"abstracta" if van is grupos else "concreta"} de {base}; tiene que ser igual, letra por letra' for x in hay if x not in van]
        for k, x in self.nombres.items():
            if x not in subclases:
                continue
            suyos, eventos = metodos(x), {}
            for t in self.trans:
                m = LLAMADA.match(t['evento'])
                if t['a'] == k and m:
                    eventos[m[1]] = t['evento']
            for m, e in eventos.items():
                if m not in metodos(base):
                    a.append(f'"{e}": con State, {self.sujeto} lo delega, y {base} no tiene "{m}"')
                elif m not in suyos:
                    a.append(f'"{e}" sale de {x}, y en el diagrama de clases {x} no redefine "{m}"')
            self.notas += [f'{x} redefine "{m}" en el diagrama de clases, y de ese estado no sale ese evento; si no es para rechazarlo, falta'
                           for m in suyos if m in metodos(base) and m not in eventos]
            u['miembros'] += [[x, t] for m, t in suyos.items() if m in eventos and [x, t] not in u['miembros']]
        for t in ([base, t] for m, t in metodos(base).items() if any((l := LLAMADA.match(e)) and l[1] == m for e in self.eventos)):
            u['miembros'].append(t)

    def _con_controladores(self, _):
        c = self.c
        firmas = {f[1]: (x, t) for x in c['controladores'] for t in c['clases'].get(x, ()) if (f := FIRMA.match(t))}
        casos = [*(c['casos'] or ()), *c['gestionar']]
        if casos and self.sujeto not in casos:
            self.avisos.append(f'"{self.sujeto}" no es un caso de uso que inicie un actor; tiene que ser igual, letra por letra')
        for e in self.eventos:
            self._evento_es(e, firmas, 'ningun controlador')

    # ---------- que se lea bien ----------
    def _controlar_dibujo(self):
        a, ks, quien = self.avisos, list(self.cajas), lambda k: self.nombres[k]
        for i, k in enumerate(ks):
            x, y, w, h = self.cajas[k]
            if x < 10 or y < 60 or x + w > self.W - 10 or y + h > self.H - 10:
                a.append(f'{quien(k)} se sale del lienzo o pisa el titulo')
            for o in ks[i + 1:]:
                ox, oy, ow, oh = self.cajas[o]
                if x < ox + ow + 15 and ox < x + w + 15 and y < oy + oh + 15 and oy < y + h + 15:
                    grande, chico = (k, o) if self._adentro(o, k) else (o, k)
                    gx, gy, gw, gh = self.cajas[grande]
                    cx, cy, cw, ch = self.cajas[chico]
                    if not self._adentro(chico, grande) or cx < gx + 12 or cx + cw > gx + gw - 12 or cy < gy + TITULO + 8 or cy + ch > gy + gh - 12:
                        a.append(f'{quien(k)} y {quien(o)} se pisan o estan pegados')
        for (x1, y1), (x2, y2), t in self.segmentos:
            if x1 != x2 and y1 != y2:
                a.append(f'{t["quien"]}: tramo en diagonal')
            for k in ks:
                x, y, w, h = self.cajas[k]
                propio = any(e == k or self._adentro(e, k) for e in (t['a'], t['b']))
                if self.tipo[k] == 'compuesto' and propio:
                    if t['a'] != t['b'] and y1 == y2 and y - 1 < y1 < y + TITULO and min(x1, x2) < x + w and max(x1, x2) > x:
                        a.append(f'{t["quien"]}: la linea pasa por el nombre de {quien(k)}')
                    continue
                if max(x1, x2) > x + 1 and min(x1, x2) < x + w - 1 and max(y1, y2) > y + 1 and min(y1, y2) < y + h - 1:
                    a.append(f'{t["quien"]}: la linea cruza {quien(k)}')
        for i, (x0, y0, x1, y1, l, t) in enumerate(self.rotulos):
            if x0 < 5 or y0 < 50 or x1 > self.W - 5 or y1 > self.H - 5:
                a.append(f'el texto "{l}" se sale del lienzo o pisa el titulo')
            for k in ks:
                x, y, w, h = self.cajas[k]
                if x0 < x + w and x1 > x and y0 < y + h and y1 > y:
                    adentro = x0 > x and x1 < x + w and y0 > y + TITULO and y1 < y + h
                    if self.tipo[k] != 'compuesto' or not adentro:
                        a.append(f'el texto "{l}" pisa {quien(k)}')
            for (p, q), (r, s), o in self.segmentos:
                if min(p, r) < x1 and max(p, r) > x0 and min(q, s) < y1 and max(q, s) > y0:
                    a.append(f'el texto "{l}" pisa la linea {o["quien"]}')
            for z in self.rotulos[i + 1:]:
                if x0 < z[2] and x1 > z[0] and y0 < z[3] and y1 > z[1]:
                    a.append(f'los textos "{l}" y "{z[4]}" se pisan')
        for i, ((x1, y1), (x2, y2), t) in enumerate(self.segmentos):
            for (x3, y3), (x4, y4), o in self.segmentos[i + 1:]:
                if t is o:
                    continue
                if x1 == x2 == x3 == x4 and min(max(y1, y2), max(y3, y4)) > max(min(y1, y2), min(y3, y4)) or \
                        y1 == y2 == y3 == y4 and min(max(x1, x2), max(x3, x4)) > max(min(x1, x2), min(x3, x4)):
                    a.append(f'las lineas {t["quien"]} y {o["quien"]} van una encima de la otra')
                elif (x1 == x2) != (x3 == x4):
                    (vx, p, q), (hy, r, s) = ((x1, y1, y2), (y3, x3, x4)) if x1 == x2 else ((x3, y3, y4), (y1, x1, x2))
                    if min(r, s) < vx < max(r, s) and min(p, q) < hy < max(p, q):
                        self.notas.append(f'las lineas {t["quien"]} y {o["quien"]} se cruzan; si se puede, reubicar')

    # ---------- dibujo ----------
    def _svg(self):
        def texto(x, y, t, ancla='middle', extra=''):
            return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{ancla}" {extra}>{escape(t)}</text>'
        s = [texto(30, 38, self.sujeto, 'start', 'font-size="22" font-weight="600"')]
        negrita = 'font-size="16" font-weight="600"'
        for k in sorted(self.cajas, key=lambda k: -self.cajas[k][2] * self.cajas[k][3]):       # los de afuera, primero
            x, y, w, h = self.cajas[k]
            cx, cy = x + w / 2, y + h / 2
            if self.tipo[k] == 'inicio':
                s.append(f'<circle cx="{cx}" cy="{cy}" r="{RADIO_INICIO}" fill="#333"/>')
            elif self.tipo[k] == 'fin':
                s.append(f'<circle cx="{cx}" cy="{cy}" r="{RADIO_FIN - .7}" fill="#fff" {BORDE}/><circle cx="{cx}" cy="{cy}" r="7.5" fill="#333"/>')
            else:
                s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{MARGEN}" fill="#fff" {BORDE}/>')
                if self.tipo[k] == 'compuesto':
                    s.append(f'<path d="M{x} {y + TITULO}H{x + w}" {BORDE}/>' + texto(cx, y + 22, self.nombres[k], extra=negrita))
                else:
                    s.append(texto(cx, cy + 6, self.nombres[k], extra=negrita))
        for t in self.trans:
            d = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in t['pts'])
            if t['pts']:
                s.append(f'<path d="{d}" fill="none" stroke="#333" stroke-width="1.5" marker-end="url(#flecha)"/>')
            if 'rotulo' in t:
                x, y, ancla, lineas = t['rotulo']
                s += [texto(x, y + i * FILA, l, ancla) for i, l in enumerate(lineas)]
        marca = ('<marker id="flecha" markerWidth="14" markerHeight="12" refX="12" refY="6" orient="auto" markerUnits="userSpaceOnUse">'
                 '<path d="M1 1L12 6L1 11" fill="none" stroke="#333" stroke-width="1.5"/></marker>')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.W} {self.H}" width="{self.W}" height="{self.H}" '
                f'font-family="{FAMILIA}, Arial, sans-serif" font-size="15" fill="#111"><defs>{marca}</defs>'
                f'<rect width="{self.W}" height="{self.H}" fill="#fff"/>' + ''.join(s) + '</svg>')

    # ---------- salida ----------
    def resumen(self):
        """Que contiene el diagrama, sin nada del dibujo. usa: lo que toma del diagrama de clases, para saber si sigue igual."""
        de_tipo = lambda tipo: [self.nombres[k] for k in self.cajas if self.tipo[k] == tipo]
        return {'diagrama': 'estados', 'sujeto': self.sujeto, 'de': self.de, 'estados': de_tipo('estado'),
                'compuestos': {self.nombres[c]: [self.nombres[k] for k in self.cajas if self.tipo[k] == 'estado' and c in self._grupos(k)]
                               for c in self.cajas if self.tipo[c] == 'compuesto'},
                'eventos': self.eventos, 'transiciones': [[self.nombres[t['a']], self.nombres[t['b']], t['texto']] for t in self.trans],
                'usa': self.usa, 'avisos': list(dict.fromkeys(self.avisos))}

    def guardar(self, ruta):
        self._controlar_modelo()
        self._controlar_dibujo()
        ruta = os.path.abspath(ruta)
        self._png(self._svg(), ruta)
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
