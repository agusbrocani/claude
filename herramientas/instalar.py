"""Copia skills de este repositorio a la carpeta .claude/skills de un proyecto, o a la personal.

    python herramientas/instalar.py --lista
    python herramientas/instalar.py ruta/al/proyecto diagrama-de-clases otra-skill
    python herramientas/instalar.py ruta/al/proyecto --grupo diagramas-uml
    python herramientas/instalar.py --personal --todas

Si la skill ya estaba instalada, la reemplaza. No toca las demas.
"""
import argparse
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def disponibles():
    """{skill: (grupo, carpeta)}"""
    return {p.parent.name: (p.parents[2].name, p.parent) for p in sorted(RAIZ.glob('plugins/*/skills/*/SKILL.md'))}


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('argumentos', nargs='*', metavar='proyecto skill', help='carpeta del proyecto (salvo con --personal) y skills a instalar')
    a.add_argument('--grupo', action='append', default=[], help='instalar todas las de un grupo')
    a.add_argument('--todas', action='store_true')
    a.add_argument('--personal', action='store_true', help='instalar en ~/.claude/skills, para todos los proyectos')
    a.add_argument('--lista', action='store_true', help='mostrar las skills disponibles')
    o = a.parse_args()
    hay = disponibles()
    if o.lista:
        for s, (g, _) in hay.items():
            print(f'{g}: {s}')
        return 0
    if o.personal:
        base, pedidas = Path.home(), o.argumentos
    elif o.argumentos:
        base, pedidas = Path(o.argumentos[0]), o.argumentos[1:]
    else:
        a.error('falta la carpeta del proyecto, o usar --personal')
    if not base.is_dir():
        a.error(f'no existe la carpeta {base}')
    grupos = {g for g, _ in hay.values()}
    mal = [s for s in pedidas if s not in hay] + [g for g in o.grupo if g not in grupos]
    if mal:
        a.error(f'no existe: {", ".join(mal)}. Ver --lista')
    elegidas = [s for s, (g, _) in hay.items() if o.todas or s in pedidas or g in o.grupo]
    if not elegidas:
        a.error('indicar que skills instalar, un --grupo o --todas')
    destino = base / '.claude' / 'skills'
    destino.mkdir(parents=True, exist_ok=True)
    for s in elegidas:
        d = destino / s
        estaba = d.exists()
        if estaba:
            shutil.rmtree(d)
        shutil.copytree(hay[s][1], d, ignore=shutil.ignore_patterns('__pycache__'))
        print('Actualizada:' if estaba else 'Instalada:', s)
    print('En', destino)
    return 0


if __name__ == '__main__':
    sys.exit(main())
