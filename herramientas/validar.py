"""Controla que el repositorio este completo antes de subirlo.

    python herramientas/validar.py

Imprime OK o un AVISO por problema. Corre ademas el control propio de cada grupo, si lo tiene.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def leer(p):
    return p.read_text(encoding='utf-8')


def main():
    av = []
    entradas = {p['name']: p for p in json.loads(leer(RAIZ / '.claude-plugin/marketplace.json'))['plugins']}
    grupos = {p.name: p for p in sorted((RAIZ / 'plugins').iterdir()) if p.is_dir()}
    av += [f'{g}: falta en .claude-plugin/marketplace.json' for g in grupos if g not in entradas]
    av += [f'marketplace.json nombra a "{g}", que no esta en plugins/' for g in entradas if g not in grupos]
    catalogo, vistas = leer(RAIZ / 'README.md'), {}
    for g, carpeta in grupos.items():
        m = carpeta / '.claude-plugin/plugin.json'
        if not m.exists() or json.loads(leer(m)).get('name') != g:
            av.append(f'{g}: falta plugin.json o su name no es "{g}"')
        if not (RAIZ / f'docs/{g}/README.md').exists():
            av.append(f'{g}: falta docs/{g}/README.md')
        for d in sorted((carpeta / 'skills').iterdir()):
            s = d.name
            if not (d / 'SKILL.md').exists():
                av.append(f'{s}: falta SKILL.md')
                continue
            if s in vistas:
                av.append(f'{s}: esta en {vistas[s]} y en {g}; el nombre no puede repetirse')
            vistas[s] = g
            t = leer(d / 'SKILL.md')
            cab = re.match(r'^---\n(.*?)\n---\n', t, re.S)
            campos = dict(re.findall(r'^([\w-]+):\s*(.*)$', cab[1], re.M)) if cab else {}
            nombre, desc = (campos.get(c, '').strip('"\'') for c in ('name', 'description'))
            if nombre != s or not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', s):
                av.append(f'{s}: name tiene que ser igual a la carpeta, en minusculas, sin tildes y con guiones')
            if not desc or len(desc) > 1024 or re.search('[<>]', desc):
                av.append(f'{s}: la descripcion falta, pasa de 1024 caracteres o tiene signos menor o mayor')
            if len(t.splitlines()) > 500:
                av.append(f'{s}: SKILL.md pasa de 500 lineas')
            for f in sorted(set(re.findall(r'\b((?:references|scripts|assets)/[\w./\-]+\.\w+)', t))):
                if not (d / f).exists():
                    av.append(f'{s}: nombra {f}, que no existe')
            if not (RAIZ / f'docs/{g}/{s}.md').exists():
                av.append(f'{s}: falta su documentacion, docs/{g}/{s}.md')
            if f'docs/{g}/{s}.md' not in catalogo:
                av.append(f'{s}: falta en el catalogo de README.md')
        for c in sorted(carpeta.glob('skills/*/scripts/verificar_skills.py')):
            r = subprocess.run([sys.executable, '-B', str(c), str(carpeta / 'skills')], capture_output=True, text=True, encoding='utf-8')
            if r.returncode:
                av += [f'{g}: {l}' for l in (r.stdout + r.stderr).splitlines() if l.startswith('AVISO') or 'Error' in l]
    for d in sorted((RAIZ / 'docs').glob('*/*.md')):
        if d.name != 'README.md' and d.stem not in vistas:
            av.append(f'{d.relative_to(RAIZ).as_posix()}: documenta una skill que no existe')
    for md in [*RAIZ.glob('*.md'), *(RAIZ / 'docs').rglob('*.md')]:
        for enlace in re.findall(r'\]\((?!https?:|#)([^)#]+)', leer(md)):
            if not (md.parent / enlace).exists():
                av.append(f'{md.relative_to(RAIZ).as_posix()}: enlace roto a {enlace}')
    for a in av:
        print('AVISO:', a)
    print(f'OK: {len(vistas)} skills en {len(grupos)} grupo(s)' if not av else f'{len(av)} avisos')
    return bool(av)


if __name__ == '__main__':
    sys.exit(main())
