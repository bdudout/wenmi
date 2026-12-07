#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble le site statique : content/<langue>/<page>.html (corps seul) + gabarit commun → <langue>/<page>.html.
Chaque fichier de contenu commence par un commentaire JSON : <!-- {"title": "...", "description": "..."} -->.
Usage : python3 tools/build.py   (depuis la racine du dépôt)"""
import json, os, re, html
from illustrations import add_illustrations
from rosamonde_illustrations import add_rosamonde_illustrations
from rosamonde_cipher_diagram import build_diagrams
from editorial_visuals import add_editorial_visuals
from bandeaux import add_bandeaux
from build_search import build_indexes, add_heading_ids, UI as SEARCH_UI

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PAGES = ['index', 'rosamonde', 'history', 'method', 'telegrams', 'relecture', 'gongmi', 'rongmi', 'chenmi', 'qianmi', 'juin1916', 'ximi', 'avril1916', 'surveillance', 'rosamonde1914', 'sources']
LANGS = {
    'en': dict(key='en', code='en', label='English', brand='The Wenmi code',
               nav=['Home', 'Rosamonde', 'The history', 'The method', 'Telegrams', '1916 condensers', 'Gongmi', 'Rongmi', 'Chenmi', 'Qianmi', 'June 1916', 'The X密 books', 'April 1916', 'Support and surveillance', 'Winter 1914–15', 'Sources'], theme='Toggle light/dark theme',
               footer='© 2026 Brice Dudout, with Claude (Anthropic). Text and code: <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Telegram images: JACAR (Japan Center for Asian Historical Records), Diplomatic Archives of the Ministry of Foreign Affairs of Japan. Prior work: Daniel Bourdeau (CC BY 4.0); S. Tomokiyo (Cryptiana). <a href="sources.html">All sources</a>. Contact: <a href="https://www.linkedin.com/in/brice-dudout" rel="author noopener">LinkedIn</a>.',
               langs='Language'),
    'fr': dict(key='fr', code='fr', label='Français', brand='Le code Wenmi',
               nav=['Accueil', 'Rosamonde', "L'histoire", 'La méthode', 'Télégrammes', 'Condensateurs 1916', 'Gongmi', 'Rongmi', 'Chenmi', 'Qianmi', 'Juin 1916', 'Les livres X密', 'Avril 1916', 'Soutenir et surveiller', 'Hiver 1914–1915', 'Sources'], theme='Basculer le thème clair/sombre',
               footer='© 2026 Brice Dudout, avec Claude (Anthropic). Textes et code : <a href="https://creativecommons.org/licenses/by/4.0/deed.fr">CC BY 4.0</a>. Images des télégrammes : JACAR (Japan Center for Asian Historical Records), Archives diplomatiques du ministère des Affaires étrangères du Japon. Travaux antérieurs : Daniel Bourdeau (CC BY 4.0) ; S. Tomokiyo (Cryptiana). <a href="sources.html">Toutes les sources</a>. Contact : <a href="https://www.linkedin.com/in/brice-dudout" rel="author noopener">LinkedIn</a>.',
               langs='Langue'),
    'zh-hans': dict(key='zh-hans', code='zh-Hans', label='简体中文', brand='文密电码',
               nav=['首页', '宋庆龄电报', '历史背景', '破译方法', '电报全文', '1916年压缩码', '共密', '容密', '辰密', '乾密', '1916年6月', 'X密电码本', '1916年4月', '支持与监视', '1914–1915年冬', '资料来源'], theme='切换浅色/深色',
               footer='© 2026 Brice Dudout，与 Claude（Anthropic）合作。文字与代码：<a href="https://creativecommons.org/licenses/by/4.0/deed.zh-hans">CC BY 4.0</a>。电报图像：日本亚洲历史资料中心（JACAR），日本外务省外交史料馆。前人研究：Daniel Bourdeau（CC BY 4.0）；S. Tomokiyo（Cryptiana）。<a href="sources.html">全部资料来源</a>。联系方式：<a href="https://www.linkedin.com/in/brice-dudout" rel="author noopener">LinkedIn</a>。',
               langs='语言'),
    'zh-hant': dict(key='zh-hant', code='zh-Hant', label='繁體中文', brand='文密電碼',
               nav=['首頁', '宋慶齡電報', '歷史背景', '破譯方法', '電報全文', '1916年壓縮碼', '共密', '容密', '辰密', '乾密', '1916年6月', 'X密電碼本', '1916年4月', '支持與監視', '1914–1915年冬', '資料來源'], theme='切換淺色/深色',
               footer='© 2026 Brice Dudout，與 Claude（Anthropic）合作。文字與程式碼：<a href="https://creativecommons.org/licenses/by/4.0/deed.zh-hant">CC BY 4.0</a>。電報影像：日本亞洲歷史資料中心（JACAR），日本外務省外交史料館。前人研究：Daniel Bourdeau（CC BY 4.0）；S. Tomokiyo（Cryptiana）。<a href="sources.html">全部資料來源</a>。聯絡方式：<a href="https://www.linkedin.com/in/brice-dudout" rel="author noopener">LinkedIn</a>。',
               langs='語言'),
    'ja': dict(key='ja', code='ja', label='日本語', brand='文密暗号',
               nav=['ホーム', '宋慶齢の電報', '歴史的背景', '解読の方法', '電報一覧', '1916年圧縮符号', '共密', '容密', '辰密', '乾密', '1916年6月', 'X密の電碼本', '1916年4月', '支援と監視', '1914–1915年の冬', '出典'], theme='ライト／ダークを切り替え',
               footer='© 2026 Brice Dudout（Claude〔Anthropic〕との共同作業）。文章とコード：<a href="https://creativecommons.org/licenses/by/4.0/deed.ja">CC BY 4.0</a>。電報画像：アジア歴史資料センター（JACAR）、外務省外交史料館。先行研究：Daniel Bourdeau（CC BY 4.0）、S. Tomokiyo（Cryptiana）。<a href="sources.html">出典一覧</a>。連絡先：<a href="https://www.linkedin.com/in/brice-dudout" rel="author noopener">LinkedIn</a>。',
               langs='言語'),
}
# Drapeau (assets/img/flags/<code>.svg, généré par make_flags.py) et étiquette courte affichés dans le sélecteur.
FLAGS = {'en': ('gb', 'EN'), 'fr': ('fr', 'FR'), 'zh-hans': ('cn', '简'), 'zh-hant': ('hk', '繁'), 'ja': ('jp', '日')}
ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='5' "
        "fill='%239b2c1f'/%3E%3Ctext x='16' y='23' font-size='20' text-anchor='middle' fill='%23f7f3ea' font-family='serif'%3E%E6%96%87%3C/text%3E%3C/svg%3E")

TEMPLATE = '''<!doctype html>
<html lang="{code}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
{alternates}
<link rel="stylesheet" href="../assets/css/style.css">
<link rel="icon" href="{icon}">
</head>
<body>
<header class="site-header"><div class="inner">
  <a class="brand" href="index.html"><span class="seal" lang="zh-Hant">文密</span> {brand}</a>
  <nav class="menu">
{nav}
  </nav>
  <div class="site-search" role="search" data-index="{search_index}" data-loading="{search_loading}">
    <label class="sr" for="site-q">{search_label}</label>
    <input id="site-q" type="search" placeholder="{search_ph}" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="search"
      role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="site-q-list">
    <div class="search-pop" hidden><p class="search-status" role="status" aria-live="polite"></p><ul id="site-q-list" role="listbox" aria-label="{search_label}"></ul></div>
  </div>
  <nav class="lang-switch" aria-label="{langs}">
    <details>
{switch}
    </details>
  </nav>
  <button class="theme-toggle" type="button" aria-label="{theme}">◐</button>
</div></header>

<main>
{body}
</main>

<footer class="site-footer"><div class="inner">
  {footer}
</div></footer>
{scripts}
</body>
</html>
'''

import hashlib
# Menu : entrées simples et groupes déroulants (<details>), libellés tirés de L['nav'] (ordre de PAGES) + L['groups'].
NAV_TREE = ['index', ('history', ['history', 'avril1916', 'juin1916', 'surveillance', 'ximi', 'rosamonde', 'rosamonde1914']), 'method',
            ('telegrams', ['telegrams', 'relecture', 'gongmi', 'rongmi', 'chenmi', 'qianmi']), 'sources']
GROUP_LABELS = {'en': {'history': 'History', 'telegrams': 'Telegrams', 'all': 'All telegrams'},
                'fr': {'history': 'Histoire', 'telegrams': 'Télégrammes', 'all': 'Tous les télégrammes'},
                'zh-hans': {'history': '历史', 'telegrams': '电报', 'all': '全部电报'},
                'zh-hant': {'history': '歷史', 'telegrams': '電報', 'all': '全部電報'},
                'ja': {'history': '歴史', 'telegrams': '電報', 'all': '電報一覧'}}

def build_nav(L, page):
    lab = {p: L['nav'][i] for i, p in enumerate(PAGES)}
    G = GROUP_LABELS[L['key']]
    out = []
    for item in NAV_TREE:
        if isinstance(item, str):
            out.append('    <a href="%s.html"%s>%s</a>' % (item, ' aria-current="page"' if item == page else '', lab[item]))
            continue
        gid, pages = item
        cur = page in pages
        links = ''.join('<a href="%s.html"%s>%s</a>' % (p, ' aria-current="page"' if p == page else '',
                        G['all'] if (gid == 'telegrams' and p == 'telegrams') else lab[p]) for p in pages)
        out.append('    <details class="nav-group%s"><summary%s>%s</summary><div class="sub">%s</div></details>'
                   % (' current' if cur else '', ' aria-current="page"' if cur else '', G[gid], links))
    return '\n'.join(out)


def bust(html):
    """Ajoute ?v=<empreinte> aux CSS/JS locaux pour que les navigateurs rechargent les fichiers modifiés."""
    def rep(m):
        path = os.path.normpath(os.path.join(ROOT, 'fr', m.group(2)))
        h = hashlib.sha256(open(path, 'rb').read()).hexdigest()[:10] if os.path.exists(path) else None
        return m.group(1) + m.group(2) + ('?v=' + h if h else '') + m.group(3)
    return re.sub(r'((?:href|src)=")(\.\./assets/(?:css|js)/[^"?]+)(")', rep, html)

def build():
    build_diagrams()
    n = 0
    built, search_pages = [], {}
    for lang, L in LANGS.items():
        os.makedirs(os.path.join(ROOT, lang), exist_ok=True)
        for page in PAGES:
            src = os.path.join(ROOT, 'content', lang, page + '.html')
            if not os.path.exists(src):
                continue
            raw = open(src, encoding='utf-8').read()
            m = re.match(r'\s*<!--\s*(\{.*?\})\s*-->\s*', raw, re.S)
            meta = json.loads(m.group(1)) if m else {}
            body = raw[m.end():] if m else raw
            body = add_illustrations(body, lang, page)
            body = add_rosamonde_illustrations(body, lang, page)
            body = add_editorial_visuals(body, lang, page)
            body = add_bandeaux(body, lang, page)
            body = add_heading_ids(body)
            search_pages.setdefault(lang, []).append((page, meta, body, L['nav'][PAGES.index(page)]))
            nav = build_nav(L, page)
            cur = LANGS[lang]
            switch = ('      <summary title="%s" aria-label="%s — %s"><img class="flag" src="../assets/img/flags/%s.svg" width="20" height="15" alt="">'
                      '<span class="lc">%s</span></summary>\n      <ul>\n' % (L['langs'], L['langs'], cur['label'], FLAGS[lang][0], FLAGS[lang][1]))
            switch += '\n'.join('        <li><a href="../%s/%s.html" hreflang="%s" lang="%s" data-lang="%s"%s>'
                                 '<img class="flag" src="../assets/img/flags/%s.svg" width="20" height="15" alt=""><span>%s</span></a></li>'
                                 % (l, page, LL['code'], LL['code'], l, ' aria-current="true"' if l == lang else '', FLAGS[l][0], LL['label'])
                                 for l, LL in LANGS.items())
            switch += '\n      </ul>'
            alternates = '\n'.join('<link rel="alternate" hreflang="%s" href="../%s/%s.html">' % (LL['code'], l, page) for l, LL in LANGS.items())
            scripts = ''
            if 'id="corpus"' in body:
                scripts += ('<script src="../assets/js/corpus.js"></script>\n<script src="../assets/js/translations.js"></script>\n'
                            '<script src="../assets/js/corpus-c1916.js"></script>\n<script src="../assets/js/corpus-n1916.js"></script>\n'
                            '<script src="../assets/js/corpus-t1915.js"></script>\n<script src="../assets/js/corpus-f1916.js"></script>\n'
                            '<script src="../assets/js/corpus-inedits.js"></script>\n<script src="../assets/js/corpus-num1916.js"></script>\n'
                            '<script src="../assets/js/systems.js"></script>\n')
            if 'decoder' in body:
                scripts += ('<script src="../assets/js/messages.js"></script>\n<script src="../assets/js/messages-y0.js"></script>\n'
                            '<script src="../assets/js/translations.js"></script>\n')
            scripts += '<script src="../assets/js/site.js"></script>\n<script src="../assets/js/search.js"></script>'
            out = TEMPLATE.format(code=L['code'], title=html.escape(meta.get('title', L['brand'])),
                                  description=html.escape(meta.get('description', '')), alternates=alternates,
                                  icon=ICON, brand=L['brand'], nav=nav, langs=L['langs'], switch=switch,
                                  theme=L['theme'], body=body.rstrip(), footer=L['footer'], scripts=scripts,
                                  search_label=SEARCH_UI[lang]['label'], search_ph=SEARCH_UI[lang]['ph'], search_loading=SEARCH_UI[lang]['loading'], search_index='{SEARCH_INDEX}')
            built.append((lang, page, out))
    # index de recherche (un par langue), puis écriture des pages avec l'empreinte de leur index
    idx = build_indexes(search_pages)
    for lang, page, out in built:
        h = hashlib.sha256(open(idx[lang], 'rb').read()).hexdigest()[:10]
        out = out.replace('{SEARCH_INDEX}', '../assets/js/search-%s.js?v=%s' % (lang, h), 1)
        open(os.path.join(ROOT, lang, page + '.html'), 'w', encoding='utf-8').write(bust(out))
        n += 1
    print(n, 'pages générées')

if __name__ == '__main__':
    build()
