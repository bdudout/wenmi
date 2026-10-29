# Trois faits marquants des déchiffrements Wenmi (1915–1916)

> **Dossier de travail** — Claude (Opus 4.8), 29 octobre 2026, à la demande de Brice.
> Périmètre : télégrammes et lettres de 1915–1916 **uniquement**. Rien sur juin 1917 (confidentiel, non résolu).
> Pour chaque fait : le **contenu lu**, **pourquoi il compte**, **notre apport réel** (vs. ce qui était déjà connu / publié), le **statut de publication** et la **solidité** de la lecture.
> Document interne, non intégré au site (placé hors de `content/`, non poussé).

---

## Contexte commun — un corpus d'interceptions japonaises

Les trois faits proviennent du même fonds : les **copies et traductions faites par l'administration japonaise** des télégrammes et courriers des révolutionnaires chinois en exil (JACAR, série 外務省 « 特定人発着郵便物取調 »). Le Bureau des communications transmettait au Bureau des affaires politiques (ex. bordereau B4 : *秘受5708號, 25/5/1916, 田中 通信局長 → 小池 政務局長*) ; l'ordre de surveillance de la maison Seki est daté du 24/5/1916 (Shidehara).

Autrement dit : **nous re-déchiffrons aujourd'hui ce que les cryptanalystes japonais interceptaient et cassaient il y a un siècle.** C'est la toile de fond — et, en soi, le quatrième fait marquant (voir la note finale).

---

## Fait n° 1 — La mort de Cai E annoncée en code (télégramme 0496a)

**Canal** : second canal Tokyo ↔ Yunnan (« grille fermée » Y0, 17×6), opéré depuis Tokyo par **趙伸 (Zhao Shen)**, adresse *青山南町四ノ二一 関方*. Déchiffré le 11/10/2026.

**Contenu lu** (0496a) :
> 轉省議會及各報 … 蔡公‹于›八號午前二‹時›病故福岡 … 應公布全滇 竭誠哀悼 並妥籌善後及記念 … 伸

→ « Transmettre à l'assemblée provinciale et à tous les journaux : M. Cai est **mort de maladie à Fukuoka le 8 [novembre 1916] à 2 h du matin** … à publier dans tout le Yunnan ; deuil sincère ; régler les suites et la commémoration. » Signé **伸 (Shen)**.

**Pourquoi ça compte.** Cai E (蔡鍔), héros de la guerre de protection nationale (護國戰爭) contre la restauration monarchique de Yuan Shikai, meurt à Fukuoka le 8 novembre 1916. Le télégramme est l'**annonce officielle de sa mort depuis le Japon vers le Yunnan**, province d'où il avait lancé le soulèvement — avec les instructions de publication et de commémoration. Un fait historique majeur, transmis chiffré, sur son propre canal.

**Notre apport / solidité.** C'est le point le plus fort du dossier sur le plan méthodologique : **0496a a été tenu délibérément à l'écart** du calage de la clé Y0 (jamais utilisé comme témoin d'ajustement E27–E29). Déchiffré « à l'aveugle » par la clé reconstruite sur les *autres* télégrammes, il obtient **+4,62/code** (corpus 1916 : +4,23/code) et donne un texte historiquement exact que le modèle ne pouvait pas « inventer ». C'est donc à la fois une **lecture** et une **validation indépendante** de tout le canal Yunnan.

Le même canal livre un cluster cohérent : demandes d'**armes** (0416a « 滇索槍萬枝 » — le Yunnan réclame 10 000 fusils), d'**avions militaires** (« 最新軍用飛機 », un aviateur, 鈴木/Suzuki), des **emprunts** (0498a : prêt à 6–7 %, minimum 3 ans), des **médailles commémoratives** (0467a), la **formation du cabinet** (內閣成立 — cabinet Terauchi, oct. 1916).

**Statut** : **publié** — la citation de 0496a figure dans la page « Histoire » du site (5 langues). Lecture consolidée par relectures aveugles ciblées (lots W1/W2 : `hupo`→`hufo` = 時, « à 2 h du matin »).

**Sources** : `wenmi/handoff` (bloc Y0) ; `wenmi/working/c31-decodage-Y0-v6.md` ; `wenmi/working/transcription/c14-yunnan-090100.json`.

---

## Fait n° 2 — Les lettres d'amour de Sun Yat-sen à Soong Ching-ling (système « Rosamonde », B1)

**Mécanisme** : texte **anglais** chiffré par **substitution réciproque** (chaque lettre échangée avec sa paire : a↔u, b↔g, c↔s, e↔o, f↔j, h↔y, i↔r, k↔z, l↔t, m↔w, n↔v, q↔x ; d, p inchangées), découpé en groupes télégraphiques de 10 lettres ; noms propres, nombres et adresses en clair. Clé trouvée par recuit simulé contre un modèle de quadrigrammes anglais (réel ≈ −5,3/quadrigramme vs −6,5 témoin ; contrôle positif 100 %). Clé identique en 1915 et mai 1916.

**Contenu lu** (extraits) :
- **Fév.–mars 1915**, Tokyo (au nom de 頭山滿 Toyama) → Shanghai (« Rosamonde, 628 E. Yuhang Road ») :
  « I am so happy, thanks to you » · « Yes, I'll save you or die myself if fail. But you must be strong too » · « **With devout love I ask you to throw off Yung at once. If not I will surely die** … » · « Whenever you see Yung you inflict torture upon me … our souls are mingled into one. You can't escape » · « Thirsty for hearing from you. Answer. »
- **Mai 1916** : Nagasaki → Rosamonde « love and many kisses to you » ; Shanghai → Rosamonde « Safely landed … French concession … very busy now » · « Do not go to Canton. You can come here … leave it to Mr Inuzuka ».

**Pourquoi ça compte.** Ce sont des **lettres personnelles de Sun Yat-sen** à celle qu'il épouse le 25/10/1915 — pendant la **cour**, alors qu'elle hésite encore. Elles nomment un **rival, « Yung »**, que Sun la presse de rompre. Or nos télégrammes nomment Yung **dès février 1915**, soit **cinq mois avant** la lettre de Charlie Soong (3/8/1915) citée par l'historien Yang Tianshi — un détail qui devance les sources connues. Le nom chinois de Yung reste inconnu.

**Notre apport / ce qui était déjà connu.** À distinguer clairement :
- L'**identité « Rosamonde » = Soong Ching-ling (宋慶齡)** n'est **pas** notre découverte : elle est identifiée par D. Bourdeau et attestée par Zhu Jiulin (2016), où « Rosamonde » = nom de couverture **洛士文** et les codes sont tenus par Ching-ling.
- Notre apport propre est le **déchiffrement du contenu** (le mécanisme n'était pas décrit par Bourdeau) et la **mise au jour des textes eux-mêmes** — les mots de Sun.

**Statut** : **publié** (page `rosamonde.html`, 5 langues). Formulations prudentes retenues : « plus anciens messages connus échangés **directement** » (des lettres de Zhu Zhuowen des 2 et 4/2/1915 sont antérieures) ; attributions « probables » signalées ; « Yung » présenté comme « à notre connaissance ». Lecture 1915 par Claude, mai 1916 par Brice (lot B1), témoins 3/4 exacts.

**Sources** : `wenmi/working/c35/rosamonde-anglais.md` ; `cryptanalysis/c35/ns/` (clé) ; `wenmi/working/posts-rosamonde-2026-10-15.md`.

---

## Fait n° 3 — La correspondance de Huang Xing interceptée (table kana « C38 » / B4)

**Mécanisme** (B4) : lettre *« 黄克強先生鑒 »* (= « à l'attention de M. Huang Kexiang », soit **Huang Xing 黃興**), en lettres latines = **japonais romanisé**, où **3 kana codent 1 caractère** du code télégraphique chinois. Forme fermée reconstruite :
> N = 10·(A(k₁) − rang(k₃)) + rang(k₂), avec A(k₁) = 30 + 20·q (q = rang par colonnes de voyelles), コ = 10.

Vérifiée sur 14/14 ancres. La lettre, interceptée, avait été transcrite en katakana par la police japonaise (annotations : 軍務院, 撫軍, 呂公望, 蔡鍔, 李烈鈞… ⇒ lettre de mai 1916 sur le **Conseil des affaires militaires** de Zhaoqing).

**Contenu / entourage.** Huang Xing, chef militaire de la révolution de 1911, est à Tokyo (sa maison : *青山南町三ノ五三*) ; son canal Shanghai↔Tokyo (dit « Ylchang », N03/N09) et ses télégrammes au 軍務院 (ex. 25/5/1916, JACAR B03050731500) relèvent du même système. La lettre B4 émane de 林虎, 李根源 … 章士釗 (le « 哿電 » auquel Huang répond le 25/5).

**Pourquoi ça compte.** Le réseau de communication chiffré du second grand dirigeant de la révolution, et la preuve que la police japonaise le lisait déjà (bordereau 田中 → 小池).

**⚠️ Honnêteté sur l'antériorité — à ne pas surinterpréter.** Contrairement aux deux faits précédents, **ce n'est pas une primeur** :
- La **formule de la table kana a déjà été publiée par S. Tomokiyo (Cryptiana, 23/9/2026)** ;
- Le **télégramme du 25/5 a déjà été déchiffré par D. Bourdeau**.
Notre travail est une **redécouverte indépendante** (reconstruction de la table sans la solution de Tomokiyo, puis lecture d'autres pièces du même système) et la **relecture de la lettre B4**. C'est solide cryptanalytiquement, mais **ce fait pèse moins** comme « secret historique » que les faits 1 et 2. La table C38 **n'est pas publiée de notre côté**, précisément à cause de cette antériorité.

**Statut** : Y30 (30/5, Shanghai → Ylchang) publié en lecture lacunaire ; B4 **non relue à l'aveugle, non publiée** ; table C38 non publiée (antériorité Tomokiyo).

**Sources** : `wenmi/working/c38/kana-b4.md` ; `cryptanalysis/c35/hx0525/` ; `cryptanalysis/c121/README.md`.

---

## Note finale — le 4ᵉ fait, et une réserve de classement

1. **Candidat n° 4, peut-être plus distinctif que le n° 3** : la **surveillance japonaise** elle-même (ordre Shidehara du 24/5/1916, circuit Bureau des communications → Affaires politiques, feuilles de cryptanalyse du 外務省). C'est **notre synthèse propre** et un fait réflexif frappant : nous rejouons un siècle plus tard le travail des services japonais. Brouillon local `wenmi/working/` — non publié. *Si l'on veut trois secrets « à nous » et vraiment inédits, il serait défendable de substituer ce fait au n° 3.*

2. **Classement révisé après vérification** : les faits **1 (Cai E)** et **2 (Rosamonde)** sont les plus solides et les plus « marquants » ; le fait **3 (Huang Xing)** est réel mais devancé par Tomokiyo/Bourdeau. À arbitrer par Brice.

### Fichiers de référence
- Journal : `wenmi/handoff` (append-only).
- Synthèses : `wenmi/working/c35/rosamonde-anglais.md`, `wenmi/working/c38/kana-b4.md`, `wenmi/working/c31-decodage-Y0-v6.md`.
- Précédent de bilan : `Veille cyber/BILAN-DECHIFFREMENTS-2026-10-23.md`.

### Règles respectées
Sources et transcriptions immuables ; aucun crib inventé ; 0406 et 0496a jamais ajustés (témoins) ; rien sur 1917 ; images DECODE jamais reproduites ; aucun envoi ni publication déclenchés par ce dossier.
