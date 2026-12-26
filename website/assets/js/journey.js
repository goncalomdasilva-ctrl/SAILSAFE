/* SAILSAFE — viagem de abertura.

   Uma só cena, contínua: o barco navega num mar calculado (mar.js) e o scroll
   leva a câmara pelos capítulos. O arrasto olha à volta e as fichas técnicas
   aparecem ancoradas às peças do modelo. */
import * as THREE from 'three';
import { modelo, envolvente, funde } from './modelo.js';
import { material, agua } from './materials.js';
import { Mar, NIVEL } from './mar.js';

const mede = q => { try { return matchMedia(q).matches; } catch { return false; } };
const LEVE = mede('(max-width:820px)') || mede('(pointer:coarse)');
/* quem pediu menos movimento continua a ver a cena, mas sem agitação */
const CALMO = mede('(prefers-reduced-motion: reduce)');

/* Capítulos. az/el/dist: de onde a câmara olha (az 0 = popa, 90 = bombordo,
   180 = proa); alvo: para onde olha, em metros; lado: quanto o barco se
   desvia para a direita num ecrã largo, para o texto ficar sobre a água;
   forca: 0 a 1 nos jatos; sol: azimute do sol visto do barco — muda porque
   é o barco que vira. */
export const CH = [
  { id: 'run',    dist: 2.55, az:  38, el:  9, fov: 33, alvo: [ .10, .040, 0],   lado: .150, forca: 1.00, sol:  55, spots: [] },
  { id: 'jets',   dist: 1.08, az:  20, el: 12, fov: 38, alvo: [ .42, .060, .01], lado: .170, forca: 0.90, sol:  15, spots: ['waterjet_esq', 'tubos_agua_esq'] },
  { id: 'hull',   dist: 1.45, az:  26, el: 47, fov: 33, alvo: [ .09, .085, .03], lado: .190, forca: 0.35, sol:  72, spots: ['bateria_5000_esq', 'rele_esq', 'esc_esq'] },
  { id: 'auto',   dist: 1.50, az: 146, el: 11, fov: 31, alvo: [-.02, .130, 0],   lado: .222, forca: 0.30, sol: 112, spots: ['camara', 'chave_corte_esq', 'antena_lora'] },
  { id: 'inside', dist: 0.84, az: 190, el: 50, fov: 29, alvo: [-.06, .200, 0],   lado: .210, forca: 0.00, sol: 122, spots: ['raspberry_pi_4', 'esp32_devkit', 'gps_modulo', 'bno055_imu'] }
];
/* a câmara inclui a fita até ao Raspberry Pi; o marcador quer-se na janela */
const ONDE = { camara: 'janela_camara' };
export const MARCAS = [...new Set(CH.flatMap(c => c.spots))];

/* Que peças se desenham, e quando. O que está fechado dentro do casco ou da
   caixa só conta quando se vê: é isso que deixa o palco leve. */
const TAMPA = /^(caixa_tampa|cintas_caixa)$/;
const ESCOTILHA = /^escotilha_(bateria|motor)_esq$/;
const NO_CASCO = /^(espuma|alojamento|bateria_5000|esc|rele|fusivel|cabos_casco|cabo_6_fios|motor|camisa|longarinas|reforco_popa)_(dir|esq)$/;
const NA_CAIXA = /^(tabuleiro|ponte_sensores|bateria_eletronica|conversor_5V|raspberry_pi_4|placa_ligacoes|esp32_devkit|ads1015|bno055_imu|gps_modulo|radio_lora|cabos_caixa)$/;
const grupoDe = p => NO_CASCO.test(p) ? (p.endsWith('_dir') ? null : 'casco')
  : TAMPA.test(p) ? 'tampa' : ESCOTILHA.test(p) ? 'escotilhas' : NA_CAIXA.test(p) ? 'caixa' : 'fixo';

const suave = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const mistura = (a, b, k) => a + (b - a) * k;

export class Journey {
  constructor(canvas) {
    this.canvas = canvas;
    this.t = 0; this.intro = 0; this.ch = 0; this.mix = 0; this.q = 0; this.qAlvo = 0;
    this.userAz = 0; this.userEl = 0; this.velAz = 0; this.velEl = 0;
    this.ready = false; this.active = true;
    this.onFrame = null;                                // os marcadores correm neste loop, não noutro
    this.escala = 1; this.soma = 0; this.contadas = 0;
    this._cena(); this._arrasto(); this._resize(); this._loop();
  }

  _cena() {
    const r = this.renderer = new THREE.WebGLRenderer({ canvas: this.canvas, antialias: true, powerPreference: 'high-performance' });
    r.setClearColor(0x000000, 0);
    r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1;
    r.shadowMap.enabled = true; r.shadowMap.type = LEVE ? THREE.PCFShadowMap : THREE.PCFSoftShadowMap;
    r.shadowMap.autoUpdate = false;
    this.dpr = Math.min(devicePixelRatio || 1, 1.5);     // a água é muito fina: acima disto só se paga, não se vê

    const sc = this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(33, 2, .03, 3000);
    this.mar = new Mar(r, sc, LEVE);
    sc.environment = this.mar.ambiente();
    this.ag = agua(NIVEL);
    this.canvas.addEventListener('webglcontextrestored', () => {
      this.mar.refaz(); sc.environment = this.mar.ambiente(); this._sm = null; r.shadowMap.needsUpdate = true;
    });

    /* O sol viaja com o barco: assim as sombras calculam-se uma vez e servem
       enquanto nada se abrir, em vez de se refazerem a cada imagem. */
    const b = this.boat = new THREE.Group(); sc.add(b);
    const s = this.sol = new THREE.DirectionalLight(0xffecd0, 3.0);
    s.layers.enable(1); s.castShadow = true;
    s.shadow.mapSize.set(LEVE ? 1024 : 2048, LEVE ? 1024 : 2048);
    Object.assign(s.shadow.camera, { left: -.62, right: .62, top: .55, bottom: -.55, near: .5, far: 3.5 });
    s.shadow.bias = -.0004; s.shadow.normalBias = .0035; s.shadow.radius = LEVE ? 2 : 3;
    s.target.position.set(0, .1, 0);
    b.add(s, s.target, this.mar.jato);
  }

  async load(fonte) {
    const todas = await modelo(fonte), grupos = {};
    const porPeca = {};
    for (const p of todas) {
      (porPeca[p.peca] || (porPeca[p.peca] = [])).push(p);
      const g = grupoDe(p.peca);
      if (g) ((grupos[g] || (grupos[g] = {}))[p.mat] || (grupos[g][p.mat] = [])).push(p);
    }
    this.g = {};
    const comuns = {};
    for (const [nome, mats] of Object.entries(grupos)) {
      const g = this.g[nome] = new THREE.Group();
      g.userData.mats = [];
      for (const [mat, partes] of Object.entries(mats)) {
        const proprio = nome === 'tampa' || nome === 'escotilhas';
        const m = proprio ? material(partes[0].origem, this.ag, !LEVE)
          : comuns[mat] || (comuns[mat] = material(partes[0].origem, this.ag, !LEVE));
        const o = new THREE.Mesh(funde(partes), m), e = Math.abs(partes[0].esc.x);
        o.position.copy(partes[0].pos); o.scale.setScalar(e);
        o.castShadow = mat !== 'vidro' && mat !== 'letreiros'; o.receiveShadow = true;
        o.layers.enable(1);
        g.add(o); if (proprio) g.userData.mats.push(m);
      }
      this.boat.add(g);
    }
    /* onde assenta cada marcador: no topo da peça, sem números à mão */
    this.ancora = {};
    for (const k of MARCAS) {
      const p = porPeca[ONDE[k] || k];
      if (!p) { console.warn('marcador sem peça:', k); continue; }
      const c = envolvente(p), v = c.getCenter(new THREE.Vector3());
      v.y = mistura(v.y, c.max.y, .6); this.ancora[k] = v;
    }
    this._abre(0, 0, true);
    this.ready = true;
    return true;
  }

  /* 0: fechada · 1: levantada e desvanecida */
  _abre(tampa, escotilhas, ja) {
    if (!ja && Math.abs(tampa - this.eTampa) < .002 && Math.abs(escotilhas - this.eEsc) < .002) return;
    this.eTampa = tampa; this.eEsc = escotilhas;
    const levanta = (g, e, alto) => {
      const op = 1 - suave(.25, .95, e);
      g.visible = op > .01; g.position.y = e * alto;
      g.children.forEach(o => { o.castShadow = op > .5; });
      g.userData.mats.forEach(m => {
        const t = op < .995; if (m.transparent !== t) { m.transparent = t; m.depthWrite = !t; m.needsUpdate = true; }
        m.opacity = op;
      });
    };
    levanta(this.g.tampa, tampa, .30); levanta(this.g.escotilhas, escotilhas, .22);
    this.g.casco.visible = escotilhas > .01; this.g.caixa.visible = tampa > .01;
    this.renderer.shadowMap.needsUpdate = true;
  }

  setProgress(p) {
    this.qAlvo = Math.max(0, Math.min(CH.length - 1, p));
  }

  /* posição de ecrã de uma peça, ou null se estiver atrás da câmara */
  project(k) {
    const a = this.ancora && this.ancora[k];
    if (!a) return null;
    const v = (this._pv || (this._pv = new THREE.Vector3())).copy(a).applyMatrix4(this.boat.matrixWorld).project(this.camera);
    return v.z > 1 ? null : { x: (v.x * .5 + .5) * this._w, y: (.5 - v.y * .5) * this._h };
  }

  reset() { this.userAz = this.userEl = this.velAz = this.velEl = 0; }

  _arrasto() {
    let baixo = null;
    const mv = e => {
      if (!baixo) return;
      const dx = e.clientX - baixo.x, dy = e.clientY - baixo.y;
      this.userAz -= dx * .5; this.userEl += dy * .3;
      this.velAz = -dx * 1.1; this.velEl = dy * .6;     // inércia ao largar
      baixo = { x: e.clientX, y: e.clientY };
    };
    const larga = () => { baixo = null; this.canvas.style.cursor = 'grab'; removeEventListener('pointermove', mv); };
    /* o listener de movimento só existe enquanto o dedo/rato está em baixo */
    this.canvas.addEventListener('pointerdown', e => {
      baixo = { x: e.clientX, y: e.clientY }; this.canvas.style.cursor = 'grabbing';
      addEventListener('pointermove', mv, { passive: true });
    });
    addEventListener('pointerup', larga); addEventListener('pointercancel', larga);
    addEventListener('resize', () => this._resize());
    if (window.ResizeObserver) new ResizeObserver(() => this._resize()).observe(this.canvas.parentElement);
    /* fora do ecrã não se desenha */
    try {
      new IntersectionObserver(es => { this.active = es[es.length - 1].isIntersecting; this._last = 0; }, { threshold: 0 }).observe(this.canvas);
    } catch { /* sem observador: mantém-se sempre ativo */ }
    document.addEventListener('visibilitychange', () => { this._last = 0; });
  }

  _resize() {
    const p = this.canvas.parentElement, w = p.clientWidth, h = p.clientHeight;
    if (!w || !h || (w === this._w && h === this._h && this._e === this.escala)) return;
    this._w = w; this._h = h; this._e = this.escala;
    this.renderer.setPixelRatio(this.dpr * this.escala);
    this.renderer.setSize(w, h, false);
    this.mar.tamanho(w * this.dpr * this.escala, h * this.dpr * this.escala);
    this.camera.aspect = w / h;
    /* Num ecrã largo o texto fica à esquerda e o barco no espaço que sobra;
       num ecrã ao alto o texto fica em baixo e o barco sobe. */
    const a = w / h;
    this.largo = suave(1.05, 1.7, a); this.alto = suave(.95, .60, a); this.estreito = suave(1.35, .5, a);
  }

  passo(dt) {
    this.t += dt;
    /* a roda do rato anda aos saltos; a câmara não */
    this.q += (this.qAlvo - this.q) * (1 - Math.exp(-dt * 7));
    if (Math.abs(this.qAlvo - this.q) < .0005) this.q = this.qAlvo;
    this.ch = Math.floor(this.q); this.mix = this.q - this.ch;
    if (this.intro < 1) this.intro = CALMO ? 1 : Math.min(1, this.intro + dt / 3.2);
    const e = 1 - Math.pow(1 - this.intro, 3);
    const a = CH[this.ch], b = CH[Math.min(CH.length - 1, this.ch + 1)], k = this.mix * this.mix * (3 - 2 * this.mix);
    const L = c => mistura(a[c], b[c], k), q = this.ch + this.mix;
    const sol = L('sol');
    const forca = L('forca') * (.5 + .5 * e), U = forca * 1.75 * (CALMO ? .35 : 1);

    const bx = this.bx = (1 - e) * 2.4, bal = Math.sin(this.t * .33) * forca;
    const bz = bal * .03;
    this.mar.avanca(CALMO ? dt * .4 : dt, { sol, U, forca, bx, bz });

    /* o barco assenta na vaga: sobe com a média e inclina-se com a diferença */
    const m = this.mar, H = (x, z) => m.altura(bx + x, bz + z);
    const pr = H(-.36, 0), pp = H(.36, 0), bo = H(0, .117), es = H(0, -.117);
    const g = this.boat;
    g.position.set(bx, (pr + pp + bo + es) / 4 * .85 + forca * .004, bz);
    g.rotation.set((es - bo) / .234 * -.45 + bal * .012, bal * .035, (pp - pr) / .72 * .75 - forca * .016);
    g.updateMatrixWorld();

    /* sol e sombras, no referencial do barco */
    const s = sol * Math.PI / 180;
    if (Math.abs(s - (this._s ?? 99)) > .004) {
      this._s = s;
      this.sol.position.set(Math.cos(s) * 1.62, 1.05 + .1, Math.sin(s) * 1.62);
      this.scene.environmentRotation.y = -s;
      this.renderer.shadowMap.needsUpdate = true;
    }
    if (this.ready) this._abre(suave(3.25, 3.95, q), suave(1.35, 1.9, q) * (1 - suave(2.2, 2.7, q)));

    /* câmara: ângulo do capítulo + arrasto, com inércia; fica onde a deixarem */
    const trava = Math.pow(.88, dt * 60);
    this.userAz += this.velAz * dt; this.velAz *= trava;
    this.userEl += this.velEl * dt; this.velEl *= trava;
    const el0 = L('el');
    this.userEl = Math.max(3 - el0, Math.min(62 - el0, this.userEl));
    const d0 = L('dist'), estr = this.estreito || 0;
    /* o fov é o vertical: num ecrã ao alto os lados cortam muito mais */
    const dist = d0 * (1 + estr * (.55 + .55 * suave(2.2, .8, d0))) + (1 - e) * 1.9 + Math.sin(k * Math.PI) * (this.ch === 2 || this.ch === 3 ? .35 : .1);
    const az = (L('az') + this.userAz) * Math.PI / 180, el = (el0 + this.userEl) * Math.PI / 180;
    const T = [0, 1, 2].map(i => mistura(a.alvo[i], b.alvo[i], k)), c = this.camera;
    T[0] += estr * .13 * Math.max(0, 1 - Math.max(0, q - 1));      // ao alto, abre espaço para os jatos
    const mexe = CALMO ? 0 : Math.sin(this.t * .6) * .006 + forca * .0018 * Math.sin(this.t * 9.1);
    c.fov = L('fov');
    c.position.set(bx + T[0] + dist * Math.cos(el) * Math.cos(az), Math.max(NIVEL + .055, T[1] + dist * Math.sin(el) + mexe), T[2] + dist * Math.cos(el) * Math.sin(az));
    c.lookAt(bx + T[0], T[1], T[2]);
    c.setViewOffset(this._w, this._h, -this._w * L('lado') * this.largo, this._h * .155 * this.alto, this._w, this._h);
    c.updateProjectionMatrix(); c.updateMatrixWorld();
  }

  desenha() {
    const r = this.renderer, s = this.sol.shadow, M = this.boat.matrixWorld;
    const nova = r.shadowMap.needsUpdate;
    /* o mapa de sombras é do barco: quando ele balança, leva-as consigo */
    if (!nova && this._sm) s.matrix.multiplyMatrices(this._sm, (this._inv || (this._inv = new THREE.Matrix4())).copy(M).invert());
    if (nova && this.ready) {                          // refaz-se com o barco como está
      const alvo = r.getRenderTarget(); r.setRenderTarget(this._mini || (this._mini = new THREE.WebGLRenderTarget(1, 1)));
      r.render(this.scene, this.camera); r.setRenderTarget(alvo);
      this._sm = s.matrix.clone().multiply(M);
    }
    this.mar.prepara(this.scene, this.camera, this._h * this.dpr * this.escala);
    r.render(this.scene, this.camera);
    if (this.onFrame) this.onFrame();
  }

  _loop() {
    requestAnimationFrame(() => this._loop());
    if (!this.active || document.hidden || this.parado) { this._last = 0; return; }
    const agora = performance.now(), real = this._last ? (agora - this._last) / 1000 : .016;
    const dt = Math.min(.05, real);
    this._last = agora;
    this.passo(dt); this.desenha();
    /* Se a máquina não acompanha, baixa logo a resolução para a que ela
       aguenta, em vez de deixar a página a arrastar. O custo anda com o número
       de pixels, daí a raiz. Nunca volta a subir, para não oscilar. */
    if (this.ready && !this.fixa && real < 1) {
      this.soma += real; this.contadas++;
      if (this.contadas >= 24 || this.soma > 1.2) {
        const media = this.soma / this.contadas; this.soma = this.contadas = 0;
        if (media > 1 / 42 && this.escala > .4) { this.escala = Math.max(.4, this.escala * Math.max(.6, Math.min(.92, Math.sqrt(1 / 50 / media)))); this._resize(); }
      }
    }
  }
}
