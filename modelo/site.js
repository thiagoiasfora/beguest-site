(() => {
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const L = JSON.parse($('#L').textContent), Q = new URLSearchParams(location.search);
const DADOS = 'https://raw.githubusercontent.com/thiagoiasfora/beguest-site/main/dados.json';
const p2 = n => String(n).padStart(2, '0'), iso = d => d.getFullYear() + '-' + p2(d.getMonth() + 1) + '-' + p2(d.getDate());
const hoje = iso(new Date()), mais = (s, n) => { const [a, m, d] = s.split('-'); return iso(new Date(+a, m - 1, +d + n)); };
const fmt = s => { const [a, m, d] = s.split('-'); return L.c === 'en' ? new Date(+a, m - 1, +d).toLocaleDateString('en-US', {month: 'short', day: 'numeric', year: 'numeric'}) : d + '/' + m + '/' + a; };
const noites = (a, b) => a && b ? Math.round((Date.parse(b) - Date.parse(a)) / 864e5) : 0;
const okData = s => /^\d{4}-\d\d-\d\d$/.test(s || '') && s >= hoje ? s : '';
// datas fechadas na hora em que o sinal é confirmado; se não responder em 3 segundos, vale a cópia da madrugada
const VIVO = 'https://beguest-minha.netlify.app/api/datas';
let dados; const pega = () => dados ||= Promise.all([fetch(DADOS).then(r => { if (!r.ok) throw 0; return r.json(); }), fetch(VIVO, {signal: AbortSignal.timeout(3000)}).then(r => r.ok ? r.json() : {}).catch(() => ({}))]).then(([d, v]) => { d.properties.forEach(p => { p.busy = (p.busy || []).concat(v[p.slug] || []); }); return d; });
const livre = (o, a, b) => !(o || []).some(x => x[0] < b && a < x[1]);
const txt = (s, o) => s.replace(/\{(\w+)\}/g, (_, k) => o[k]);

// menu
const bt = $('.burger'), mn = $('.menu');
const tp = $('.topo'), rola = () => tp.classList.toggle('sol', scrollY > 30 || mn.classList.contains('on'));
if (document.body.classList.contains('cheia')) { addEventListener('scroll', rola, {passive: true}); rola(); }
const fecha = () => { mn.classList.remove('on'); rola(); document.body.classList.remove('fixa'); bt.setAttribute('aria-expanded', 'false'); };
bt.onclick = () => { const on = mn.classList.toggle('on'); document.body.classList.toggle('fixa', on); rola(); bt.setAttribute('aria-expanded', on); };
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

// passar as fotos do imóvel sem sair da lista; cada foto só carrega quando vai aparecer
const MINI = 'https://raw.githubusercontent.com/thiagoiasfora/beguest-site/main/mini/', poe = (i, f) => { i.src = MINI + f + '.jpg'; };
$$('.card[data-f]').forEach(c => { const F = c.dataset.f ? c.dataset.f.split(',') : [], cx = $('.f', c), i0 = $('img', cx); if (!F.length) return;
  const n = +c.dataset.n, tr = document.createElement('div'), nf = document.createElement('span'); tr.className = 'tr'; nf.className = 'nf'; nf.setAttribute('aria-hidden', 'true');
  const q = [i0]; cx.prepend(tr); [null, ...F].forEach((f, k) => { const s = document.createElement('span'); let i = i0; if (k) { i = new Image(); i.alt = ''; i.decoding = 'async'; i.width = i.height = 800; q.push(i); } s.append(i); if (k === F.length && n > F.length + 1) s.dataset.m = txt(L.mais, {n: n - k}); tr.append(s); });
  const carrega = k => { for (const j of [k, k + 1]) if (j && q[j] && !q[j].dataset.ok) { q[j].dataset.ok = 1; poe(q[j], F[j - 1]); } };
  const pos = () => Math.round(tr.scrollLeft / (tr.clientWidth || 1)), bs = [['a', -1, 'M15 5l-7 7 7 7'], ['d', 1, 'M9 5l7 7-7 7']].map(([x, d, p]) => { const b = document.createElement('button'); b.type = 'button'; b.className = 'st ' + x; b.tabIndex = -1; b.setAttribute('aria-hidden', 'true');
    b.innerHTML = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="' + p + '"/></svg>';
    b.onclick = e => { e.preventDefault(); e.stopPropagation(); const k = Math.max(0, Math.min(F.length, pos() + d)); carrega(k); tr.scrollTo({left: k * tr.clientWidth, behavior: 'smooth'}); }; cx.append(b); return b; });
  const ve = () => { const k = pos(); nf.textContent = k + 1 + '/' + n; bs[0].disabled = !k; bs[1].disabled = k >= F.length; if (k) carrega(k); }; cx.append(nf); ve();
  tr.addEventListener('scroll', ve, {passive: true}); c.addEventListener('pointerenter', () => carrega(0), {once: true}); c.addEventListener('touchstart', () => carrega(0), {once: true, passive: true}); });

// favoritos: ficam só no aparelho do cliente
const guarda = {le: () => { try { return localStorage.getItem('favoritos'); } catch (e) { return ''; } }, poe: s => { try { localStorage.setItem('favoritos', s); } catch (e) {} },
  viu: () => { try { const v = localStorage.getItem('favdica'); localStorage.setItem('favdica', '1'); return v; } catch (e) { return ''; } }};
let FV; try { FV = JSON.parse(guarda.le() || '[]'); } catch (e) {} if (!Array.isArray(FV)) FV = [];
FV = FV.filter(x => x && /^[\w-]+$/.test(x.i) && /^[\w-]+$/.test(x.s) && x.n);
const HT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linejoin="round" aria-hidden="true"><path d="M12 20.3S3.6 15.4 3.6 9.3A4.6 4.6 0 0 1 12 6.7a4.6 4.6 0 0 1 8.4 2.6c0 6.1-8.4 11-8.4 11z"/></svg>';
const cria = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x) e.textContent = x; return e; }, PRE = L.c === 'pt' ? '' : '/' + L.c, fb = $('.favb'), cos = [];
const pinta = () => { const n = FV.length, b = $('b', fb); b.hidden = !n; b.textContent = n; fb.setAttribute('aria-label', L.fav + (n ? ': ' + n : ''));
  cos.forEach(([e, i]) => { const on = FV.some(x => x.i === i); e.setAttribute('aria-pressed', on); if (e.className === 'salva') e.lastChild.textContent = on ? L.salvo : L.salvar; else e.title = on ? L.favt : L.favp; }); };
const troca = o => { const ha = FV.some(x => x.i === o.i); if (!ha) dispatchEvent(new CustomEvent('guardou', {detail: o})); FV = ha ? FV.filter(x => x.i !== o.i) : [...FV, o]; guarda.poe(JSON.stringify(FV)); pinta(); };
// no primeiro favorito, uma caixa junto do coração explica como usar
let dica; const tiraDica = () => { if (dica) { dica.remove(); dica = null; fb.classList.remove('olha'); } };
const explica = b => { tiraDica(); dica = cria('div', 'dica'); const x = cria('button', 'x'), v = cria('button', 'v', L.dicab), t = cria('div'); t.setAttribute('role', 'status'); x.type = v.type = 'button'; x.setAttribute('aria-label', L.fechar);
  x.innerHTML = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19"/></svg>'; x.onclick = tiraDica; v.onclick = () => { tiraDica(); abreFv(); };
  dica.append(t, v, x); document.body.append(dica); t.append(cria('b', '', L.dicat), cria('p', '', L.dica));
  const r = b.getBoundingClientRect(), w = dica.offsetWidth, h = dica.offsetHeight, m = r.left + (b.className === 'salva' ? 28 : r.width / 2), lx = Math.max(12, Math.min(document.documentElement.clientWidth - w - 12, m - w + 40)), cima = r.top - h - 12 > tp.offsetHeight;
  dica.classList.toggle('baixo', !cima); dica.style.left = lx + 'px'; dica.style.top = scrollY + (cima ? r.top - h - 8 : r.bottom + 8) + 'px'; dica.style.setProperty('--seta', m - lx + 'px'); fb.classList.add('olha'); };
addEventListener('click', e => { if (dica && !dica.contains(e.target)) tiraDica(); }); addEventListener('keydown', e => { if (e.key === 'Escape') tiraDica(); });
const coracao = (c, i, o, onde) => { const b = cria('button', c); b.type = 'button'; b.innerHTML = HT; if (c === 'salva') b.append(cria('span')); else b.setAttribute('aria-label', L.favp + ': ' + o().n); b.onclick = e => { e.preventDefault(); e.stopPropagation(); const n = FV.length; troca(o()); if (!n && FV.length && !guarda.viu()) explica(b); else tiraDica(); }; onde.append(b); cos.push([b, i]); };
$$('.card[data-i]').forEach(c => coracao('cor', c.dataset.i, () => ({i: c.dataset.i, s: c.getAttribute('href').split('?')[0].split('/').pop(), n: $('h3', c).textContent.trim(), l: $('.onde', c).textContent.trim(), f: $('.f img', c).getAttribute('src')}), $('.f', c)));
if ($('#P') && $('.galw')) { const p = JSON.parse($('#P').textContent); coracao('salva', p.i, () => ({i: p.i, s: p.u.split('/').pop(), n: p.n, l: p.l, f: $('.gal img').getAttribute('src')}), $('.galw')); }
let fv; const abreFv = () => { if (!fv) { fv = cria('dialog', 'fv'); fv.setAttribute('aria-label', L.fav); document.body.append(fv); fv.onclick = e => { if (e.target === fv && e.clientX < fv.getBoundingClientRect().left) fv.close(); }; fv.onclose = () => document.body.classList.remove('fixa'); }
  const X = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19"/></svg>';
  const h = cria('header'), x = cria('button'); h.append(cria('h2', '', L.fav), x); x.type = 'button'; x.innerHTML = X; x.setAttribute('aria-label', L.fechar); x.onclick = () => fv.close(); fv.replaceChildren(h);
  if (!FV.length) fv.append(cria('p', 'vz', L.favv)); else { const u = cria('ul'); FV.forEach(o => { const li = cria('li'), a = cria('a'), d = cria('div'), t = cria('button'), g = new Image(); a.href = PRE + '/' + o.s; if (/^(\/arq\/f\/|data:image\/)/.test(o.f)) g.src = o.f; g.alt = ''; d.append(cria('b', '', o.n), cria('small', '', o.l)); a.append(g, d);
      t.type = 'button'; t.innerHTML = X; t.setAttribute('aria-label', L.favt + ': ' + o.n); t.onclick = () => { troca(o); abreFv(); $('header button', fv).focus(); }; li.append(a, t); u.append(li); });
    const pg = FV.length === 1 ? PRE + '/' + FV[0].s : $$('a', mn)[1].getAttribute('href').split('?')[0] + '?lista=' + FV.map(o => o.i).join(','), // um só: link do próprio imóvel, que aparece com a foto dele no WhatsApp
      fone = new URL($('.topo .zap').href).searchParams.get('phone');
    const m = t => encodeURIComponent(t + '\n\n' + FV.map((o, i) => i + 1 + '. ' + o.n + ' (' + o.l + ')').join('\n') + '\n\n' + L.favl + ' https://www.beguesttemporada.com' + pg), z = (c, t, w) => { const a = cria('a', c, t); a.href = w; a.target = '_blank'; a.rel = 'noopener'; return a; }, r = cria('footer'), j = cria('a', 'lk', L.favj); j.href = pg;
    r.append(z('btn', L.favq, 'https://api.whatsapp.com/send/?phone=' + fone + '&text=' + m(L.favo)), z('btn dois', L.favc, 'https://api.whatsapp.com/send/?text=' + m(L.favm)), j); fv.append(u, r); }
  if (!fv.open) { fv.showModal(); document.body.classList.add('fixa'); } };
fb.onclick = abreFv; pinta(); addEventListener('storage', e => { if (e.key === 'favoritos') { try { FV = JSON.parse(e.newValue || '[]'); pinta(); } catch (x) {} } });

// a página do imóvel começa a carregar quando o mouse ou o dedo chega no cartão, antes do clique
if (HTMLScriptElement.supports && HTMLScriptElement.supports('speculationrules')) { const r = cria('script'); r.type = 'speculationrules'; r.textContent = JSON.stringify({prerender: [{where: {selector_matches: 'a.card, a.dest'}, eagerness: 'moderate'}]}); document.head.append(r); }
else { const ja = new Set(), pre = e => { const a = e.target.closest && e.target.closest('a.card, a.dest'); if (!a || ja.has(a.href)) return; ja.add(a.href); const l = cria('link'); l.rel = 'prefetch'; l.href = a.href; document.head.append(l); };
  addEventListener('pointerover', pre, {passive: true}); addEventListener('touchstart', pre, {passive: true}); }

// a foto clicada é a que cresce na troca de página
$$('.card').forEach(c => c.addEventListener('click', () => { $$('.gal img, .tr>span, .card .f').forEach(x => { x.style.viewTransitionName = 'none'; }); const t = $('.tr', c); (t ? t.children[Math.round(t.scrollLeft / t.clientWidth)] : $('.f', c)).style.viewTransitionName = 'foto'; }));

// lista de imóveis
const li = $('#lista');
if (li) { let tipo = Q.get('tipo') || ''; const de = okData(Q.get('entrada')), ate = okData(Q.get('saida')), h = +Q.get('hospedes') || 0, pet = +Q.get('pets') || 0, ds = Q.get('destino') || '', lst = (Q.get('lista') || '').split(',').filter(x => /^[\w-]+$/.test(x));
  const cs = $$('.card', li); let oc = null, falhou = false;
  const passa = c => (!lst.length || lst.includes(c.dataset.i)) && (!ds || c.dataset.d.split(' ').includes(ds)) && +c.dataset.h >= h && (!pet || c.dataset.t.includes('pet')) && (!tipo || c.dataset.t.split(' ').includes(tipo)) && (!oc || livre(oc[c.dataset.i], de, ate));
  const ve = () => { let n = 0; cs.forEach(c => { const s = passa(c); c.hidden = !s; n += s; });
    $('#vazio').hidden = n > 0; const datas = de && ate && de < ate;
    $('#resumo').textContent = txt(n === 1 ? L.um : L.varios, {n}) + (datas ? ' · ' + (falhou ? L.semdisp : txt(L.livres, {a: fmt(de), b: fmt(ate)})) : '');
    if (lst.length) { const a = cria('a', 'lk', L.todosv); a.href = f.getAttribute('action'); $('#resumo').prepend(L.lst + ': '); $('#resumo').append(' ', a); }
    $$('.filtros button').forEach(b => b.setAttribute('aria-pressed', b.dataset.t === tipo)); };
  $$('.filtros button').forEach(b => b.onclick = () => { tipo = b.dataset.t; const u = new URLSearchParams(location.search); tipo ? u.set('tipo', tipo) : u.delete('tipo'); history.replaceState(null, '', '?' + u); ve(); });
  // busca fixa no topo
  const fxo = $('#fixo'), mb = $('#mb'); if (fxo) { const op = f && f.destino.selectedOptions[0], cur = s => fmt(s).slice(0, L.c === 'en' ? 6 : 5).replace(',', '');
    $('span', mb).textContent = [op ? op.textContent : '', de && ate ? cur(de) + ' – ' + cur(ate) : ''].filter(Boolean).join(' · ');
    mb.onclick = () => { scrollTo({top: 0, behavior: 'smooth'}); f && setTimeout(() => f.destino.focus({preventScroll: true}), 500); };
    const pr = () => fxo.classList.toggle('pr', fxo.getBoundingClientRect().top <= tp.offsetHeight + 1 && scrollY > 60); addEventListener('scroll', pr, {passive: true}); pr(); }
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

// cartão e pino da mesma praia acendem juntos
$$('.trilho [data-p]').forEach(x => { const lig = v => $$(`[data-p="${x.dataset.p}"]`, x.closest('.trilho')).forEach(y => y.classList.toggle('on', v));
  x.addEventListener('pointerenter', e => e.pointerType === 'mouse' && lig(true)); x.addEventListener('pointerleave', () => lig(false));
  x.addEventListener('focus', () => x.matches(':focus-visible') && lig(true)); x.addEventListener('blur', () => lig(false)); });

// entrada suave
if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion:reduce)').matches) {
  const io = new IntersectionObserver(es => es.forEach(e => { if (!e.isIntersecting) return; const x = e.target; io.unobserve(x); x.classList.add('ja'); setTimeout(() => { x.classList.remove('vem', 'ja'); x.style.transitionDelay = ''; }, 1300); }), {rootMargin: '0px 0px -8% 0px'});
  $$('main .cab,.dest,.quatro .card,.duo>*,.itens>div,.post,.dono h2,.dono p,.fecho h2,.fecho p').forEach(x => { if (x.getBoundingClientRect().top < innerHeight) return; const k = [...x.parentNode.children].indexOf(x); x.classList.add('vem'); x.style.transitionDelay = Math.min(k, 4) * 70 + 'ms'; io.observe(x); }); }

// links enviados antes: /#imovel-p12
const h = location.hash.match(/^#imovel-([\w-]+)$/), M = $('#M');
if (h && M) { const s = JSON.parse(M.textContent)[h[1]]; if (s) location.replace('/' + s); }

// contagem de visitas e de cliques (PostHog, modo sem cookies). Nunca envia datas, texto digitado nem mensagem do WhatsApp.
// Para não contar um aparelho: abrir o site uma vez com ?naocontar=1 (e ?naocontar=0 para voltar a contar).
try { const CH = 'phc_AnMtv69dPy49kPxXCpNrQVmvSoTiStZXrDYckDHS895U', ua = navigator.userAgent; let fora = false;
  try { const q = Q.get('naocontar'); if (q === '1') localStorage.setItem('naocontar', '1'); if (q === '0') localStorage.removeItem('naocontar'); fora = localStorage.getItem('naocontar') === '1'; } catch (e) {}
  if (/^(www\.)?beguesttemporada\.com$/.test(location.hostname) && !fora && !navigator.webdriver && !/bot|crawl|spider|headless|lighthouse|preview/i.test(ua)) {
    const utm = {}; ['source', 'medium', 'campaign', 'content', 'term'].forEach(k => { const v = Q.get('utm_' + k); if (v) utm['utm_' + k] = v.slice(0, 80); });
    const lim = u => { try { const x = new URL(u); return [x.origin + x.pathname, x.hostname]; } catch (e) { return ['$direct', '$direct']; } }, [ref, dom] = lim(document.referrer), usp = new URLSearchParams(utm) + '';
    const ach = (l, d) => { for (const [n, r] of l) { const m = ua.match(r); if (m) return [n, +m[1] || null]; } return d; }, tab = /iPad|Tablet/.test(ua) || (/Android/.test(ua) && !/Mobile/.test(ua)) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1), cel = !tab && /Mobi|iPhone|Android/.test(ua);
    const [nav, ver] = ach([['Instagram', /Instagram (\d+)/], ['Facebook Mobile', /FBAV\/(\d+)/], ['Microsoft Edge', /Edg\w*\/(\d+)/], ['Opera', /OPR\/(\d+)/], ['Samsung Internet', /SamsungBrowser\/(\d+)/], ['Firefox', /(?:Firefox|FxiOS)\/(\d+)/], ['Chrome iOS', /CriOS\/(\d+)/], ['Chrome', /Chrome\/(\d+)/], ['Mobile Safari', /Version\/(\d+).*Mobile.*Safari/], ['Safari', /Version\/(\d+).*Safari/]], ['Outro', null]);
    const base = {distinct_id: '$posthog_cookieless', token: CH, $cookieless_mode: true, $device_id: null, $process_person_profile: false, $is_identified: false, $lib: 'web', $raw_user_agent: ua, $browser: nav, $browser_version: ver, $os: tab && /Macintosh/.test(ua) ? 'iOS' : ach([['iOS', /iPhone|iPad/], ['Android', /Android/], ['Windows', /Windows/], ['Mac OS X', /Mac/], ['Linux', /Linux/]], ['Outro'])[0], $device_type: tab ? 'Tablet' : cel ? 'Mobile' : 'Desktop',
      $timezone: Intl.DateTimeFormat().resolvedOptions().timeZone, $timezone_offset: new Date().getTimezoneOffset(), $browser_language: navigator.language, $browser_language_prefix: (navigator.language || '').split('-')[0], $screen_width: screen.width, $screen_height: screen.height, $viewport_width: innerWidth, $viewport_height: innerHeight,
      $host: location.hostname, $pathname: location.pathname, $current_url: location.origin + location.pathname + (usp ? '?' + usp : ''), $referrer: ref, $referring_domain: dom, title: document.title, idioma: L.c, ...utm};
    const im = $('#P') ? JSON.parse($('#P').textContent) : null; if (im) { base.imovel = im.n; base.imovel_id = im.i; }
    const manda = (event, mais) => { try { const agora = new Date().toISOString(), id = ([1e7] + -1e3 + -4e3 + -8e3 + -1e11).replace(/[018]/g, c => (c ^ crypto.getRandomValues(new Uint8Array(1))[0] & 15 >> c / 4).toString(16));
      fetch('https://eu.i.posthog.com/e/', {method: 'POST', keepalive: true, credentials: 'omit', referrerPolicy: 'no-referrer', headers: {'Content-Type': 'text/plain'}, body: JSON.stringify({api_key: CH, batch: [{uuid: id, event, timestamp: agora, properties: {...base, $insert_id: id, ...mais}}], sent_at: agora})}).catch(() => {}); } catch (e) {} };
    let viu = false; const visita = () => { viu = true; manda('$pageview'); }, saiu = () => { if (viu) manda('$pageleave'); };
    // a página pré-carregada pelo mouse só conta quando a pessoa abre de verdade
    document.prerendering ? document.addEventListener('prerenderingchange', visita, {once: true}) : visita();
    addEventListener('pagehide', saiu); addEventListener('pageshow', e => { if (e.persisted) visita(); });
    const lugar = a => (a.closest('.topo') && 'topo') || (a.closest('.menu') && 'menu do celular') || (a.closest('.fv') && 'favoritos') || (a.closest('.pe') && 'rodapé') || (a.closest('.fecho') && 'fim da página') || (im && a.id === 'wa' && 'orçamento do imóvel') || 'página';
    const clicou = e => { if (e.type === 'auxclick' && e.button !== 1) return; const a = e.target.closest && e.target.closest('a[href]'); if (!a) return; const h = a.href;
      if (h.startsWith('https://api.whatsapp.com/')) manda(h.includes('phone=') ? 'whatsapp' : 'compartilhou_lista', {lugar: lugar(a)}); else if (h.startsWith('tel:')) manda('telefone', {lugar: lugar(a)}); };
    addEventListener('click', clicou, true); addEventListener('auxclick', clicou, true);
    addEventListener('guardou', e => manda('favoritou', {imovel: e.detail.n, imovel_id: e.detail.i}));
    addEventListener('submit', e => { const d = e.target.elements && e.target.elements.destino; if (d && d.selectedOptions) manda('buscou', {destino: d.value || 'todos', com_datas: !!(e.target.elements.entrada || {}).value}); }, true);
  } } catch (e) {}
})();
