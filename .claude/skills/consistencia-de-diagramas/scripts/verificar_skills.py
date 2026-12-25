"""Controla que las skills de diagramas sean consistentes entre si.

Uso: python3 verificar_skills.py [carpeta ...]
Cada carpeta es una skill (tiene SKILL.md) o contiene varias. Las ultimas reemplazan a las anteriores.
Sin argumentos usa la carpeta donde esta instalada esta skill.
"""
import re
import sys
from itertools import combinations
from pathlib import Path

import verificar_sistema as sistema

CENTRAL = 'consistencia-de-diagramas'
ALCANCE = re.compile(r'^(diagrama|especificacion|analisis|patrones)-')
DOCUMENTO = re.compile(r'^(diagrama|especificacion)-')     # las demas deciden: no tienen ejemplo ni resumen
RECURSOS = '| Archivo | Cuándo usarlo |'
PARECIDA = re.compile(r'diagrama|casos-de-uso|clases|secuencia|estados|patrones')


def cargar(carpetas):
    skills = {}
    for c in map(Path, carpetas):
        if not c.is_dir():
            sys.exit(f'No existe la carpeta {c}')
        for d in ([c] if (c / 'SKILL.md').exists() else sorted(p.parent for p in c.glob('*/SKILL.md'))):
            skills[d.resolve().name] = d
    return skills


def encabezados(carpeta):
    """Encabezado de cada tabla de la skill, salvo la de Recursos, que tienen todas."""
    ls = [l for f in [carpeta / 'SKILL.md', *sorted(carpeta.glob('references/*.md'))]
          for l in f.read_text(encoding='utf-8').splitlines()]
    return [re.sub(r'\s+', ' ', a.strip()) for a, b in zip(ls, ls[1:])
            if a.startswith('|') and re.match(r'^\|[\s\-:|]+\|$', b) and a != RECURSOS]


def comparar_ejemplos(skills):
    """Los ejemplos son del mismo sistema: se comparan como los de cualquier otro, por sus resumenes."""
    rutas, av = [], []
    for k, d in sorted(skills.items()):
        if not DOCUMENTO.match(k):
            continue
        rs = sorted(d.glob('*/*' + sistema.SUFIJO))
        rutas += rs
        if not rs:
            av.append(f'{k}: su ejemplo no tiene resumen, no se pudo comparar')
    partes, mal = sistema.leer(rutas)
    return av + mal + ['ejemplos: ' + x for x in sistema.comparar(*partes)]


def controlar_estructura(k, d, t):
    """Estructura comun: references/estructura-de-skills.md."""
    av = []
    m = re.match(r'^---\n(.*?)\n---\n', t, re.S)
    cab = dict(re.findall(r'^(\w+):\s*(.*)$', m[1], re.M)) if m else {}
    desc = cab.get('description', '').strip('"\'')
    if cab.get('name', '').strip('"\'') != k:
        av.append(f'{k}: el campo name dice "{cab.get("name", "")}"')
    if not desc or len(desc) > 1024 or re.search(r'[<>]', desc):
        av.append(f'{k}: la descripcion falta, pasa de 1024 caracteres o tiene signos menor o mayor')
    if len(t.splitlines()) > 500:
        av.append(f'{k}: SKILL.md pasa de 500 lineas; llevar detalle a references/')
    archivos = any((d / c).is_dir() for c in ('references', 'scripts', 'assets'))
    for s in (('Recursos',) if archivos else ()) + ('Pasos',) + (() if k == CENTRAL else ('Entregar',)):
        if not re.search(rf'^## {s}', t, re.M):
            av.append(f'{k}: falta la seccion {s}')
    citados = set(re.findall(r'\b((?:references|scripts|assets)/[\w.\-]+\.\w+)', t))
    reales = {str(f.relative_to(d)) for c in ('references', 'scripts', 'assets') for f in (d / c).glob('*.*') if f.is_file()}
    av += [f'{k}: nombra {f}, que no existe' for f in sorted(citados - reales)]
    av += [f'{k}: {f} no se nombra en SKILL.md' for f in sorted(reales - citados)]
    return av


def main():
    todas = cargar(sys.argv[1:] or [Path(__file__).resolve().parents[2]])
    skills = {k: v for k, v in todas.items() if ALCANCE.match(k)}
    textos = {k: (todas[k] / 'SKILL.md').read_text(encoding='utf-8') for k in todas if k in skills or k == CENTRAL}
    avisos = []
    print('Skills revisadas:', ', '.join(sorted(textos)) or 'ninguna')

    for k in sorted(todas):
        if k not in textos and PARECIDA.search(k):
            avisos.append(f'{k}: parece de diagramas pero su nombre no sigue el patron; si es una version vieja, borrarla')
    if CENTRAL not in textos:
        avisos.append(f'falta la skill {CENTRAL}')

    for k, t in textos.items():
        avisos += controlar_estructura(k, todas[k], t)
        for ref in sorted(set(re.findall(r'`([a-z0-9]+(?:-[a-z0-9]+)+)`', t))):
            if not (ALCANCE.match(ref) or PARECIDA.search(ref)):
                continue
            if k != CENTRAL:
                avisos.append(f'{k}: nombra a la skill "{ref}"; cada una se ocupa solo de lo suyo')
            elif ref not in textos:
                avisos.append(f'{k}: nombra a "{ref}", que no existe')

    for a, b in combinations(sorted(textos), 2):
        for e in sorted(set(encabezados(todas[a])) & set(encabezados(todas[b]))):
            avisos.append(f'{a} y {b}: repiten la tabla "{e}"; dejarla en una sola')

    avisos += comparar_ejemplos(skills)
    for a in avisos:
        print('AVISO:', a)
    print('OK' if not avisos else f'{len(avisos)} avisos')
    return bool(avisos)


if __name__ == '__main__':
    sys.exit(main())
