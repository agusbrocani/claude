"""Controla que una skill cumpla los requisitos y las buenas practicas que se pueden medir.

Uso: python3 validar_skill.py carpeta-de-la-skill [otra-carpeta ...]
Imprime OK o un AVISO por problema. No juzga el contenido: para eso esta la Revision de SKILL.md.
Solo necesita Python 3.
"""
import re
import sys
from pathlib import Path

# Limites de la documentacion oficial de Anthropic
MAX_NOMBRE = 64
MAX_DESCRIPCION = 1024
MAX_LINEAS = 500
MAX_PALABRAS = 5000
MAX_SIN_INDICE = 100

RESERVADAS = ('claude', 'anthropic')
CARPETAS = ('references', 'scripts', 'assets')
RUTA = re.compile(r'\b(?:references|scripts|assets)/[\w./\-]*\w')
RUTA_WINDOWS = re.compile(r'\b(?:references|scripts|assets)\\+\w')


def leer_campos(cabecera):
    """Campos de primer nivel del frontmatter. Une los valores que ocupan varias lineas."""
    campos, actual = {}, None
    for linea in cabecera.splitlines():
        m = re.match(r'^([\w-]+):(?:\s+(.*))?$', linea)
        if m:
            actual = m[1]
            campos[actual] = (m[2] or '').strip()
        elif actual and linea.startswith((' ', '\t')):
            campos[actual] += ' ' + linea.strip()
    return campos


def controlar_cabecera(carpeta, campos):
    av = []
    nombre = campos.get('name', '').strip('"\'')
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', nombre) or len(nombre) > MAX_NOMBRE:
        av.append(f'name "{nombre}": usar minusculas sin tildes, numeros y guiones, hasta {MAX_NOMBRE} caracteres')
    if nombre != carpeta.name:
        av.append(f'name "{nombre}" y la carpeta "{carpeta.name}" tienen que ser iguales')
    av += [f'name no puede contener "{r}", es una palabra reservada' for r in RESERVADAS if r in nombre]

    cruda = campos.get('description', '')
    bloque = re.match(r'^[>|][+-]?\s+', cruda)
    entre_comillas = cruda[:1] in ('"', "'")
    desc = cruda[bloque.end():] if bloque else cruda.strip('"\'')
    if not desc:
        av.append('falta description')
    if len(desc) > MAX_DESCRIPCION:
        av.append(f'description tiene {len(desc)} caracteres y el maximo es {MAX_DESCRIPCION}')
    if re.search('[<>]', desc):
        av.append('description no puede tener los signos menor y mayor')
    if not (bloque or entre_comillas) and re.search(r': | #', desc):
        av.append('description tiene ": " o " #", que rompen el YAML: ponerla entre comillas o cambiar la redaccion')
    if re.search(r'\[[^\]]+\]', desc):
        av.append('description tiene un texto entre corchetes sin completar de la plantilla')
    return av


def controlar_archivos(carpeta, texto):
    """Todo lo que SKILL.md nombra existe, y todo lo que existe esta nombrado (el archivo o su carpeta)."""
    av = []
    citadas = {r.rstrip('/') for r in RUTA.findall(texto)}
    reales = {f.relative_to(carpeta).as_posix() for c in CARPETAS for f in (carpeta / c).rglob('*')
              if f.is_file() and '__pycache__' not in f.parts}
    av += [f'SKILL.md nombra {r}, que no existe' for r in sorted(citadas) if not (carpeta / r).exists()]
    for f in sorted(reales):
        if not any(f == c or f.startswith(c + '/') for c in citadas):
            av.append(f'{f} no se nombra en SKILL.md: decir cuando usarlo, o borrarlo')
    for f in sorted(r for r in reales if r.startswith('references/') and r.endswith('.md')):
        t = (carpeta / f).read_text(encoding='utf-8')
        otras = {r for r in RUTA.findall(t) if r.startswith('references/') and r != f and r in reales}
        av += [f'{f} manda a {o}: nombrarlo directamente en SKILL.md' for o in sorted(otras) if o not in citadas]
        lineas = t.splitlines()
        if len(lineas) > MAX_SIN_INDICE and not re.search(r'^#+ *([ií]ndice|contenidos?|contents|table of contents)\b', t, re.I | re.M):
            av.append(f'{f} tiene {len(lineas)} lineas: empezar con un indice')
    return av


def validar(carpeta):
    if not carpeta.is_dir():
        return [f'no existe la carpeta {carpeta}']
    if 'SKILL.md' not in {f.name for f in carpeta.iterdir()}:
        return ['falta SKILL.md, con ese nombre exacto']
    try:
        texto = (carpeta / 'SKILL.md').read_text(encoding='utf-8')
    except UnicodeDecodeError:
        return ['SKILL.md no esta en UTF-8: guardarlo con esa codificacion']
    m = re.match(r'^---\r?\n(.*?)\r?\n---\r?\n(.*)', texto, re.S)
    if not m:
        return ['SKILL.md tiene que empezar con el frontmatter, entre dos lineas ---']
    cuerpo = m[2]
    av = controlar_cabecera(carpeta, leer_campos(m[1]))
    if not cuerpo.strip():
        av.append('SKILL.md no tiene instrucciones despues del frontmatter')
    if len(cuerpo.splitlines()) >= MAX_LINEAS or len(cuerpo.split()) >= MAX_PALABRAS:
        av.append(f'SKILL.md pasa de {MAX_LINEAS} lineas o {MAX_PALABRAS} palabras: llevar detalle a references/')
    if re.search(r'^#+ \[[^\]]+\]\s*$', cuerpo, re.M):
        av.append('SKILL.md tiene un titulo entre corchetes sin completar de la plantilla')
    if RUTA_WINDOWS.search(cuerpo):
        av.append('SKILL.md tiene rutas con \\: usar /')
    if (carpeta / 'README.md').exists():
        av.append('sobra README.md: la carpeta es para Claude, la documentacion para personas va afuera')
    return av + controlar_archivos(carpeta, cuerpo)


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
        print(__doc__)
        return 2
    total = 0
    for ruta in sys.argv[1:]:
        carpeta = Path(ruta).resolve()
        avisos = validar(carpeta)
        total += len(avisos)
        for a in avisos:
            print(f'AVISO {carpeta.name}: {a}')
        if not avisos:
            print(f'OK {carpeta.name}')
    return 1 if total else 0


if __name__ == '__main__':
    sys.exit(main())
