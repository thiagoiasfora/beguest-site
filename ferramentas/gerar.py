"""Gera dados.json para o site da BeGuest a partir da coleção "vitrine" da Central.

Uso: python3 -I gerar.py vitrine.txt PASTA_FOTOS_NOVAS resumo.json
A vitrine só tem texto e fotos do anúncio e datas ocupadas. Este programa não lê
reservas, proprietários nem valores. Fotos que faltam saem como "FOTO <id>";
salve cada uma em PASTA_FOTOS_NOVAS/<id>.jpg (ou .png, .webp) e rode de novo.
Depois disso, quem envia é o publicar.py, que passa antes pelo conferir.py.
"""
import datetime, json, pathlib, re, sys, unicodedata

RAIZ = pathlib.Path(__file__).resolve().parent.parent
BASE = 'https://raw.githubusercontent.com/thiagoiasfora/beguest-site/main/'
HOJE = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=3)).date().isoformat()
DATA = re.compile(r'\d{4}-\d\d-\d\d')


def ler(f):
    o = {}
    for l in open(f, encoding='utf-8'):
        if l.strip().startswith('{'):
            d = json.loads(l)
            if isinstance(d.get('id'), str) and isinstance(d.get('data'), dict):
                o[d['id']] = d['data']
    return o


def num(v):
    try:
        return max(0, int(float(v)))
    except (TypeError, ValueError):
        return 0


def txt(v):
    return str(v or '').strip()


def slug(s):
    s = unicodedata.normalize('NFD', txt(s)).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def ocupadas(x):
    """Une períodos vizinhos e descarta o que já passou. Só datas saem daqui."""
    o = []
    for a, b in sorted((txt(d.get('de')), txt(d.get('ate'))) for d in x.get('busy') or [] if isinstance(d, dict)):
        if not (DATA.fullmatch(a) and DATA.fullmatch(b)) or a >= b or b <= HOJE:
            continue
        if o and a <= o[-1][1]:
            o[-1][1] = max(o[-1][1], b)
        else:
            o.append([a, b])
    return o


def trazer(orig, dest):
    """Regrava a foto nova do zero: some qualquer metadado (local, aparelho, data)."""
    from PIL import Image, ImageOps
    i = ImageOps.exif_transpose(Image.open(orig)).convert('RGB')
    i.thumbnail((2560, 2560), Image.LANCZOS)
    limpa = Image.new('RGB', i.size)
    limpa.paste(i)
    dest.parent.mkdir(parents=True, exist_ok=True)
    limpa.save(dest, 'JPEG', quality=88, optimize=True, progressive=True)


def minis(usadas, P):
    """Miniaturas em mini/, com o mesmo caminho das fotos. As 8 primeiras de cada imóvel são maiores: passam na lista."""
    grandes = {u[len(BASE):] for p in P for u in p['imgs'][:8]}
    try:
        from PIL import Image
    except ImportError:
        return print('AVISO sem Pillow: miniaturas não atualizadas')
    for c in usadas:
        m = RAIZ / 'mini' / c[6:]
        lado = 800 if c in grandes else 480
        if (RAIZ / c).is_file() and (not m.exists() or max(Image.open(m).size) != min(lado, max(Image.open(RAIZ / c).size))):
            m.parent.mkdir(parents=True, exist_ok=True)
            i = Image.open(RAIZ / c).convert('RGB')
            i.thumbnail((lado, lado), Image.LANCZOS)
            i.save(m, 'JPEG', quality=82, optimize=True)
    for f in (RAIZ / 'mini').rglob('*.jpg'):
        if 'fotos/' + f.relative_to(RAIZ / 'mini').as_posix() not in usadas:
            f.unlink()


def main():
    V = ler(sys.argv[1])
    novas = pathlib.Path(sys.argv[2])
    V.pop('copia', None)
    if not V:
        sys.exit('ERRO: a vitrine veio vazia. Nada foi alterado.')
    T, P, usadas, fora, faltam = {}, [], set(), [], 0
    for i, x in V.items():
        sl = slug(x.get('sid'))
        if not sl:
            continue
        if x.get('pub') is not True:  # fora do site: só mantém as fotos já copiadas
            usadas.update(f['u'][len(BASE):] for f in x.get('imgs') or [] if txt(f.get('u')).startswith(BASE + 'fotos/'))
            continue
        falta = [n for n, ok in (('nome', txt(x.get('nome'))), ('localização', x.get('loc')), ('destino', x.get('dest')),
                 ('máximo de hóspedes', num(x.get('hosp'))), ('quartos', num(x.get('qua'))), ('descrição curta', txt(x.get('desc'))),
                 ('foto', x.get('imgs'))) if not ok]
        if falta:
            fora.append(f"{txt(x.get('nome')) or sl}: falta {', '.join(falta)}")
            continue
        im = []
        for f in x['imgs']:
            u, a = txt(f.get('u')), txt(f.get('a'))
            if u.startswith(BASE + 'fotos/') and re.fullmatch(r'fotos/[\w-]+/[\w-]+\.jpg', u[len(BASE):]):
                c = u[len(BASE):]
            elif re.fullmatch(r'[\w-]{8,80}', a):
                c = f'fotos/{sl}/{a[-24:]}.jpg'
                orig = next(iter(novas.glob(a + '.*')), None)
                if not (RAIZ / c).is_file() and orig:
                    trazer(orig, RAIZ / c)
                if not (RAIZ / c).is_file():
                    faltam += 1
                    print('FOTO', a)
            else:
                continue
            usadas.add(c)
            if (RAIZ / c).is_file():
                im.append(BASE + c)
        if not im:
            fora.append(f"{txt(x['nome'])}: fotos ainda não copiadas")
            continue
        T[i] = ocupadas(x)
        P.append((x.get('ord') if isinstance(x.get('ord'), (int, float)) else 999, slug(x['nome']), dict(
            id=sl, name=txt(x['nome']), location=txt(x['loc']), dest=txt(x['dest']), tags=x.get('tags') or [], guests=num(x.get('hosp')),
            bedrooms=num(x.get('qua')), bathrooms=num(x.get('ban')), parking=num(x.get('vag')), pet=txt(x.get('pet')),
            priceFrom=txt(x.get('preco')), desc=txt(x['desc']), descFull=txt(x.get('full')) or txt(x['desc']), amenities=x.get('com') or [],
            img=im[0], imgs=im, featured=bool(x.get('dq')), busy=T[i], slug=txt(x.get('slug')) or sl, waNumber='5581991815647')))
    P = [p for *_, p in sorted(P, key=lambda t: t[:2])]
    ids = [p['id'] for p in P]
    if len(set(ids)) < len(ids):
        sys.exit('ERRO: dois anúncios com o mesmo endereço: ' + ', '.join(sorted({i for i in ids if ids.count(i) > 1})))
    arq = RAIZ / 'dados.json'
    antes = json.loads(arq.read_text('utf-8'))['properties'] if arq.exists() else []
    if not P or len(P) < len(antes) / 2:
        sys.exit(f'ERRO: só {len(P)} imóveis, antes eram {len(antes)}. Nada foi alterado.')
    arq.write_text(json.dumps({'em': HOJE, 'properties': P}, ensure_ascii=False, indent=1) + '\n', 'utf-8')
    agora = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
    json.dump({'em': agora, 'n': len(P), 'auto': True, 'bz': json.dumps({k: v for k, v in T.items() if v})}, open(sys.argv[3], 'w'))
    if not faltam:
        for f in (RAIZ / 'fotos').rglob('*.jpg'):
            if f.relative_to(RAIZ).as_posix() not in usadas:
                f.unlink()
        minis(usadas, P)
    a, b = {p['id']: p for p in antes}, {p['id']: p for p in P}
    print(f'OK {len(P)} imóveis, {sum(bool(p["busy"]) for p in P)} com datas ocupadas, {faltam} fotos por copiar')
    print('NOVOS', sorted(b.keys() - a.keys()) if antes else '-', '| SAÍRAM', sorted(a.keys() - b.keys()), '| MUDARAM', sorted(k for k in b if k in a and a[k] != b[k]))
    for f in fora:
        print('FORA', f)


main()
