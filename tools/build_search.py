#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Recherche plein texte du site : un index léger par langue (assets/js/search-<langue>.js), lu par assets/js/search.js.

Chaque entrée est une section de page (titre h2/h3 + texte jusqu'au titre suivant) ou une fiche de télégramme
(identifiant, expéditeur et destinataire, itinéraire, date, système, mots clés, note, texte chinois, traduction).
Les champs portent un code ; search.js en tire le palier de pertinence (titre > personnes/lieux > description > texte).
Appelé par tools/build.py ; les données des télégrammes sont lues par node (tools/search_dump.cjs).

Repli simplifié/traditionnel : tools/data/search_t2s.json (traditionnel → simplifié, caractère par caractère), complété
au besoin sous macOS par la translittération ICU « Hant-Hans » ; seules les paires utiles sont embarquées dans l'index."""
import json, os, re, html, subprocess, sys
from html.parser import HTMLParser

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
T2S_PATH = os.path.join(ROOT, 'tools', 'data', 'search_t2s.json')
DATA_LANG = {'fr': 'fr', 'en': 'en', 'zh-hans': 'zh-Hans', 'zh-hant': 'zh-Hant', 'ja': 'ja'}

# Libellés de l'interface (aussi utilisés par build.py pour le champ de l'en-tête).
UI = {
    'fr': dict(label='Rechercher sur le site', ph='Rechercher…', none='Aucun résultat', one='1 résultat', many='{n} résultats',
               more='{n} premiers affichés', loading='Chargement de l’index…', page='Page', tg='Télégramme',
               f=dict(t='dans le titre', id='identifiant', who='expéditeur / destinataire', route='itinéraire, lieux', date='date',
                      sys='système de chiffrement', desc='description', keys='mots clés', note='note', plain='texte chinois',
                      tr='traduction', text='dans le texte')),
    'en': dict(label='Search the site', ph='Search…', none='No results', one='1 result', many='{n} results',
               more='first {n} shown', loading='Loading the index…', page='Page', tg='Telegram',
               f=dict(t='in the title', id='identifier', who='sender / recipient', route='route, places', date='date',
                      sys='cipher system', desc='description', keys='key words', note='note', plain='Chinese text',
                      tr='translation', text='in the text')),
    'zh-hans': dict(label='站内搜索', ph='搜索…', none='没有结果', one='1 条结果', many='{n} 条结果',
                    more='显示前 {n} 条', loading='正在加载索引…', page='页面', tg='电报',
                    f=dict(t='标题', id='编号', who='发报人 / 收报人', route='路线、地点', date='日期',
                           sys='密码系统', desc='简介', keys='关键词', note='注释', plain='中文原文',
                           tr='译文', text='正文')),
    'zh-hant': dict(label='站內搜尋', ph='搜尋…', none='沒有結果', one='1 筆結果', many='{n} 筆結果',
                    more='顯示前 {n} 筆', loading='正在載入索引…', page='頁面', tg='電報',
                    f=dict(t='標題', id='編號', who='發報人 / 收報人', route='路線、地點', date='日期',
                           sys='密碼系統', desc='簡介', keys='關鍵詞', note='註釋', plain='中文原文',
                           tr='譯文', text='正文')),
    'ja': dict(label='サイト内検索', ph='検索…', none='該当なし', one='1 件', many='{n} 件',
               more='上位 {n} 件を表示', loading='索引を読み込み中…', page='ページ', tg='電報',
               f=dict(t='タイトル', id='番号', who='発信者・受信者', route='経路・地名', date='日付',
                      sys='暗号方式', desc='概要', keys='キーワード', note='注記', plain='漢文原文',
                      tr='訳文', text='本文')),
}

SKIP = {'script', 'style', 'svg', 'noscript'}
BLOCK = {'p', 'div', 'section', 'article', 'li', 'ul', 'ol', 'table', 'tr', 'td', 'th', 'br', 'h1', 'h2', 'h3', 'h4', 'h5',
         'figure', 'figcaption', 'blockquote', 'dd', 'dt', 'dl', 'details', 'summary', 'header', 'footer', 'nav', 'aside', 'pre', 'hr'}
WS = re.compile(r'\s+')


def clean(s):
    return WS.sub(' ', s).strip()


def strip_tags(s):
    return clean(html.unescape(re.sub(r'<[^>]+>', ' ', s or '')))


class Sections(HTMLParser):
    """Découpe un corps de page en sections : [anchor, titre, texte]. Les h2/h3 (porteurs d'un id) ouvrent une section."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.secs = [['', '', []]]
        self.skip = 0
        self.head = None   # [anchor, [texte]] pendant un titre

    def handle_starttag(self, tag, attrs):
        if tag in SKIP:
            self.skip += 1; return
        if self.skip: return
        if tag in ('h2', 'h3'):
            self.head = [dict(attrs).get('id', ''), []]
        elif tag in BLOCK:
            self._add(' ')

    def handle_startendtag(self, tag, attrs):
        if not self.skip and tag in BLOCK: self._add(' ')

    def handle_endtag(self, tag):
        if tag in SKIP:
            self.skip = max(0, self.skip - 1); return
        if self.skip: return
        if tag in ('h2', 'h3') and self.head is not None:
            anchor, txt = self.head
            self.head = None
            self.secs.append([anchor, clean(''.join(txt)), []])
        elif tag in BLOCK:
            self._add(' ')

    def handle_data(self, data):
        if not self.skip: self._add(data)

    def _add(self, s):
        (self.head[1] if self.head is not None else self.secs[-1][2]).append(s)


def page_records(page, meta, body, nav_label):
    p = Sections()
    p.feed(body)
    recs = []
    title = meta.get('title') or nav_label
    for i, (anchor, head, txt) in enumerate(p.secs):
        text = clean(''.join(txt))
        if i == 0:
            recs.append([0, page + '.html', title, '', 't', title, 'desc', meta.get('description', ''), 'text', text])
        elif head and (anchor or text):
            recs.append([0, page + '.html' + ('#' + anchor if anchor else ''), head, nav_label, 't', head, 'text', text])
    return recs


def dump_data():
    try:
        out = subprocess.run(['node', os.path.join(ROOT, 'tools', 'search_dump.cjs'), ROOT], capture_output=True, check=True)
        return json.loads(out.stdout.decode('utf-8'))
    except (OSError, subprocess.CalledProcessError) as e:
        print('build_search : données des télégrammes illisibles (node ?) :', e, file=sys.stderr)
        return None


def who_data(lang):
    src = open(os.path.join(ROOT, 'content', lang, 'telegrams.html'), encoding='utf-8').read()
    m = re.search(r'id="who-data"[^>]*>(.*?)</script>', src, re.S)
    return json.loads(m.group(1)) if m else {}


def telegram_records(lang, D):
    dl = DATA_LANG[lang]
    SY = D.get('WENMI_SYSTEMS') or {}
    ST = (SY.get('text') or {}).get(dl) or (SY.get('text') or {}).get('fr') or {}
    sysname = lambda s: (ST.get('sys', {}).get(s) or [''])[0]
    W = who_data(lang)
    recs = []
    corpora = [('CORPUS', 'WENMI_CORPUS', 'WENMI_I18N'), ('C1916', 'WENMI_C1916', 'WENMI_C1916_I18N'),
               ('N1916', 'WENMI_N1916', 'WENMI_N1916_I18N'), ('T1915', 'WENMI_T1915', 'WENMI_T1915_I18N'),
               ('F1916', 'WENMI_F1916', 'WENMI_F1916_I18N'), ('INEDITS', 'WENMI_INEDITS', 'WENMI_INEDITS_I18N'),
               ('NUM1916', 'WENMI_NUM1916', 'WENMI_NUM1916_I18N')]
    for cid, ck, ik in corpora:
        C, IX = D.get(ck), D.get(ik)
        if not C or not IX: continue
        I = IX.get(dl) or IX.get('fr')
        for m in C['messages']:
            i = m['id']
            label = m.get('label') or i
            date = (I.get('date') or {}).get(i, '')
            route = (I.get('route') or {}).get(i) or m.get('route', '')
            who = strip_tags(W.get(i) or (I.get('who') or {}).get(i, ''))
            sid = ((SY.get('map') or {}).get(cid) or {}).get(m.get('grid'))
            system = ' · '.join(x for x in [sysname(sid) if sid else '', (I.get('channel') or {}).get(m.get('grid'), '')] if x)
            R = m.get('readable')
            plain = ''.join(t[0] for t in R['toks']) if R else ''.join(m.get('chars') or [])
            if m.get('rawText') and m['rawText'] not in plain: plain += ' ' + m['rawText']
            keys = ' · '.join((m.get('fiche') or {}).get('keys') or [])
            f = ['id', label + (' ' + i if i != label else ''), 'who', who, 'route', route, 'date', date, 'sys', system,
                 'keys', keys, 'note', strip_tags((I.get('note') or {}).get(i, '')), 'plain', plain,
                 'tr', strip_tags((I.get('tr') or {}).get(i, ''))]
            # champs vides retirés
            f = [x for k in range(0, len(f), 2) if f[k + 1] for x in f[k:k + 2]]
            recs.append([1, 'telegrams.html#t' + i, label + (' · ' + date if date else ''), route] + f)
    # les messages non déchiffrés de 1917 ont leurs sections dans la page (#t0509a, #t0511) : indexés comme sections
    return recs


def is_cjk(c):
    o = ord(c)
    return 0x3400 <= o <= 0x9FFF or 0xF900 <= o <= 0xFAFF


def t2s_pairs(texts):
    """Paires traditionnel → simplifié pour les caractères présents ; table en cache dans tools/data/search_t2s.json."""
    tab = {'checked': '', 'map': {}}
    if os.path.exists(T2S_PATH):
        tab = json.load(open(T2S_PATH, encoding='utf-8'))
    chars = sorted({c for t in texts for c in t if is_cjk(c)})
    checked = set(tab['checked'])
    new = [c for c in chars if c not in checked]
    if new and sys.platform == 'darwin':
        try:
            s = ''.join(new)
            js = ('ObjC.import("Foundation");function run(a){return $.NSString.stringWithString(a[0])'
                  '.stringByApplyingTransformReverse("Hant-Hans", false).js}')
            out = subprocess.run(['osascript', '-l', 'JavaScript', '-e', js, s], capture_output=True, check=True)
            conv = out.stdout.decode('utf-8').rstrip('\n')
            if len(conv) == len(s):
                for a, b in zip(s, conv):
                    if a != b and is_cjk(b): tab['map'][a] = b
                tab['checked'] = ''.join(sorted(checked | set(new)))
                os.makedirs(os.path.dirname(T2S_PATH), exist_ok=True)
                json.dump({'checked': tab['checked'], 'map': dict(sorted(tab['map'].items()))},
                          open(T2S_PATH, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        except (OSError, subprocess.CalledProcessError) as e:
            print('build_search : table simplifié/traditionnel non complétée :', e, file=sys.stderr)
    present = set(chars)
    return ''.join(a + b for a, b in sorted(tab['map'].items()) if a in present)


def build_indexes(pages):
    """pages : {lang: [(page, meta, body, nav_label), ...]}. Écrit assets/js/search-<lang>.js ; renvoie {lang: chemin}."""
    D = dump_data()
    per_lang = {}
    for lang, items in pages.items():
        recs = []
        for page, meta, body, nav in items:
            recs += page_records(page, meta, body, nav)
        if D: recs += telegram_records(lang, D)
        per_lang[lang] = recs
    texts = [str(x) for recs in per_lang.values() for r in recs for x in r[2:]]
    fold = t2s_pairs(texts)
    paths = {}
    for lang, recs in per_lang.items():
        U = UI[lang]
        data = {'ui': {k: v for k, v in U.items() if k not in ('label', 'ph')}, 't2s': fold, 'r': recs}
        js = '// Généré par tools/build_search.py — ne pas éditer à la main.\nwindow.WENMI_SEARCH = ' + \
             json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
        path = os.path.join(ROOT, 'assets', 'js', 'search-%s.js' % lang)
        open(path, 'w', encoding='utf-8').write(js)
        paths[lang] = path
        print('index de recherche %s : %d entrées, %d ko' % (lang, len(recs), len(js.encode('utf-8')) // 1024))
    return paths


HEAD_ID = re.compile(r'<h([23])((?:\s[^>]*)?)>')


def add_heading_ids(body):
    """Donne un id stable (h-1, h-2…) aux h2/h3 qui n'en ont pas, pour que les résultats pointent sur la section."""
    n = [0]
    def rep(m):
        attrs = m.group(2) or ''
        if re.search(r'\sid\s*=', attrs): return m.group(0)
        n[0] += 1
        return '<h%s id="h-%d"%s>' % (m.group(1), n[0], attrs)
    return HEAD_ID.sub(rep, body)
