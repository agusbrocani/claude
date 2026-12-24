"""Dibuja el diagrama de secuencia de un caso de uso y controla cada mensaje contra el diagrama de clases.

Uso minimo:
    from secuencia import Secuencia
    d = Secuencia('Registrar Devolución', 'diagrama-clases-x.resumen.json')    # idioma='en' para ingles
    d.actor('Encargado')
    d.objeto('cp', 'ControladorPrestamos')                  # de izquierda a derecha
    d.objeto('in', 'Instituto')
    d.objeto('so', 'Socio', 'socio')
    with d.mensaje('cp', 'registrarDevolucion(dni, codigo)'):      # lo que va adentro lo envia quien lo recibio
        d.mensaje('in', 'buscarSocio(dni)', devuelve='socio')
    d.guardar('diagrama.png')                     # deja diagrama.resumen.json, e imprime AVISO y termina con codigo 1 si hay problemas

Las posiciones, los numeros y las flechas de vuelta salen solos. El nombre del caso y sus metodos salen del resumen del diagrama de clases.
"""
import base64, glob, json, os, re, shutil, subprocess, sys, tempfile
from html import escape
from pathlib import Path
from PIL import ImageFont

COLOR = {'controlador': '#E4E0FB', 'dominio': '#E3F1EC', 'fabricacion': '#FCEBCB'}
CAMPOS = {'clases', 'controladores', 'casos', 'gestionar', 'pasos', 'relaciones', 'hereda', 'roles', 'abstractas'}
FIRMA = re.compile(r'^([+\-#~]) (\w+)\((.*)\)\s*(?::\s*([^{]+?))?\s*(?:\{.*\})?$')
MENSAJE = re.compile(r'^(\w+)\((.*)\)$')
SIN_RETORNO = {'void', 'None', 'Unit', ''}
VARIOS = re.compile(r'\.\.(?!1\])|\[[2-9*]|\[\]|\b(?:List|Set|Collection|Iterable|IEnumerable|Lista|Conjunto)\b', re.I)     # el retorno es una coleccion
PASCAL = re.compile(r'[^\W\d_a-z][^\W_]*')
TEXTOS = {
    'es': {'cada': 'por cada', 'en': 'en',
           'colores': {'controlador': 'Controlador', 'dominio': 'Dominio', 'fabricacion': 'Fabricación Pura, Indirección, Variaciones Protegidas'},
           'mensaje': 'Mensaje síncrono: espera la respuesta', 'asincrono': 'Mensaje asíncrono: sigue sin esperar la respuesta', 'devuelve': 'Retorno: el objeto o dato, u ok si no devuelve nada',
           'numero': 'Cada mensaje y cada retorno lleva su número de orden', 'si': '[condición]: se envía sólo si se cumple', 'alt': 'alt: ocurre sólo la rama cuya condición se cumple',
           'cada_ref': '*[iteración]: se repite', 'create': 'create: crea el objeto, que aparece a esa altura',
           'include': '«include»: mensajes del caso incluido', 'extend': '«extend»: mensajes del caso que extiende',
           'omitidos': 'No se muestran la interfaz de usuario, getters ni setters'},
    'en': {'cada': 'for each', 'en': 'in',
           'colores': {'controlador': 'Controller', 'dominio': 'Domain', 'fabricacion': 'Pure Fabrication, Indirection, Protected Variations'},
           'mensaje': 'Synchronous message: waits for the answer', 'asincrono': 'Asynchronous message: goes on without waiting for the answer', 'devuelve': 'Return: the object or data, or ok if it returns nothing',
           'numero': 'Every message and every return has its order number', 'si': '[condition]: sent only if it holds', 'alt': 'alt: only the branch whose condition holds takes place',
           'cada_ref': '*[iteration]: repeated', 'create': 'create: creates the object, which appears at that height',
           'include': '«include»: messages of the included use case', 'extend': '«extend»: messages of the extending use case',
           'omitidos': 'The user interface, getters and setters are not shown'},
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


_F = {'n': _fuente('FiraSans-Regular.ttf', 15), 'b': _fuente('FiraSans-SemiBold.ttf', 16)}
FILA, CAJA, SUELO, BARRA = 46, 40, 166, 6      # alto de fila, alto de la caja, donde termina el encabezado, medio ancho de la activacion


def _ancho(t, f='n'):
    return _F[f].getlength(t)


def plano(t):
    """Para comparar nombres sin importar mayusculas, tildes, espacios ni guiones bajos."""
    t = t.lower().replace('ñ', 'ni').translate(str.maketrans('áéíóúü', 'aeiouu'))
    return re.sub(r'[\W_]', '', t)


def separar(t):
    """Los parametros o argumentos, sin cortar en las comas de adentro de parentesis, genericos ni comillas."""
    r, nivel, comilla, actual = [], 0, '', ''
    for c in t:
        if comilla:
            comilla = '' if c == comilla else comilla
        elif c in '"\'':
            comilla = c
        elif c in '([{<':
            nivel += 1
        elif c in ')]}>':
            nivel -= 1
        if c == ',' and not nivel and not comilla:
            r.append(actual.strip())
            actual = ''
        else:
            actual += c
    return r + [actual.strip()] if actual.strip() else r


def nombres(parametros):
    """Los nombres, sin tipo ni valor por defecto."""
    return [re.split(r'[:=\s]', p)[0] for p in parametros]


class Nodo:
    """Un mensaje, o un grupo de mensajes. Con `with`, lo que se agrega queda adentro."""
    def __init__(self, d, tipo, k=None, texto='', si=None, cada=None, devuelve=None, asincrono=False):
        self.d, self.tipo, self.k, self.texto, self.si, self.cada = d, tipo, k, texto, si, cada
        self.devuelve, self.asincrono, self.vuelta = devuelve, asincrono, ''
        self.hijos = []
        d._pila[-1].hijos.append(self)

    def __enter__(self):
        self.d._pila.append(self)
        return self

    def __exit__(self, *_):
        self.d._pila.pop()


class Secuencia:
    def __init__(self, caso, clases, idioma='es'):
        """caso: el nombre del caso de uso, letra por letra. clases: el .resumen.json del diagrama de clases."""
        self.caso, self.t = caso, TEXTOS[idioma]
        self.avisos, self.notas = [], []
        ruta = Path(clases)
        if not ruta.exists():
            raise SystemExit(f'No existe {ruta}. Hace falta el resumen del diagrama de clases, que queda junto a su imagen.')
        self.c = json.loads(ruta.read_text(encoding='utf-8'))
        if self.c.get('diagrama') != 'clases' or CAMPOS - set(self.c):
            raise SystemExit(f'{ruta.name} no es de un diagrama de clases o esta incompleto; volver a correr el script que lo dibuja')
        if self.c.get('avisos'):
            self.avisos.append('el diagrama de clases tiene avisos sin corregir; corregirlo antes')
        self.quien, self.tipo_actor = None, 'persona'
        self.orden, self.obj = [], {}
        self.raiz = type('Raiz', (), {'hijos': []})()
        self._pila = [self.raiz]
        self.padres = {}
        for h, p in self.c['hereda']:
            self.padres.setdefault(h, []).append(p)
        self.usa = {k: [] for k in ('clases', 'creadas', 'miembros', 'relaciones', 'hereda')}

    # ---------- que contiene ----------
    def actor(self, nombre, tipo='persona'):
        """Quien inicia el caso. tipo='sistema' si no es una persona, como el Reloj."""
        self.quien, self.tipo_actor = nombre, tipo

    def objeto(self, k, clase, nombre=''):
        """nombre: para distinguirlo o para recibirlo como retorno o parametro. Sin nombre es :Clase."""
        self.orden.append(k)
        if k in self.obj:
            self.avisos.append(f'el identificador "{k}" esta repetido')
        self.obj[k] = (nombre, clase)

    def mensaje(self, k, texto, si=None, por_cada=None, devuelve=None, asincrono=False):
        """Lo envia quien tiene el control: el actor, o el objeto que recibio el mensaje que lo contiene.

        texto: 'metodo(parametros)', igual que en el diagrama de clases. La vuelta se dibuja sola.
        si: condicion. por_cada: 'socio en socios', o la expresion de la iteracion.
        devuelve: nombre del objeto que recibe quien envia, 'socio'. asincrono: quien envia sigue sin esperar la respuesta.
        """
        return Nodo(self, 'mensaje', k, texto, si, por_cada, devuelve, asincrono)

    def crea(self, k, texto='create()', si=None, por_cada=None):
        return Nodo(self, 'crea', k, texto, si, por_cada)

    def por_cada(self, expresion):
        """Varios mensajes seguidos que se repiten."""
        return Nodo(self, 'serie', cada=expresion)

    def alt(self):
        """Caminos que se excluyen. Adentro van solo ramas: with d.alt(): with d.rama('hay stock'): ..."""
        return Nodo(self, 'alt')

    def rama(self, condicion):
        return Nodo(self, 'rama', texto=condicion)

    def incluye(self, caso):
        """Los mensajes que resuelven un caso incluido, con el nombre que tiene en el diagrama de casos de uso."""
        return Nodo(self, 'include', texto=caso)

    def extiende(self, caso):
        return Nodo(self, 'extend', texto=caso)

    # ---------- consistencia con el diagrama de clases ----------
    def _camino(self, clase):
        """La clase y sus antecesores, cada uno con las herencias que lo unen a ella."""
        r, cola = {clase: []}, [clase]
        while cola:
            c = cola.pop(0)
            for p in self.padres.get(c, ()):
                if p not in r:
                    r[p] = r[c] + [[c, p]]
                    cola.append(p)
        return r

    def _anotar(self, campo, *datos):
        for x in datos:
            if x not in self.usa[campo]:
                self.usa[campo].append(x)

    def _relacion(self, a, b):
        """Si a guarda una referencia a b (visibilidad de atributo), contando lo heredado por los dos."""
        ca, cb = self._camino(a), self._camino(b)
        for x, y in self.c['relaciones']:
            if x in ca and y in cb:
                self._anotar('relaciones', [x, y])
                self._anotar('hereda', *ca[x], *cb[y])
                return True
        return False

    def _metodo(self, clase, nombre):
        """(clase que lo declara, acceso, parametros, tipo de retorno) o None."""
        hallado = None
        for c, camino in self._camino(clase).items():
            for t in self.c['clases'].get(c, ()):
                m = FIRMA.match(t)
                if m and m[2] == nombre:
                    if not hallado:
                        hallado = [c, m[1], separar(m[3]), (m[4] or '').strip()]
                    elif hallado[3] or not m[4]:
                        continue
                    hallado[3] = (m[4] or '').strip()      # una redefinicion puede no repetir el retorno
                    self._anotar('miembros', [c, t])
                    self._anotar('hereda', *camino)
        return hallado

    def _clases_en(self, tipo):
        return [x for x in re.findall(r'\w+', tipo) if x in self.c['clases']]

    def _etiqueta(self, k):
        n, c = self.obj[k]
        return f'{n} : {c}' if n else f':{c}'

    def _controlar(self):
        a = self.avisos
        if not self.quien:
            a.append('falta el actor que inicia el caso')
        vistos = set()
        for k in self.orden:
            n, c = self.obj[k]
            if c not in self.c['clases']:
                a.append(f'{c}: no esta en el diagrama de clases')
            elif self.c['roles'].get(c) == 'enumeracion':
                a.append(f'{c}: es una enumeracion, no participa como objeto')
            else:
                self._anotar('clases', c)
            if (n or c) in vistos:
                a.append(f'{self._etiqueta(k)}: hay dos iguales; ponerles nombres distintos')
            vistos.add(n or c)
        self.por_nombre = {n: k for k, (n, _) in self.obj.items() if n}
        self.usados, self.creados, self.se_crean = set(), set(), set()
        self.eventos, self.mensajes, self.ramas, self.casos_dentro = [], [], [], {'include': [], 'extend': []}

        def buscar(ns):
            for n in ns:
                if n.tipo == 'crea':
                    if n.k in self.se_crean:
                        a.append(f'{n.k}: se lo crea mas de una vez')
                    self.se_crean.add(n.k)
                buscar(n.hijos)
        buscar(self.raiz.hijos)
        self._recorrer(self.raiz.hijos, None, set())
        a += [f'{self._etiqueta(k)}: no recibe ningun mensaje' for k in self.orden if k not in self.usados]
        self._controlar_caso()

    def _recorrer(self, nodos, emisor, conoce):
        """conoce: los nombres que tiene a mano el objeto durante este metodo (visibilidad de parametro y local)."""
        a = self.avisos
        for n in nodos:
            if n.tipo in ('include', 'extend'):
                if n.texto not in self.casos_dentro[n.tipo]:
                    self.casos_dentro[n.tipo].append(n.texto)
                if not n.hijos:
                    a.append(f'«{n.tipo}» {n.texto}: no tiene mensajes')
                self._recorrer(n.hijos, emisor, conoce)
                continue
            if n.tipo == 'alt':
                self._alternativas(n, emisor, conoce)
                continue
            if n.tipo == 'rama':
                a.append(f'[{n.texto}]: una rama va adentro de un alt')
                continue
            if n.cada:
                self._iterar(n, emisor, conoce)
            if n.tipo == 'serie':
                if len(n.hijos) < 2:
                    a.append(f'*[{n.cada}]: para un solo mensaje, usar por_cada en el mensaje')
                self._recorrer(n.hijos, emisor, conoce)
                continue
            if n.k not in self.obj:
                a.append(f'"{n.texto}": va a "{n.k}", que no es un objeto del diagrama')
                continue
            n.p = m = MENSAJE.match(n.texto)
            if not m:
                a.append(f'"{n.texto}": escribirlo como metodo(parametros); lo que devuelve va en devuelve')
                continue
            args = nombres(separar(m[2]))
            sigue = set(args)
            self.usados.add(n.k)
            self.mensajes.append([self.quien if emisor is None else self._etiqueta(emisor), self._etiqueta(n.k),
                                  ' '.join(filter(None, (*self.ramas, n.cada and f'*[{n.cada}]', n.si and f'[{n.si}]', n.texto)))])
            if n.tipo == 'crea':
                self._creacion(n, m, args, emisor)
            else:
                sigue |= self._envio(n, m, args, emisor, conoce)
            self._recorrer(n.hijos, n.k, sigue)
            if n.devuelve:
                conoce.add(n.devuelve)
            if n.tipo == 'crea':
                conoce.add(self.obj[n.k][0])

    def _alternativas(self, n, emisor, conoce):
        """Cada rama parte de lo mismo. Despues del alt solo se cuenta con lo que paso en todas."""
        a, creados, saben, crean = self.avisos, set(self.creados), [], []
        if any(r.tipo != 'rama' for r in n.hijos):
            a.append('alt: adentro van solo ramas, cada una con su condicion')
        ramas = [r for r in n.hijos if r.tipo == 'rama']
        if len(ramas) < 2:
            a.append('alt: necesita dos ramas o mas; para un solo camino, usar si en el mensaje')
        for r in ramas:
            if not r.texto or not r.hijos:
                a.append(f'alt [{r.texto}]: cada rama necesita su condicion y al menos un mensaje')
            saben.append(set(conoce))
            self.creados = set(creados)
            self.ramas.append(f'alt [{r.texto}]')
            self._recorrer(r.hijos, emisor, saben[-1])
            self.ramas.pop()
            crean.append(self.creados)
        conoce |= set.intersection(*saben) if saben else set()
        self.creados = set.intersection(*crean) if crean else creados

    def _iterar(self, n, emisor, conoce):
        m = re.fullmatch(rf'(\w+) {self.t["en"]} (\w+)(?:\(\))?', n.cada)
        if not m or emisor is None:
            return
        k = self.por_nombre.get(m[1])
        if m[2] not in conoce and not (k and self._relacion(self.obj[emisor][1], self.obj[k][1])):
            self.avisos.append(f'*[{n.cada}]: {self._etiqueta(emisor)} no conoce "{m[2]}"')
        conoce.add(m[1])

    def _creacion(self, n, m, args, emisor):
        a, (_, clase) = self.avisos, self.obj[n.k]
        self.creados.add(n.k)
        n.vuelta = clase
        if not PASCAL.fullmatch(clase):
            a.append(f'{clase}: el objeto creado se devuelve en PascalCase; corregir el nombre en el diagrama de clases')
        if m[1] != 'create':
            a.append(f'"{n.texto}": el mensaje que crea un objeto se llama create')
        if clase in self.c['abstractas']:
            a.append(f'{clase}: es abstracta o interfaz, no se puede crear; crear una de sus subclases')
        self._anotar('creadas', clase)
        self._parametros_de_create(n, clase, args)
        if emisor is None:
            a.append(f'{self._etiqueta(n.k)}: un actor no crea objetos')
            return
        e = self.obj[emisor][1]
        devuelve = {c for t in self._retornos(emisor) for c in self._clases_en(t)} & set(self._camino(clase))
        if not self._relacion(e, clase) and not devuelve:
            a.append(f'{e} crea {clase}, y en el diagrama de clases no se relacionan')

    def _parametros_de_create(self, n, clase, args):
        """Los del constructor, si el diagrama de clases lo muestra. Si no, atributos de la clase u objetos con los que se relaciona."""
        a, camino = self.avisos, self._camino(clase)
        constructor = self._metodo(clase, clase) or self._metodo(clase, 'create')
        if constructor:
            if args != nombres(constructor[2]):
                a.append(f'"{n.texto}": en el diagrama de clases el constructor de {clase} lleva ({", ".join(nombres(constructor[2]))})')
            return
        atributos = {m[1]: [c, t] for c in camino for t in self.c['clases'].get(c, ()) if (m := re.match(r'^[+\-#~] /?(\w+)\s*:', t))}
        for x in args:
            k = self.por_nombre.get(x)
            otras = [self.obj[k][1]] if k else [c for c in self.c['clases'] if plano(c) == plano(x)]
            if x in atributos:
                self._anotar('miembros', atributos[x])
            elif not any(self._relacion(clase, c) or self._relacion(c, clase) for c in otras):
                a.append(f'"{n.texto}": "{x}" no es un atributo de {clase} ni un objeto con el que se relacione en el diagrama de clases')
        if atributos and not args:
            self.notas.append(f'"{n.texto}": {clase} tiene atributos y se crea sin parametros')

    def _retornos(self, emisor):
        """Tipos que devuelven los metodos de la clase: una fabrica crea lo que devuelve sin guardarlo."""
        for c in self._camino(self.obj[emisor][1]):
            for t in self.c['clases'].get(c, ()):
                m = FIRMA.match(t)
                if m and m[4]:
                    yield m[4]

    def _envio(self, n, m, args, emisor, conoce):
        """Controla que el metodo exista, se llame bien y que el emisor vea al receptor. Devuelve los parametros."""
        a, (nombre, clase) = self.avisos, self.obj[n.k]
        quien = self.quien if emisor is None else self._etiqueta(emisor)
        if n.k in self.se_crean and n.k not in self.creados:
            a.append(f'"{n.texto}": {self._etiqueta(n.k)} todavia no fue creado')
        if m[1] == 'create':
            a.append(f'"{n.texto}": para crear un objeto, usar crea')
            return set()
        metodo = self._metodo(clase, m[1])
        n.vuelta = self._vuelta(n, metodo) if emisor != n.k else ''
        if clase in self.c['clases'] and not metodo:
            a.append(f'{clase} no tiene "{m[1]}" en el diagrama de clases')
        if emisor is None:
            self.eventos.append((m[1], clase))
        else:
            e = self.obj[emisor][1]
            if emisor != n.k and nombre not in conoce | {''} or emisor != n.k and not nombre:
                por_tipo = any(f'<{c}>' in conoce for c in self._camino(clase))      # lo recibio en un parametro de ese tipo
                if not por_tipo and not self._relacion(e, clase):
                    a.append(f'"{n.texto}": {quien} no conoce a {self._etiqueta(n.k)}; no hay una relacion entre {e} y {clase}, '
                             'ni lo recibio como parametro o retorno')
            if metodo and (metodo[1] == '-' and e != metodo[0] or metodo[1] == '#' and metodo[0] not in self._camino(e)):
                a.append(f'"{n.texto}": es {"privado" if metodo[1] == "-" else "protegido"} de {metodo[0]} y lo llama {e}')
        if not metodo:
            return set()
        if len(args) != len(metodo[2]):
            a.append(f'"{n.texto}": en el diagrama de clases {clase}.{m[1]} lleva {len(metodo[2])} parametros, no {len(args)}')
        elif args != nombres(metodo[2]):
            a.append(f'"{n.texto}": en el diagrama de clases los parametros de {clase}.{m[1]} son ({", ".join(nombres(metodo[2]))})')
        if n.devuelve:
            k = self.por_nombre.get(n.devuelve)
            if metodo[3] in SIN_RETORNO:
                a.append(f'"{n.texto}": en el diagrama de clases {clase}.{m[1]} no devuelve nada, y aca devuelve "{n.devuelve}"')
            elif k:
                camino = self._camino(self.obj[k][1])
                tipo = next((x for x in self._clases_en(metodo[3]) if x in camino), None)
                if tipo:
                    self._anotar('hereda', *camino[tipo])
                else:
                    a.append(f'"{n.texto}": devuelve {metodo[3]}, y {n.devuelve} es {self.obj[k][1]}')
        return set(nombres(metodo[2])) | {f'<{c}>' for p in metodo[2] if ':' in p for c in self._clases_en(p.split(':', 1)[1])}

    def _vuelta(self, n, metodo):
        """Lo que devuelve en el diagrama de clases: un objeto, con el nombre de su clase; un dato, con su tipo. Si no hay nada, ok."""
        tipo = metodo[3] if metodo else ''
        if tipo in SIN_RETORNO:
            return 'ok'
        clases = [c for c in self._clases_en(tipo) if self.c['roles'].get(c) != 'enumeracion']
        return clases[0] if clases and not VARIOS.search(tipo) else tipo

    def _controlar_caso(self):
        """El nombre, el controlador y los eventos del caso, segun lo que dice el diagrama de clases."""
        a, c = self.avisos, self.c
        if not self.eventos:
            a.append('el actor no envia ningun mensaje')
        clases = list(dict.fromkeys(x for _, x in self.eventos))
        a += [f'el actor le habla a {x}, que no es un controlador' for x in clases if x not in c['controladores']]
        if len(clases) > 1:
            a.append(f'el caso esta repartido entre {", ".join(clases)}; va en un solo controlador')
        if c['casos'] is None:
            self.notas.append('el diagrama de clases no indica casos de uso; no se pudo verificar el nombre')
            return
        nombres = [*c['casos'], *c['gestionar']]
        if self.caso not in nombres:
            igual = next((x for x in nombres if plano(x) == plano(self.caso)), None)
            a.append(f'el nombre "{self.caso}" tiene que ser igual al del caso de uso, "{igual}"' if igual else
                     f'"{self.caso}" no es un caso de uso que inicie un actor; si es un include o extend, va dentro del caso que lo usa')
            return
        suyos = {plano(x): x for x in (*(c['gestionar'].get(self.caso) or [self.caso]), *c['pasos'].get(self.caso, ()))}
        hay = {plano(m) for m, _ in self.eventos}
        a += [f'"{m}" no es un metodo del caso "{self.caso}"' for m, _ in self.eventos if plano(m) not in suyos]
        a += [f'falta el mensaje del actor para "{x}"' for p, x in suyos.items() if p not in hay]

    # ---------- disposicion: filas de arriba a abajo, y columnas del ancho que piden los textos ----------
    def _filas(self):
        """Da la altura de cada mensaje y junta lo que hay que dibujar. Las columnas se numeran: 0 es el actor."""
        self.col = {None: 0, **{k: i + 1 for i, k in enumerate(self.orden)}}
        self.flechas, self.barras, self.marcos, self.marcas, self.nace = [], [], [], [], {}
        self.y, self.fila, self.numero = SUELO + 4, 0, 0
        activas = []                                      # columnas con el control, de afuera hacia adentro

        def poner(ns, emisor):
            for n in ns:
                if n.tipo in ('include', 'extend'):
                    ini, arriba = self.fila, self.y + 14
                    poner(n.hijos, emisor)
                    sigue = next((m for m in self.marcas if m[:2] == [n.tipo, n.texto] and m[3] == ini), None)
                    if sigue:      # el mismo caso, en mensajes seguidos de otro objeto
                        sigue[3], sigue[5] = self.fila, self.y + 14
                    else:
                        self.marcas.append([n.tipo, n.texto, ini, self.fila, arriba, self.y + 14])
                elif n.tipo in ('serie', 'alt'):
                    self.y += 30
                    marco = {'tipo': n.tipo, 'emisor': emisor, 'desde': len(self.flechas), 'partes': []}
                    self.marcos.append(marco)
                    partes = [(self._cada(n.cada), n.hijos)] if n.tipo == 'serie' else [(f'[{r.texto}]', r.hijos) for r in n.hijos if r.tipo == 'rama']
                    for titulo, hijos in partes:
                        marco['partes'].append((self.y, titulo))
                        self.y += 14
                        poner(hijos, emisor)
                        self.y += 22
                    marco['fin'], marco['hasta'] = self.y, len(self.flechas)
                elif getattr(n, 'p', None):
                    mensaje(n, emisor)

        def mensaje(n, emisor):
            evento = emisor is None
            if evento and self.flechas:
                self.y += 20
            self.numero += 1
            guardia = ' '.join(filter(None, (str(self.numero), n.cada and self._cada(n.cada), n.si and f'[{n.si}]'))) + ':'
            partir = (n.cada or n.si) and _ancho(f'{guardia} {n.texto}') > 260
            lineas = [guardia, n.texto] if partir else [f'{guardia} {n.texto}']
            propio, crea = emisor == n.k, n.tipo == 'crea'
            self.y += FILA + 17 * (len(lineas) - 1) + (12 if crea else 0)
            self.fila += 1
            a, b = self.col[emisor], self.col[n.k]
            f = {'y': self.y, 'a': a, 'b': b, 'na': max(activas.count(a) - 1, 0), 'nb': activas.count(b), 'lineas': lineas,
                 'tipo': 'propio' if propio else 'crea' if crea else 'asincrono' if n.asincrono else 'mensaje', 'activas': set(activas)}
            self.flechas.append(f)
            if crea:
                self.nace[b] = self.y
                self.y += 14
            elif propio:
                self.y += 20
            ini = self.y + (CAJA // 2 - 14 if crea else 0)
            activas.append(b)
            poner(n.hijos, n.k)
            if n.vuelta:
                self.numero += 1
                self.y += 38 if n.hijos or crea else 32
                self.flechas.append({'y': self.y, 'a': b, 'b': a, 'na': f['nb'], 'nb': f['na'], 'lineas': [f'{self.numero}: {n.vuelta}'],
                                     'tipo': 'retorno', 'activas': set(activas)})
            activas.pop()
            self.barras.append((b, f['nb'], ini, self.y + (0 if n.vuelta else 16)))
            self.y += 0 if n.vuelta else 6

        poner(self.raiz.hijos, None)
        self.fondo = self.y + 40

    def _cada(self, e):
        return f'*[{self.t["cada"]} {e}]' if re.fullmatch(rf'\w+ {self.t["en"]} [\w()]+', e) else f'*[{e}]'

    def _columnas(self):
        rot = [f':{self.quien or ""}'] + [self._etiqueta(k) for k in self.orden]
        self.anchos = [max(110, _ancho(t, 'b') + 28) for t in rot]
        pide = [(i, i + 1, (self.anchos[i] + self.anchos[i + 1]) / 2 + 26) for i in range(len(rot) - 1)]
        for f in self.flechas:
            w = max(map(_ancho, f['lineas']))
            a, b = f['a'], f['b']
            if f['tipo'] == 'propio':
                f['tramo'] = (a, a)
                sig = min((c for c in f['activas'] if c > a), default=None)
                if sig:
                    pide.append((a, sig, w + 60))
                continue
            i, j = min(a, b), max(a, b)
            puntos = [i, *sorted(c for c in f['activas'] if i < c < j), j]     # el texto no tapa una activacion
            tramos = list(zip(puntos, puntos[1:]))
            f['tramo'] = max(tramos, key=lambda t: (t[1] - t[0], -abs((t[0] if a < b else t[1]) - a)))
            extra = self.anchos[b] / 2 if f['tipo'] == 'crea' and b in f['tramo'] else 0     # la flecha llega a la caja, no al centro
            pide.append((*f['tramo'], w + 44 + extra))
        self.x = [30 + self.anchos[0] / 2] + [0] * (len(rot) - 1)
        for j in range(1, len(rot)):
            self.x[j] = max(self.x[i] + w for i, b, w in pide if b == j)

    # ---------- dibujo ----------
    def _texto(self, x, y, t, ancla='start', extra='', tapar=False):
        s = ''
        if tapar:
            w = _ancho(t)
            x0 = x - {'start': 0, 'middle': w / 2, 'end': w}[ancla]
            s = f'<rect x="{x0-3:.1f}" y="{y-14:.1f}" width="{w+6:.1f}" height="18" fill="#fff"/>'
        return s + f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{ancla}" {extra}>{escape(t)}</text>'

    def _svg(self):
        x, borde, s = self.x, 'stroke="#333" stroke-width="1.4"', []
        negrita = 'font-size="16" font-weight="600" text-decoration="underline"'
        s.append(self._texto(30, 42, self.caso, extra='font-size="22" font-weight="600"'))
        for i in range(len(x)):
            y0 = self.nace[i] + CAJA / 2 if i in self.nace else SUELO
            s.append(f'<path d="M{x[i]:.1f} {y0}V{self.fondo}" stroke="#777" stroke-width="1.3" stroke-dasharray="7 5"/>')
        derecha = max(a + w / 2 for a, w in zip(x, self.anchos))
        for f in self.flechas:
            if f['tipo'] == 'propio':
                derecha = max(derecha, x[f['a']] + 46 + max(map(_ancho, f['lineas'])))
        for n, m in enumerate(self.marcos):
            i, j, emisor = m['desde'], m['hasta'], m['emisor']
            y0, y1 = m['partes'][0][0] if m['partes'] else m['fin'], m['fin']
            cs = [self.col[emisor]] + [c for f in self.flechas[i:j] for c in (f['a'], f['b'])]
            dentro = sum(1 for o in self.marcos[:n + 1] if o['desde'] <= i and o['fin'] >= y1)      # los de afuera se guardan antes
            iz, de = x[min(cs)] - 60 + 8 * dentro, x[max(cs)] + max(44, self.anchos[max(cs)] / 2 + 14) - 8 * dentro
            xt = x[self.col[emisor]] + 24                # a la derecha de la activacion, para que no la tape
            de = max([de] + [xt + _ancho(t) + 14 for _, t in m['partes']] + [x[f['a']] + 56 + max(map(_ancho, f['lineas'])) for f in self.flechas[i:j] if f['tipo'] == 'propio'])
            derecha = max(derecha, de)
            s.append(f'<rect x="{iz:.1f}" y="{y0}" width="{de-iz:.1f}" height="{y1-y0}" fill="none" {borde}/>')
            s += [self._texto(xt, y + 19, t, tapar=True) for y, t in m['partes']]
            s += [f'<path d="M{iz:.1f} {y}H{de:.1f}" stroke="#333" stroke-width="1.4" stroke-dasharray="7 5"/>' for y, _ in m['partes'][1:]]
            if m['tipo'] == 'alt':
                s.append(f'<path d="M{iz:.1f} {y0}h32v14l-8 8h-24z" fill="#fff" {borde}/>' + self._texto(iz + 6, y0 + 15, 'alt', extra='font-size="14" font-weight="600"'))
        for i, nivel, y0, y1 in sorted(self.barras, key=lambda b: b[1]):
            s.append(f'<rect x="{x[i]-BARRA+nivel*5:.1f}" y="{y0}" width="{2*BARRA}" height="{y1-y0}" fill="#fff" {borde}/>')
        # encabezados
        mx = x[0]
        if self.tipo_actor == 'persona':
            y = 104
            s.append(f'<g fill="none" stroke="#333" stroke-width="1.8"><circle cx="{mx}" cy="{y-28}" r="10" fill="#fff"/>'
                     f'<path d="M{mx} {y-18}V{y+10}M{mx-17} {y-7}H{mx+17}M{mx} {y+10}L{mx-14} {y+32}M{mx} {y+10}L{mx+14} {y+32}"/></g>'
                     + self._texto(mx, SUELO - 8, f':{self.quien}', 'middle', negrita))
        else:
            w = self.anchos[0]
            s.append(f'<rect x="{mx-w/2}" y="{SUELO-54}" width="{w}" height="54" fill="#fff" {borde}/>' + self._texto(mx, SUELO - 34, '«actor»', 'middle', 'font-size="14"')
                     + self._texto(mx, SUELO - 13, f':{self.quien}', 'middle', negrita))
        roles = set()
        for i, k in enumerate(self.orden, 1):
            rol, w = self.c['roles'].get(self.obj[k][1], 'dominio'), self.anchos[i]
            roles.add(rol)
            y = self.nace[i] - CAJA / 2 if i in self.nace else SUELO - CAJA
            s.append(f'<rect x="{x[i]-w/2:.1f}" y="{y}" width="{w:.1f}" height="{CAJA}" fill="{COLOR.get(rol, "#fff")}" {borde}/>'
                     + self._texto(x[i], y + 26, self._etiqueta(k), 'middle', negrita))
        # mensajes
        for f in self.flechas:
            y, a, b, ls = f['y'], f['a'], f['b'], f['lineas']
            if f['tipo'] == 'propio':
                x0, x1 = x[a] + BARRA + f['na'] * 5, x[a] + BARRA + f['nb'] * 5
                s.append(f'<path d="M{x0} {y}H{x1+26}V{y+20}H{x1}" fill="none" stroke="#333" stroke-width="1.5" marker-end="url(#fin)"/>')
                s += [self._texto(x1 + 34, y + 15 - 17 * (len(ls) - 1 - i), t, tapar=True) for i, t in enumerate(ls)]
                continue
            d = 1 if b > a else -1
            x0 = x[a] + (0 if a == 0 else f['na'] * 5 + d * BARRA)
            x1 = x[b] - (0 if b == 0 else d * self.anchos[b] / 2 if f['tipo'] == 'crea' else d * BARRA - f['nb'] * 5)
            i, j = f['tramo']
            iz = min(x0, x1) if i == min(a, b) else x[i] + BARRA
            de = max(x0, x1) if j == max(a, b) else x[j] - BARRA
            s += [self._texto((iz + de) / 2, y - 7 - 17 * (len(ls) - 1 - n), t, 'middle', tapar=True) for n, t in enumerate(ls)]
            retorno = ' stroke-dasharray="7 5"' if f['tipo'] == 'retorno' else ''
            s.append(f'<path d="M{x0:.1f} {y}H{x1:.1f}" fill="none" stroke="#333" stroke-width="1.5"{retorno} marker-end="url(#{"fin" if f["tipo"] in ("mensaje", "crea") else "abierta"})"/>')
        derecha = self._casos_al_margen(s, derecha + 26)
        ancho, alto = self._referencias(s, roles)
        self.W, self.H = int(max(derecha, ancho)) + 30, int(alto)
        marcas = ('<marker id="fin" markerWidth="14" markerHeight="12" refX="11" refY="5.5" orient="auto" markerUnits="userSpaceOnUse"><path d="M0 0L11 5.5L0 11Z" fill="#333"/></marker>'
                  '<marker id="abierta" markerWidth="14" markerHeight="12" refX="12" refY="6" orient="auto" markerUnits="userSpaceOnUse"><path d="M1 1L12 6L1 11" fill="none" stroke="#333" stroke-width="1.5"/></marker>')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.W} {self.H}" width="{self.W}" height="{self.H}" '
                f'font-family="{FAMILIA}, Arial, sans-serif" font-size="15" fill="#111"><defs>{marcas}</defs>'
                f'<rect width="{self.W}" height="{self.H}" fill="#fff"/>' + ''.join(s) + '</svg>')

    def _casos_al_margen(self, s, x):
        """Una llave a la derecha por cada caso incluido o que extiende, con las de adentro mas cerca."""
        ms, nivel = self.marcas, {}
        dentro = lambda i, j: i != j and ms[i][2] <= ms[j][2] and ms[i][3] >= ms[j][3] and (ms[i][2:4] != ms[j][2:4] or i > j)
        for i in sorted(range(len(ms)), key=lambda i: (ms[i][3] - ms[i][2], i)):
            nivel[i] = 1 + max((nivel[j] for j in nivel if dentro(i, j)), default=-1)
        for i, (tipo, caso, _, _, y0, y1) in enumerate(ms):
            lineas = ['']
            for p in caso.split():
                if lineas[-1] and _ancho(f'{lineas[-1]} {p}') > 170:
                    lineas.append('')
                lineas[-1] = f'{lineas[-1]} {p}'.strip()
            xi, medio = x + nivel[i] * 215, (y0 + y1) / 2
            s.append(f'<path d="M{xi} {y0}q9 0 9 9V{medio-9}q0 9 9 9q-9 0 -9 9V{y1-9}q0 9 -9 9" fill="none" stroke="#333" stroke-width="1.4"/>')
            y = medio - 9 * len(lineas) + 4
            s += [self._texto(xi + 26, y + 18 * n, t) for n, t in enumerate([f'«{tipo}»', *lineas])]
        return x + (max(nivel.values()) + 1) * 215 if nivel else x

    def _referencias(self, s, roles):
        """Abajo, y solo lo que el diagrama usa."""
        t, y = self.t, self.fondo + 44
        colores = [(c, n) for c, n in t['colores'].items() if c in roles]
        tipos = {f['tipo'] for f in self.flechas}
        linea = lambda e, m: f'<path d="M{{x}} {{y}}h44" fill="none" stroke="#333" stroke-width="1.5"{e} marker-end="url(#{m})"/>'
        notas = [(linea('', 'fin'), t['mensaje'])]
        notas += [(linea('', 'abierta'), t['asincrono'])] if 'asincrono' in tipos else []
        notas += [(linea(' stroke-dasharray="7 5"', 'abierta'), t['devuelve'])] if 'retorno' in tipos else []
        antes = [f['lineas'][0].split(':')[0] for f in self.flechas]      # numero, iteracion y condicion
        textos = [t['numero']] + ([t['create']] if 'crea' in tipos else [])
        textos += [t['si']] if any(re.search(r'(?<!\*)\[', x) for x in antes) else []
        textos += [t['alt']] if any(m['tipo'] == 'alt' for m in self.marcos) else []
        textos += [t['cada_ref']] if any(m['tipo'] == 'serie' for m in self.marcos) or any('*[' in x for x in antes) else []
        textos += [t[k] for k in ('include', 'extend') if any(m[0] == k for m in self.marcas)]
        for i, (c, n) in enumerate(colores):
            s.append(f'<rect x="30" y="{y+i*28-14}" width="26" height="18" fill="{COLOR[c]}" stroke="#333"/>' + self._texto(66, y + i * 28, n))
        x2 = 66 + max((_ancho(n) for _, n in colores), default=0) + 50
        for i, (dibujo, n) in enumerate(notas):
            s.append(dibujo.format(x=x2, y=y + i * 28 - 5) + self._texto(x2 + 56, y + i * 28, n))
        x3 = x2 + 56 + max(_ancho(n) for _, n in notas) + 50
        s += [self._texto(x3, y + i * 28, n) for i, n in enumerate(textos)]
        abajo = y + max(len(colores), len(notas), len(textos)) * 28
        s.append(self._texto(30, abajo + 4, t['omitidos']))
        return x3 + max(map(_ancho, textos), default=0), abajo + 26

    # ---------- salida ----------
    def resumen(self):
        """Que contiene el diagrama, sin nada del dibujo. usa: lo que toma del diagrama de clases, para saber si sigue igual."""
        return {'diagrama': 'secuencia', 'caso': self.caso, 'actor': self.quien, 'participantes': [self.obj[k][1] for k in self.orden],
                'eventos': [m for m, _ in self.eventos], 'mensajes': self.mensajes, 'incluye': self.casos_dentro['include'],
                'extiende': self.casos_dentro['extend'], 'usa': self.usa, 'avisos': list(dict.fromkeys(self.avisos))}

    def guardar(self, ruta):
        self._controlar()
        self._filas()
        self._columnas()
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
