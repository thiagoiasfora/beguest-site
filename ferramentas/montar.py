"""Monta as páginas do site em site/ a partir de dados.json, blog/, modelo/ e textos.py.

Uso: python3 -I montar.py [pasta]
Mesma entrada, mesma saída: o conferir.py monta de novo e compara, então nada entra no site por outro caminho.
"""
import hashlib, html, json, pathlib, re, shutil, sys, unicodedata

RAIZ = pathlib.Path(__file__).resolve().parent.parent
_g = {}
exec(compile((RAIZ / 'ferramentas/textos.py').read_text('utf-8'), 'textos.py', 'exec'), _g)
LINGUAS, ROTAS, COLECOES, DESTINOS, CONDOS, T, COMOD, SERRA, CASAS = (_g[k] for k in ('LINGUAS', 'ROTAS', 'COLECOES', 'DESTINOS', 'CONDOS', 'T', 'COMOD', 'SERRA', 'CASAS'))
SITE = 'https://www.beguesttemporada.com'
# Foto de capa licenciada: fica só no projeto da capa no Netlify, nunca neste repositório. As fotos em modelo/ são a reserva.
CAPA = 'https://adorable-kataifi-1c31dd.netlify.app'
FOTOS = 'https://raw.githubusercontent.com/thiagoiasfora/beguest-site/main/'
WA = '5581991815647'
e = lambda s: html.escape(str(s), quote=True).replace('R$ ', 'R$\u00a0')
IC = {
    'bed': '<path d="M3 19V6M3 15h18v4M21 15v-2.5A3.5 3.5 0 0 0 17.5 9H11v6"/><circle cx="7" cy="11.5" r="1.7"/>', 'bath': '<path d="M4 12h16v3a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4z"/><path d="M6 12V6a2 2 0 0 1 3.5-1.3M7.5 19 6.5 21M16.5 19l1 2"/>',
    'users': '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>', 'pin': '<path d="M12 21s7-6.2 7-11a7 7 0 0 0-14 0c0 4.8 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/>',
    'car': '<path d="M19 17H5a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2h1l2-3h8l2 3h1a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2Z"/><circle cx="7.5" cy="17" r="1.5"/><circle cx="16.5" cy="17" r="1.5"/>', 'wave': '<path d="M2 8c1.5 1 3 1 4.5 0s3-1 4.5 0 3 1 4.5 0 3-1 4.5 0"/><path d="M2 13c1.5 1 3 1 4.5 0s3-1 4.5 0 3 1 4.5 0 3-1 4.5 0"/><path d="M2 18c1.5 1 3 1 4.5 0s3-1 4.5 0 3 1 4.5 0 3-1 4.5 0"/>',
    'pool': '<path d="M8 3v10M16 3v10M8 6.5h8M8 10h8"/><path d="M2 16c1.5 1 3 1 4.5 0s3-1 4.5 0 3 1 4.5 0 3-1 4.5 0"/><path d="M2 21c1.5 1 3 1 4.5 0s3-1 4.5 0 3 1 4.5 0 3-1 4.5 0"/>', 'paw': '<circle cx="11" cy="4" r="2"/><circle cx="18" cy="8" r="2"/><circle cx="20" cy="16" r="2"/><path d="M9 10a5 5 0 0 1 5 5v3.5a3.5 3.5 0 0 1-6.84 1.045Q6.52 17.48 4.46 16.84A3.5 3.5 0 0 1 5.5 10Z"/>',
    'building': '<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M9 22v-4h6v4M8 6h.01M12 6h.01M16 6h.01M8 10h.01M12 10h.01M16 10h.01M8 14h.01M12 14h.01M16 14h.01"/>', 'ac': '<rect x="2" y="3" width="20" height="8" rx="2"/><path d="M17 11v4a2 2 0 0 1-2 2H9a2 2 0 0 1-2-2v-4M12 15v6M8 21h8"/>',
    'wifi': '<path d="M5 12.55a11 11 0 0 1 14.08 0M1.42 9a16 16 0 0 1 21.16 0M8.53 16.11a6 6 0 0 1 6.95 0"/><circle cx="12" cy="20" r="1"/>', 'flame': '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.07-2.14-.22-4.05 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.15.43-2.29 1-3a2.5 2.5 0 0 0 2.5 2.5z"/>',
    'utensils': '<path d="M3 2v7c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V2M7 2v20M21 15V2a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3zm0 0v7"/>', 'sun': '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>',
    'money': '<path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/>', 'check': '<path d="M5 12.5l4.5 4.5L19 7.5"/>', 'chat': '<path d="M21 12a8 8 0 0 1-11.7 7.1L4 20l1-4.4A8 8 0 1 1 21 12z"/>', 'cal': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4M9 15l2 2 4-4"/>',
    'star': '<path d="M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.6 6.6 19.5l1.2-6L3.3 9.3l6.1-.7z"/>', 'home': '<path d="M3 11l9-8 9 8M5 10v10h14V10M10 20v-6h4v6"/>', 'camera': '<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>', 'search': '<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.35-4.35"/>',
    'down': '<path d="M5 9l7 7 7-7"/>', 'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>', 'insta': '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".7" fill="currentColor"/>', 'linkedin': '<path d="M6 9v11M6 5v.01M10 20v-7a3 3 0 0 1 6 0v7M10 9v11"/>',
    'heart': '<path d="M12 20.3S3.6 15.4 3.6 9.3A4.6 4.6 0 0 1 12 6.7a4.6 4.6 0 0 1 8.4 2.6c0 6.1-8.4 11-8.4 11z"/>',
    'left': '<path d="M15 5l-7 7 7 7"/>', 'right': '<path d="M9 5l7 7-7 7"/>', 'close': '<path d="M5 5l14 14M19 5L5 19"/>', 'menu': '<path d="M4 7h16M4 12h16M4 17h16"/>', 'user': '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.5 3.6-7 8-7s8 2.5 8 7"/>',
}
EMOJI = {'🌊': 'wave', '🏊': 'pool', '🐾': 'paw', '🏢': 'building', '🏨': 'building', '🛏': 'bed', '🚿': 'bath', '🚗': 'car', '❄': 'ac', '📶': 'wifi', '🔥': 'flame', '🍳': 'utensils', '🍽': 'utensils', '👥': 'users', '🌅': 'sun', '💰': 'money'}
REPETE = ('bed', 'bath', 'users', 'car')  # já estão nos ícones do topo


ZAP = 'M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 0 1-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 0 1-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 0 1 2.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0 0 12.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 0 0 5.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 0 0-3.48-8.413Z'


def ic(n, s=18):
    if n == 'zap':
        return f'<svg class="i" width="{s}" height="{s}" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="{ZAP}"/></svg>'
    return f'<svg class="i" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{IC[n]}</svg>'


def js(o):
    return json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')


def pre(l):
    return '' if l == 'pt' else '/' + l


def rota(k, l):
    r = ROTAS[k][LINGUAS.index(l)]
    return (pre(l) + ('/' + r if r else '')) or '/'


def wa(t):
    from urllib.parse import quote
    return f'https://api.whatsapp.com/send/?phone={WA}&amp;text={quote(t)}'


def norma(s):
    return unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower()


def no(p, d):
    return any(p['dest'] == x[5:] if x.startswith('dest:') else x in norma(p['location']) for x in d['loc'])


def lugar(p):
    return p['location'].replace(' — ', ', ')


def nome(p):
    return e(p['name']).replace('Beira-mar', '<span class="nb">Beira-mar</span>')


def frase(d, l):
    return d['frase'][l] if 'frase' in d else d['nome']


def plural(n, par):
    return f'{n} {par[0 if n == 1 else 1]}'


MINHA = {'pt': 'Minha área', 'es': 'Mi área', 'en': 'My area'}

class Site:
    def __init__(self, saida):
        self.out, self.mapa, self.usadas = saida, [], set()
        self.P = json.loads((RAIZ / 'dados.json').read_text('utf-8'))['properties']
        for p in self.P:
            if 'serra' not in p['tags']:
                p['tags'] = p['tags'] + ['praia']
            p['ds'] = [d for d in DESTINOS if no(p, d)]
            # página do destino mais específico (Muro Alto antes de Porto de Galinhas)
            p['d0'] = next((d for d in p['ds'] if norma(d['nome']) in norma(p['location'])), p['ds'][0] if p['ds'] else DESTINOS[0])
            p['praia'] = p['location'].split(' — ')[0]
        self.B = sorted((json.loads(f.read_text('utf-8')) for f in (RAIZ / 'blog').glob('*.json')), key=lambda b: (b['atualizado'], b['data'], b['slug']), reverse=True)
        reservados = {r for v in ROTAS.values() for r in v} | {d['slug'] for d in DESTINOS} | {c[0] for c in CONDOS} | {'blog', 'es', 'en', 'arq', '404', 'muro-alto'} | {x['rota'] for x in SERRA.values()}
        vistos = set()
        for p in self.P:
            if p['slug'] in reservados or p['slug'] in vistos or not re.fullmatch(r'[a-z0-9-]+', p['slug']):
                p['slug'] = p['id'] if p['id'] not in reservados | vistos else 'imovel-' + p['id']
            vistos.add(p['slug'])
        self.v = hashlib.sha256(b''.join((RAIZ / 'modelo' / n).read_bytes() for n in ('site.css', 'site.js'))).hexdigest()[:8]
        self.vi = hashlib.sha256(b''.join((RAIZ / 'modelo' / n).read_bytes() for n in ('icone.svg', 'apple-touch-icon.png'))).hexdigest()[:8]

    def grava(self, rel, s):
        f = self.out / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(s, 'utf-8')

    def capa(self, caminho, w=800, h=None, jpg=False, q=82):
        """Cópia menor da foto, servida pelo próprio site."""
        nome = re.sub(r'^fotos-', '', caminho[:-4].replace('/', '-')) + (f'-{w}' if w != 800 else '') + ('.jpg' if jpg else '.webp')
        self.usadas.add(nome)
        f = RAIZ / 'site/arq/f' / nome
        if not f.exists():
            from PIL import Image
            i = Image.open(RAIZ / caminho).convert('RGB')
            if h:
                a, b = i.size
                k = min(a / w, b / h)
                x, y = (a - w * k) / 2, (b - h * k) / 2
                i = i.crop((int(x), int(y), int(x + w * k), int(y + h * k)))
            i.thumbnail((w, h or w))
            c = Image.new('RGB', i.size)
            c.paste(i)
            f.parent.mkdir(parents=True, exist_ok=True)
            c.save(f, 'JPEG', quality=80, optimize=True, progressive=True) if jpg else c.save(f, 'WEBP', quality=q, method=6)
        return '/arq/f/' + nome

    # ── moldura
    def pagina(self, l, urls, titulo, desc, corpo, ativo='', ld=(), og=CAPA + '/og.jpg', cls='', extra='', artigo=None, indexa=True):
        """urls: endereço da mesma página em cada idioma que existe."""
        t = T[l]
        u = urls[l]
        alt = ''.join(f'<link rel="alternate" hreflang="{"pt-BR" if k == "pt" else k}" href="{SITE}{v}">' for k, v in urls.items()) + f'<link rel="alternate" hreflang="x-default" href="{SITE}{urls.get("pt", u)}">' if len(urls) > 1 else ''
        nav = [('home', rota('home', l), t['inicio']), ('imoveis', rota('imoveis', l), t['imoveis']), ('dono', rota('dono', l), t['dono']), ('quem', rota('quem', l), t['quem']), ('blog', '/blog', t['blog'].split(' (')[0])]
        ma = f'<a class="mia" href="https://minha.beguesttemporada.com/" rel="nofollow">{ic("user", 17)}{MINHA[l]}</a>'  # entrada de hóspedes e proprietários: outro projeto, sem nenhum dado aqui
        a = lambda k, h, n: f'<a href="{h}"{" aria-current=page" if k == ativo else ""}>{n}</a>'
        lang = '<div class="lang" role="group" aria-label="' + t['idioma'] + '">' + ''.join(f'<a href="{urls.get(k, rota("home", k))}" hreflang="{"pt-BR" if k == "pt" else k}" lang="{k}" aria-label="{n}"{" aria-current=true" if k == l else ""}>{k.upper()}</a>' for k, n in (('pt', 'Português'), ('es', 'Español'), ('en', 'English'))) + '</div>'
        dl = [(pre(l) + '/' + d['slug'], d['nome']) for d in DESTINOS]
        tipos = [(rota(k, l), i, t['tp'][x]) for k, i, x in (('mar', 'wave', 'beira'), ('pisc', 'pool', 'piscina'), ('pet', 'paw', 'pet'))]
        sub = f'<div class="dd"><a href="{rota("imoveis", l)}"{" aria-current=page" if ativo == "imoveis" else ""}>{t["imoveis"]}{ic("down", 12)}</a><div class="ddm"><div><a href="{rota("imoveis", l)}">{ic("home", 17)}{t["verto"]}</a><b>{SERRA[l]["praia"]}</b>' + ''.join(f'<a href="{h}">{n}</a>' for (h, n), d in zip(dl, DESTINOS) if 'campo' not in d) + f'<b>{SERRA[l]["serra"]}</b>' + ''.join(f'<a href="{h}">{n}</a>' for (h, n), d in zip(dl, DESTINOS) if 'campo' in d) + f'<b>{t["ptp"]}</b>' + ''.join(f'<a href="{h}">{ic(i, 17)}{n}</a>' for h, i, n in tipos) + '</div></div></div>'
        menu = a(*nav[0]) + a(*nav[1]) + ''.join(f'<b class="gr">{SERRA[l][g]}</b>' + ''.join(f'<a class="s" href="{h}">{n}</a>' for (h, n), d in zip(dl, DESTINOS) if ('campo' in d) == c) for g, c in (('praia', False), ('serra', True))) + ''.join(a(k, h, n if k != 'blog' else t['blog']) for k, h, n in nav[2:])
        marca = f'<a class="marca" href="{rota("home", l)}" aria-label="BeGuest Temporada"><i></i></a>'
        org = {'@context': 'https://schema.org', '@type': 'RealEstateAgent', '@id': SITE + '/#empresa', 'name': 'BeGuest Temporada', 'url': SITE + '/', 'logo': SITE + '/arq/apple-touch-icon.png', 'image': CAPA + '/og.jpg', 'telephone': '+55 81 99181-5647', 'email': 'administrativo@beguesttemporada.com', 'foundingDate': '2019', 'founder': {'@type': 'Person', 'name': 'Iracy Inojosa'},
               'address': {'@type': 'PostalAddress', 'addressRegion': 'PE', 'addressCountry': 'BR'}, 'areaServed': [d['nome'] + ', ' + d['uf'] for d in DESTINOS], 'sameAs': ['https://www.instagram.com/beguest.temporada/', 'https://www.linkedin.com/company/be-guest-brasil/']}
        ld = ''.join(f'<script type="application/ld+json">{js(x)}</script>' for x in ([org] if u == rota('home', l) else []) + list(ld))
        fc = lambda h, xs: f'<div><h2>{h}</h2><ul>' + ''.join(f'<li><a href="{x}">{n}</a></li>' for x, n in xs) + '</ul></div>'
        pe = f'''<footer class="pe"><div><div>{marca}<p>{t['ftag']}<br>{t['local']}. CRECI-PE 15253-J</p><p><a href="mailto:administrativo@beguesttemporada.com">administrativo@beguesttemporada.com</a><br><a href="{wa(t['wa'])}">+55 81 99181-5647</a><br><a href="tel:+5581999605509">+55 81 99960-5509</a></p></div>{fc(t['destinos'], dl)}{fc(t['imoveis'], [(rota('imoveis', l), t['verto'])] + [(rota(k, l), t['tp'][x]) for k, x in (('mar', 'beira'), ('pisc', 'piscina'), ('pet', 'pet'))] + [(pre(l) + '/' + c[0], c[1]) for c in CONDOS])}{fc(t['empresa'], [(rota('quem', l), t['quem']), (rota('dono', l), t['dono']), ('https://minha.beguesttemporada.com/', MINHA[l]), ('/blog', t['blog']), (wa(t['wa']), t['contato'])])}</div><div class="fim"><span>© BeGuest Temporada. {t['direitos']}<br><span class="cred">{t['cred']}: <a href="https://commons.wikimedia.org/wiki/File:Serrambi-002.jpg" rel="noopener">Serrambi</a>, <a href="https://commons.wikimedia.org/wiki/File:Muro_Alto-001.jpg" rel="noopener">Muro Alto</a>, Cleferson Comarela, <a href="https://creativecommons.org/licenses/by-sa/3.0/deed.{'pt-br' if l == 'pt' else l}" rel="license noopener">CC BY-SA 3.0</a>; <a href="https://commons.wikimedia.org/wiki/File:Capela_de_S%C3%A3o_Benedito_constru%C3%ADda_em_1910_na_Praia_dos_Carneiros.jpg" rel="noopener">Carneiros</a>, Antonino Visalli Neto, <a href="https://creativecommons.org/licenses/by/2.0/deed.{'pt-br' if l == 'pt' else l}" rel="license noopener">CC BY 2.0</a></span></span><span class="redes"><a href="https://www.instagram.com/beguest.temporada/" rel="noopener" aria-label="Instagram">{ic('insta', 19)}</a><a href="https://www.linkedin.com/company/be-guest-brasil/" rel="noopener" aria-label="LinkedIn">{ic('linkedin', 19)}</a><a href="{wa(t['wa'])}" aria-label="WhatsApp">{ic('zap', 19)}</a></span></div></footer>'''
        s = f'''<!DOCTYPE html>
<html lang="{t['loc']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(titulo)}</title><meta name="description" content="{e(desc)}">{'' if indexa else '<meta name="robots" content="noindex">'}
{f'<link rel="canonical" href="{SITE}{u}">' if indexa else ''}{alt}
<meta property="og:type" content="{'article' if artigo else 'website'}"><meta property="og:site_name" content="BeGuest Temporada"><meta property="og:locale" content="{t['og']}"><meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{SITE}{u}"><meta property="og:image" content="{og if og.startswith('http') else SITE + og}"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#FBF8F1"><link rel="icon" href="/arq/icone.svg?v={self.vi}" type="image/svg+xml"><link rel="apple-touch-icon" href="/arq/apple-touch-icon.png?v={self.vi}"><meta name="apple-mobile-web-app-title" content="BeGuest"><link rel="preload" href="/arq/cormorant.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="/arq/montserrat.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/arq/site.css?v={self.v}">{ld}</head>
<body{f' class="{cls}"' if cls else ''}><a class="btn" style="position:absolute;top:-99px" onfocus="this.style.top='4px';this.style.zIndex=99" onblur="this.style.top='-99px'" href="#c">{t['pular']}</a>
<header class="topo">{marca}<nav aria-label="{t['menu']}">{''.join(sub if x[0] == 'imoveis' else a(*x) for x in nav)}</nav>{lang}{ma}<button class="favb" type="button" aria-label="{t['js']['fav']}" aria-haspopup="dialog">{ic('heart', 23)}<b hidden></b></button><a class="btn" href="{wa(t['wa'])}" target="_blank" rel="noopener">{ic('zap', 17)}{t['fale']}</a><a class="zap" href="{wa(t['wa'])}" target="_blank" rel="noopener" aria-label="{t['fale']} (WhatsApp)">{ic('zap', 22)}</a><button class="burger" type="button" aria-label="{t['menu']}" aria-expanded="false" aria-controls="menu">{ic('menu', 26)}</button></header>
<div class="menu" id="menu">{menu}{ma}<a class="btn" href="{wa(t['wa'])}">{ic('zap')}{t['fale']}</a></div>
<main id="c">
{corpo}
</main>
{pe}
<script type="application/json" id="L">{js(t['js'])}</script>{extra}<script src="/arq/site.js?v={self.v}" defer></script></body></html>
'''
        rel = 'index.html' if u == '/' else u.strip('/') + ('/index.html' if u in ('/es', '/en') else '.html')
        self.grava(rel, s)
        if indexa:
            self.mapa.append((u, urls, artigo))

    def trilha(self, l, xs):
        """Caminho da página, visível e para o Google."""
        xs = [(rota('home', l), T[l]['inicio'])] + xs
        ld = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': n, 'item': SITE + h} for i, (h, n) in enumerate(xs, 1)]}
        return ''.join(f'<a href="{h}">{e(n)}</a><span aria-hidden="true">/</span>' for h, n in xs[:-1]) + f'<span aria-current="page">{e(xs[-1][1])}</span>', ld

    def icones(self, p, l, s=18, tudo=False):
        t, o = T[l], []
        if p['bedrooms']:
            o.append(('bed', plural(p['bedrooms'], t['quartos'])))
        if p['bathrooms']:
            o.append(('bath', plural(p['bathrooms'], t['banheiros'])))
        o.append(('users', t['ate'].format(n=p['guests'])))
        if p['parking'] and tudo:
            o.append(('car', plural(p['parking'], t['vagas'])))
        for k, i, n in (('beira-mar', 'wave', 'beira'), ('piscina', 'pool', 'piscina'), ('pet', 'paw', 'pet'), ('condominio', 'building', 'condominio')):
            if k in p['tags'] and tudo:
                o.append((i, t['tp'][n]))
        return '<div class="ics">' + ''.join(f'<span>{ic(i, s)}{e(x)}</span>' for i, x in o) + '</div>'

    def selos(self, p, l):
        o = [(i, T[l]['tp'][n]) for k, i, n in (('beira-mar', 'wave', 'beira'), ('piscina', 'pool', 'piscina'), ('pet', 'paw', 'pet'), ('condominio', 'building', 'condominio')) if k in p['tags']][:2]
        return '<div class="selos">' + ''.join(f'<span>{ic(i, 14)}{n}</span>' for i, n in o) + '</div>' if o else ''

    def cartao(self, p, l, cedo=False):
        c = p['imgs'][0][len(FOTOS):]
        return f'''<a class="card" href="{pre(l)}/{p['slug']}" data-i="{p['id']}" data-h="{p['guests']}" data-t="{' '.join(p['tags'])}" data-d="{' '.join(d['slug'] for d in p['ds'])}" data-n="{len(p['imgs'])}" data-f="{','.join(u[len(FOTOS) + 6:-4] for u in p['imgs'][1:8])}"><div class="f"><img src="{self.capa(c)}" srcset="{self.capa(c)} 800w, {self.capa(c, 1200)} 1200w" sizes="(max-width:700px) 92vw, 400px" alt="{e(p['name'])}, {e(lugar(p))}" width="900" height="900" {'' if cedo else 'loading="lazy" '}decoding="async">{self.selos(p, l)}</div><p class="onde">{ic('pin', 14)}{e(p['location'])}</p><h3>{nome(p)}</h3>{self.icones(p, l, 16)}</a>'''

    def cartoes(self, ps, l, cedo=0):
        return '<div class="cards">' + ''.join(self.cartao(p, l, i < cedo) for i, p in enumerate(ps)) + '</div>'

    def busca(self, l):
        t = T[l]
        q = lambda nome, rot, mi, v, mx: f'<div><span class="r" id="r-{nome}">{rot}</span><div class="q" role="group" aria-labelledby="r-{nome}" data-min="{mi}" data-max="{mx}"><button type="button" aria-label="{t["menos"]}: {rot}">−</button><b aria-live="polite">{v}</b><button type="button" aria-label="{t["mais"]}: {rot}">+</button><input type="hidden" name="{nome}" value="{v}"></div></div>'
        op = ''.join(f'<optgroup label="{g}">' + ''.join(f'<option value="{d["slug"]}">{d["nome"]}</option>' for d in DESTINOS if ('campo' in d) == c) + '</optgroup>' for g, c in ((SERRA[l]['praia'], False), (SERRA[l]['serra'], True)))
        return f'''<form class="busca" action="{rota('imoveis', l)}" role="search"><div class="d1"><label for="b-d">{t['destino']}</label><select id="b-d" name="destino"><option value="">{t['todos']}</option>{op}</select></div><div><label for="b-e">{t['entrada']}</label><input id="b-e" type="date" name="entrada"></div><div><label for="b-s">{t['saida']}</label><input id="b-s" type="date" name="saida"></div>{q('hospedes', t['hosp'], 1, 2, 30)}{q('pets', t['pets'], 0, 0, 5)}<button type="submit">{ic('search')}{t['buscar']}</button></form>'''

    def faq(self, qs, titulo):
        h = f'<section class="sec faq"><h2>{titulo}</h2>' + ''.join(f'<details><summary>{e(q)}</summary><p>{e(r)}</p></details>' for q, r in qs) + '</section>'
        return h, {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': r}} for q, r in qs]}

    def posts(self, bs, h='h3'):
        return '<div class="posts">' + ''.join(f'<a class="post" href="/blog/{b["slug"]}"><img src="{self.capa(b["foto"])}" alt="" width="900" height="600" loading="lazy" decoding="async"><h3>{e(b["titulo"])}</h3><p>{e(b["descricao"])}</p></a>' for b in bs) + '</div>'

    # ── páginas
    def sobre(self, l, h):
        t = T[l]
        return f'''<div class="duo sobre"><img src="/arq/iracy.jpg" alt="Iracy Inojosa" width="960" height="1200" loading="lazy"><div><{h}>{t['qh']}</{h}>{''.join(f'<p>{x}</p>' for x in t['qa'])}<div class="ela"><h3>Iracy Inojosa</h3><p class="cargo">{t['cargo']}</p>{''.join(f'<p>{x}</p>' for x in t['qp'])}<p><b>{t['qr']}</b></p></div></div></div>
<div class="itens">{''.join(f'<div>{ic(i, 30)}<h3>{a}</h3><p>{x}</p></div>' for i, a, x in t['qs'])}</div>'''

    def home(self, l):
        t = T[l]
        f = [p for p in self.P if p['featured']] or self.P[:6]
        f = sorted(f, key=lambda p: DESTINOS.index(p['d0']))
        c = f'''<section class="hero"><picture><source media="(max-width:700px)" srcset="{CAPA}/hero-m.jpg"><img src="{CAPA}/hero.jpg" onerror="this.onerror=null;this.previousElementSibling.srcset='/arq/hero-m.jpg';this.src='/arq/hero.jpg'" alt="" width="2200" height="1368" fetchpriority="high"></picture><div><p class="chapeu">{t['h0']}</p><h1>{t['h1']}</h1><p>{t['hp']}</p><a class="btn" href="{rota('imoveis', l)}">{t['hb']}{ic('arrow', 17)}</a></div>{self.busca(l)}</section>
{self.praias(l)}
<section class="band"><div class="sec"><div class="cab"><h2>{t['destaque']}</h2><a class="lk" href="{rota('imoveis', l)}">{t['verto']}{ic('arrow', 16)}</a></div>{self.cartoes(f, l).replace('"cards"', '"cards quatro"', 1)}</div></section>
{self.serra(l)}
<section class="agua" id="quem-somos"><div class="sec">{self.sobre(l, 'h2')}</div></section>
<section class="dono"><i></i><div class="sec"><h2>{t['donoh']}</h2><p>{t['donop']}</p><a class="btn claro" href="{rota('dono', l)}">{t['donob']}{ic('arrow', 16)}</a></div></section>
<section class="fecho"><h2>{t['fh']}</h2><p>{t['fp']}</p><a class="btn" href="{wa(t['wa'])}" target="_blank" rel="noopener">{ic('zap')}{t['fb']}</a></section>'''
        ld = [{'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'BeGuest Temporada', 'url': SITE + '/', 'inLanguage': t['loc']}]
        ids = {p['id']: (pre(l) + '/' + p['slug']).lstrip('/') for p in self.P}
        self.pagina(l, {k: rota('home', k) for k in LINGUAS}, t['ht'], t['hd'], c, 'home', ld, cls='cheia', extra=f'<script type="application/json" id="M">{js(ids)}</script>')

    def praias(self, l):
        """Cartões das praias sobre a costa, na ordem da viagem, do norte para o sul (Muro Alto a Japaratinga). Desenho ilustrativo, sem escala."""
        t = T[l]
        ordem = ('porto-de-galinhas', 'serrambi-enseadinha', 'praia-dos-carneiros', 'maragogi', 'japaratinga')
        alt = (60, 84, 52, 92, 58)
        ds = ps = ''
        for i, d in enumerate(sorted((d for d in DESTINOS if 'campo' not in d), key=lambda d: ordem.index(d['slug']))):
            n = sum(d in p['ds'] for p in self.P)
            q = (t['js']['um'] if n == 1 else t['js']['varios']).format(n=n) if n else ''
            h = f'{pre(l)}/{d["slug"]}'
            ds += f'<a class="dest" href="{h}" data-p="{i}"><img src="{self.capa(d["foto"])}" alt="" width="600" height="820" loading="lazy" decoding="async"><span>{d["nome"]}<small>{d["uf"]}</small></span></a>'
            ps += f'<a class="pino" href="{h}" data-p="{i}" style="--y:{alt[i]}px;left:calc((100% + 14px)/5*{i})"><i></i><b>{q}</b>{ic("arrow", 15)}</a>'
        xs = [-150, *(100 + 200 * i for i in range(5)), 1150]
        ys = [80, *alt, 70]
        k = f'M-2000 {ys[0]}H{xs[0]}' + ''.join(f'C{(xs[i] + xs[i + 1]) // 2} {ys[i]} {(xs[i] + xs[i + 1]) // 2} {ys[i + 1]} {xs[i + 1]} {ys[i + 1]}' for i in range(6))
        def solo(x):
            """Altura da areia em x."""
            i = max(n for n in range(6) if xs[n] <= x)
            lo, hi = 0, 1
            for _ in range(30):
                m = (lo + hi) / 2
                bx = xs[i] + (xs[i + 1] - xs[i]) * (1.5 * m * (1 - m) + m ** 3)
                lo, hi = (m, hi) if bx < x else (lo, m)
            return ys[i] + (ys[i + 1] - ys[i]) * (3 * lo * lo - 2 * lo ** 3)
        # poucos coqueiros, longe dos pinos e dos nomes dos estados: posição, altura, lado
        coq = ''.join(f'<svg class="coq{' fora' if not 0 < x < 1000 else ''}" viewBox="0 0 48 60" aria-hidden="true" style="left:{x / 10}%;top:{solo(x) + 1:.0f}px;height:{a}px;--l:{v}"><use href="#coq"/></svg>' for x, a, v in ((-105, 42, -1), (32, 46, 1), (194, 40, -1), (384, 46, -1), (793, 46, 1), (970, 42, -1)))
        ondas = ''.join(f'<svg class="onda{' fora' if not 0 < x < 1000 else ''}" viewBox="0 0 60 10" aria-hidden="true" style="left:{x / 10}%;top:{y}px;width:{w}px"><path d="M2 7Q9 1 16 7T30 7T44 7T58 7"/></svg>' for x, y, w in ((-230, 128, 44), (-150, 162, 60), (-70, 118, 40), (12, 150, 56), (118, 164, 40), (200, 128, 48), (262, 168, 60), (392, 158, 44), (418, 110, 36), (505, 146, 56), (598, 122, 40), (640, 166, 52), (745, 164, 40), (806, 126, 48), (884, 158, 60), (985, 122, 42), (1050, 160, 54), (1120, 124, 44), (1210, 156, 58)))
        onda = lambda c, dy: f'<path class="{c}" d="{k}H3000" transform="translate(0 {dy})"/>'
        return f'''<section class="rota" id="destinos"><div class="sec"><div class="cab"><h2>{t['onde']}</h2><p>{t['ondep']}</p></div><div class="dests"><div class="trilho">{ds}<div class="costa"><svg viewBox="0 0 1000 190" preserveAspectRatio="none" aria-hidden="true"><defs><linearGradient id="agua" gradientUnits="userSpaceOnUse" x1="0" y1="50" x2="0" y2="190"><stop offset="0" stop-color="#2b7f86"/><stop offset="1" stop-color="#23595f"/></linearGradient></defs><path class="mar" d="{k}H3000V400H-2000V80Z"/>{onda('espuma', 11)}<path class="praia" d="{k}H3000"/><path class="div" d="M600 0V72"/></svg><svg width="0" height="0" aria-hidden="true"><symbol id="coq" viewBox="0 0 48 60"><path class="tronco" d="M20.6 60C21 44 23 32 27.4 19.5l2.4.9C26.400 32 25 45 25.400 60Z"/><path class="folha" d="M28.500 20C22 11 11 10 3 18c8-3 17-3 25.500 2ZM28.500 20C19 17 9 22 7 33c5-7 12-11 21.500-13ZM28.500 20C26 10 18 4 9 5c8 2 14 7 19.500 15ZM28.500 20C28 10 34 3 43 4c-7 3-11 8-14.500 16ZM28.500 20C34 12 42 12 47 20c-6-3-12-3-18.500 0ZM28.500 20C38 19 44 25 44 34c-4-7-8-11-15.500-14ZM28.500 20C21 22 17 29 18 38c2-7 5-12 10.500-18ZM28.500 20C34 24 36 30 34 38c-1-7-3-12-5.500-18Z"/></symbol></svg>{ondas}{coq}<span class="uf" style="right:calc(40% + 14px)">Pernambuco</span><span class="uf" style="left:calc(60% + 14px)">Alagoas</span>{ps}</div></div></div></div></section>'''

    def serra(self, l):
        """Faixa do interior: o vale no lugar da costa."""
        ps = [p for p in self.P if 'serra' in p['tags']]
        if not ps:
            return ''
        n, p, x = len(ps), ps[0], SERRA[l]
        cp = p['imgs'][0][len(FOTOS):]
        ch = '<svg class="mato" viewBox="0 0 34 56" aria-hidden="true" style="left:{x}%;top:{y}px;height:{h}px"><path d="M17 56V24"/><path class="copa" d="{d}"/></svg>'
        pinh = 'M17 2 29 27H23L32 43H2L11 27H5Z'
        copa = 'M17 4C25 4 30 10 30 17S25 31 17 31 4 25 4 17 9 4 17 4Z'
        ar = ''.join(ch.format(x=x, y=y, h=h, d=copa if k else pinh) for x, y, h, k in ((7, 77, 40, 1), (11, 80, 30, 1), (31, 95, 36, 1), (66, 112, 44, 1), (70.5, 113, 32, 1), (93, 88, 38, 1)))
        return f'''<section class="serra" id="serra"><div class="sec"><div class="stx"><p class="snv">{x['novo']}</p><h2>{x['h']}</h2><p>{x['p']}</p><a class="btn" href="{pre(l)}/{x['rota']}">{x['b']}{ic('arrow', 17)}</a></div>
<a class="sft" href="{pre(l)}/{p['slug']}"><div class="f"><img src="{self.capa(cp, 2400, q=92)}" alt="{e(p["name"])}: {x['alt']}" width="1400" height="1050" loading="lazy" decoding="async"></div><span class="sleg"><b>{e(p['name'])}</b><small>{e(lugar(p))}</small></span></a></div>
<div class="vale"><svg viewBox="0 0 1000 200" preserveAspectRatio="none" aria-hidden="true"><path fill="#C3CBA8" d="M0 92C70 60 130 48 200 66S330 104 410 78 540 20 620 34 760 92 840 74 950 38 1000 46V200H0Z"/><path fill="#8FA07A" d="M0 118C90 96 150 92 240 110S400 140 480 116 620 84 710 104 880 132 1000 96V200H0Z"/><path fill="#566E4F" d="M0 150C110 122 200 128 300 144S500 172 620 152 830 132 1000 150V200H0Z"/></svg>{ar}<a class="lug" href="{pre(l)}/{p['d0']['slug']}"><i></i><b>{p['d0']['nome']}</b><span>{plural(n, x['imovel'])}{ic('arrow', 15)}</span></a></div></section>'''

    def lista(self, l):
        t = T[l]
        tr, ld = self.trilha(l, [(rota('imoveis', l), t['ih'])])
        fs = ''.join(f'<button type="button" data-t="{k}" aria-pressed="{"false" if k else "true"}">{ic(i) if i else ""}{n}</button>' for k, i, n in (('', '', t['tudo']), ('praia', 'sun', SERRA[l]['praia']), ('serra', 'home', SERRA[l]['serra']), ('beira-mar', 'wave', t['tp']['beira']), ('piscina', 'pool', t['tp']['piscina']), ('pet', 'paw', t['tp']['pet']), ('condominio', 'building', t['tp']['condominio'])))
        ps = sorted(self.P, key=lambda p: (not p['featured'], DESTINOS.index(p['d0'])))
        c = f'''<div class="sec pag"><div class="trilha">{tr}</div><h1>{t['ih']}</h1><div style="margin:18px 0 24px;border:1px solid var(--line);border-radius:17px">{self.busca(l).replace('class="busca"', 'class="busca" style="box-shadow:none"')}</div><div class="fixo" id="fixo"><div class="filtros"><button type="button" class="mb" id="mb" aria-label="{t['mudar']}">{ic('search')}<span></span></button>{fs}</div></div><p class="resumo" id="resumo" role="status">{t['js']['varios'].format(n=len(ps))}</p><div id="lista">{self.cartoes(ps, l, 2)}</div><div class="vazio" id="vazio" hidden><h2>{t['nada']}</h2><p>{t['nadap']}</p><p><a class="lk" href="{rota('imoveis', l)}">{t['limpar']}</a></p></div></div>'''
        self.pagina(l, {k: rota('imoveis', k) for k in LINGUAS}, t['it'], t['id'], c, 'imoveis', [ld, self.itens(ps, l)])

    def itens(self, ps, l):
        return {'@context': 'https://schema.org', '@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': p['name'], 'url': f'{SITE}{pre(l)}/{p["slug"]}'} for i, p in enumerate(ps, 1)]}

    def colecao(self, l, urls, h1, txt, ps):
        t = T[l]
        tr, ld = self.trilha(l, [(rota('imoveis', l), t['ih']), (urls[l], h1)])
        self.pagina(l, urls, h1 + ' | BeGuest', txt, f'<div class="sec pag"><div class="trilha">{tr}</div><h1>{e(h1)}</h1><div class="txt"><p class="txt-p">{e(txt)}</p></div><div style="height:14px"></div>{self.cartoes(ps, l, 2)}</div>', '', [ld, self.itens(ps, l)])

    def destino(self, l, d):
        t = T[l]
        h1, p1, p2, *r = d[l]
        urls = {k: pre(k) + '/' + d['slug'] for k in LINGUAS}
        tr, ld = self.trilha(l, [(rota('imoveis', l), t['ih']), (urls[l], d['nome'])])
        ps = sorted((p for p in self.P if d in p['ds']), key=lambda p: (p['d0'] is not d, not p['featured']))
        fq, fl = self.faq([(t[k].format(d=frase(d, l)), x) for k, x in zip(('chegar', 'epoca', 'paraquem'), r)], t['faq'])
        if 'partes' in d:
            pula = '<p class="pula">' + ''.join(f'<a class="btn" href="#{x["id"]}">{x["nome"]} ({sum(p["praia"] == x["nome"] for p in ps)})</a>' for x in d['partes']) + '</p>'
            lista = pula + ''.join(f'<section class="parte" id="{x["id"]}"><h2>{x["nome"]}</h2><p class="txt">{x[l]}</p>{self.cartoes([p for p in ps if p["praia"] == x["nome"]], l)}</section>' for x in d['partes'])
            resto = [p for p in ps if p['praia'] not in [x['nome'] for x in d['partes']]]
            lista += f'<section class="parte"><h2>{t["outros"]}</h2>{self.cartoes(resto, l)}</section>' if resto else ''
        else:
            lista = f'<div class="cab" style="margin-top:32px"><h2>{t["casasem"].format(d=d["nome"])}</h2></div>{self.cartoes(ps, l, 1)}'
        bs = [b for b in self.B if d['slug'] in b['destinos'] or 'partes' in d and 'muro-alto' in b['destinos']][:3] if l == 'pt' else []
        c = f'''<div class="sec pag"><div class="trilha">{tr}</div><h1>{h1}</h1><div class="txt"><p class="txt-p">{p1}</p><p>{p2}</p></div>{lista}</div><div class="band">{fq}</div>{f'<section class="sec"><div class="cab"><h2>{t["leia"]}</h2></div>{self.posts(bs)}</section>' if bs else ''}'''
        self.pagina(l, urls, f'{h1} | BeGuest', p1 if len(p1) < 165 else p1[:p1.rfind(' ', 0, 158)].rstrip(',;:') + '…', c, 'dest', [ld, fl, self.itens(ps, l)], self.capa(d['foto'], jpg=True))

    def comodidades(self, p, l):
        o = []
        for a in p['amenities']:
            a = a.replace('\ufe0f', '')
            i = next((v for k, v in EMOJI.items() if a.startswith(k)), 'check')
            x = re.sub(r'^[^\w]+', '', a).strip()
            if i in REPETE and not re.fullmatch(r'Piscinas? do (condomínio|resort)', x) or i == 'paw' or not x or re.fullmatch(r'Beira-mar|Frente ao mar|Condomínio fechado', x):
                continue
            if l != 'pt':
                m = next(((m, c) for c in COMOD if (m := re.fullmatch(c[0], x))), None)
                if not m:
                    continue
                x = m[1][LINGUAS.index(l)].format(*m[0].groups())
            o.append((i, x))
        return o

    def imovel(self, l, p):
        t = T[l]
        urls = {k: pre(k) + '/' + p['slug'] for k in LINGUAS}
        d, n = p['d0'], len(p['imgs'])
        tipo = t['tipos'][next((k for k in ('bangalo', 'flat', 'rooftop') if k in norma(p['name'])), 'casa')]
        q, b = plural(p['bedrooms'], t['quartos']), plural(p['bathrooms'], t['banheiros'])
        desc = t['pt_d'].format(t=tipo, l=lugar(p), q=q, b=b, g=p['guests'], f=n)
        reg = next((x for x in d.get('partes', []) if x['nome'] == p['praia']), None)
        rnome, rtxt, ranc = (reg['nome'], reg[l], '#' + reg['id']) if reg else (frase(d, l), d[l][1], '')
        tr, ld = self.trilha(l, [(rota('imoveis', l), t['ih']), (pre(l) + '/' + d['slug'], d['nome']), (urls[l], p['name'])])
        fs = ''
        for i, u in enumerate(p['imgs']):
            m = u.replace('/main/fotos/', '/main/mini/')
            src = self.capa(u[len(FOTOS):]) if not i else u
            fs += f'<button type="button" aria-label="{t["foto"]} {i + 1}"><img src="{src}" data-g="{u}"' + (f' srcset="{m} {800 if i < 8 else 480}w, {u} 2000w" sizes="(max-width:700px) 60vw, 25vw"' if i else f' srcset="{src} 800w, {self.capa(u[len(FOTOS):], 1800)} 1800w" sizes="(max-width:700px) 100vw, 50vw"') + f' alt="{e(p["name"])}, {t["foto"]} {i + 1}" width="1200" height="900" {"loading=lazy " if i else "fetchpriority=high "}decoding="async"></button>'
        cm = self.comodidades(p, l)
        preco = t['preco'].format(p=p['priceFrom']) if p['priceFrom'] else ''
        outros = [x for x in self.P if x['praia'] == p['praia'] and x is not p]
        otit = t['parecidos'].format(d=p['praia']) if outros else t['outros']
        outros = outros or [x for x in self.P if (x['d0'] is d or x['dest'] == p['dest']) and x is not p]
        outros = sorted(outros, key=lambda x: abs(x['guests'] - p['guests']))[:4]
        c = f'''<div class="sec pag" style="padding-bottom:14px"><div class="trilha" style="margin:0">{tr}</div></div>
<div class="galw"><div class="gal">{fs}</div><button class="todas" type="button">{ic('camera')}{t['verfotos'].format(n=n)}</button></div>
<div class="imv" id="imv"><div><h1>{nome(p)}</h1>{self.topo(p, l)}{f'<p class="preco">{e(preco)}</p>' if preco else ''}
{CASAS.get(p['id'], {}).get(l, '')}
{f'<section><h2>{t["comod"]}</h2><ul class="com">' + ''.join(f'<li>{ic(i, 22)}{e(x)}</li>' for i, x in cm) + '</ul></section>' if cm else ''}
<section><div class="calh"><h2>{t['disp']}</h2><div><button type="button" id="ant" aria-label="{t['ant']}">{ic('left')}</button><button type="button" id="pro" aria-label="{t['pro']}">{ic('right')}</button></div></div><div class="cals" id="cal"></div><p class="nota" id="caln"></p></section>
<section><h2>{t['regiao'].format(d=rnome)}</h2><p>{rtxt}</p><p><a class="lk" href="{pre(l)}/{d['slug']}{ranc}">{t['conheca'].format(d=rnome)}</a></p></section></div>
<aside class="orc" id="orc"><h2>{t['orc']}</h2><div class="g"><div><label for="de">{t['entrada']}</label><input type="date" id="de"></div><div><label for="ate">{t['saida']}</label><input type="date" id="ate"></div></div><div class="cx"><span class="r" id="r-h">{t['hosp']}</span><div class="q" role="group" aria-labelledby="r-h" data-min="1" data-max="{p['guests']}"><button type="button" aria-label="{t['menos']}">−</button><b aria-live="polite">2</b><button type="button" aria-label="{t['mais']}">+</button><input type="hidden" id="hosp" value="2"></div></div><p class="noites" id="noites" hidden><span>{t['periodo']}</span><b></b></p><p class="aviso" id="aviso" role="alert" hidden>{t['aviso']}</p><a class="btn wa" id="wa" href="{wa(t['wa'])}" target="_blank" rel="noopener">{ic('zap', 19)}{t['orcb']}</a><p class="nota">{t['orcn']}</p></aside></div>
{f'<section class="band"><div class="sec"><div class="cab"><h2>{otit}</h2></div>{self.cartoes(outros, l)}</div></section>' if outros else ''}
<div class="barra"><div>{f'<b>{e(p["priceFrom"])}</b>{e(t["preco"].split("{p}")[0].strip() if l == "pt" else t["preco"].replace("{p}", "").strip())}' if preco else t['consulta']}</div><a class="btn" href="#orc">{t['cdatas']}</a></div>
<div id="lb" role="dialog" aria-modal="true" aria-label="{t['fotos']}"><header><span id="lbn"></span><button type="button" id="lbx" aria-label="{t['fechar']}">{ic('close', 22)}</button></header><div id="lbf"></div><button type="button" class="s a" aria-label="{t['ant']}">{ic('left', 24)}</button><button type="button" class="s d" aria-label="{t['pro']}">{ic('right', 24)}</button></div>'''
        lm = {'@context': 'https://schema.org', '@type': 'Apartment' if 'flat' in norma(p['name']) else 'House', 'name': p['name'], 'description': desc, 'url': SITE + urls[l], 'image': p['imgs'][:8], 'numberOfBedrooms': p['bedrooms'], 'numberOfBathroomsTotal': p['bathrooms'], 'petsAllowed': 'pet' in p['tags'],
              'occupancy': {'@type': 'QuantitativeValue', 'maxValue': p['guests']}, 'address': {'@type': 'PostalAddress', 'addressLocality': p['location'].split(' — ')[0], 'addressRegion': p['location'].split(' — ')[-1], 'addressCountry': 'BR'}, 'amenityFeature': [{'@type': 'LocationFeatureSpecification', 'name': x, 'value': True} for _, x in cm]}
        dados = {'i': p['id'], 'n': p['name'], 'l': lugar(p), 'u': SITE + urls[l], 'w': p['waNumber']}
        self.pagina(l, urls, t['pt_t'].format(n=p['name']) + (' | BeGuest' if len(p['name']) < 34 else ''), desc, c, 'imoveis', [ld, lm], self.capa(p['imgs'][0][len(FOTOS):], 1200, jpg=True), 'tem-barra', f'<script type="application/json" id="P">{js(dados)}</script>')

    def topo(self, p, l):
        return self.icones(p, l, 20, True).replace('<div class="ics">', f'<div class="ics"><span>{ic("pin", 20)}{e(lugar(p))}</span>', 1)

    def quem(self, l):
        t = T[l]
        urls = {k: rota('quem', k) for k in LINGUAS}
        tr, ld = self.trilha(l, [(urls[l], t['quem'])])
        c = f'''<div class="agua"><div class="sec pag"><div class="trilha" style="margin-bottom:36px">{tr}</div>{self.sobre(l, 'h1')}</div></div>'''
        pes = {'@context': 'https://schema.org', '@type': 'Person', 'name': 'Iracy Inojosa', 'jobTitle': t['cargo'], 'image': SITE + '/arq/iracy.jpg', 'worksFor': {'@id': SITE + '/#empresa'}, 'url': SITE + urls[l]}
        self.pagina(l, urls, t['qt'], t['qd'], c, 'quem', [ld, pes], '/arq/iracy.jpg')

    def dono(self, l):
        t = T[l]
        urls = {k: rota('dono', k) for k in LINGUAS}
        tr, ld = self.trilha(l, [(urls[l], t['dono'])])
        c = f'''<div class="sec pag"><div class="trilha">{tr}</div><h1>{t['dt']}</h1><div class="txt"><p class="txt-p">{t['dp']}</p></div><p style="margin:8px 0 48px"><a class="btn wa" href="{wa(t['wad'])}">{ic('zap')}{t['db']}</a></p><div class="tres" style="gap:36px 28px;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr))">{''.join(f'<div>{ic(i, 30)}<h2 style="font-size:27px;margin-bottom:8px">{h}</h2><p>{x}</p></div>' for i, h, x in t['ds'])}</div></div>'''
        self.pagina(l, urls, t['dt'] + (' | BeGuest' if len(t['dt']) < 52 else ''), t['dd'], c, 'dono', [ld])

    def blog(self):
        t, l = T['pt'], 'pt'
        dt = lambda s: '/'.join(reversed(s.split('-')))
        tr, ld = self.trilha(l, [('/blog', t['blog'])])
        self.pagina(l, {l: '/blog'}, t['bt'], t['bd'], f'<div class="sec pag"><div class="trilha">{tr}</div><h1>{t["bh"]}</h1><div class="txt"><p class="txt-p">{t["bd"]}</p></div><div style="height:14px"></div>{self.posts(self.B).replace("<h3>", "<h2 style=\"margin:16px 0 8px\">").replace("</h3>", "</h2>")}</div>', 'blog', [ld])

        def linha(s):
            return re.sub(r'\[([^\]]+)\]\((/[a-z0-9/-]*(?:#[a-z-]+)?)\)', r'<a href="\2">\1</a>', html.escape(s, quote=False))
        for b in self.B:
            u = '/blog/' + b['slug']
            tr, ld = self.trilha(l, [('/blog', t['blog']), (u, b['titulo'])])
            x = ''.join('<ul>' + ''.join(f'<li>{linha(i)}</li>' for i in c) + '</ul>' if k == 'ul' else f'<{k}>{linha(c)}</{k}>' for k, c in b['corpo'])
            lds = [ld, {'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': b['titulo'], 'description': b['descricao'], 'datePublished': b['data'], 'dateModified': b['atualizado'], 'inLanguage': 'pt-BR', 'mainEntityOfPage': SITE + u, 'image': SITE + self.capa(b['foto'], 1200, 675),
                         'author': {'@type': 'Organization' if b['autor'].startswith('Equipe') else 'Person', 'name': b['autor'], 'url': SITE + '/quem-somos'}, 'publisher': {'@id': SITE + '/#empresa', '@type': 'Organization', 'name': 'BeGuest Temporada'}}]
            fq = ''
            if b['faq']:
                fq, fl = self.faq(b['faq'], t['faq'])
                fq = f'<div class="faq">{re.sub(r"</?section[^>]*>", "", fq)}</div>'
                lds.append(fl)
            ft = f'<div class="fontes"><b>{t["fontes"]}</b><ul>' + ''.join(f'<li><a href="{e(h)}" rel="noopener">{e(n)}</a></li>' for n, h in b['fontes']) + '</ul></div>' if b['fontes'] else ''
            ds = [d for d in DESTINOS if d['slug'] in b['destinos'] or 'partes' in d and 'muro-alto' in b['destinos']]
            ps = [p for d in ds for p in self.P if p['d0'] is d]
            ps = sorted(dict.fromkeys(p['id'] for p in ps), key=lambda i: next((not p['featured'] for p in ps if p['id'] == i), 1))[:3]
            ps = [next(p for p in self.P if p['id'] == i) for i in ps]
            outros = sorted((o for o in self.B if o is not b), key=lambda o: -len(set(o['destinos']) & set(b['destinos'])))[:3]
            meta = f'{b["autor"]} · {t["publ"]} {dt(b["data"])}' + (f', {t["atu"]} {dt(b["atualizado"])}' if b['atualizado'] != b['data'] else '')
            c = f'''<article class="art"><div class="trilha">{tr}</div><h1>{e(b['titulo'])}</h1><p class="meta">{meta}</p><img class="capa" src="{self.capa(b['foto'], 1200, 675)}" alt="{e(b['alt'])}" width="1200" height="675" fetchpriority="high"><div class="txt">{x}</div>{fq}{ft}</article>{f'<section class="band"><div class="sec"><div class="cab"><h2>{t["destaque"]}</h2><a class="lk" href="/imoveis">{t["verto"]}</a></div>{self.cartoes(ps, l)}</div></section>' if ps else ''}<section class="sec"><div class="cab"><h2>{t['leia']}</h2></div>{self.posts(outros)}</section>'''
            self.pagina(l, {l: u}, b['titulo'] + (' | BeGuest' if len(b['titulo']) < 54 else ''), b['descricao'], c, 'blog', lds, self.capa(b['foto'], 1200, 675, jpg=True), artigo=b['atualizado'])

    def redirecionamentos(self):
        """Endereços do site antigo que mudaram: nenhum link enviado antes fica sem destino."""
        vivos = {u for u, *_ in self.mapa}
        ate = lambda u, d: (u, d)
        R = [ate('/muro-alto', '/porto-de-galinhas'), ate('/home', '/'), ate('/index', '/'), ate('/todos-imoveis', '/imoveis'), ate('/todos-imoveis-1', '/imoveis'), ate('/imoveis-pet-friendly', '/casas-pet-friendly'), ate('/imovel-beira-mar', '/casas-beira-mar'), ate('/piscina-privativa', '/casas-com-piscina'), ate('/tporto-de-galinhas', '/porto-de-galinhas'), ate('/serrambi-enseadinha-1', '/serrambi-enseadinha'), ate('/serrambi', '/serrambi-enseadinha'), ate('/carneiros', '/praia-dos-carneiros'),
             ate('/souproprietario', '/proprietarios'), ate('/form', '/quem-somos'), ate('/maracajaurn', '/vila-maracajau' if '/vila-maracajau' in vivos else '/imoveis'), ate('/villa-cantavento-maracaja-/*', '/vila-maracajau' if '/vila-maracajau' in vivos else '/imoveis'),
             ate('/blog/muro-alto-aluguel-por-temporada', '/porto-de-galinhas'), ate('/blog/melhores-restaurantes-muro-alto', '/porto-de-galinhas'), ate('/blog/ilha-de-santo-aleixo', '/blog'), ate('/blog/maracajau', '/blog'), ate('/blog/parrachos-de-maracajau', '/blog')]
        for s, d in (('bangalo-b-ecoresort-praia-dos-carneiros bangalo-ecoresort-praia-dos-carneiros-1', '/praia-dos-carneiros'), ('casa-beira-mar-serrambi-v', '/serrambi-enseadinha'), ('casa-mc-muro-alto flat-nannai-1 flat-p-nannai loft-nannai flat-r-ecolife-muro-alto casa-camboa-beira-mar', '/porto-de-galinhas'),
                     ('casa-residencial-praia-do-cupe flat-a-marulhos-porto-de-galinhas flat-f-cupe-beach-living-1 flat-g-cupe-beach-living-1-1 flat-l-cupe-beach-living flat-m-cupe-beach-living-1 flat-marulhos-porto-de-galinhas flat-marulhos-porto-l-de-galinhas flat-mp-cupe-beach-living flat-p-cupe-beach-living flat-sky-malawi', '/porto-de-galinhas')):
            R += [ate('/' + x, d) for x in s.split()]
        # sem 301 quando o endereço existe de novo (imóvel publicado na central)
        self.grava('_redirects', ''.join(f'{u} {d} {301 if d != "/blog" else 302}\n' for u, d in R if u not in vivos))

    def monta(self):
        for l in LINGUAS:
            self.home(l), self.lista(l), self.quem(l), self.dono(l)
            for d in DESTINOS:
                self.destino(l, d)
            if any('serra' in p['tags'] for p in self.P):
                self.colecao(l, {x: pre(x) + '/' + SERRA[x]['rota'] for x in LINGUAS}, SERRA[l]['titulo'], SERRA[l]['desc'], [p for p in self.P if 'serra' in p['tags']])
            for k, tag in COLECOES.items():
                self.colecao(l, {x: rota(k, x) for x in LINGUAS}, *T[l][k], [p for p in self.P if tag in p['tags']])
            for s, n, ks in CONDOS:
                ps = [p for p in self.P if any(k in p['name'] + ' ' + ' '.join(p['amenities']) for k in ks)]
                if ps:
                    self.colecao(l, {x: pre(x) + '/' + s for x in LINGUAS}, T[l]['condoh'].format(c=n), T[l]['condop'].format(c=n, l=lugar(ps[0])), ps)
            for p in self.P:
                self.imovel(l, p)
        self.blog()
        t = T['pt']
        self.pagina('pt', {'pt': '/404'}, t['nt'] + ' | BeGuest', t['np'], f'<div class="sec pag"><h1>{t["nt"]}</h1><p>{t["np"]}</p><p style="margin:20px 0 40px"><a class="btn" href="/imoveis">{t["verto"]}</a></p><div class="cab"><h2>{t["onde"]}</h2></div><div class="dests"><div class="trilho">' + ''.join(f'<a class="dest" href="/{d["slug"]}"><img src="{self.capa(d["foto"])}" alt="" loading="lazy"><span>{d["nome"]}</span></a>' for d in DESTINOS) + '</div></div></div>', indexa=False)
        self.redirecionamentos()
        sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        for u, urls, a in self.mapa:
            sm += f'<url><loc>{SITE}{u}</loc>' + (f'<lastmod>{a}</lastmod>' if a else '') + (''.join(f'<xhtml:link rel="alternate" hreflang="{"pt-BR" if k == "pt" else k}" href="{SITE}{v}"/>' for k, v in urls.items()) if len(urls) > 1 else '') + '</url>\n'
        self.grava('sitemap.xml', sm + '</urlset>\n')
        self.grava('robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
        self.grava('_headers', '/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: SAMEORIGIN\n/arq/*\n  Cache-Control: public, max-age=2592000\n')
        for n in ('site.css', 'site.js', 'cormorant.woff2', 'cormorant-i.woff2', 'montserrat.woff2', 'logo.svg', 'logo-claro.svg', 'icone.svg', 'simbolo.svg', 'simbolo-claro.svg', 'apple-touch-icon.png', 'hero.jpg', 'hero-m.jpg', 'og.jpg', 'iracy.jpg'):
            (self.out / 'arq').mkdir(parents=True, exist_ok=True)
            shutil.copyfile(RAIZ / 'modelo' / n, self.out / 'arq' / n)
        return self


def main():
    saida = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / 'site'
    s = Site(saida)
    if saida == RAIZ / 'site' and saida.exists():  # refaz do zero, menos as fotos já reduzidas
        for f in sorted(saida.rglob('*'), reverse=True):
            if f.is_file() and '/arq/f/' not in f.as_posix():
                f.unlink()
    s.monta()
    if saida == RAIZ / 'site':
        for f in (saida / 'arq/f').glob('*.*'):
            if f.name not in s.usadas:
                f.unlink()
    print(f'SITE montado: {len(s.mapa)} páginas, {len(s.usadas)} fotos, {len(s.B)} artigos')


if __name__ == '__main__':
    main()
