// Do OpenStreetMap ate a placa: o que website/mapa.html escreve tem de ser o que
// a pagina da placa le, com a mesma margem. Sem internet e sem browser:
//   node software/radio/tests/test_mapa.mjs
// dados/: © contribuidores do OpenStreetMap, ODbL.
import fs from 'fs'
import vm from 'vm'
const ler = p => fs.readFileSync(new URL(p, import.meta.url), 'utf8')
const bloco = (t, de, ate) => { const a = t.indexOf(de), b = t.indexOf(ate, a); if (a < 0 || b < 0) throw Error(de); return t.slice(a, b) }
const casaT = ler('../../../website/mapa.html'), placaT = ler('../pagina.h')
const casa = {}, placa = {}
vm.runInNewContext(bloco(casaT, 'const RAIO=', 'const $=') + ';Object.assign(fora,{coordenadas,pergunta,cose,cortaAnel,cortaLinha,alisa,alisaAnel,area,margem,escreve,MAX})', { fora: casa })
vm.runInNewContext(bloco(placaT, 'const K=', 'const cosO=') + bloco(placaT, 'const ABC=', '// Cada troco') +
  ';Object.assign(fora,{abre,lados,dentro,dSS,naAgua:(m,q)=>{mapa=m;return naAgua(q)}})', { fora: placa })
let total = 0, falhas = 0
const ve = (c, m, x = '') => { total++; if (!c) { falhas++; console.log('FALHA', m, x) } }
const igual = (a, b) => JSON.stringify(a) === JSON.stringify(b)

// coordenadas, como o Google Maps e as pessoas as escrevem
for (const [t, r] of [['38.7360, -9.1400', [38.736, -9.14]], ['38.7360,-9.1400', [38.736, -9.14]], ['38,7360 -9,1400', [38.736, -9.14]],
  ['38,7360; -9,1400', [38.736, -9.14]], [' 38.7 -9.1 ', [38.7, -9.1]], ['38.7360', null], ['ola', null], ['91, 0', null], ['', null], ['1 2 3', null]])
  ve(igual(casa.coordenadas(t), r), 'coordenadas ' + t, JSON.stringify(casa.coordenadas(t)))

// caminhos soltos, em qualquer ordem e sentido, dao um anel
const quad = [[0, 0], [10, 0], [10, 10], [0, 10]]
for (const l of [[[quad[0], quad[1]], [quad[2], quad[1]], [quad[2], quad[3], quad[0]]], [[quad[2], quad[3]], [quad[0], quad[3]], [quad[2], quad[1], quad[0]]]]) {
  const r = casa.cose(l); ve(r.length === 1 && r[0].length === 5 && casa.area(r[0].slice(0, -1)) === 100, 'coser', JSON.stringify(r)) }

// corte pelo quadrado
ve(casa.area(casa.cortaAnel([[-50, -50], [50, -50], [50, 50], [-50, 50]], 20)) === 1600, 'anel maior do que o mapa')
ve(casa.cortaAnel([[30, 30], [40, 30], [40, 40]], 20).length === 0, 'anel todo de fora')
{ const l = casa.cortaLinha([[-50, 0], [50, 0], [50, 5], [-50, 5]], 20)
  ve(igual(l, [[[-20, 0], [20, 0]], [[20, 5], [-20, 5]]]), 'linha que sai e volta a entrar', JSON.stringify(l)) }

// ida e volta: lago com ilha, inventado
const g = (x, y) => ({ lat: 38.736 + y / 111194.93, lon: -9.14 + x / (111194.93 * Math.cos(38.736 * Math.PI / 180)) })
const roda = (r, n, x = 0, y = 0) => Array.from({ length: n + 1 }, (_, i) => g(x + r * Math.cos(i % n / n * 2 * Math.PI), y + r * Math.sin(i % n / n * 2 * Math.PI)))
const volta = roda(200, 90), dado = { elements: [
  { type: 'relation', id: 1, tags: { natural: 'water' }, members: [{ type: 'way', ref: 2, role: 'outer', geometry: volta.slice(0, 40) }, { type: 'way', ref: 3, role: 'outer', geometry: volta.slice(39).reverse() }, { type: 'way', ref: 4, role: 'inner', geometry: roda(20, 30, 50, 0) }, { type: 'node', ref: 9, role: '' }] },
  { type: 'way', id: 4, tags: { natural: 'water' }, geometry: roda(20, 30, 50, 0) }] }
const passa = (d, c) => { const a = casa.margem(d, c, 400), e = casa.escreve(c, 400, a), m = placa.abre(e.texto); if (m) m.l = placa.lados(m); return { a, e, m } }
{ const { a, e, m } = passa(dado, [38.736, -9.14])
  ve(igual(a.map(x => x.t), ['A', 'I']), 'lago e ilha, e a ilha nao volta a ser agua', JSON.stringify(a.map(x => x.t)))
  ve(m && igual(m.o, [38.736, -9.14]) && m.r === 400, 'centro e raio')
  ve(/^[A-Za-z0-9;_-]+$/.test(e.texto), 'so letras que cabem num endereco')
  for (const [q, r] of [[[0, 0], true], [[50, 0], false], [[190, 0], true], [[210, 0], false], [[75, 0], true]]) ve(placa.naAgua(m, q) === r, 'agua em ' + q)
  const toca = (p, q) => Math.min(...m.l.map(s => placa.dSS(p, q, s[0], s[1])))
  ve(toca([0, 0], [100, 0]) === 0, 'a linha pela ilha toca em terra')
  ve(Math.abs(toca([0, 40], [100, 40]) - 20) < 1, 'ao lado dela passa a 20 m', toca([0, 40], [100, 40])) }

// mapa todo dentro de agua: os lados do quadrado nao sao margem
{ const { m } = passa({ elements: [{ type: 'way', id: 1, tags: { natural: 'water' }, geometry: roda(2000, 60) }] }, [38.736, -9.14])
  ve(m && m.l.length === 0 && placa.naAgua(m, [0, 0]), 'no meio de um lago grande nao ha margem') }

// costa aberta
{ const mar = (id, ...p) => ({ type: 'way', id, tags: { natural: 'coastline' }, geometry: p })
  const { a, m } = passa({ elements: [mar(1, g(-900, 10), g(0, 10)), mar(2, g(0, 10), g(900, 10))] }, [38.736, -9.14])
  ve(a.length === 1 && a[0].t === 'M' && m.l.length === 1, 'costa: uma linha aberta, sem fechar', JSON.stringify(a)) }

// estragos
for (const t of ['', 'SM1', 'SM2;1;1;400;AAAAA', 'SM1;38736000;-9140000;400;', 'SM1;38736000;-9140000;400;A!!', 'SM1;999999999;0;400;AAAAA', 'SM1;1;1;0;AAAA'])
  ve(placa.abre(t) === null, 'mapa estragado: ' + t)

// resposta verdadeira, e mais as que se passarem na linha de comandos: ficheiro lat lon
const reais = [['dados/montargil_overpass.json', 39.08, -8.175], ['dados/campo_grande.json', 38.7553, -9.1526]]
for (let i = 2; i + 2 < process.argv.length; i += 3) reais.push([process.argv[i], +process.argv[i + 1], +process.argv[i + 2]])
for (const [f, la, lo] of reais) {
  const d = JSON.parse(fs.existsSync(f) ? fs.readFileSync(f, 'utf8') : ler(f)), t0 = Date.now(), { a, e, m } = passa(d, [la, lo]), dt = Date.now() - t0
  ve(a.length > 0 && m && e.texto.length <= casa.MAX, f + ': cabe na placa')
  let pior = 0                                     // cada ponto da margem original continua em cima da desenhada
  if (m) for (const x of a) for (const q of x.p) if (Math.max(Math.abs(q[0]), Math.abs(q[1])) < 399) pior = Math.max(pior, Math.min(...m.l.map(s => placa.dSS(q, q, s[0], s[1]))))
  ve(pior <= e.tol + .2, f + ': margem fiel', pior)
  console.log(`    ${f.split('/').pop()}: ${a.map(x => x.t).join('')}, ${e.texto.length} letras, ${m && m.l.length} lados, desvio ${pior.toFixed(2)} m, ${dt} ms`)
}
console.log(`${total} verificacoes, ${falhas} falhas`)
process.exit(falhas ? 1 : 0)
