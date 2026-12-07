// Lit les données des corpus (assets/js/*.js, qui affectent window.*) et les écrit en JSON sur la sortie standard.
// Appelé par tools/build_search.py : node tools/search_dump.cjs <racine du site>
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const root = process.argv[2] || path.join(__dirname, '..');
const ctx = { window: {} };
vm.createContext(ctx);
for (const f of ['corpus.js', 'translations.js', 'corpus-c1916.js', 'corpus-n1916.js', 'corpus-t1915.js',
                 'corpus-f1916.js', 'corpus-inedits.js', 'corpus-num1916.js', 'systems.js']) {
  const p = path.join(root, 'assets', 'js', f);
  if (fs.existsSync(p)) vm.runInContext(fs.readFileSync(p, 'utf8'), ctx, { filename: f });
}
const W = ctx.window, out = {};
for (const k of Object.keys(W)) if (/^WENMI_/.test(k)) out[k] = W[k];
process.stdout.write(JSON.stringify(out));
