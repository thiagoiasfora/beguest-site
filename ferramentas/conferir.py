"""QA de segurança: decide se o que está aqui pode ir para um repositório público.

Uso: python3 -I conferir.py [commit]
Independente do gerar.py. Funciona por lista do que é PERMITIDO: qualquer arquivo,
campo ou formato fora dela reprova tudo. Sai com código 1 se achar um problema.
"""
import datetime, json, pathlib, re, subprocess, sys, tempfile
import xml.etree.ElementTree as X

RAIZ = pathlib.Path(__file__).resolve().parent.parent
BASE = 'https://raw.githubusercontent.com/thiagoiasfora/beguest-site/main/'
ARQ = re.compile(r'(dados\.json|README\.md|netlify\.toml|ferramentas/(gerar|conferir|publicar|montar|textos)\.py|\.githooks/pre-push|modelo/[\w-]{1,30}\.(css|js|svg|jpg|woff2)|(modelo|site/arq)/apple-touch-icon\.png|blog/[a-z0-9-]{1,90}\.json|site/((blog/|es/|en/)?[a-z0-9-]{1,100}\.html|sitemap\.xml|robots\.txt|_redirects|_headers|arq/[\w-]{1,30}\.(css|js|svg|jpg|woff2)|arq/f/[\w-]{1,130}\.(jpg|webp))|(fotos|mini)/[\w-]{1,80}/[\w-]{1,40}\.jpg)')
# Visual: logo, cores e layout. Pode mudar, mas cada arquivo passa por visual(), que só aceita desenho e estilo.
VISUAL = {'modelo/site.css', 'modelo/apple-touch-icon.png', *(f'modelo/{n}.svg' for n in ('logo', 'logo-claro', 'icone', 'simbolo', 'simbolo-claro'))}
PROG = ['README.md', 'ferramentas', '.githooks', 'modelo', 'netlify.toml']
DEST = {'Porto de Galinhas', 'Praia dos Carneiros', 'Serrambi', 'Japaratinga', 'Maragogi', 'Maracajaú', 'Gravatá'}
TAGS = {'beira-mar', 'piscina', 'condominio', 'pet', 'serra'}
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


def artigo(nome, b, fotos):
    """Artigo do blog: só texto geral de turismo, sem dado de pessoa e sem valores."""
    a = json.loads(b)
    tipos = {'slug': str, 'titulo': str, 'descricao': str, 'data': str, 'atualizado': str, 'autor': str, 'destinos': list, 'foto': str, 'alt': str, 'corpo': list, 'faq': list, 'fontes': list}
    if not isinstance(a, dict) or set(a) != set(tipos) or any(type(a[k]) is not t for k, t in tipos.items()):
        return E.append(f'{nome}: campos diferentes dos permitidos')
    if nome != f"blog/{a['slug']}.json" or a['autor'] != 'Equipe BeGuest' or a['foto'] not in fotos | {'modelo/iracy.jpg'}:
        E.append(f'{nome}: endereço, autor ou foto fora do permitido')
    lim = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
    if any(not re.fullmatch(r'\d{4}-\d\d-\d\d', a[k]) or a[k] > lim for k in ('data', 'atualizado')):
        E.append(f'{nome}: data inválida ou no futuro')
    if not 25 <= len(a['titulo']) <= 80 or not 80 <= len(a['descricao']) <= 170:
        E.append(f'{nome}: título ou descrição fora do tamanho')
    try:
        tx = [a['titulo'], a['descricao'], a['alt']] + [x for f in a['faq'] for x in f]
        for k, c in a['corpo']:
            if k not in ('p', 'h2', 'h3', 'ul') or (k == 'ul') != isinstance(c, list):
                raise ValueError
            tx += c if k == 'ul' else [c]
        if any(len(f) != 2 for f in a['faq']) or any(len(f) != 2 or not re.fullmatch(r'https://[^\s"<>]{8,400}', f[1]) for f in a['fontes']) or not all(isinstance(x, str) for x in tx):
            raise ValueError
        tx += [f[0] for f in a['fontes']]
    except (ValueError, TypeError):
        return E.append(f'{nome}: texto em formato diferente do permitido')
    if sum(len(x.split()) for x in tx) < 200:
        E.append(f'{nome}: artigo curto demais')
    for x in tx:
        for n, r in PROIBIDO[:-1]:
            if re.search(r, x):
                E.append(f'{nome}: tem {n}')
        if VALOR.search(x) or '<' in x:
            E.append(f'{nome}: tem valor em R$ ou código')


def paginas(nomes, ler):
    """Monta o site de novo, à parte, e exige que seja igual ao que vai ser enviado."""
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for n in nomes:
            if n == 'dados.json' or n.startswith(('blog/', 'modelo/', 'ferramentas/', 'site/arq/f/')):
                (t / 'r' / n).parent.mkdir(parents=True, exist_ok=True)
                (t / 'r' / n).write_bytes(b'' if n.startswith('site/') else ler(n))
        r = subprocess.run([sys.executable, '-I', str(t / 'r/ferramentas/montar.py'), str(t / 's')], capture_output=True, text=True)
        if r.returncode:
            return E.append('o site não pôde ser montado de novo: ' + r.stderr[-200:])
        novo = {'site/' + f.relative_to(t / 's').as_posix(): f.read_bytes() for f in (t / 's').rglob('*') if f.is_file()}
    tem = {n for n in nomes if n.startswith('site/') and not n.startswith('site/arq/f/')}
    for n in sorted(tem ^ set(novo)) + sorted(n for n in tem & set(novo) if ler(n) != novo[n]):
        E.append(f'{n}: não é igual ao que o montar.py gera')
    ruas, fs = set(), set()
    for n, b in novo.items():
        if n.endswith('.html'):
            s = b.decode()
            ruas.update(re.findall(r'(?:href|src)="/([^"#?]*)', s))
            fs.update(re.findall(r'/(arq/f/[\w-]+\.(?:jpg|webp))', s))
    for h in sorted(ruas):
        if h and not {f'site/{h}', f'site/{h}.html', f'site/{h}/index.html'} & (set(novo) | set(nomes)):
            E.append(f'link sem página: /{h[:80]}')
    if {'site/' + f for f in fs} != {n for n in nomes if n.startswith('site/arq/f/')}:
        E.append('fotos do site diferentes das usadas nas páginas')


def foto(nome, b):
    """Foto sem metadados: sem local, aparelho, autor ou miniatura escondida."""
    if nome.endswith('.webp'):
        if b[:4] != b'RIFF' or b[8:12] != b'WEBP' or len(b) > 1_000_000 or int.from_bytes(b[4:8], 'little') + 8 != len(b):
            return E.append(f'{nome}: não é WebP ou é grande demais')
        i = 12
        while i + 8 <= len(b):
            if b[i:i + 4] not in (b'VP8 ', b'VP8L', b'VP8X', b'ALPH'):
                return E.append(f'{nome}: tem metadados')
            n = int.from_bytes(b[i + 4:i + 8], 'little')
            i += 8 + n + n % 2
        return
    if b[:2] != b'\xff\xd8' or len(b) > 3_000_000:
        return E.append(f'{nome}: não é JPEG ou é grande demais')
    i = 2
    while i + 4 <= len(b) and b[i] == 0xFF and b[i + 1] != 0xDA:
        t, n = b[i + 1], int.from_bytes(b[i + 2:i + 4], 'big')
        c = b[i + 4:i + 2 + n]
        if (0xE1 <= t <= 0xEF and not (t == 0xEE and c[:5] == b'Adobe') and not (t == 0xE2 and c[:11] == b'ICC_PROFILE')) or (t == 0xFE and not re.fullmatch(rb'\d{1,6}', c)):
            return E.append(f'{nome}: tem metadados')
        i += 2 + n


def visual(nome, b):
    """Logo e estilo: só desenho, cor e medida. Nenhum texto livre, programa, endereço de fora ou dado escondido."""
    if nome.endswith('.png'):
        if b[:8] != b'\x89PNG\r\n\x1a\n' or len(b) > 60_000 or b[16:24] != b'\0\0\0\xb4\0\0\0\xb4':
            return E.append(f'{nome}: não é um ícone PNG de 180 por 180')
        i, fim = 8, False
        while i + 12 <= len(b) and not fim:
            t = b[i + 4:i + 8]
            if t not in (b'IHDR', b'PLTE', b'IDAT', b'IEND', b'sRGB', b'gAMA', b'pHYs', b'tRNS', b'bKGD'):
                return E.append(f'{nome}: tem metadados')
            fim = t == b'IEND'
            i += 12 + int.from_bytes(b[i:i + 4], 'big')
        if not fim or i != len(b):
            E.append(f'{nome}: tem conteúdo depois do fim da imagem')
        return
    try:
        s = b.decode('utf-8')
    except UnicodeDecodeError:
        return E.append(f'{nome}: não é texto')
    if nome.endswith('.svg'):
        if len(b) > 60_000 or re.search(r'<[!?]', s):
            return E.append(f'{nome}: grande demais ou com comentário')
        try:
            r = X.fromstring(s)
        except X.ParseError:
            return E.append(f'{nome}: desenho inválido')
        nomep = r'(?i)(be\.?guest|temporada|s[ií]mbolo|bg|logo|[ .])+'
        vale = {'d': r'[MmLlHhVvCcSsQqTtAaZz\d\s.,+-]+', 'viewBox': r'[\d\s.-]+', 'role': r'img', 'aria-label': nomep, 'fill': r'none|#[0-9A-Fa-f]{3,8}', 'stroke': r'none|#[0-9A-Fa-f]{3,8}', 'fill-rule': r'evenodd|nonzero', 'stroke-linejoin': r'round|miter|bevel', 'stroke-linecap': r'round|butt|square'}
        for e in r.iter():
            t = e.tag.replace('{http://www.w3.org/2000/svg}', '')
            if t not in ('svg', 'title', 'g', 'rect', 'circle', 'path') or (e.tail or '').strip() or ((e.text or '').strip() and (t != 'title' or not re.fullmatch(nomep, e.text))):
                return E.append(f'{nome}: tem algo além de desenho')
            for k, v in e.attrib.items():
                if not re.fullmatch(vale.get(k, r'-?\d{1,5}(\.\d{1,4})?' if k in ('x', 'y', 'width', 'height', 'rx', 'ry', 'r', 'cx', 'cy', 'stroke-width') else r'(?!)'), v):
                    return E.append(f'{nome}: atributo fora do permitido: {k[:30]}')
        return
    if len(b) > 90_000 or re.search(r'(?i)@import|expression\s*\(|javascript:|(?<!-)behavior\s*:|</|\\[0-9a-f]', s):
        return E.append(f'{nome}: estilo grande demais ou com comando proibido')
    seta = r'data:image/svg\+xml,%3Csvg xmlns=\'http://www\.w3\.org/2000/svg\'[\w\s=\'.%#-]*%3E%3Cpath d=\'[\w\s.-]+\'/%3E%3C/svg%3E'
    for u in re.findall(r'(?i)url\(\s*("[^"]*"|[^)]*)\s*\)', s):
        if not re.fullmatch(r'#\w+|/arq/[\w-]{1,30}\.(svg|jpg|woff2)(\?v=\d{1,4})?|"' + seta + '"', u):
            E.append(f'{nome}: endereço fora do permitido: {u[:60]}')
    if re.search(r'(?i)https?:|//[a-z]', re.sub(seta, '', s)):
        E.append(f'{nome}: tem link')
    for x in re.findall(r'/\*(.*?)\*/', s, re.S) + re.findall(r'content:\s*["\']([^"\']*)', s):
        for n, r in PROIBIDO[:-1]:
            if len(x) > 200 or re.search(r, x):
                E.append(f'{nome}: texto com {n} ou longo demais')
                break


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
        elif n in VISUAL:
            visual(n, ler(n))
    prog = [n for n in prog if n not in VISUAL]
    if prog:
        E.append('os programas ou o texto do repositório mudaram: ' + ', '.join(prog))
    dados(ler('dados.json'))
    fx = {n for n in nomes if n.startswith('fotos/')}
    for n in nomes:
        if n.startswith('blog/') and ARQ.fullmatch(n):
            artigo(n, ler(n), fx)
    if not E or prog and len(E) == 1:
        paginas(nomes, ler)
    fotos = [n for n in novos if n.endswith(('.jpg', '.webp')) and ARQ.fullmatch(n)]
    for n in fotos:
        foto(n, ler(n))
    if E:
        print('QA REPROVADO. Nada pode ser enviado.')
        for e in E[:30]:
            print(' -', e)
        sys.exit(1)
    print(f'QA APROVADO: {len(nomes)} arquivos na lista permitida, {len(fotos)} fotos sem metadados, textos sem dado pessoal ou financeiro.')


main()
