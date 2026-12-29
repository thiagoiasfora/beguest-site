(() => {
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const L = JSON.parse($('#L').textContent), Q = new URLSearchParams(location.search);
const DADOS = 'https://raw.githubusercontent.com/thiagoiasfora/beguest-site/main/dados.json';
const p2 = n => String(n).padStart(2, '0'), iso = d => d.getFullYear() + '-' + p2(d.getMonth() + 1) + '-' + p2(d.getDate());
const hoje = iso(new Date()), mais = (s, n) => { const [a, m, d] = s.split('-'); return iso(new Date(+a, m - 1, +d + n)); };
const fmt = s => { const [a, m, d] = s.split('-'); return L.c === 'en' ? new Date(+a, m - 1, +d).toLocaleDateString('en-US', {month: 'short', day: 'numeric', year: 'numeric'}) : d + '/' + m + '/' + a; };
const noites = (a, b) => a && b ? Math.round((Date.parse(b) - Date.parse(a)) / 864e5) : 0;
const okData = s => /^\d{4}-\d\d-\d\d$/.test(s || '') && s >= hoje ? s : '';
let dados; const pega = () => dados ||= fetch(DADOS).then(r => { if (!r.ok) throw 0; return r.json(); });
const livre = (o, a, b) => !(o || []).some(x => x[0] < b && a < x[1]);
const txt = (s, o) => s.replace(/\{(\w+)\}/g, (_, k) => o[k]);

// menu
const bt = $('.burger'), mn = $('.menu');
const fecha = () => { mn.classList.remove('on'); document.body.classList.remove('fixa'); bt.setAttribute('aria-expanded', 'false'); };
bt.onclick = () => { const on = mn.classList.toggle('on'); document.body.classList.toggle('fixa', on); bt.setAttribute('aria-expanded', on); };
mn.onclick = e => { if (e.target.closest('a')) fecha(); };
matchMedia('(min-width:1121px)').addEventListener('change', fecha);
// trocar de idioma mantém as datas escolhidas
$$('.lang a').forEach(a => a.addEventListener('click', () => { a.search = location.search; }));

// contadores e datas
$$('.q[data-min]').forEach(q => { const b = $('b', q), i = $('input', q), mx = +q.dataset.max;
  const ve = n => { n = Math.max(+q.dataset.min, Math.min(mx, n)); i.value = n; b.textContent = n; i.dispatchEvent(new Event('change', {bubbles: true})); };
  $$('button', q).forEach((x, k) => x.onclick = () => ve(+i.value + (k ? 1 : -1))); q.ve = ve; });
const par = (a, b) => { if (!a) return; a.min = hoje; b.min = mais(hoje, 1);
  a.addEventListener('change', () => { b.min = mais(a.value || hoje, 1); if (b.value && b.value <= a.value) b.value = ''; }); };
const f = $('.busca');
if (f) { par(f.entrada, f.saida);
  if (Q.get('destino')) f.destino.value = Q.get('destino'); if (f.destino.selectedIndex < 0) f.destino.value = '';
  f.entrada.value = okData(Q.get('entrada')); f.saida.value = okData(Q.get('saida')); if (f.entrada.value) f.saida.min = mais(f.entrada.value, 1);
  $$('.q', f).forEach(q => { const v = +Q.get($('input', q).name); if (v) q.ve(v); });
  f.addEventListener('submit', e => { e.preventDefault(); const o = new URLSearchParams();
    for (const [k, v] of new FormData(f)) if (v && !(k === 'pets' && v === '0')) o.set(k, v);
    location.href = f.action + '?' + o; }); }

// lista de imóveis
const li = $('#lista');
if (li) { let tipo = Q.get('tipo') || ''; const de = okData(Q.get('entrada')), ate = okData(Q.get('saida')), h = +Q.get('hospedes') || 0, pet = +Q.get('pets') || 0, ds = Q.get('destino') || '';
  const cs = $$('.card', li); let oc = null, falhou = false;
  const passa = c => (!ds || c.dataset.d.split(' ').includes(ds)) && +c.dataset.h >= h && (!pet || c.dataset.t.includes('pet')) && (!tipo || c.dataset.t.split(' ').includes(tipo)) && (!oc || livre(oc[c.dataset.i], de, ate));
  const ve = () => { let n = 0; cs.forEach(c => { const s = passa(c); c.hidden = !s; n += s; });
    $('#vazio').hidden = n > 0; const datas = de && ate && de < ate;
    $('#resumo').textContent = txt(n === 1 ? L.um : L.varios, {n}) + (datas ? ' · ' + (falhou ? L.semdisp : txt(L.livres, {a: fmt(de), b: fmt(ate)})) : '');
    $$('.filtros button').forEach(b => b.setAttribute('aria-pressed', b.dataset.t === tipo)); };
  $$('.filtros button').forEach(b => b.onclick = () => { tipo = b.dataset.t; const u = new URLSearchParams(location.search); tipo ? u.set('tipo', tipo) : u.delete('tipo'); history.replaceState(null, '', '?' + u); ve(); });
  if (Q.toString()) { const u = new URLSearchParams(); [['entrada', de], ['saida', ate], ['hospedes', h || '']].forEach(([k, v]) => v && u.set(k, v)); if (u.toString()) cs.forEach(c => c.search = u); }
  ve();
  if (de && ate && de < ate) pega().then(d => { oc = {}; d.properties.forEach(p => oc[p.id] = p.busy); ve(); }).catch(() => { falhou = true; ve(); }); }

// imóvel
const im = $('#imv');
if (im) { const P = JSON.parse($('#P').textContent), a = $('#de'), b = $('#ate'), g = $('#hosp'); let oc = null, em = '', m = 0;
  par(a, b); a.value = okData(Q.get('entrada')); b.value = okData(Q.get('saida')); if (b.value <= a.value) b.value = ''; if (a.value) b.min = mais(a.value, 1);
  if (+Q.get('hospedes')) g.closest('.q').ve(+Q.get('hospedes'));
  if (a.value) m = Math.max(0, Math.min(18, (+a.value.slice(0, 4) - +hoje.slice(0, 4)) * 12 + +a.value.slice(5, 7) - +hoje.slice(5, 7)));
  const cal = $('#cal'), ant = $('#ant'), pro = $('#pro');
  const des = () => { const [y, mo] = hoje.split('-'); cal.textContent = '';
    for (let k = 0; k < (innerWidth < 701 ? 1 : 2); k++) { const d0 = new Date(+y, mo - 1 + m + k, 1), pre = iso(d0).slice(0, 8), n = new Date(d0.getFullYear(), d0.getMonth() + 1, 0).getDate();
      const c = document.createElement('div'); let s = '<h3>' + d0.toLocaleDateString(L.loc, {month: 'long', year: 'numeric'}) + '</h3><div class="calg">' + L.sem.map(x => '<span aria-hidden="true">' + x + '</span>').join('') + '<i></i>'.repeat(d0.getDay());
      for (let x = 1; x <= n; x++) { const d = pre + p2(x), o = oc && !livre(oc, d, mais(d, 1)), z = a.value && (d === a.value || (b.value && d >= a.value && d <= b.value));
        s += '<button type="button" data-d="' + d + '" class="' + (z ? 'sel ' : '') + (o && d >= hoje ? 'oc' : '') + '"' + (d < hoje ? ' disabled' : '') + ' aria-label="' + fmt(d) + (o ? ', ' + L.ocup : '') + '">' + x + '</button>'; }
      c.innerHTML = s + '</div>'; cal.append(c); }
    ant.disabled = !m; pro.disabled = m > 17; $('#caln').textContent = (oc ? L.risc + (em ? ' ' + txt(L.atu, {d: fmt(em)}) : '') : L.carr) + ' ' + L.conf; };
  const ve = () => { const n = noites(a.value, b.value), x = n > 0 && oc && !livre(oc, a.value, b.value), h = +g.value;
    $('#aviso').hidden = !x; $('#noites').hidden = !(n > 0); $('#noites b').textContent = n > 0 ? txt(n > 1 ? L.nn : L.n1, {n}) : '';
    let t = L.ola + '\n\n🏠 *' + L.imv + ':* ' + P.n + '\n📍 *' + L.local + ':* ' + P.l + '\n🔗 *Link:* ' + P.u + '\n';
    if (a.value) t += '📅 *Check-in:* ' + fmt(a.value) + '\n'; if (b.value) t += '📅 *Check-out:* ' + fmt(b.value) + '\n';
    if (n > 0) t += '🌙 *' + L.per + ':* ' + txt(n > 1 ? L.nn : L.n1, {n}) + (x ? ' ' + L.indisp : '') + '\n';
    t += '👥 *' + L.hos + ':* ' + h + '\n\n' + L.obr;
    $('#wa').href = 'https://api.whatsapp.com/send/?phone=' + P.w + '&text=' + encodeURIComponent(t); des(); };
  cal.onclick = e => { const d = e.target.dataset.d; if (!d) return; if (!a.value || b.value || d <= a.value) { a.value = d; b.value = ''; b.min = mais(d, 1); } else b.value = d; ve(); };
  ant.onclick = () => { m--; des(); }; pro.onclick = () => { m++; des(); }; im.addEventListener('change', ve); let lg = innerWidth; addEventListener('resize', () => { if (innerWidth !== lg) { lg = innerWidth; des(); } }); ve();
  pega().then(d => { const p = d.properties.find(x => x.id === P.i); if (p) { oc = p.busy; em = d.em; ve(); } }).catch(() => { $('#caln').textContent = L.semdisp + '. ' + L.conf; });
  // fotos em tela cheia
  const lb = $('#lb'), fx = $('#lbf'), fs = $$('.gal img'); let volta;
  const cont = () => { $('#lbn').textContent = Math.round(fx.scrollLeft / fx.clientWidth) + 1 + ' / ' + fs.length; };
  const abre = i => { if (!fx.children.length) fs.forEach(x => { const y = new Image(); y.loading = 'lazy'; y.alt = x.alt; y.src = x.dataset.g || x.src; fx.append(y); });
    volta = document.activeElement; lb.classList.add('on'); document.body.classList.add('fixa'); fx.scrollLeft = i * fx.clientWidth; cont(); $('#lbx').focus(); history.pushState({f: 1}, ''); };
  const sai = () => { lb.classList.remove('on'); document.body.classList.remove('fixa'); volta && volta.focus({preventScroll: true}); };
  const anda = n => fx.scrollTo({left: (Math.round(fx.scrollLeft / fx.clientWidth) + n + fs.length) % fs.length * fx.clientWidth});
  $$('.gal button').forEach((x, i) => x.onclick = () => abre(i)); $('.todas').onclick = () => { const e = $('.gal'); abre(e.scrollWidth > e.clientWidth + 5 ? Math.round(e.scrollLeft / e.clientWidth) : 0); };
  fx.onscroll = cont; $('#lbx').onclick = () => history.back(); addEventListener('popstate', () => lb.classList.contains('on') && sai());
  $('#lb .a').onclick = () => anda(-1); $('#lb .d').onclick = () => anda(1);
  addEventListener('keydown', e => { if (!lb.classList.contains('on')) return; if (e.key === 'Escape') history.back(); if (e.key === 'ArrowRight') anda(1); if (e.key === 'ArrowLeft') anda(-1);
    if (e.key === 'Tab') { const t = $$('button', lb).filter(x => x.offsetParent), i = t.indexOf(document.activeElement); e.preventDefault(); t[(i + (e.shiftKey ? -1 : 1) + t.length) % t.length].focus(); } }); }
addEventListener('keydown', e => { if (e.key === 'Escape' && mn.classList.contains('on')) { fecha(); bt.focus(); } });

// links enviados antes: /#imovel-p12
const h = location.hash.match(/^#imovel-([\w-]+)$/), M = $('#M');
if (h && M) { const s = JSON.parse(M.textContent)[h[1]]; if (s) location.replace('/' + s); }
})();
