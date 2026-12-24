"""Pruebas de los hooks. Solo necesitan Python 3 y git.

Uso: python3 -m unittest discover pruebas
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / '.claude' / 'hooks' / 'frenar_marcas_de_ia.py'
PERSONA = ('Ana Paz', 'ana@ejemplo.com')
IA = ('Claude', 'noreply@anthropic.com')
# Sin la configuracion de git de quien corre las pruebas
ENTORNO = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')} | {
    'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_CONFIG_NOSYSTEM': '1'}


class FrenarMarcasDeIA(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.base, self.repo = Path(t.name), Path(t.name) / 'mi repo'
        self.git('init', '-q', '--bare', 'remoto.git', en=self.base)
        self.git('init', '-q', '-b', 'main', 'mi repo', en=self.base)
        self.git('remote', 'add', 'origin', '../remoto.git')
        self.firmar(PERSONA)
        self.commit('docs: empezar')
        self.git('push', '-q', '-u', 'origin', 'main')

    def git(self, *args, en=None):
        subprocess.run(['git', *args], cwd=en or self.repo, env=ENTORNO, check=True, capture_output=True)

    def firmar(self, identidad):
        self.git('config', 'user.name', identidad[0])
        self.git('config', 'user.email', identidad[1])

    def commit(self, mensaje):
        self.git('commit', '-q', '--allow-empty', '-m', mensaje)

    def correr(self, comando, en=None):
        entrada = json.dumps({'tool_name': 'Bash', 'tool_input': {'command': comando}, 'cwd': str(en or self.repo)})
        return subprocess.run([sys.executable, '-B', str(HOOK)], input=entrada, env=ENTORNO,
                              capture_output=True, text=True, encoding='utf-8')

    def pasa(self, comando, en=None):
        r = self.correr(comando, en)
        self.assertEqual((r.returncode, r.stderr), (0, ''), comando)

    def frena(self, comando, motivo, en=None):
        r = self.correr(comando, en)
        self.assertEqual(r.returncode, 2, comando + r.stderr)
        self.assertIn(motivo, r.stderr)

    def test_deja_pasar_lo_que_no_tiene_marcas(self):
        for c in ('ls -la', 'git status', 'git log --grep="git push"', 'git merge-base main HEAD',
                  'git commit -m "feat: agregar login"', 'git push origin main',
                  'git commit -m "fix: avisar antes de git push; git push falla"',
                  "git commit -F - <<'EOF'\ndocs: explicar\n\ngit push sube los cambios\nEOF"):
            self.pasa(c)

    def test_hablar_de_ia_no_es_una_marca(self):
        for m in ('docs: explicar cómo usar Claude Code', 'feat: quitar el Co-Authored-By de Claude',
                  'fix: leer el archivo generado por Claude', 'fix: corregir el cursor del editor',
                  'feat: login\n\nCo-Authored-By: Juan Pérez <juan@ejemplo.com>',
                  'feat: login\n\nCo-Authored-By: Claude Dupont <claude.dupont@ejemplo.com>'):
            self.pasa(f'git commit -m "{m}"')
            self.commit(m)
        self.pasa('git push')

    def test_frena_marcas_en_el_mensaje(self):
        for m in ('Co-Authored-By: Claude <noreply@anthropic.com>', 'Co-authored-by: Claude Opus 5 <x@ejemplo.com>',
                  'Co-authored-by: Copilot <copilot@github.com>', '🤖 Generated with [Claude Code](https://claude.com)',
                  'Made-with: Cursor', 'Hecho con Claude', 'https://claude.ai/code/session_01'):
            self.frena(f'git commit -m "feat: login\n\n{m}"', 'el mensaje tiene una marca')
            self.frena(f"git commit -F - <<'EOF'\nfeat: login\n\n{m}\nEOF", 'el mensaje tiene una marca')

    def test_frena_si_firma_una_ia(self):
        self.firmar(IA)
        for c in ('git commit -m "feat: login"', 'git add -A && git commit -m x', 'git merge otra'):
            self.frena(c, 'git va a firmar como Claude <noreply@anthropic.com>')

    def test_push_revisa_lo_que_no_se_subio(self):
        self.commit('feat: login\n\nCo-Authored-By: Claude <noreply@anthropic.com>')
        self.commit('fix: otro')
        self.frena('git push', 'tiene una marca')

    def test_push_revisa_autor_y_otras_ramas(self):
        self.git('checkout', '-q', '-b', 'otra')
        self.firmar(IA)
        self.commit('feat: login')
        self.git('checkout', '-q', 'main')
        self.pasa('git push origin main')
        for c in ('git push -u origin otra', 'git push origin otra:nueva', 'git push --all'):
            self.frena(c, 'Claude <noreply@anthropic.com>')

    def test_lo_ya_subido_no_frena(self):
        self.commit('feat: login\n\nHecho con Claude')
        self.git('push', '-q')
        self.commit('fix: otro')
        self.pasa('git push')

    def test_encuentra_la_carpeta(self):
        self.firmar(IA)
        for c in ('cd "mi repo" && git commit -m x', 'git -C "mi repo" commit -m x', "cd 'mi repo'\ngit commit -m x"):
            self.frena(c, 'git va a firmar como', en=self.base)

    def test_commit_y_push_van_separados(self):
        self.frena('git commit -m x && git push', 'comandos separados')

    def test_si_no_puede_revisar_un_push_lo_frena(self):
        self.frena('git push', 'no se pudieron revisar', en=self.base)


if __name__ == '__main__':
    unittest.main()
