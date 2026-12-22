"""Controla que una especificacion de caso de uso en Markdown cumpla el formato aprobado.

Uso: python3 verificar_especificacion.py archivo.md [otro.md ...]
Imprime OK o un AVISO por problema y deja archivo.resumen.json. No juzga el contenido ni compara con el diagrama.
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

CAMPOS = ['Nombre', 'Tipo', 'Descripción general', 'Actor principal', 'Actor secundario', 'Autor',
          'Fecha de creación', 'Casos incluidos', 'Puntos de extensión']
SECCIONES = ['Precondiciones', 'Flujo normal', 'Postcondiciones', 'Flujos alternativos']
IA = re.compile(r'\b(claude|chat ?gpt|gpt|gemini|copilot|openai|anthropic|codex|ia|inteligencia artificial)\b', re.I)
INTERNOS = (r'registra|cierra|guarda|actualiza|valida|verifica|calcula|procesa|busca|persiste|almacena|graba|inserta|crea|elimina|'
            r'borra|modifica|asigna|asocia|comprueba|chequea|determina|descuenta')
# Tambien pueden ser sustantivos ("muestra la marca"): solo cuentan como primer verbo del sistema
INTERNOS_AL_INICIO = r'marca|consulta|reserva|cambia|controla|revisa|genera'
SUBORDINA = r'que|si|cuando|donde|quien|quienes|cual|cuales|mientras|porque'
VACIO = {'no tiene', 'no aplica', ''}


def plano(t):
    """Sin negrita, cursiva, barras de escape ni comillas tipograficas."""
    t = re.sub(r'\\([\[\]*.])', r'\1', t).replace('“', '"').replace('”', '"')
    t = re.sub(r'\*\*(.+?)\*\*', r'\1', t)
    return re.sub(r'(?<!\w)\*(?=[\["])(.+?)(?<=[\]"])\*', r'\1', t).strip()


def leer(ruta):
    """Devuelve campos, secciones en orden y pasos: {numero: texto}, {numero: [aclaraciones]}."""
    campos, orden, cuerpo, sec = {}, [], {}, None
    for l in Path(ruta).read_text(encoding='utf-8').splitlines():
        if l.startswith('## '):
            sec = plano(l[3:])
            orden.append(sec)
            cuerpo[sec] = []
        elif sec:
            cuerpo[sec].append(l)
        elif l.startswith('|'):
            c = [plano(x) for x in l.strip().strip('|').split('|')]
            if len(c) == 2 and not re.fullmatch(r'[\s\-:]*', c[0]):
                campos[c[0]] = c[1]
    return campos, orden, cuerpo


def pasos(lineas):
    ps, notas, n = {}, {}, None
    for l in map(plano, lineas):
        m = re.match(r'^((?:\d+|\*)(?:\.\d+)*)[.)]\s+(.*)', l)
        if m:
            n = m[1]
            ps[n] = m[2]
            notas[n] = []
        elif n and re.match(r'^\[.*\]$', l):
            notas[n].append(l[1:-1])
    return ps, notas


def quien(texto, actores):
    m = re.match(r'^(?:El|La|Los|Las) (.+)', texto)
    if not m:
        return None
    if re.match(r'sistema\b', m[1]):
        return 'sistema'
    return next((a for a in actores if m[1].lower().startswith(a.lower())), None)


def es_interno(texto):
    """El sistema hace algo que el actor no ve.

    No cuenta lo que va entre comillas, que es lo que se muestra, ni el verbo que depende de un "que" o un "si":
    en "muestra el préstamo que registra el atraso", lo que hace el sistema es mostrar.
    """
    t = re.sub(r'"[^"]*"', '', texto)
    if 'en la base de datos' in t or re.match(rf'El sistema ({INTERNOS_AL_INICIO})\b', t):
        return True
    t = re.sub(rf'\bsi ({INTERNOS})\b[^,;.]*', '', t)      # una pregunta entera: "si guarda los cambios y cierra la sesión"
    partes = re.split(r'[,;.]| (?:y|e|o) ', t)
    return any(re.match(rf'(?:(?!\b(?:{SUBORDINA})\b).)*?\b({INTERNOS})\b', p) for p in partes)


def es_fecha(t):
    """DD/MM/AAAA, y que ese dia exista."""
    if not re.fullmatch(r'[0-9]{2}/[0-9]{2}/[0-9]{4}', t):
        return False
    try:
        return bool(datetime.strptime(t, '%d/%m/%Y'))
    except ValueError:
        return False


def lista(t):
    """Nombres separados por coma o punto y coma. "y" no separa: puede ser parte del nombre."""
    return [x.strip() for x in re.split(r'[,;]', t) if x.strip().lower() not in VACIO]


def precondiciones(lineas):
    """Pares (caso, estado que deja). El estado va despues de los dos puntos y puede llevar comas."""
    r = []
    for l in lineas:
        caso, _, estado = plano(l).lstrip('- ').partition(':')
        r += [(x, estado.strip()) for x in lista(caso.strip().rstrip('.'))]
    return r


def resumir(ruta):
    """Que contiene la especificacion, para poder compararla con otros documentos."""
    campos, _, cuerpo = leer(ruta)
    ps, notas = pasos(cuerpo.get('Flujo normal', []))
    aps, anotas = pasos(cuerpo.get('Flujos alternativos', []))
    todas = [x for d in (notas, anotas) for xs in d.values() for x in xs]
    return {
        'diagrama': 'especificacion',
        'nombre': campos.get('Nombre', ''), 'tipo': campos.get('Tipo', ''),
        'principales': lista(campos.get('Actor principal', '')), 'secundarios': lista(campos.get('Actor secundario', '')),
        'incluidos': lista(campos.get('Casos incluidos', '')),
        'puntos': [x.strip() for x in re.findall(r'([^,;]+), paso', campos.get('Puntos de extensión', ''))],
        'precondiciones': [c for c, _ in precondiciones(cuerpo.get('Precondiciones', []))],
        'externos': sorted({m[1].strip() for x in todas for m in [re.match(r'Se incluye comunicación con (?:el |la )?(.+?), a los efectos', x)] if m}),
        'texto': Path(ruta).read_text(encoding='utf-8'),
    }


def verificar(ruta):
    av = []
    campos, orden, cuerpo = leer(ruta)
    av += [f'falta el campo "{c}"' for c in CAMPOS if not campos.get(c)]
    av += [f'el campo "{c}" no es del formato' for c in campos if c not in CAMPOS]
    if [s for s in orden if s in SECCIONES] != SECCIONES:
        av.append('las secciones tienen que ser, en orden: ' + ', '.join(SECCIONES))
    av += [f'la seccion "{s}" no va' for s in orden if s not in SECCIONES]
    tipo = campos.get('Tipo', '')
    if tipo and tipo not in ('Base', 'Include', 'Extend'):
        av.append(f'Tipo "{tipo}": tiene que ser Base, Include o Extend')
    if IA.search(campos.get('Autor', '')):
        av.append('el autor tiene que ser una persona, no una IA')
    fecha = campos.get('Fecha de creación', '')
    if fecha and not es_fecha(fecha):
        av.append(f'Fecha de creación "{fecha}": tiene que ser una fecha real, como DD/MM/AAAA')

    av += [f'precondicion "{c}": falta el estado que deja, como "{c}: el socio tiene un préstamo activo"'
           for c, estado in precondiciones(cuerpo.get('Precondiciones', [])) if not estado]

    actores = lista(campos.get('Actor principal', '')) + lista(campos.get('Actor secundario', ''))
    ps, notas = pasos(cuerpo.get('Flujo normal', []))
    ciclos = {n for n, t in ps.items() if t.startswith('Para cada')}
    quienes = {n: quien(t, actores) for n, t in ps.items() if n not in ciclos}
    if not quienes:
        return av + ['el flujo normal no tiene pasos numerados']

    # Numeracion, quien actua y ping pong
    nums = [int(n) for n in ps if '.' not in n]
    if nums != list(range(1, len(nums) + 1)):
        av.append(f'los pasos no estan numerados de corrido: {nums}')
    for c in ciclos:
        sub = [n for n in ps if n.startswith(c + '.')]
        if sub != [f'{c}.{i}' for i in range(1, len(sub) + 1)] or len(sub) < 2:
            av.append(f'paso {c}: los pasos del Para cada van numerados {c}.1), {c}.2), etc.')
    for n, q in quienes.items():
        if q is None:
            av.append(f'paso {n}: tiene que empezar con el nombre de un actor de la tabla o con "El sistema"')
        if q == 'sistema' and es_interno(ps[n]):
            av.append(f'paso {n}: el sistema hace algo interno; su resultado va en las postcondiciones')
    ns = list(quienes)
    for a, b in zip(ns, ns[1:]):
        if (quienes[a] == 'sistema') == (quienes[b] == 'sistema') and quienes[a] and quienes[b]:
            av.append(f'pasos {a} y {b}: no hay ping pong, actua dos veces seguidas el mismo lado')
    pri, ult = ps[ns[0]], ps[ns[-1]]
    if quienes[ns[0]] in (None, 'sistema') or 'inicia el caso de uso' not in pri:
        av.append('paso 1: lo hace el actor y termina en "e inicia el caso de uso"')
    if tipo == 'Base' and f'"{campos.get("Nombre", "")}"' not in pri:
        av.append('paso 1: tiene que nombrar el caso de uso entre comillas')
    if quienes[ns[-1]] != 'sistema' or 'finaliza el caso de uso' not in ult:
        av.append('ultimo paso: lo hace el sistema y termina en "finaliza el caso de uso"')

    # Alternativos
    alt = cuerpo.get('Flujos alternativos', [])
    titulos = [plano(l[4:]) for l in alt if l.startswith('### ')]
    # Se puede cancelar si el actor vuelve a actuar despues de iniciar; con el Reloj o en dos pasos, no
    cancelable = sum(q not in (None, 'sistema') for q in quienes.values()) > 1
    a0 = bool(titulos) and titulos[0].startswith('A0:') and 'Cancel' in titulos[0]
    if cancelable and not a0:
        av.append('falta "A0: Cancelación", que va primero')
    if not cancelable and a0:
        av.append('A0: el actor no vuelve a actuar despues del paso 1, asi que no hay cuando cancelar')
    if [t.split(':')[0] for t in titulos] != [f'A{i + (not a0)}' for i in range(len(titulos))]:
        av.append('los alternativos se numeran de corrido: A0 es la cancelación y despues A1, A2, etc.')
    if not titulos and 'no tiene' not in ' '.join(alt).lower():
        av.append('Flujos alternativos: si no hay, poner "No tiene"')
    for l in alt:
        for x in re.findall(r'(?:en el|antes del) paso (\d+(?:\.\d+)*)', plano(l)):
            if x not in ps:
                av.append(f'un alternativo nombra el paso {x}, que no existe')
    aps, anotas = pasos(alt)
    av += [f'alternativo {n}: el sistema hace algo interno; su resultado va en las postcondiciones'
           for n, t in aps.items() if quien(t, actores) == 'sistema' and es_interno(t)]
    grupos = {}
    for n in aps:
        if not n.startswith('*'):
            grupos.setdefault(n.rsplit('.', 1)[0], []).append(n)
    por_paso = {}
    for g, xs in grupos.items():
        base, _, k = g.rpartition('.')
        por_paso.setdefault(base, []).append(int(k))
        if base not in quienes:
            av.append(f'alternativo {xs[0]}: el paso {base or g} no existe; la numeracion es paso.alternativa.subpaso')
            continue
        if quienes[base] != 'sistema':
            av.append(f'alternativo {xs[0]}: tiene que reemplazar un paso del sistema y el {base} es del actor')
        qs = [quien(aps[x], actores) for x in xs]
        if qs[0] != 'sistema' or any((a == 'sistema') == (b == 'sistema') for a, b in zip(qs, qs[1:])) or None in qs:
            av.append(f'alternativo {xs[0]}: empieza el sistema y sigue el ping pong')
        fin = aps[xs[-1]]
        m = re.search(r'contin[uú]a en el paso (\d+(?:\.\d+)*)', fin)
        if not m and 'finaliza el caso de uso' not in fin:
            av.append(f'alternativo {xs[-1]}: tiene que decir en que paso continua o que finaliza')
        elif m and quienes.get(m[1]) == 'sistema':
            av.append(f'alternativo {xs[-1]}: continua en el paso {m[1]}, que tambien es del sistema')
    for b, ks in por_paso.items():
        if ks != list(range(1, len(ks) + 1)):
            av.append(f'alternativos del paso {b}: numerarlos {b}.1, {b}.2, etc.')

    # Include y extend: la tabla y los flujos dicen lo mismo
    todas = [(n, x) for d in (notas, anotas) for n, xs in d.items() for x in xs]
    inc = {x[len('Se incluye '):].strip() for _, x in todas if x.startswith('Se incluye ') and not x.startswith('Se incluye comunicación')}
    for x in sorted(inc ^ set(lista(campos.get('Casos incluidos', '')))):
        av.append(f'el caso incluido "{x}" tiene que estar en la tabla y en su paso')
    ext = {(x.split(':', 1)[1].strip(), n) for n, x in todas if x.startswith('Punto de extensión:')}
    tab = set(re.findall(r'([^,;]+), paso (\d+(?:\.\d+)*)', campos.get('Puntos de extensión', '')))
    for e, n in sorted(ext ^ {(e.strip(), n) for e, n in tab}):
        av.append(f'el punto de extension "{e}" (paso {n}) tiene que estar igual en la tabla y en el flujo')
    return av


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    mal = 0
    for r in sys.argv[1:]:
        avisos = list(dict.fromkeys(verificar(r)))
        try:
            Path(r).with_suffix('.resumen.json').write_text(json.dumps({**resumir(r), 'avisos': avisos}, ensure_ascii=False, indent=1), encoding='utf-8')
        except OSError:
            pass    # carpeta de solo lectura
        for a in avisos:
            print('AVISO:', a)
        print('OK' if not avisos else f'{len(avisos)} avisos', '->', r)
        mal |= bool(avisos)
    sys.exit(mal)
