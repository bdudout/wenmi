#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bandeaux de découverte de l'accueil et « Dans la même affaire » en bas d'article (3/12/2026).

Langues : fr, zh-hans, zh-hant (les autres langues ne sont pas touchées).
- A « Ce que disent les télégrammes » : citations dans la langue d'origine, avec la traduction déjà publiée
  (article ou fiche). Remplace les deux listes de l'accueil (1915 ; avril–juin 1916).
- C « Sept chiffres sur le papier » : une image par système, déjà publiée dans l'article du système, avec sa cote.
- B « Adresses de couverture » : noms d'emprunt et adresses télégraphiques, extrait de l'article, nombre de fiches.
- F « Dans la même affaire » : cartes de l'accueil reliées à la page courante.

Chaque citation, traduction et extrait est vérifié mot pour mot contre content/<langue>/*.html ou les fiches
(assets/js/*.js) ; chaque image doit déjà être utilisée par une page de content/fr. Tout écart arrête le build.
Le bloc de l'accueil remplace le marqueur <!-- bandeaux --> de content/<langue>/index.html.
"""
import html, json, os, re, subprocess, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
LANGS = ('fr', 'zh-hans', 'zh-hant')
CODE = {'fr': 'fr', 'zh-hans': 'zh-Hans', 'zh-hant': 'zh-Hant'}
E = html.escape


def _strip(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s)))


_pages, _data = {}, None


def page_text(lang, name):
    if (lang, name) not in _pages:
        _pages[(lang, name)] = _strip(open(os.path.join(ROOT, 'content', lang, name), encoding='utf-8').read())
    return _pages[(lang, name)]


def data():
    """Objets window.* des fichiers assets/js (corpus, traductions, systèmes), évalués par node."""
    global _data
    if _data is None:
        js = ("const fs=require('fs'),vm=require('vm'),p=require('path');const c={window:{}};vm.createContext(c);"
              "const d=process.argv[1];for(const f of fs.readdirSync(d).filter(f=>/^(corpus.*|translations|systems)\\.js$/.test(f)).sort())"
              "vm.runInContext(fs.readFileSync(p.join(d,f),'utf8'),c);process.stdout.write(JSON.stringify(c.window));")
        out = subprocess.run(['node', '-e', js, os.path.join(ROOT, 'assets', 'js')], capture_output=True, text=True, check=True).stdout
        _data = json.loads(out)
    return _data


ERR = []


def P(lang, name, s):
    """s doit figurer (texte sans balises) dans content/<lang>/<name>."""
    if _strip(s) not in page_text(lang, name):
        ERR.append('absent de content/%s/%s : %s' % (lang, name, s[:80]))
    return s


def F(corpus, lang, mid, s):
    """s doit figurer dans la traduction de la fiche <mid> (lang = fr, zh-Hant, zh-Hans…)."""
    d = data()
    i18 = d['WENMI_I18N'] if corpus == 'CORPUS' else d['WENMI_%s_I18N' % corpus]
    if s not in i18[lang]['tr'].get(mid, ''):
        ERR.append('absent de la fiche %s/%s (%s) : %s' % (corpus, mid, lang, s[:80]))
    return s


def R(corpus, mid, s):
    """s doit figurer dans le texte chinois de la fiche (caractères douteux entre crochets)."""
    for m in data()['WENMI_%s' % corpus]['messages']:
        if m['id'] == mid:
            t = ''.join('[%s]' % x[0] if x[2] else x[0] for x in m['readable']['toks'])
            if s not in t:
                ERR.append('absent du texte de la fiche %s/%s : %s' % (corpus, mid, s[:80]))
            return s
    ERR.append('fiche introuvable : %s/%s' % (corpus, mid))
    return s


def img_used(path):
    for f in os.listdir(os.path.join(ROOT, 'content', 'fr')):
        if f.endswith('.html') and not f.startswith('._') and path in open(os.path.join(ROOT, 'content', 'fr', f), encoding='utf-8').read():
            return path
    ERR.append('image non publiée : ' + path)
    return path


# ----------------------------------------------------------------------- A. citations
# tr[lang] = (traduction, mention) ; None = pas de traduction (original chinois sur une page chinoise).
Q = []


def q(date, orig, olang, link, att, tr):
    Q.append(dict(date=date, orig=orig, olang=olang, link=link, att=att, tr=tr))


def ros(lang, s):
    return P(lang, 'rosamonde.html', s)


def _quotes():
    if Q:
        return
    EXF, EXZ = 'extrait de la traduction', '譯文節錄'
    q('1915-02-20', R('T1915', '1915-0220', '日要求廿一款全載美報，直以韓待我，亡無日矣'), 'zh-Hant', 'telegrams.html#t1915-0220',
      {'fr': '« Lin et autres » (林等, probablement Lin Sen) à Sun Yat-sen · New York → Tokyo',
       'zh-hant': '署名「林等」（可能是林森）致孫中山 · 紐約 → 東京', 'zh-hans': '署名「林等」（可能是林森）致孙中山 · 纽约 → 东京'},
      {'fr': (F('T1915', 'fr', '1915-0220', 'Les vingt et une demandes du Japon sont publiées en entier dans la presse américaine ; on nous traite tout bonnement comme la Corée ; notre perte est imminente.'), 'début de la traduction de la fiche')})
    q('1915-02-23', ros('fr', "Yes, I'll save you or die myself if fail. But you must b[e] strong too."), 'en', 'rosamonde.html#1915',
      {'fr': 'Sun Yat-sen à Soong Ching-ling · Tokyo → « Laisaosang »', 'zh-hant': '孫中山 → 宋慶齡 · 東京 → Laisaosang', 'zh-hans': '孙中山 → 宋庆龄 · 东京 → Laisaosang'},
      {'fr': (ros('fr', "Oui, je te sauverai, ou je mourrai moi-même si j'échoue. Mais toi aussi, tu dois être forte."), ''),
       'zh-hant': (ros('zh-hant', '是的，我會救你；若失敗，我寧可自己死去。但你也必須堅強。'), ''),
       'zh-hans': (ros('zh-hans', '是的，我会救你；若失败，我宁可自己死去。但你也必须坚强。'), '')})
    q('1915-03-07', R('T1915', '1915-0307', '[犬]塚來電悉。今劉核請款[已]無，先生處存者卽匯。'), 'zh-Hant', 'telegrams.html#t1915-0307',
      {'fr': 'Les fonds sont épuisés, M. Inuzuka sollicité · Shanghai → « Rosamonde », Tokyo',
       'zh-hant': '款已用盡，求助於犬塚 · 上海 → Rosamonde（東京）', 'zh-hans': '款已用尽，求助于犬冢 · 上海 → Rosamonde（东京）'},
      {'fr': (F('T1915', 'fr', '1915-0307', "Reçu le télégramme d'Inuzuka. Liu a fait les comptes : il n'y a plus de fonds pour les demandes. Ce que vous avez en dépôt, Monsieur, virez-le immédiatement."), 'traduction de la fiche')})
    q('1915-03-09', ros('fr', 'I am well and sound usual.'), 'en', 'rosamonde.html#1915',
      {'fr': 'Sun Yat-sen à Soong Ching-ling, contre une rumeur venue de Shanghai', 'zh-hant': '孫中山 → 宋慶齡，回應上海的傳言', 'zh-hans': '孙中山 → 宋庆龄，回应上海的传言'},
      {'fr': (ros('fr', "Je suis bien portant, solide comme d'habitude."), EXF),
       'zh-hant': (ros('zh-hant', '我一如往常，身體健康。'), EXZ), 'zh-hans': (ros('zh-hans', '我一如往常，身体健康。'), '译文节录')})
    q('1915-03-10', ros('fr', ros('zh-hant', ros('zh-hans', '上海近日有何謠言關[於]弟自[身]安寧者否？'))), 'zh-Hant', 'telegrams.html#t1915-0310',
      {'fr': 'Sun Yat-sen (signé 文), le lendemain, en code chinois · Tokyo → « Junzaburo »',
       'zh-hant': '孫中山（署名「文」），次日改用漢字電碼 · 東京 → Junzaburo', 'zh-hans': '孙中山（署名「文」），次日改用汉字电码 · 东京 → Junzaburo'},
      {'fr': (F('T1915', 'fr', '1915-0310', 'Quelles rumeurs court-il ces jours-ci à Shanghai sur ma sécurité ?'), 'début de la traduction de la fiche')})
    q('1915-03-11', ros('fr', 'Must write it at home, never do it in office, for [t]hey see.'), 'en', 'rosamonde.html#1915',
      {'fr': 'Sun Yat-sen apprend à Soong Ching-ling à chiffrer · Tokyo → « Laisaosang »', 'zh-hant': '孫中山教宋慶齡加密 · 東京 → Laisaosang', 'zh-hans': '孙中山教宋庆龄加密 · 东京 → Laisaosang'},
      {'fr': (ros('fr', 'Écris-le à la maison, jamais au bureau, car ils voient.'), EXF),
       'zh-hant': (ros('zh-hant', '務必在家裡寫，切勿在辦公室寫，因為他們會看見。'), EXZ), 'zh-hans': (ros('zh-hans', '务必在家里写，切勿在办公室写，因为他们会看见。'), '译文节录')})
    q('1915-03-15', ros('fr', 'Are you land Kobe or Yoko?'), 'en', 'rosamonde.html#1915',
      {'fr': ros('fr', 'Sun Yat-sen → Soong Ching-ling') + ' · Tokyo → « Miss Nit », paquebot Korea (radio)',
       'zh-hant': ros('zh-hant', '孫中山 → 宋慶齡') + ' · ' + ros('zh-hant', '東京 → 「Miss Nit」，「高麗號」輪船（無線電）'),
       'zh-hans': ros('zh-hans', '孙中山 → 宋庆龄') + ' · ' + ros('zh-hans', '东京 → “Miss Nit”，“高丽号”轮船（无线电）')},
      {'fr': (ros('fr', 'Débarques-tu à Kobe ou à Yokohama ?'), EXF),
       'zh-hant': (ros('zh-hant', '你在神戶還是橫濱上岸？'), EXZ), 'zh-hans': (ros('zh-hans', '你在神户还是横滨上岸？'), '译文节录')})
    q('1915-07-07', ros('fr', 'Lovesick pains torture. Be merciful. Come or free me forever.'), 'en', 'rosamonde.html#1915',
      {'fr': 'Sans doute Soong Ching-ling à Sun Yat-sen · Shanghai → « Rosamonde, Tokio »',
       'zh-hant': '很可能是宋慶齡致孫中山 · 上海 → Rosamonde, Tokio', 'zh-hans': '很可能是宋庆龄致孙中山 · 上海 → Rosamonde, Tokio'},
      {'fr': (ros('fr', "Malade d'amour, souffrances, torture. Sois clément. Viens, ou libère-moi pour toujours."), ''),
       'zh-hant': (ros('zh-hant', '相思成疾，痛楚，折磨。請發慈悲：要麼來，要麼永遠放我走。'), ''),
       'zh-hans': (ros('zh-hans', '相思成疾，痛楚，折磨。请发慈悲：要么来，要么永远放我走。'), '')})
    av = lambda l, s: P(l, 'avril1916.html', s)
    q('1916-04-24', av('fr', av('zh-hant', av('zh-hans', '唐{爲}滇代表主舉黎，且無力動盧、楊。展'))), 'zh-Hant', 'avril1916.html',
      {'fr': 'Hu Hanmin (signé 展) répond au projet de gouvernement de Sun · Shanghai → « Rosamonde »',
       'zh-hant': '胡漢民（署名「展」）回覆孫中山的組府計劃 · 上海 → Rosamonde', 'zh-hans': '胡汉民（署名「展」）回复孙中山的组府计划 · 上海 → Rosamonde'},
      {'fr': (av('fr', "« Tang [Shaoyi] représente le Yunnan et est d'avis d'élire Li [Yuanhong] ; de plus, nous n'avons pas les moyens de faire bouger Lu [Yongxiang] ni Yang [Shande]. — Zhan. »"), 'traduction de travail de l’article'),
       'zh-hant': (av('zh-hant', '「唐紹儀是雲南的代表，主張推舉黎元洪；而且我們沒有力量使盧永祥、楊善德行動。——展」'), '文章試譯（白話）'),
       'zh-hans': (av('zh-hans', '「唐绍仪是云南的代表，主张推举黎元洪；而且我们没有力量使卢永祥、杨善德行动。——展」'), '文章试译（白话）')})
    q('1916-04-30', P('fr', 'method.html', '黃鄧到日，換船赴滬。鐵城'), 'zh-Hant', 'telegrams.html#th0430',
      {'fr': 'Wu Tiecheng (signé 鐵城) annonce le retour de Huang Xing · Honolulu → Tokyo',
       'zh-hant': '吳鐵城（署名「鐵城」）報告黃興歸程 · 檀香山 → 東京', 'zh-hans': '吴铁城（署名「鐵城」）报告黄兴归程 · 檀香山 → 东京'},
      {'fr': (F('N1916', 'fr', 'h0430', 'Huang (黃, Huang Xing) et Deng (鄧) arrivent au Japon et y changent de navire pour Shanghai. — Tiecheng (鐵城, Wu Tiecheng).'), '')})
    q('1916-05-05', F('N1916', 'zh-Hant', 's0505', '帳券人請兄酌奪。文。'), 'zh-Hant', 'telegrams.html#ts0505',
      {'fr': 'Sun Yat-sen (signé 文), après une commande de billets · Shanghai → Tokyo (« Linwailuk »)',
       'zh-hant': '孫中山（署名「文」）訂印紙幣之後 · 上海 → 東京（Linwailuk）', 'zh-hans': '孙中山（署名「文」）订印纸币之后 · 上海 → 东京（Linwailuk）'},
      {'fr': (F('N1916', 'fr', 's0505', 'Pour [les responsables] des comptes et des billets, je te laisse en décider, frère. — Wen (Sun Yat-sen).'), 'fin de la traduction de la fiche')})
    q('1916-05-08', F('N1916', 'zh-Hant', 'n0508', '四日占領周村，本軍以同日攻濰縣城'), 'zh-Hant', 'telegrams.html#tn0508',
      {'fr': 'Xie Chi (signé 持) relaie Ju Zheng : la campagne du Shandong · Tokyo → Shanghai',
       'zh-hant': '謝持（署名「持」）轉居正來電：山東戰事 · 東京 → 上海', 'zh-hans': '谢持（署名「持」）转居正来电：山东战事 · 东京 → 上海'},
      {'fr': (F('N1916', 'fr', 'n0508', 'le 4, [nous avons] pris Zhoucun (周村) ; notre armée a attaqué la ville de Weixian le même jour (?)'), 'extrait de la traduction de la fiche')})
    q('1916-05-10', F('N1916', 'zh-Hant', 'n0510', '克強昨日到，避人，尚未晤。'), 'zh-Hant', 'telegrams.html#tn0510',
      {'fr': 'Xie Chi (signé 持) : Huang Xing est au Japon · Tokyo → Shanghai',
       'zh-hant': '謝持（署名「持」）：黃興抵日 · 東京 → 上海', 'zh-hans': '谢持（署名「持」）：黄兴抵日 · 东京 → 上海'},
      {'fr': (F('N1916', 'fr', 'n0510', "Keqiang (Huang Xing) est arrivé hier ; il évite les visiteurs, je ne l'ai pas encore vu."), 'début de la traduction de la fiche')})
    q('1916-05-11', P('fr', 'method.html', '聞張繼已回日，頗奇，是否？'), 'zh-Hant', 'telegrams.html#tn0511',
      {'fr': 'Tokyo → Shanghai · table « Thirtyeight », retrouvée ici', 'zh-hant': '東京 → 上海 · 「Thirtyeight」碼表，本站復原', 'zh-hans': '东京 → 上海 · 「Thirtyeight」码表，本站复原'},
      {'fr': (F('N1916', 'fr', 'n0511', "J'apprends que Zhang Ji (張繼) est rentré au Japon ; c'est très surprenant — est-ce vrai ?"), '')})
    q('1916-05-12', F('N1916', 'zh-Hant', 'n0512', '箱已交犬塚，十五日附法船來。'), 'zh-Hant', 'telegrams.html#tn0512',
      {'fr': 'Probablement Soong Ching-ling, de la maison de Sun à Harajuku · Tokyo → Shanghai · table « Thirtyeight »',
       'zh-hant': '可能是宋慶齡，從孫中山原宿住所發出 · 東京 → 上海 · 「Thirtyeight」碼表', 'zh-hans': '可能是宋庆龄，从孙中山原宿住所发出 · 东京 → 上海 · 「Thirtyeight」码表'},
      {'fr': (F('N1916', 'fr', 'n0512', 'La malle a été remise à Inuzuka (犬塚). Le 15, [je] viens par un navire français.'), 'début de la traduction de la fiche')})
    q('1916-05-15', F('N1916', 'zh-Hant', 'n0515', '今日晤克強，頗稱先生……赴滬從緩。'), 'zh-Hant', 'telegrams.html#tn0515',
      {'fr': 'Xie Chi (signé 持), après avoir vu Huang Xing · Tokyo → Shanghai',
       'zh-hant': '謝持（署名「持」）晤黃興後 · 東京 → 上海', 'zh-hans': '谢持（署名「持」）晤黄兴后 · 东京 → 上海'},
      {'fr': (F('N1916', 'fr', 'n0515', "Vu aujourd'hui Keqiang (Huang Xing) : il insiste pour que la venue de Monsieur [Sun] à Shanghai soit différée."), 'début de la traduction de la fiche')})
    sv = lambda l, s: P(l, 'surveillance.html', s)
    q('1916-05-24', sv('fr', '今般赤坂區青山南町三丁目五十三番地ニ居住セル関正義ト稱スル者ハ支那南軍側ト關係ヲ有スルモノニシテ……'), 'ja', 'surveillance.html',
      {'fr': 'Note « très secret » du vice-ministre Shidehara Kijūrō (幣原喜重郎) : la surveillance, pas un télégramme',
       'zh-hant': '外務次官幣原喜重郎的「極秘」通牒：監視文件，並非電報', 'zh-hans': '外务次官幣原喜重郎的「极秘」通牒：监视文件，并非电报'},
      {'fr': (sv('fr', '« Le nommé Seki Masayoshi (?), qui réside au 53, Aoyama Minami-chō 3-chōme, arrondissement d’Akasaka, a des liens avec le camp de l’armée du Sud chinoise… »'), 'traduction de travail de l’article ; l’article coupe lui-même la citation'),
       'zh-hant': (sv('zh-hant', '「現住赤坂區青山南町三丁目五十三號、名叫關正義（？）的人，與中國南軍方面有關係……」'), '文章試譯（白話）；原文由文章節錄'),
       'zh-hans': (sv('zh-hans', '「现住赤坂区青山南町三丁目五十三号、名叫关正义（？）的人，与中国南军方面有关系……」'), '文章试译（白话）；原文由文章节录')})
    q('1916-06-03', F('N1916', 'zh-Hant', 'n0603b', '今夜晤商田中：槍二千、砲六門，不日可運。'), 'zh-Hant', 'telegrams.html#tn0603b',
      {'fr': 'Huang Xing (signé 興) après avoir vu Tanaka · Tokyo → Shanghai · table de Huang Xing',
       'zh-hant': '黃興（署名「興」）晤田中後 · 東京 → 上海 · 黃興的碼表', 'zh-hans': '黄兴（署名「興」）晤田中后 · 东京 → 上海 · 黄兴的码表'},
      {'fr': (F('N1916', 'fr', 'n0603b', 'Ce soir, entretien avec Tanaka (田中) : 2 000 fusils et 6 canons pourront être expédiés sous peu.'), 'début de la traduction de la fiche')})
    hi = lambda l, s: P(l, 'history.html', s)
    q('1916-06-07', hi('fr', hi('zh-hant', '袁賊旣死，速定大計')), 'zh-Hant', 'telegrams.html#tn0607',
      {'fr': 'Le lendemain de la mort de Yuan Shikai · Tokyo → Shanghai', 'zh-hant': '袁世凱死後翌日 · 東京 → 上海', 'zh-hans': '袁世凯死后翌日 · 东京 → 上海'},
      {'fr': (F('N1916', 'fr', 'n0607', 'Yuan le traître est mort : arrêtez vite le grand plan.'), 'début de la traduction de la fiche')})
    xi = lambda l, s: P(l, 'ximi.html', s)
    q('1916-06', xi('fr', xi('zh-hant', '袁死。此間態度未變，候交涉有望，再電告。興。')), 'zh-Hant', 'ximi.html',
      {'fr': 'Huang Xing (signé 興) · Tokyo → Shanghai · code 乾密, lu d’après une idée de S. Tomokiyo',
       'zh-hant': '黃興（署名「興」） · 東京 → 上海 · 乾密，依 S. Tomokiyo 的構想讀出', 'zh-hans': '黄兴（署名「興」） · 东京 → 上海 · 乾密，依 S. Tomokiyo 的构想读出'},
      {'fr': (xi('fr', '« Yuan est mort. Ici, l’attitude n’a pas changé ; j’attendrai que les négociations soient en bonne voie pour télégraphier de nouveau. Xing. »'), '')})
    q('1916-07-19', hi('fr', '報傳取消日人態度遽變確否速示俾便行止伸'), 'zh-Hant', 'telegrams.html#t0416b',
      {'fr': 'Zhao Shen (signé 伸) · Tokyo → Zhaoqing (Conseil des affaires militaires) · Wenmi, grille G0',
       'zh-hant': '趙伸（署名「伸」） · 東京 → 肇慶（軍務院） · 文密，G0 表', 'zh-hans': '赵伸（署名「伸」） · 东京 → 肇庆（军务院） · 文密，G0 表'},
      {'fr': (hi('fr', "« On annonce une annulation ; l'attitude des Japonais a brusquement changé. Dites vite si c'est exact, afin que je sache quoi faire. — Shen. »"), 'traduction de l’article')})
    Q.sort(key=lambda x: x['date'])


# ---------------------------------------------------------- B. adresses de couverture
ADR = []


def _adresses():
    if ADR:
        return
    routes = [m.get('route', '') for c in ['C1916', 'F1916', 'INEDITS', 'N1916', 'NUM1916', 'T1915', 'CORPUS']
              for m in data()['WENMI_%s' % c]['messages']]
    spec = [
        # alias, motif dans le champ route (None = pas de compte), lieu, extraits {lang: (page, extrait)}, lien
        ('Rosamonde', r'Rosamond[ae]', {'fr': 'Tokyo', 'zh-hant': '東京', 'zh-hans': '东京'},
         {'fr': ('avril1916.html', "l'adresse télégraphique du foyer de Sun à Tokyo"), 'zh-hant': ('avril1916.html', '即孫中山東京寓所的電報掛號'),
          'zh-hans': ('avril1916.html', '即孙中山东京寓所的电报挂号')}, 'avril1916.html'),
        ('Junzaburo', r'Junzaburo', {'fr': 'Shanghai', 'zh-hant': '上海', 'zh-hans': '上海'},
         {'fr': ('avril1916.html', "c'est-à-dire Yamada Junzaburō, un ami japonais"), 'zh-hant': ('avril1916.html', '即日本友人山田純三郎'),
          'zh-hans': ('avril1916.html', '即日本友人山田纯三郎')}, 'avril1916.html'),
        ('Laisaosang', r'Lais?ao ?S(?:ang|ung)', {'fr': 'Shanghai', 'zh-hant': '上海', 'zh-hans': '上海'},
         {'fr': ('rosamonde.html', 'vers deux adresses de Shanghai — « Laisaosang, 445 Chaoufoong Road »'),
          'zh-hant': ('rosamonde.html', '發往上海的兩個地址——「Laisaosang, 445 Chaoufoong Road」'),
          'zh-hans': ('rosamonde.html', '发往上海的两个地址——“Laisaosang, 445 Chaoufoong Road”')}, 'rosamonde.html#1915'),
        ('頭山滿 · Reinanzaka', r'Toyama|Tōyama|Re(?:i)?nanzaka|頭山', {'fr': 'Tokyo', 'zh-hant': '東京', 'zh-hans': '东京'},
         {'fr': ('rosamonde.html', '頭山滿 (Tōyama Mitsuru, voisin et protecteur de Sun)'), 'zh-hant': ('rosamonde.html', '頭山滿（孫中山的鄰居和庇護者）'),
          'zh-hans': ('rosamonde.html', '頭山滿（头山满，孙中山的邻居和庇护者）')}, 'rosamonde1914.html'),
        ('Konglipo', r'Konglipo', {'fr': 'Manille', 'zh-hant': '馬尼拉', 'zh-hans': '马尼拉'},
         {'fr': ('method.html', 'un télégramme de Tokyo à « Konglipo » (Manille)'), 'zh-hant': ('method.html', '東京發往「Konglipo」（馬尼拉）'),
          'zh-hans': ('method.html', '东京发往“Konglipo”（马尼拉）')}, 'telegrams.html#t1915'),
        ('Kayano', r'Kayano', {'fr': 'Qingdao', 'zh-hant': '青島', 'zh-hans': '青岛'},
         {'fr': ('relecture.html', 'Aoyama → Kayano (Qingdao)'), 'zh-hant': ('history.html', '致萱野電'), 'zh-hans': ('history.html', '致萱野电')}, 'relecture.html'),
        ('Linwailuk', r'Linwailuk', {'fr': 'Tokyo', 'zh-hant': '東京', 'zh-hans': '东京'},
         {'fr': ('index.html', 'Tokyo ↔ Shanghai (Junzaburo / Linwailuk)'), 'zh-hant': ('index.html', '東京 ↔ 上海（Junzaburo／Linwailuk）'),
          'zh-hans': ('index.html', '东京 ↔ 上海（Junzaburo／Linwailuk）')}, 'telegrams.html#n1916'),
        ('Ylchang', r'Ylchang', {'fr': 'Tokyo', 'zh-hant': '東京', 'zh-hans': '东京'},
         {'fr': ('surveillance.html', 'Or ces télégrammes sont adressés à Huang Xing'), 'zh-hant': ('surveillance.html', '而這些電報是發給黃興的'),
          'zh-hans': ('surveillance.html', '而这些电报是发给黄兴的')}, 'surveillance.html'),
        # 関正雄 signe les formulaires Wenmi sans figurer dans le champ « route » : pas de compte.
        ('関正雄 (Seki Masao)', None, {'fr': 'Tokyo', 'zh-hant': '東京', 'zh-hans': '东京'},
         {'fr': ('history.html', 'la signature au bas du formulaire est celle de Seki Masao (関正雄), chez qui Zhao Shen est domicilié à Tokyo'),
          'zh-hant': ('history.html', '電報紙上以日文簽著 関正雄 三個字'), 'zh-hans': ('history.html', '电报纸上用日文签着 関正雄 三个字')}, 'history.html'),
        ('Nakayama, 109 Harajuku', r'Nakayama', {'fr': 'Tokyo', 'zh-hant': '東京', 'zh-hans': '东京'},
         {'fr': ('rosamonde.html', 'Shanghai → « Nakayama, 109 Harajuku, Tokio »'), 'zh-hant': ('rosamonde.html', '上海 →「Nakayama, 109 Harajuku, Tokio」'),
          'zh-hans': ('rosamonde.html', '上海 →「Nakayama, 109 Harajuku, Tokio」')}, 'rosamonde.html#1916'),
    ]
    for alias, rx, place, ex, link in spec:
        n = None if rx is None else sum(1 for r in routes if re.search(rx, r, re.I))
        ADR.append(dict(alias=alias, n=n, place=place, ex={l: P(l, p, s) for l, (p, s) in ex.items()}, link=link))


# --------------------------------------------------------------------- C. galerie
GAL = []


def _galerie():
    if GAL:
        return
    S = data()['WENMI_SYSTEMS']['text']

    def first(t, cut=r'(?<=[.。])\s*'):
        s = re.split(cut, _strip(t), maxsplit=1)[0]
        return re.sub(r'\s*[;；]$', ' …', s)

    def sysd(key, img, ref, link, pos):
        return dict(img=img, ref=ref, link=link, pos=pos,
                    name={l: _strip(S[CODE[l]]['sys'][key][0]) for l in LANGS},
                    line={l: first(S[CODE[l]]['sys'][key][1]) for l in LANGS})
    GAL.append(dict(img='rosamonde/B03050087600-p52-1915-02-26.jpg', ref=('B03050087600', '52'), link='rosamonde.html', pos='50% 35%',
                    name={l: _strip(S[CODE[l]]['rosamonde'][0]) for l in LANGS},
                    line={'fr': ros('fr', 'Tokyo → « Laisaosang, Shanghai », 26 février 1915, signé 頭山滿.'),
                          'zh-hant': ros('zh-hant', '東京 → 「Laisaosang, Shanghai」，1915年2月26日，署名頭山滿。'),
                          'zh-hans': ros('zh-hans', '东京 → “Laisaosang, Shanghai”，1915年2月26日，署名頭山滿。')}))
    GAL.append(dict(img='condensateur-graphies.webp', ref=None, link='relecture.html', pos='50% 20%',
                    name={l: _strip(S[CODE[l]]['groups']['condensers'][0]) for l in LANGS},
                    line={l: first(S[CODE[l]]['groups']['condensers'][1], r'(?<=[.。；;])\s*') for l in LANGS}))
    GAL.append(sysd('G0', 'jacar-B03050090000-fr0416b.jpg', ('B03050090000', '0416'), 'method.html', '50% 40%'))
    GAL.append(sysd('gongmi', 'gongmi/source-106667da0d89d991.jpg', ('B03050089300', 'N17-1'), 'gongmi.html', '50% 30%'))
    GAL.append(sysd('rongmi', 'rongmi/N14-1.jpg', ('B03050089300', 'N14-1'), 'rongmi.html', '50% 30%'))
    GAL.append(sysd('chenmi', 'chenmi/N05-1.jpg', ('B03050089200', 'N05-1'), 'chenmi.html', '50% 30%'))
    GAL.append(sysd('qianmi', 'qianmi/N09-1.jpg', ('B03050089200', 'N09-1'), 'qianmi.html', '50% 30%'))
    for g in GAL:
        img_used('../assets/img/' + g['img'])
        if g['ref'] and not any(g['ref'][0] in page_text('fr', p) for p in (g['link'], 'index.html')):
            ERR.append('cote absente de content/fr/%s : %s' % (g['link'], g['ref'][0]))


# ------------------------------------------------------------- F. dans la même affaire
AFFAIRES = [
    ['rosamonde.html', 'rosamonde1914.html', 'telegrams.html#t1915'],                                   # Rosamonde
    ['avril1916.html', 'method.html', 'telegrams.html#n1916', 'surveillance.html'],                     # Avril 1916
    ['juin1916.html', 'gongmi.html', 'rongmi.html', 'chenmi.html', 'qianmi.html', 'ximi.html', 'surveillance.html'],  # Juin 1916
    ['history.html', 'method.html', 'relecture.html', 'surveillance.html'],                              # Zhao Shen, Wenmi
]
MAX_AFF = 6


def affaire_links(page):
    href = page + '.html'
    out = []
    for grp in AFFAIRES:
        if href in grp:
            out += [h for h in grp if h != href and h not in out]
    return out[:MAX_AFF]


def card_title(lang, href):
    s = open(os.path.join(ROOT, 'content', lang, 'index.html'), encoding='utf-8').read()
    m = re.search(r'<a class="card" href="' + re.escape(href) + r'">\s*(?:<img[^>]*>)?\s*<p class="kicker">(.*?)</p>\s*<h2>(.*?)</h2>', s, re.S)
    if not m:
        ERR.append('carte introuvable : %s %s' % (lang, href))
        return '', href
    return _strip(m.group(1)), _strip(m.group(2))


# --------------------------------------------------------------------------- rendu
UI = {
    'fr': dict(
        a_t='Ce que disent les télégrammes',
        a_s='Des phrases des télégrammes déchiffrés, dans leur langue, avec la traduction du site. Crochets et accolades : lectures incertaines, comme dans les fiches.',
        b_t='Adresses de couverture',
        b_s='Les télégrammes portent rarement un vrai nom : adresses télégraphiques et noms d’emprunt, avec ce qu’en disent les articles. Le nombre : fiches du corpus chinois où le nom figure, en adresse ou en signature.',
        c_t='Sept chiffres sur le papier',
        c_s='Pour chaque système lu ici, une image prise dans son article : copies japonaises de 1915–1916 (JACAR), avec leur cote.',
        f_t='Dans la même affaire',
        n1='fiche', nn='fiches', prev='Précédent', next='Suivant',
        img='image', cond='mots relevés sur les scans JACAR',
        orig={'zh-Hant': 'chinois', 'en': 'anglais', 'ja': 'japonais'}),
    'zh-hant': dict(
        a_t='電報裡說了什麼',
        a_s='摘自已破譯電報的原文：中文、英文、日文。英文與日文附本站譯文。方括號與大括號表示存疑的讀法，與電報頁相同。',
        b_t='化名與電報掛號',
        b_s='電報很少寫真名。以下是電報掛號與化名，以及本站文章對它們的說明。數字為中文電報中以該名稱作地址或署名的封數。',
        c_t='紙上的七種密碼',
        c_s='本站已讀出的每一種密碼各一張圖，取自相關文章：1915–1916年日方抄件（JACAR），附檔號。',
        f_t='同一事件',
        n1='封', nn='封', prev='上一張', next='下一張',
        img='影像', cond='JACAR 掃描件上的手寫詞',
        orig={'zh-Hant': '中文', 'en': '英文', 'ja': '日文'}),
    'zh-hans': dict(
        a_t='电报里说了什么',
        a_s='摘自已破译电报的原文：中文、英文、日文。英文与日文附本站译文。方括号与大括号表示存疑的读法，与电报页相同。',
        b_t='化名与电报挂号',
        b_s='电报很少写真名。以下是电报挂号与化名，以及本站文章对它们的说明。数字为中文电报中以该名称作地址或署名的封数。',
        c_t='纸上的七种密码',
        c_s='本站已读出的每一种密码各一张图，取自相关文章：1915–1916年日方抄件（JACAR），附档号。',
        f_t='同一事件',
        n1='封', nn='封', prev='上一张', next='下一张',
        img='影像', cond='JACAR 扫描件上的手写词',
        orig={'zh-Hant': '中文', 'en': '英文', 'ja': '日文'}),
}


def band(bid, title, sub, cards, ui, cls=''):
    sub_html = '<p class="bd-sub">%s</p>' % E(sub) if sub else ''
    return ('<section class="bd%s" id="%s" aria-labelledby="%s-t"><div class="bd-head"><h2 id="%s-t">%s</h2>%s'
            '<div class="bd-nav"><button class="bd-prev" type="button" aria-label="%s">‹</button>'
            '<button class="bd-next" type="button" aria-label="%s">›</button></div></div>'
            '<ul class="bd-row" tabindex="0" aria-label="%s">%s</ul></section>'
            % (' ' + cls if cls else '', bid, bid, bid, E(title), sub_html, E(ui['prev']), E(ui['next']), E(title), ''.join(cards)))


def fmt_date(d, lang):
    y, *r = d.split('-')
    if lang == 'fr':
        mois = ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.']
        return (('%d ' % int(r[1])) if len(r) > 1 else '') + (mois[int(r[0]) - 1] + ' ' if r else '') + y
    return y + '年' + (('%d月' % int(r[0])) if r else '') + (('%d日' % int(r[1])) if len(r) > 1 else '')


def home_block(lang):
    _quotes(); _adresses(); _galerie()
    ui = UI[lang]
    qa = []
    for x in Q:
        tr = x['tr'].get(lang)
        if lang != 'fr' and x['olang'] == 'zh-Hant':
            tr = None   # original chinois : pas de traduction sur les pages chinoises
        elif tr is None:
            ERR.append('traduction manquante (%s) : %s' % (lang, x['orig'][:40]))
        wide = ' wide' if len(x['orig']) > 34 or (tr and len(tr[0]) > 150) else ''
        h = ('<li class="bd-card%s"><p class="bd-meta">%s · %s</p><p class="bd-o" lang="%s">%s</p>'
             % (wide, E(fmt_date(x['date'], lang)), E(ui['orig'][x['olang']]), x['olang'], E(x['orig'])))
        if tr:
            h += '<p class="bd-tr">%s%s</p>' % (E(tr[0]), (' <span class="bd-credit">(%s)</span>' % E(tr[1])) if tr[1] else '')
        else:
            h += '<p class="bd-tr"></p>'
        h += '<p class="bd-att"><a class="bd-x" href="%s">%s</a></p></li>' % (x['link'], E(x['att'][lang]))
        qa.append(h)
    gc = []
    for g in GAL:
        ref = ui['cond'] if g['ref'] is None else ('JACAR %s, %s %s' % (g['ref'][0], ui['img'], g['ref'][1]) if lang == 'fr'
                                                  else 'JACAR %s，%s %s' % (g['ref'][0], ui['img'], g['ref'][1]))
        gc.append('<li class="bd-card"><img class="bd-img" src="../assets/img/%s" alt="" loading="lazy" decoding="async" style="object-position:%s">'
                  '<p class="bd-name"><a class="bd-x" href="%s">%s</a></p><p class="bd-line">%s</p><p class="bd-credit">%s</p></li>'
                  % (g['img'], g['pos'], g['link'], E(g['name'][lang]), E(g['line'][lang]), E(ref)))
    bc = []
    for a in ADR:
        ex = ('… %s …' if lang == 'fr' else '……%s……') % a['ex'][lang]
        cnt = '' if a['n'] is None else '<p class="bd-meta"><span class="bd-n">%d</span> %s</p>' % (a['n'], E(ui['n1'] if a['n'] == 1 else ui['nn']))
        bc.append('<li class="bd-card"><p class="bd-alias"><a class="bd-x" href="%s">%s</a></p><p class="bd-place">%s</p><p class="bd-ex">%s</p>%s</li>'
                  % (a['link'], E(a['alias']), E(a['place'][lang]), E(ex), cnt))
    return ('<div class="bdx">' + band('decouvertes', ui['a_t'], ui['a_s'], qa, ui)
            + '<span id="decouvertes1915"></span>'
            + band('chiffres', ui['c_t'], ui['c_s'], gc, ui)
            + band('adresses', ui['b_t'], ui['b_s'], bc, ui) + '</div>')


def affaire_block(lang, page):
    links = affaire_links(page)
    if not links:
        return ''
    cards = []
    for href in links:
        k, t = card_title(lang, href)
        cards.append('<li class="bd-card"><p class="bd-kick">%s</p><p class="bd-name"><a class="bd-x" href="%s">%s</a></p></li>' % (E(k), href, E(t)))
    return '\n<div class="bdx bdx-aff">' + band('meme-affaire', UI[lang]['f_t'], '', cards, UI[lang], cls='bd-aff') + '</div>\n'


MARK = '<!-- bandeaux -->'


def add_bandeaux(body, lang, page):
    if lang not in LANGS:
        return body
    if page == 'index':
        if MARK not in body:
            sys.exit('bandeaux : marqueur %s absent de content/%s/index.html' % (MARK, lang))
        body = body.replace(MARK, home_block(lang), 1)
    else:
        body = body.rstrip() + affaire_block(lang, page)
    if ERR:
        sys.exit('bandeaux : écarts avec les sources\n  ' + '\n  '.join(ERR))
    return body


if __name__ == '__main__':
    for l in LANGS:
        home_block(l)
        for p in ['rosamonde', 'history', 'method', 'avril1916', 'juin1916', 'gongmi', 'surveillance']:
            affaire_block(l, p)
    if ERR:
        print('\n'.join(ERR)); sys.exit(1)
    print('OK :', len(Q), 'citations,', len(ADR), 'adresses,', len(GAL), 'images')
    for a in ADR:
        print('  %s : %s' % (a['alias'], a['n']))
