/* Carimba no index.html a versão de cada ficheiro (um resumo do conteúdo), para
   o browser nunca juntar ficheiros novos com antigos que tinha guardados.
   Correr depois de mexer em qualquer coisa de assets/:   node versao.mjs     */
import fs from 'fs';
import path from 'path';
import { createHash } from 'crypto';
const aqui = path.dirname(new URL(import.meta.url).pathname), A = p => path.join(aqui, p);
const v = p => `${p}?v=${createHash('sha256').update(fs.readFileSync(A(p))).digest('hex').slice(0, 10)}`;
const js = fs.readdirSync(A('assets/js')).filter(f => f.endsWith('.js') && f !== 'app.js').sort().map(f => 'assets/js/' + f);
let h = fs.readFileSync(A('index.html'), 'utf8');
const mapa = {
  three: './assets/vendor/three/three.module.js', 'three/addons/': './assets/vendor/three/addons/',
  ...Object.fromEntries(js.map(f => ['./' + f, './' + v(f)]))
};
h = h.replace(/<script type="importmap">[\s\S]*?<\/script>/, () => `<script type="importmap">\n${JSON.stringify({ imports: mapa }, null, 1)}\n</script>`)
  .replace(/assets\/css\/style\.css(\?v=\w+)?/, () => v('assets/css/style.css'))
  .replace(/assets\/js\/app\.js(\?v=\w+)?"/, () => v('assets/js/app.js') + '"');
fs.writeFileSync(A('index.html'), h);
console.log('versões carimbadas:', js.length + 2);
