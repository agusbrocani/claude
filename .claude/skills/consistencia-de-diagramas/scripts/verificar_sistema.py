"""Compara entre si los diagramas y especificaciones de un mismo sistema. Puede faltar cualquiera.

Uso: python3 verificar_sistema.py archivo_o_carpeta ... [--viejo "Nombre"] [--viejo "Cliente=Cliente Mayorista"]

Lee los *.resumen.json que deja cada script al dibujar o verificar (ver references/resumenes.md). En los demas
archivos que se le pasen, y en los resumenes, --viejo busca menciones de un nombre que se reemplazo o se quito.
Si el nombre nuevo contiene al viejo, pasar los dos con un igual.
Imprime OK o un AVISO por problema, y una NOTA por lo que falta y puede ser a proposito. No entiende el
contenido: datos, reglas, postcondiciones y el estado que deja cada precondicion hay que leerlos.
"""
import argparse
import json
import re
import sys
from pathlib import Path

SUFIJO = '.resumen.json'
CAMPOS = {
    'casos-de-uso': {'casos', 'actores', 'comunica', 'incluye', 'extiende', 'avisos'},
    'especificacion': {'nombre', 'tipo', 'principales', 'secundarios', 'incluidos', 'puntos', 'precondiciones', 'externos', 'texto', 'avisos'},
    'clases': {'clases', 'controladores', 'casos', 'gestionar', 'avisos'},
    'secuencia': {'caso', 'actor', 'participantes', 'eventos', 'mensajes', 'incluye', 'extiende', 'usa', 'avisos'},
    'estados': {'sujeto', 'de', 'estados', 'compuestos', 'eventos', 'transiciones', 'usa', 'avisos'},
}


def plano(t):
    """Para comparar nombres sin importar mayusculas, tildes, espacios ni guiones bajos."""
    t = t.lower().replace('ñ', 'ni').translate(str.maketrans('áéíóúü', 'aeiouu'))
    return re.sub(r'[\W_]', '', t)


def leer(rutas):
    """Agrupa los resumenes por tipo. Devuelve (partes, avisos), con partes listas para comparar()."""
    av, por = [], {}
    for r in rutas:
        try:
            j = json.loads(r.read_text(encoding='utf-8'))
        except ValueError:
            av.append(f'{r.name}: no se puede leer; volver a correr el script que lo genera')
            continue
        t = j.get('diagrama')
        if t not in CAMPOS:
            av.append(f'{r.name}: tipo de diagrama "{t}" que esta skill no sabe comparar')
        elif CAMPOS[t] - set(j):
            av.append(f'{r.name}: al resumen le falta {", ".join(sorted(CAMPOS[t] - set(j)))}; cambio la skill que lo genera')
        else:
            por.setdefault(t, []).append(j)
    for t in ('casos-de-uso', 'clases'):
        if len(por.get(t, ())) > 1:
            av.append(f'hay mas de un resumen de {t}; pasar solo el vigente')
    d, c = por.get('casos-de-uso'), por.get('clases')
    return (preparar_dcu(d[0]) if d else None, preparar_clases(c[0]) if c else None,
            [preparar_especificacion(e) for e in por.get('especificacion', ())], por.get('secuencia', []), por.get('estados', [])), av


def preparar_dcu(j):
    return {'casos': {c['nombre']: c['subfuncion'] for c in j['casos']},
            'puntos': {c['nombre']: set(c['puntos']) for c in j['casos']},
            'actores': {a['nombre'] for a in j['actores']},
            'externos': {a['nombre'] for a in j['actores'] if a['externo']},
            'une': {tuple(x) for x in j['comunica']}, 'incluye': {tuple(x) for x in j['incluye']},
            'extiende': {tuple(x) for x in j['extiende']}, 'avisos': j['avisos']}


def preparar_clases(j):
    return {'metodos': {plano(m): f'{c}.{m}' for c, ms in j['controladores'].items() for m in ms},
            'nombres': set(j['clases']), 'casos': j['casos'], 'gestionar': j['gestionar'],
            'pasos': j.get('pasos', {}), 'avisos': j['avisos'], 'miembros': j['clases'], 'controladores': set(j['controladores']),
            'relaciones': j.get('relaciones', []), 'hereda': j.get('hereda', []), 'abstractas': set(j.get('abstractas', ())), 'activas': set(j.get('activas', ()))}


def preparar_especificacion(j):
    return {**j, **{k: set(j[k]) for k in ('incluidos', 'puntos', 'precondiciones', 'externos')}}


def comparar(dcu=None, clases=None, esp=(), sec=(), est=()):
    av = [f'diagrama de casos de uso: {x}' for x in (dcu or {}).get('avisos', ())]
    av += [f'diagrama de clases: {x}' for x in (clases or {}).get('avisos', ())]
    por = {}
    for e in esp:
        av += [f'especificacion "{e["nombre"]}": {x}' for x in e['avisos']]
        if e['nombre'] in por:
            av.append(f'hay dos especificaciones de "{e["nombre"]}"')
        por[e['nombre']] = e
    entre_especificaciones(por, av)
    if dcu:
        for n, e in por.items():
            especificacion_con_dcu(n, e, dcu, av)
    if clases and (dcu or por):
        clases_con_casos(clases, dcu, por, av)
    vistos = set()
    for s in sec:
        q = f'secuencia "{s["caso"]}"'
        av += [f'{q}: {x}' for x in s['avisos']]
        if s['caso'] in vistos:
            av.append(f'hay dos diagramas de secuencia de "{s["caso"]}"; va uno por caso de uso')
        vistos.add(s['caso'])
        secuencia_con_clases(q, s, clases, av)
        if dcu:
            secuencia_con_dcu(q, s, dcu, clases, av)
        if s['caso'] in por:
            secuencia_con_especificacion(q, s, por[s['caso']], dcu, av)
    vistos = set()
    for s in est:
        q = f'estados "{s["sujeto"]}"'
        av += [f'{q}: {x}' for x in s['avisos']]
        if s['sujeto'] in vistos:
            av.append(f'hay dos diagramas de estados de "{s["sujeto"]}"')
        vistos.add(s['sujeto'])
        if clases:
            estados_con_clases(q, s, clases, av)
        if s['de'] == 'objeto':
            for x in sec:
                estados_con_secuencia(q, s, x, clases, av)
        if s['de'] == 'caso' and (dcu or por) and s['sujeto'] not in (dcu['casos'] if dcu else por):
            av.append(f'{q}: ese nombre no esta en {"el DCU" if dcu else "ninguna especificacion"}; tiene que ser igual, letra por letra')
    return list(dict.fromkeys(av))


def entre_especificaciones(por, av):
    def exige(n):
        """Todas las precondiciones de un caso, directas e indirectas, de las que tienen especificacion."""
        r, cola = set(), [n]
        while cola:
            c = cola.pop()
            nuevas = (por[c]['precondiciones'] if c in por else set()) - r
            r |= nuevas
            cola += nuevas
        return r
    for n, e in por.items():
        pre = e['precondiciones']
        if n in exige(n):
            av.append(f'especificacion "{n}": termina siendo precondicion de si misma')
            continue
        for p in sorted(pre):
            for q in sorted(pre - {p}):
                if p in exige(q):
                    av.append(f'especificacion "{n}": la precondicion "{p}" no es inmediata, ya la exige "{q}"')
        for i in sorted(e['incluidos']):
            if i in por and por[i]['tipo'] == 'Extend':
                av.append(f'especificacion "{i}": es Tipo Extend y "{n}" lo incluye')


def especificacion_con_dcu(n, e, d, av):
    q = f'especificacion "{n}"'
    if n not in d['casos']:
        av.append(f'{q}: ese caso no esta en el DCU')
        return
    # Tipo
    extiende = {x for x, _, _ in d['extiende']}
    incluido = {x for _, x in d['incluye']}
    bien = {'Base'} if not d['casos'][n] else ({'Extend'} if n in extiende else set()) | ({'Include'} if n in incluido else set())
    if bien and e['tipo'] not in bien:
        av.append(f'{q}: es Tipo {e["tipo"]} y en el DCU es {" o ".join(sorted(bien))}')
    # Actores. A un caso de subfuncion lo dispara el actor de alguno de los que lo usan
    usan, cola = {n}, [n]
    while cola:
        c = cola.pop()
        for b in {b for b, i in d['incluye'] if i == c} | {b for x, b, _ in d['extiende'] if x == c}:
            if b not in usan:
                usan.add(b)
                cola.append(b)
    for a in e['principales']:
        if a not in d['actores']:
            av.append(f'{q}: el actor "{a}" no esta en el DCU')
        elif not any((a, c) in d['une'] for c in (usan if d['casos'][n] else {n})):
            av.append(f'{q}: el actor principal "{a}" no esta unido al caso en el DCU')
    for a in e['secundarios']:
        if (a, n) not in d['une']:
            av.append(f'{q}: el actor secundario "{a}" no esta unido al caso en el DCU')
    for a in sorted(a for a, c in d['une'] if c == n and a not in e['texto']):
        av.append(f'{q}: el actor "{a}" esta unido al caso en el DCU y no se lo nombra')
    for x in sorted(e['externos']):
        if (x, n) not in d['une']:
            av.append(f'{q}: se comunica con "{x}", que no esta unido al caso en el DCU')
    for x in sorted(x for x in d['externos'] - e['externos'] if (x, n) in d['une']):
        av.append(f'{q}: "{x}" esta unido al caso en el DCU y ningun paso dice que se comunica con el')
    # Include, extend y precondiciones
    for x in sorted(e['incluidos'] ^ {i for b, i in d['incluye'] if b == n}):
        av.append(f'{q}: el include de "{x}" no coincide con el DCU')
    for x in sorted(e['puntos'] ^ d['puntos'][n]):
        av.append(f'{q}: el punto de extension "{x}" no coincide con el DCU')
    for x in sorted(e['precondiciones'] - set(d['casos'])):
        av.append(f'{q}: la precondicion "{x}" no esta en el DCU')


def operaciones(c):
    """Los metodos de cada Gestionar X y los que respaldan un paso de algun caso."""
    return {plano(o) for d in (c['gestionar'], c['pasos']) for v in d.values() for o in v}


def clases_con_casos(c, d, por, av):
    es_gestion = lambda n: n in c['gestionar'] or re.match(r'(Gestionar|Manage) ', n)
    con_metodo = {n for n, sub in d['casos'].items() if not sub} if d else {n for n, e in por.items() if e['tipo'] == 'Base'}
    sin_metodo = {n for n, sub in d['casos'].items() if sub} if d else {n for n, e in por.items() if e['tipo'] in ('Include', 'Extend')}
    for n in sorted(con_metodo):
        if not es_gestion(n) and plano(n) not in c['metodos']:
            av.append(f'clases: ningun controlador tiene un metodo con el nombre del caso "{n}"')
        if es_gestion(n) and not c['gestionar'].get(n):
            av.append(f'clases: no se indicaron las operaciones de "{n}"')
    for n in sorted(sin_metodo):
        if plano(n) in c['metodos']:
            av.append(f'clases: {c["metodos"][plano(n)]} es un caso de subfuncion; lo resuelven los objetos, no el controlador')
    for n, ops in c['gestionar'].items():
        av += [f'clases: falta el metodo "{o}" del caso "{n}"' for o in ops if plano(o) not in c['metodos']]
    if d:
        if c['casos'] is None:
            av.append('clases: hay DCU y no se indicaron sus casos al dibujar')
        for n in sorted((set(c['casos'] or ()) | set(c['gestionar'])) - con_metodo):
            av.append(f'clases: "{n}" no es un caso del DCU iniciado por un actor')
        for n in sorted(set(c['pasos']) - con_metodo):
            av.append(f'clases: hay metodos de los pasos de "{n}", que no es un caso del DCU iniciado por un actor')
        ops = operaciones(c) | {plano(n) for n in con_metodo | sin_metodo}
        av += [f'clases: {m} no corresponde a ningun caso del DCU' for p, m in c['metodos'].items() if p not in ops]
    # Sistemas externos y adaptadores
    externos = set(d['externos']) if d else set().union(*(e['externos'] for e in por.values()))
    adap = {plano(re.sub(r'^Adaptador|Adapter$', '', x)): x for x in c['nombres'] if re.match(r'Adaptador|\w+Adapter$', x)}
    for x in sorted(externos):
        if plano(x) not in adap:
            av.append(f'clases: no hay un adaptador para el sistema externo "{x}"')
    if d:
        for p, x in adap.items():
            if p not in {plano(e) for e in externos}:
                av.append(f'clases: {x} no corresponde a ningun sistema externo del DCU')


def secuencia_con_clases(q, s, c, av):
    """El script de la secuencia ya controlo cada mensaje. Aca, que lo que uso siga igual en el diagrama de clases."""
    if not c:
        av.append(f'{q}: no hay diagrama de clases con que compararla, y sin el no corresponde hacerla')
        return
    u, otra = s['usa'], 'actualizarla y volver a correr su script'
    av += [f'{q}: la clase {x} no esta en el diagrama de clases' for x in u['clases'] if x not in c['nombres']]
    av += [f'{q}: usa {x} "{m}", que ya no esta asi en el diagrama de clases; {otra}'
           for x, m in u['miembros'] if x in c['nombres'] and m not in c['miembros'][x]]
    av += [f'{q}: usa la relacion {x} - {y}, que ya no esta en el diagrama de clases; {otra}' for x, y in u['relaciones'] if [x, y] not in c['relaciones']]
    av += [f'{q}: cuenta con que {x} es {y}, y en el diagrama de clases ya no; {otra}' for x, y in u['hereda'] if [x, y] not in c['hereda']]
    activas = set(u.get('activas', ()))
    av += [f'{q}: {x} es activa en uno solo, la secuencia o el diagrama de clases; {otra}' for x in u['clases'] if (x in activas) != (x in c['activas'])]
    av += [f'{q}: crea {x}, que ahora es abstracta' for x in u['creadas'] if x in c['abstractas']]
    propios = c['gestionar'].get(s['caso']) or [s['caso']]
    hay = {plano(e) for e in s['eventos']}
    av += [f'{q}: falta el mensaje del actor para "{x}"' for x in [*propios, *c['pasos'].get(s['caso'], ())] if plano(x) not in hay]


def secuencia_con_dcu(q, s, d, c, av):
    n = s['caso']
    if n not in d['casos']:
        av.append(f'{q}: ese nombre no esta en el DCU; tiene que ser igual, letra por letra')
        return
    if d['casos'][n]:
        av.append(f'{q}: es un caso de subfuncion; va dentro de la secuencia del caso que lo usa')
        return
    if (s['actor'], n) not in d['une']:
        av.append(f'{q}: el actor "{s["actor"]}" no esta unido al caso en el DCU')
    incluye, extiende, cola = set(), set(), [n]
    while cola:      # tambien los de los incluidos: se resuelven en los mismos mensajes
        b = cola.pop()
        for x, r in [(i, incluye) for a, i in d['incluye'] if a == b] + [(e, extiende) for e, a, _ in d['extiende'] if a == b]:
            if x not in r:
                r.add(x)
                cola.append(x)
    for tipo, hay, va in (('include', set(s['incluye']), incluye), ('extend', set(s['extiende']), extiende)):
        av += [f'{q}: no muestra el {tipo} de "{x}", que esta en el DCU' for x in sorted(va - hay)]
        av += [f'{q}: el {tipo} de "{x}" no esta en el DCU' for x in sorted(hay - va)]
    if c:
        for x in sorted(x for x in d['externos'] if any((x, k) in d['une'] for k in {n} | incluye | extiende)):
            suyas = {k for k in c['nombres'] if plano(re.sub(r'^Adaptador|Adapter$', '', k)) == plano(x)}
            suyas |= {p for h, p in c['hereda'] if h in suyas}
            if suyas and not suyas & set(s['participantes']):
                av.append(f'{q}: el caso se comunica con "{x}" y no participa {" ni ".join(sorted(suyas))}')


def secuencia_con_especificacion(q, s, e, dcu, av):
    if s['actor'] not in e['principales']:
        av.append(f'{q}: el actor "{s["actor"]}" no es el principal de su especificacion')
    if not dcu:
        av += [f'{q}: no muestra el include de "{x}", que esta en su especificacion' for x in sorted(e['incluidos'] - set(s['incluye']))]


def estados_con_clases(q, s, c, av):
    """El script de estados ya controlo cada evento. Aca, que lo que uso siga igual en el diagrama de clases."""
    u, otra = s['usa'], 'actualizarlo y volver a correr su script'
    if s['de'] == 'objeto' and s['sujeto'] not in c['nombres']:
        av.append(f'{q}: esa clase no esta en el diagrama de clases')
        return
    if not u['clases']:
        av.append(f'{q}: se hizo sin el diagrama de clases; pasarselo en clases y {otra}')
    av += [f'{q}: usa {x} "{m}", que ya no esta asi en el diagrama de clases; {otra}' for x, m in u['miembros'] if m not in c['miembros'].get(x, ())]
    av += [f'{q}: cuenta con que {x} es {y}, y en el diagrama de clases ya no; {otra}' for x, y in u['hereda'] if [x, y] not in c['hereda']]
    if u.get('base'):
        b, padres = u['base'], {}
        for h, p in c['hereda']:
            padres.setdefault(h, set()).add(p)
        def es_base(x):
            return b in padres.get(x, ()) or any(map(es_base, padres.get(x, ())))
        subclases = {x for x in c['nombres'] if es_base(x)}
        for hay, van, que in ((set(s['estados']), subclases - c['abstractas'], ''), (set(s['compuestos']), subclases & c['abstractas'], ' abstracta')):
            av += [f'{q}: "{x}" es una subclase{que} de {b} y no esta en el diagrama de estados' for x in sorted(van - hay)]
            av += [f'{q}: "{x}" no es una subclase{que} de {b} en el diagrama de clases' for x in sorted(hay - van)]
    if u['enumeracion']:
        valores = c['miembros'].get(u['enumeracion'])
        if valores is None:
            av.append(f'{q}: la enumeracion {u["enumeracion"]} no esta en el diagrama de clases')
        else:
            av += [f'{q}: "{x}" esta en uno solo, el diagrama de estados o la enumeracion {u["enumeracion"]}' for x in sorted(set(s['estados']) ^ set(valores))]


def estados_con_secuencia(q, s, x, c, av):
    """Con State, el estado es un objeto: lo que recibe y el que crea tienen que ser una transicion del diagrama de estados.

    Con una enumeracion, la secuencia no dice en que estado esta el objeto, y eso hay que leerlo.
    """
    if not s['usa'].get('base'):
        return
    metodo = lambda t: (re.findall(r'(\w+)\([^()]*\)$', t) or [''])[0]
    clase = lambda t: t.split(':')[-1].strip()
    dentro = lambda e: [e, *(k for k, es in s['compuestos'].items() if e in es)]
    delega = {f.split('(')[0].split()[-1] for k, f in s['usa']['miembros'] if k == s['usa']['base']}
    # de donde sale, a donde llega y con que metodo
    cambios = [(o, b, e.split('(')[0]) for o, b, e in s['transiciones']]
    recibe = {}                                       # lo ultimo que recibio cada estado, que es lo que esta resolviendo
    for de, a, t in x['mensajes']:
        de, a, m = clase(de), clase(a), metodo(t)
        if m == 'create' and a in s['estados']:
            if de == s['sujeto']:
                iniciales = {b for o, b, _ in s['transiciones'] if o == 'el inicio'}
                if a not in iniciales:
                    av.append(f'{q}: en la secuencia "{x["caso"]}", {de} empieza en {a}, y ahi no llega la flecha del inicio')
            elif de in recibe and not any(o in dentro(de) and e == recibe[de] and b in dentro(a) for o, b, e in cambios):
                av.append(f'{q}: en la secuencia "{x["caso"]}", {recibe[de]} pasa de {de} a {a}, y esa transicion no esta')
        elif a in s['estados']:
            recibe[a] = m
            if m in delega and not any(o in dentro(a) and e == m for o, _, e in cambios):
                av.append(f'{q}: en la secuencia "{x["caso"]}", {a} recibe {m}, y de ese estado no sale ese evento')


def notas(dcu=None, clases=None, esp=(), sec=(), est=()):
    """Lo que falta y puede ser a proposito: no todos los casos se especifican."""
    r, con = [], {e['nombre'] for e in esp}
    if dcu and esp:
        r += [f'"{n}" esta en el DCU y no tiene especificacion' for n in sorted(set(dcu['casos']) - con)]
    if clases and esp and not dcu:
        ops = operaciones(clases) | {plano(n) for n in con}
        r += [f'{m} no corresponde a ninguna especificacion' for p, m in clases['metodos'].items() if p not in ops]
    if clases and sec:
        casos = {n for n, sub in dcu['casos'].items() if not sub} if dcu else {*(clases['casos'] or ()), *clases['gestionar']}
        faltan = sorted(casos - {s['caso'] for s in sec})
        r += [f'"{n}" no tiene diagrama de secuencia' for n in faltan]
        if not faltan:      # con todos los casos a la vista, un metodo que nadie llama sobra o falta en alguna secuencia
            usados = {(x, m) for s in sec for x, m in s['usa']['miembros']}
            hijas = lambda x: {h for h, p in clases['hereda'] if p == x}
            nombre = lambda m: re.match(r'^\+ (\w+)\(', m)
            for x, ms in sorted(clases['miembros'].items()):
                suben = {x} | {p for h, p in clases['hereda'] if h == x} | hijas(x)
                for m in filter(nombre, ms):
                    if not any(y in suben and nombre(u) and nombre(u)[1] == nombre(m)[1] for y, u in usados):
                        r.append(f'{x} "{m}" no lo usa ninguna secuencia')
            for s in est:
                if s['de'] == 'objeto':
                    recibe = {(a.split(':')[-1].strip(), m) for q in sec for _, a, t in q['mensajes'] for m in re.findall(r'(\w+)\([^()]*\)$', t)}
                    r += [f'estados "{s["sujeto"]}": ninguna secuencia envia "{e}"' for e in s['eventos'] if '(' in e and (s['sujeto'], e.split('(')[0]) not in recibe]
    return r


def buscar_viejo(nombre, archivos):
    """Menciones de un nombre reemplazado, tambien dentro de otro, como en registrarX.

    Con "Viejo=Nuevo" no cuenta las que ya son parte del nuevo, por si uno contiene al otro.
    """
    sin = lambda t: t.lower().translate(str.maketrans('áéíóúüñ', 'aeiouun'))
    patron = lambda t: r'(?:\\n|[\s_\-])*'.join(map(re.escape, sin(t).split()))
    viejo, _, nuevo = nombre.partition('=')
    r = []
    for f in archivos:
        for i, l in enumerate(f.read_text(encoding='utf-8').splitlines(), 1):
            t = re.sub(patron(nuevo), '', sin(l)) if nuevo else sin(l)
            for m in re.finditer(patron(viejo), t):
                r.append(f'{f.name}, linea {i}: todavia dice "{viejo}": ...{t[max(0, m.start() - 30):m.end() + 30].strip()}...')
    return r


def main():
    a = argparse.ArgumentParser(usage=__doc__)
    a.add_argument('rutas', type=Path, nargs='+')
    a.add_argument('--viejo', action='append', default=[])
    o = a.parse_args()
    archivos = [f for r in o.rutas for f in (sorted(r.rglob('*' + SUFIJO)) if r.is_dir() else [r])]
    partes, av = leer([f for f in archivos if f.name.endswith(SUFIJO)])
    d, c, e, s, t = partes
    print('Se comparan:', ', '.join(x for x in ('diagrama de casos de uso' if d else '', f'{len(e)} especificaciones' if e else '',
                                                'diagrama de clases' if c else '', f'{len(s)} de secuencia' if s else '', f'{len(t)} de estados' if t else '') if x) or 'nada')
    av += comparar(*partes)
    for v in o.viejo:
        av += buscar_viejo(v, archivos)
    for x in av:
        print('AVISO:', x)
    for x in notas(*partes):
        print('NOTA:', x)
    print('OK' if not av else f'{len(av)} avisos')
    return bool(av)


if __name__ == '__main__':
    sys.exit(main())
