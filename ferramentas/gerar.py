"""Gera dados.json para o site da BeGuest a partir da Central de reservas.

Uso: python3 -I gerar.py site.txt imoveis.txt reservas.txt resumo.json
Cada arquivo tem um documento JSON por linha (id, data). Só campos públicos do
anúncio e datas ocupadas saem daqui: nada de hóspedes, valores ou contratos.
Se faltar baixar fotos, imprime uma linha "FOTO <id> <caminho>" para cada uma.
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


def firme(r):
    """Mesma regra do calendário: bloqueio, ou reserva confirmada."""
    if r.get('status') == 'cancelada':
        return False
    if r.get('tipo') == 'bloqueio':
        return True
    if r.get('status') != 'assinado':
        return False
    if r.get('portal') and r['portal'] not in ('Direto', 'Comercial'):
        return True
    p = r.get('parc') or []
    return bool(p and p[0].get('pago'))


def ocupadas(R, i):
    o = []
    for a, b in sorted((r['in'], r['out']) for r in R.values() if r.get('imovel') == i and firme(r)
                       and DATA.fullmatch(txt(r.get('in'))) and DATA.fullmatch(txt(r.get('out'))) and r['out'] > HOJE):
        if o and a <= o[-1][1]:
            o[-1][1] = max(o[-1][1], b)
        else:
            o.append([a, b])
    return o


def minis(usadas):
    """Miniaturas da galeria, em mini/, com o mesmo caminho das fotos."""
    try:
        from PIL import Image
    except ImportError:
        return print('AVISO sem Pillow: miniaturas não atualizadas')
    for c in usadas:
        m = RAIZ / 'mini' / c[6:]
        if not m.exists() and (RAIZ / c).is_file():
            m.parent.mkdir(parents=True, exist_ok=True)
            i = Image.open(RAIZ / c).convert('RGB')
            i.thumbnail((480, 480))
            i.save(m, 'JPEG', quality=70, optimize=True)
    for f in (RAIZ / 'mini').rglob('*.jpg'):
        if 'fotos/' + f.relative_to(RAIZ / 'mini').as_posix() not in usadas:
            f.unlink()


def main():
    S, I, R = map(ler, sys.argv[1:4])
    if not S or not I or not R:
        sys.exit('ERRO: algum arquivo veio vazio. Nada foi alterado.')
    T = {}
    P, usadas, fora, faltam = [], set(), [], 0
    for i, h in I.items():
        x = S.get(i)
        if not x:
            continue
        if x.get('pub') is not True:
            usadas.update(f['u'][len(BASE):] for f in x.get('imgs') or [] if txt(f.get('u')).startswith(BASE + 'fotos/'))
            continue
        falta = [n for n, ok in (('nome', txt(x.get('nome'))), ('localização', x.get('loc')), ('destino', x.get('dest')),
                 ('máximo de hóspedes', num(h.get('max'))), ('quartos', num(x.get('qua'))), ('descrição curta', txt(x.get('desc'))),
                 ('foto', x.get('imgs'))) if not ok]
        if falta:
            fora.append(f"{h.get('nome')}: falta {', '.join(falta)}")
            continue
        sl = slug(x.get('sid') or x['nome'])
        im = []
        for f in x['imgs']:
            if txt(f.get('u')).startswith(BASE + 'fotos/'):
                c = f['u'][len(BASE):]
                if re.fullmatch(r'fotos/[\w-]+/[\w-]+\.jpg', c) and (RAIZ / c).is_file():
                    usadas.add(c)
                    im.append(f['u'])
            elif txt(f.get('u')).startswith('https://'):
                im.append(f['u'])
            elif re.fullmatch(r'[\w-]{8,80}', txt(f.get('a'))):
                c = f"fotos/{sl}/{f['a'][-24:]}.jpg"
                usadas.add(c)
                if (RAIZ / c).is_file():
                    im.append(BASE + c)
                else:
                    faltam += 1
                    print('FOTO', f['a'], c)
        if not im:
            fora.append(f"{h.get('nome')}: fotos ainda não copiadas")
            continue
        T[i] = ocupadas(R, i)
        P.append((x.get('ord') if isinstance(x.get('ord'), (int, float)) else 999, slug(x['nome']), dict(
            id=sl, name=txt(x['nome']), location=txt(x['loc']), dest=txt(x['dest']), tags=x.get('tags') or [], guests=num(h.get('max')),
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
    if len(sys.argv) > 4:
        agora = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
        json.dump({'em': agora, 'n': len(P), 'auto': True, 'bz': json.dumps({k: v for k, v in T.items() if v})}, open(sys.argv[4], 'w'))
    if not faltam:
        for f in (RAIZ / 'fotos').rglob('*.jpg'):
            if f.relative_to(RAIZ).as_posix() not in usadas:
                f.unlink()
        minis(usadas)
    a, b = {p['id']: p for p in antes}, {p['id']: p for p in P}
    print(f'OK {len(P)} imóveis, {sum(bool(p["busy"]) for p in P)} com datas ocupadas, {faltam} fotos por copiar')
    print('NOVOS', sorted(b.keys() - a.keys()) if antes else '-', '| SAÍRAM', sorted(a.keys() - b.keys()), '| MUDARAM', sorted(k for k in b if k in a and a[k] != b[k]))
    for f in fora:
        print('FORA', f)


main()
