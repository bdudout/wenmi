// Wenmi — recherche plein texte (champ de l'en-tête). Index par langue : assets/js/search-<langue>.js (tools/build_search.py),
// chargé à la première utilisation. Classement par paliers : titre ou identifiant > personnes, lieux, date >
// système, description, mots clés, note > texte (clair, traduction). Dans un palier : mot entier, puis préfixe, puis occurrences.
// Plusieurs mots : tous requis. Casse et accents ignorés ; chinois et japonais par sous-chaîne, simplifié = traditionnel.
(function () {
  'use strict';
  var box = document.querySelector('.site-search');
  if (!box) return;
  var input = box.querySelector('input'), pop = box.querySelector('.search-pop'),
      list = box.querySelector('[role=listbox]'), status = box.querySelector('.search-status');
  var TIER = { t: 1, id: 1, who: 2, route: 2, date: 2, sys: 3, desc: 3, keys: 3, note: 3, plain: 4, tr: 4, text: 4 };
  var CJK_FIELD = { plain: 1, keys: 1 };
  var MAX = 40;
  var S = null, loading = false, active = -1, timer = null, results = [];

  // ---------- normalisation : un caractère donne un caractère (les positions restent alignées pour le surlignage) ----------
  var T2S = {}, memo = {};
  function foldChar(c) {
    var r = memo[c];
    if (r !== undefined) return r;
    r = T2S[c];
    if (!r) {
      var d = c.normalize ? c.normalize('NFD').replace(/[̀-ͯ]/g, '') : c;
      if (d.length !== 1) d = d.length ? d.charAt(0) : c;
      d = d.toLowerCase();
      if (d.length !== 1) d = c;
      if (d === '’' || d === '‘' || d === 'ʼ') d = "'";
      r = d;
    }
    memo[c] = r;
    return r;
  }
  function fold(s) { var o = ''; for (var i = 0; i < s.length; i++) o += foldChar(s.charAt(i)); return o; }
  var CJK = /[぀-ヿ㐀-鿿豈-﫿]/;
  var WORD = /[0-9a-zÀ-ɏͰ-ϿЀ-ӿ]/;
  function isWord(c) { return !!c && WORD.test(c); }

  function prepare() {
    var p = S.t2s || '';
    for (var i = 0; i + 1 < p.length; i += 2) T2S[p.charAt(i)] = p.charAt(i + 1);
    memo = {};
    S.r.forEach(function (r) {
      r.f = [];
      for (var k = 4; k < r.length; k += 2) r.f.push({ k: r[k], v: r[k + 1], n: fold(r[k + 1]) });
    });
  }

  // ---------- recherche ----------
  // Pour un terme et un texte normalisé : {q: 0 mot entier | 1 préfixe, c: occurrences, p: première position} ou null.
  function scan(n, term, cjk) {
    var best = 9, c = 0, first = -1, i = n.indexOf(term);
    while (i >= 0) {
      var q;
      if (cjk) q = 0;
      else if (isWord(n.charAt(i - 1)) && isWord(term.charAt(0))) q = 9;   // milieu de mot : ignoré
      else q = (isWord(n.charAt(i + term.length)) && isWord(term.charAt(term.length - 1))) ? 1 : 0;
      if (q < 9) { c++; if (q < best) best = q; if (first < 0) first = i; }
      i = n.indexOf(term, i + 1);
    }
    return c ? { q: best, c: c, p: first } : null;
  }
  function search(qs) {
    var terms = fold(qs).split(/\s+/).filter(function (t, i, a) { return t && a.indexOf(t) === i; });
    if (!terms.length) return [];
    var out = [];
    S.r.forEach(function (r, ri) {
      var tierSum = 0, qSum = 0, cBest = 0, cAll = 0, label = null, show = null;
      for (var ti = 0; ti < terms.length; ti++) {
        var term = terms[ti], cjk = CJK.test(term), bt = 9, bq = 9, bc = 0, bf = null, all = 0;
        for (var fi = 0; fi < r.f.length; fi++) {
          var f = r.f[fi], m = scan(f.n, term, cjk);
          if (!m) continue;
          all += m.c;
          var t = TIER[f.k] || 4;
          if (t < bt || (t === bt && (m.q < bq || (m.q === bq && m.c > bc)))) { bt = t; bq = m.q; bc = m.c; bf = f; }
        }
        if (!bf) return;                 // tous les mots sont requis
        tierSum += bt; qSum += bq; cBest += bc; cAll += all;
        if (!label || bt < TIER[label.k]) label = bf;
      }
      // extrait : le champ du meilleur palier, sauf le titre (déjà affiché) → premier autre champ qui contient un terme
      show = label;
      if (label.k === 't' || label.k === 'id') {
        show = null;
        for (var fj = 0; fj < r.f.length && !show; fj++) {
          var g = r.f[fj];
          if (g.k === 't' || g.k === 'id') continue;
          for (var tj = 0; tj < terms.length; tj++) if (scan(g.n, terms[tj], CJK.test(terms[tj]))) { show = g; break; }
        }
        if (!show) show = r.f.filter(function (g) { return g.k === 'tr' || g.k === 'desc' || g.k === 'text'; })[0] || null;
      }
      out.push({ r: r, key: [tierSum, qSum, -cBest, -cAll, r[0], r[1].indexOf('#') < 0 ? 0 : 1, ri], label: label, show: show });
    });
    out.sort(function (a, b) { for (var i = 0; i < a.key.length; i++) if (a.key[i] !== b.key[i]) return a.key[i] - b.key[i]; return 0; });
    out.terms = terms;
    return out;
  }

  // ---------- affichage ----------
  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function mark(text, n, terms) {
    var on = new Array(text.length + 1);
    terms.forEach(function (t) {
      var cjk = CJK.test(t), i = n.indexOf(t);
      while (i >= 0) {
        if (cjk || !(isWord(n.charAt(i - 1)) && isWord(t.charAt(0)))) for (var k = i; k < i + t.length; k++) on[k] = 1;
        i = n.indexOf(t, i + 1);
      }
    });
    var h = '', open = false;
    for (var i = 0; i < text.length; i++) {
      if (on[i] && !open) { h += '<mark>'; open = true; }
      if (!on[i] && open) { h += '</mark>'; open = false; }
      h += esc(text.charAt(i));
    }
    return h + (open ? '</mark>' : '');
  }
  function snippet(f, terms) {
    if (!f) return '';
    var p = -1;
    terms.forEach(function (t) { var m = scan(f.n, t, CJK.test(t)); if (m && (p < 0 || m.p < p)) p = m.p; });
    var cjk = CJK.test(f.v.slice(Math.max(0, p), p + 20)), before = cjk ? 24 : 60, len = cjk ? 90 : 170;
    var a = Math.max(0, p - before), b = Math.min(f.v.length, a + len);
    if (!cjk) {
      if (a > 0) { var sp = f.v.indexOf(' ', a); if (sp > 0 && sp < (p < 0 ? a + 15 : p)) a = sp + 1; }
      if (b < f.v.length) { var se = f.v.lastIndexOf(' ', b); if (se > a + 40) b = se; }
    }
    return (a > 0 ? '…' : '') + mark(f.v.slice(a, b), f.n.slice(a, b), terms) + (b < f.v.length ? '…' : '');
  }
  function render(qs) {
    if (!S) return;
    results = search(qs);
    var U = S.ui, n = results.length;
    status.textContent = n === 0 ? U.none : (n === 1 ? U.one : U.many.replace('{n}', n)) + (n > MAX ? ' · ' + U.more.replace('{n}', MAX) : '');
    var h = '';
    results.slice(0, MAX).forEach(function (x, i) {
      var r = x.r, title = mark(r[2], fold(r[2]), results.terms);
      h += '<li role="option" id="site-q-opt-' + i + '" aria-selected="false"><a href="' + esc(r[1]) + '" tabindex="-1">' +
        '<span class="sr-title">' + title + (r[3] ? ' <small>' + esc(r[3]) + '</small>' : '') + '</span>' +
        '<span class="sr-meta"><span class="sr-kind">' + esc(r[0] ? U.tg : U.page) + '</span> <span class="sr-tier sr-t' + TIER[x.label.k] + '">' +
        esc(U.f[x.label.k] || '') + '</span></span>' +
        (x.show ? '<span class="sr-snip"' + (CJK_FIELD[x.show.k] ? ' lang="zh-Hant"' : '') + '>' + snippet(x.show, results.terms) + '</span>' : '') +
        '</a></li>';
    });
    list.innerHTML = h;
    active = -1;
    input.removeAttribute('aria-activedescendant');
    open(true);
  }
  function open(on) {
    pop.hidden = !on;
    input.setAttribute('aria-expanded', on ? 'true' : 'false');
    box.classList.toggle('open', on);
    if (!on) { active = -1; input.removeAttribute('aria-activedescendant'); }
  }
  function setActive(i) {
    var opts = list.querySelectorAll('[role=option]');
    if (!opts.length) return;
    active = (i + opts.length) % opts.length;
    opts.forEach(function (o, k) { o.setAttribute('aria-selected', k === active ? 'true' : 'false'); });
    input.setAttribute('aria-activedescendant', opts[active].id);
    opts[active].scrollIntoView({ block: 'nearest' });
  }

  // ---------- chargement de l'index ----------
  function load(then) {
    if (S) { then(); return; }
    if (loading) return;
    loading = true;
    status.textContent = box.getAttribute('data-loading') || '…';
    list.innerHTML = '';
    if (input.value.trim()) open(true);
    var s = document.createElement('script');
    s.src = box.getAttribute('data-index');
    s.onload = function () { S = window.WENMI_SEARCH; if (!S) return; prepare(); loading = false; then(); };
    s.onerror = function () { loading = false; };
    document.head.appendChild(s);
  }
  function run() {
    var q = input.value.trim();
    if (!q || (q.length < 2 && !CJK.test(q))) { open(false); list.innerHTML = ''; return; }
    load(function () { render(input.value.trim()); });
  }

  input.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(run, S ? 80 : 0); });
  input.addEventListener('focus', function () { load(function () { if (input.value.trim()) run(); }); });
  input.addEventListener('keydown', function (ev) {
    if (ev.isComposing) return;
    if (ev.key === 'ArrowDown') { ev.preventDefault(); if (pop.hidden) run(); else setActive(active + 1); }
    else if (ev.key === 'ArrowUp') { ev.preventDefault(); setActive(active - 1); }
    else if (ev.key === 'Enter') {
      var opts = list.querySelectorAll('[role=option] a');
      if (!pop.hidden && opts.length) { ev.preventDefault(); go(opts[active >= 0 ? active : 0]); }
    } else if (ev.key === 'Escape') {
      if (!pop.hidden) { ev.preventDefault(); open(false); } else if (input.value) { ev.preventDefault(); input.value = ''; }
    }
  });
  function go(a) { open(false); window.location.href = a.href; }
  list.addEventListener('mousemove', function (ev) {
    var li = ev.target.closest('[role=option]');
    if (li) { var i = Array.prototype.indexOf.call(list.children, li); if (i !== active) setActive(i); }
  });
  list.addEventListener('click', function () { open(false); });
  document.addEventListener('click', function (ev) { if (!box.contains(ev.target)) open(false); });
  box.addEventListener('focusout', function (ev) { if (ev.relatedTarget && !box.contains(ev.relatedTarget)) open(false); });
  // « / » place le curseur dans le champ (hors champs de saisie)
  document.addEventListener('keydown', function (ev) {
    if (ev.key !== '/' || ev.ctrlKey || ev.metaKey || ev.altKey) return;
    var t = ev.target, tag = t && t.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || (t && t.isContentEditable)) return;
    ev.preventDefault(); input.focus();
  });
})();
