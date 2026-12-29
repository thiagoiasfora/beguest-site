"""Único caminho para enviar: confere, grava, confere de novo o commit e só então envia.

Uso: python3 -I publicar.py
"""
import pathlib, subprocess, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
QA = str(RAIZ / 'ferramentas' / 'conferir.py')


def roda(*a, ok=True):
    r = subprocess.run(a, cwd=RAIZ, capture_output=True, text=True)
    if ok and r.returncode:
        sys.exit('ERRO em ' + ' '.join(a[:3]) + ': ' + (r.stderr or r.stdout)[-400:])
    return r


def qa(*a):
    r = roda(sys.executable, '-I', QA, *a, ok=False)
    print(r.stdout.strip() or r.stderr[-400:])
    if r.returncode or 'QA APROVADO' not in r.stdout:
        roda('git', 'reset', '-q', 'origin/main')
        sys.exit('BLOQUEADO: nada foi enviado.')


roda('git', 'config', 'core.hooksPath', '.githooks')
roda('git', 'fetch', '-q', 'origin', 'main')
if roda('git', 'rev-list', 'origin/main..HEAD').stdout.strip():
    sys.exit('BLOQUEADO: há gravações antigas não enviadas neste clone.')
if roda('git', 'diff', '--name-only', 'origin/main', '--', 'ferramentas', '.githooks', 'README.md').stdout.strip():
    sys.exit('BLOQUEADO: os programas de segurança foram alterados.')
qa()
roda('git', 'add', '-A', '--', 'dados.json', 'fotos', 'mini')
apagadas = roda('git', 'diff', '--cached', '--name-only', '--no-renames', '--diff-filter=D', '--', 'fotos').stdout.split()
if len(apagadas) > 200:
    roda('git', 'reset', '-q')
    sys.exit(f'BLOQUEADO: {len(apagadas)} fotos seriam apagadas de uma vez.')
if not roda('git', 'diff', '--cached', '--name-only').stdout.strip():
    sys.exit(print('SEM MUDANÇAS: nada a enviar.'))
roda('git', '-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-qm', 'Cópia diária da central')
qa('HEAD')
roda('git', 'push', 'origin', 'HEAD:main')
roda('git', 'fetch', '-q', 'origin', 'main')
if roda('git', 'rev-parse', 'HEAD').stdout != roda('git', 'rev-parse', 'origin/main').stdout:
    sys.exit('ERRO: o envio não foi confirmado pelo GitHub.')
print('ENVIADO e confirmado.')
