"""QA de segurança: decide se o que está aqui pode ir para um repositório público.

Uso: python3 -I conferir.py [commit]
Independente do gerar.py. Funciona por lista do que é PERMITIDO: qualquer arquivo,
campo ou formato fora dela reprova tudo. Sai com código 1 se achar um problema.
"""
import datetime, json, pathlib, re, subprocess, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
BASE = 'https://raw.githubusercontent.com/thiagoiasfora/beguest-site/main/'
ARQ = re.compile(r'(dados\.json|README\.md|ferramentas/(gerar|conferir|publicar)\.py|\.githooks/pre-push|(fotos|mini)/[\w-]{1,80}/[\w-]{1,40}\.jpg)')
PROG = ['README.md', 'ferramentas', '.githooks']
DEST = {'Porto de Galinhas', 'Praia dos Carneiros', 'Serrambi', 'Japaratinga', 'Maragogi', 'Maracajaú'}
TAGS = {'beira-mar', 'piscina', 'condominio', 'pet'}
CAMPOS = {'id': str, 'name': str, 'location': str, 'dest': str, 'tags': list, 'guests': int, 'bedrooms': int, 'bathrooms': int, 'parking': int,
          'pet': str, 'priceFrom': str, 'desc': str, 'descFull': str, 'amenities': list, 'img': str, 'imgs': list, 'featured': bool, 'busy': list,
          'slug': str, 'waNumber': str}
MAX = {'id': 80, 'name': 90, 'location': 80, 'pet': 20, 'desc': 400, 'descFull': 4000, 'slug': 90}
PROIBIDO = [
    ('CPF ou CNPJ', r'\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b|\b\d{2}\.?\d{3}\.?\d{3}/\d{4}-?\d{2}\b'),
    ('número longo', r'\d{7,}'),
    ('telefone', r'(?:\+?55\s*)?\(?\d{2}\)?[\s.-]*9?\d{4}[\s.-]?\d{4}\b'),
    ('e-mail', r'[\w.+-]+@[\w-]+\.\w'),
    ('link', r'https?://|www\.'),
    ('CEP', r'\b\d{5}-\d{3}\b'),
    ('data', r'\b\d{1,2}/\d{1,2}(/\d{2,4})?\b|\b\d{4}-\d{2}-\d{2}\b'),
    ('termo interno', r'(?i)\b(cpf|cnpj|rg|pix|banco|ag[eê]ncia|conta corrente|titular|comiss[aã]o|repasse|propriet[aá]ri[oa]s?|cau[cç][aã]o|comprovante|'
                      r'contrato|parcelas?|recibo|fatura|l[ií]quido|check-?in de|reservad[oa] (por|para)|sr\.?a?|h[oó]spede:)(?!\w)'),
]
VALOR = re.compile(r'R\$\s*[\d.,]*\d')
E = []


def git(*a):
    return subprocess.run(['git', '-C', str(RAIZ), *a], capture_output=True, text=True, check=True).stdout


def texto(onde, v, preco):
    for n, r in PROIBIDO:
        if re.search(r, v):
            E.append(f'{onde}: tem {n}')
    for m in VALOR.finditer(v):  # só o "a partir de" que já é público
        if not re.search(r'(?i)a partir de\s*$', v[:m.start()]) or (preco and m[0].replace(' ', '') != preco.replace(' ', '')):
            E.append(f'{onde}: tem valor em R$ que não é o "a partir de" do anúncio')


def dados(bruto):
    d = json.loads(bruto)
    if set(d) != {'em', 'properties'} or not re.fullmatch(r'\d{4}-\d\d-\d\d', d['em']) or not isinstance(d['properties'], list):
        return E.append('dados.json: estrutura diferente da permitida')
    lim = (datetime.date.today() + datetime.timedelta(days=1100)).isoformat()
    for n, p in enumerate(d['properties'], 1):
        o = f'imóvel {n}'
        if not isinstance(p, dict) or set(p) != set(CAMPOS):
            E.append(f'{o}: campos diferentes dos permitidos: {sorted(set(p) ^ set(CAMPOS))}')
            continue
        ruim = [k for k, t in CAMPOS.items() if type(p[k]) is not t]
        if ruim:
            E.append(f'{o}: tipo errado em {ruim}')
            continue
        for k, m in MAX.items():
            if len(p[k]) > m:
                E.append(f'{o}: {k} longo demais')
        if not re.fullmatch(r'[a-z0-9-]+', p['id']) or p['dest'] not in DEST or not set(map(str, p['tags'])) <= TAGS or p['waNumber'] != '5581991815647':
            E.append(f'{o}: id, destino, etiqueta ou WhatsApp fora do permitido')
        if any(not 0 <= p[k] <= 60 for k in ('guests', 'bedrooms', 'bathrooms', 'parking')):
            E.append(f'{o}: quantidade fora do normal')
        if p['pet'] not in ('', 'SIM', 'NÃO', 'Sob consulta', 'Sim', 'Não'):
            E.append(f'{o}: campo pet fora do permitido')
        if not re.fullmatch(r'(R\$ \d{1,3}(\.\d{3})*(,\d\d)?)?', p['priceFrom']):
            E.append(f'{o}: preço "a partir de" em formato inesperado')
        for b in p['busy']:
            if not (isinstance(b, list) and len(b) == 2 and all(isinstance(x, str) and re.fullmatch(r'\d{4}-\d\d-\d\d', x) for x in b) and b[0] < b[1] < lim):
                E.append(f'{o}: período ocupado com algo além de duas datas')
        if not p['imgs'] or p['img'] != p['imgs'][0] or any(not isinstance(u, str) or not re.fullmatch(re.escape(BASE) + r'fotos/[\w-]+/[\w-]+\.jpg', u) for u in p['imgs']):
            E.append(f'{o}: endereço de foto fora do permitido')
        for k in ('name', 'location', 'desc', 'descFull'):
            texto(f'{o}, {k}', p[k], p['priceFrom'])
        for a in p['amenities']:
            if not isinstance(a, str) or len(a) > 80:
                E.append(f'{o}: comodidade fora do permitido')
            else:
                texto(f'{o}, comodidades', a, p['priceFrom'])


def foto(nome, b):
    """JPEG sem metadados: sem local, aparelho, autor ou miniatura escondida."""
    if b[:2] != b'\xff\xd8' or len(b) > 3_000_000:
        return E.append(f'{nome}: não é JPEG ou é grande demais')
    i = 2
    while i + 4 <= len(b) and b[i] == 0xFF and b[i + 1] != 0xDA:
        t, n = b[i + 1], int.from_bytes(b[i + 2:i + 4], 'big')
        c = b[i + 4:i + 2 + n]
        if (0xE1 <= t <= 0xEF and not (t == 0xEE and c[:5] == b'Adobe') and not (t == 0xE2 and c[:11] == b'ICC_PROFILE')) or (t == 0xFE and not re.fullmatch(rb'\d{1,6}', c)):
            return E.append(f'{nome}: tem metadados')
        i += 2 + n


def main():
    c = sys.argv[1] if len(sys.argv) > 1 else None
    if c:  # confere o conteúdo exato do commit, não a pasta
        nomes = git('ls-tree', '-r', '--name-only', '-z', c).split('\0')[:-1]
        novos = git('diff', '--name-only', '--no-renames', '--diff-filter=d', '-z', 'origin/main', c).split('\0')[:-1]
        ler = lambda n: subprocess.run(['git', '-C', str(RAIZ), 'cat-file', 'blob', f'{c}:{n}'], capture_output=True, check=True).stdout
        prog = git('diff', '--name-only', 'origin/main', c, '--', *PROG).split()
        if len(git('rev-list', f'origin/main..{c}').split()) > 1:
            E.append('mais de um commit para enviar')
    else:
        nomes = git('ls-files', '-co', '--exclude-standard', '-z').split('\0')[:-1]
        nomes = [n for n in nomes if (RAIZ / n).exists()]
        novos = nomes
        ler = lambda n: (RAIZ / n).read_bytes()
        prog = git('diff', '--name-only', 'origin/main', '--', *PROG).split()
    for n in nomes:
        if not ARQ.fullmatch(n):
            E.append(f'arquivo fora da lista permitida: {n[:80]}')
    if prog:
        E.append('os programas ou o texto do repositório mudaram: ' + ', '.join(prog))
    dados(ler('dados.json'))
    fotos = [n for n in novos if n.endswith('.jpg') and ARQ.fullmatch(n)]
    for n in fotos:
        foto(n, ler(n))
    if E:
        print('QA REPROVADO. Nada pode ser enviado.')
        for e in E[:30]:
            print(' -', e)
        sys.exit(1)
    print(f'QA APROVADO: {len(nomes)} arquivos na lista permitida, {len(fotos)} fotos sem metadados, textos sem dado pessoal ou financeiro.')


main()
