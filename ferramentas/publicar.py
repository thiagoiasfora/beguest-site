"""Único caminho para enviar: confere, grava, confere de novo o commit e só então envia.

Uso: python3 -I publicar.py          envia a cópia da central (dados e fotos)
     python3 -I publicar.py blog     envia só artigos do blog
Antes de conferir, monta de novo as páginas em site/.
"""
import pathlib, subprocess, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
BLOG = sys.argv[1:] == ['blog']
PODE = ['blog'] if BLOG else ['dados.json', 'fotos', 'mini']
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
if roda('git', 'diff', '--name-only', 'origin/main', '--', 'ferramentas', '.githooks', 'README.md', 'modelo', 'netlify.toml').stdout.strip():
    sys.exit('BLOQUEADO: os programas de segurança foram alterados.')
for x in roda('git', 'status', '--porcelain', '-uall', '--no-renames').stdout.splitlines():
    if not x[3:].strip('"').startswith(tuple(PODE) + ('site/',)):
        sys.exit('BLOQUEADO: mudou algo que este envio não pode mudar: ' + x[3:][:80])
print(roda(sys.executable, '-I', str(RAIZ / 'ferramentas' / 'montar.py')).stdout.strip())
qa()
roda('git', 'add', '-A', '--', *PODE, 'site')
apagadas = roda('git', 'diff', '--cached', '--name-only', '--no-renames', '--diff-filter=D', '--', 'fotos').stdout.split()
if len(apagadas) > 200:
    roda('git', 'reset', '-q')
    sys.exit(f'BLOQUEADO: {len(apagadas)} fotos seriam apagadas de uma vez.')
if not roda('git', 'diff', '--cached', '--name-only').stdout.strip():
    sys.exit(print('SEM MUDANÇAS: nada a enviar.'))
roda('git', '-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-qm', 'Artigo novo no blog' if BLOG else 'Cópia diária da central')
qa('HEAD')
roda('git', 'push', 'origin', 'HEAD:main')
roda('git', 'fetch', '-q', 'origin', 'main')
if roda('git', 'rev-parse', 'HEAD').stdout != roda('git', 'rev-parse', 'origin/main').stdout:
    sys.exit('ERRO: o envio não foi confirmado pelo GitHub.')
print('ENVIADO e confirmado.')
