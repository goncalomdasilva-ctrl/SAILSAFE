/* SAILSAFE — visualizador 3D */
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { parte, SUBSYSTEMS } from './data.js';
import { modelo } from './modelo.js';
import { material, agua, studioEnvironment } from './materials.js';
import { aguaDeEstudio, jatosDeEstudio, NIVEL } from './mar.js';

/* Peças que fecham o barco e escondem o que está dentro. "Ver interior"
   torna-as translúcidas; a espuma e o alojamento da bateria quase somem. */
const CASCA = /^(casco|conves|escotilha|caixa_IP66|caixa_tampa|cintas_caixa|espuma|alojamento|reforco|travessa|apoios)/;
const MIOLO = /^(espuma|alojamento|reforco|caixa_tampa)/;

const SOBE = .125, RECUA = .72, ATRAS = .17;                        // vista explodida: quanto sobe o centro da imagem (m) e recua a câmara

/* Menos qualidade em ecrãs pequenos ou de toque: sombras e muitos pixels
   custam bateria. Pode ser forçado com window.__SS_MOBILE__ = true/false. */
const LEVE = (() => {
  if (typeof window.__SS_MOBILE__ !== 'undefined') return !!window.__SS_MOBILE__;
  try { return matchMedia('(max-width: 820px)').matches || matchMedia('(pointer: coarse)').matches; }
  catch { return false; }
})();

/* alfa que desce do centro para a borda (o alphaMap usa o canal verde) */
function halo() {
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d'), d = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  d.addColorStop(0, '#fff'); d.addColorStop(.28, '#ddd'); d.addColorStop(.62, '#444'); d.addColorStop(1, '#000');
  g.fillStyle = d; g.fillRect(0, 0, 256, 256);
  return new THREE.CanvasTexture(c);
}

const VISTAS = { iso: [.86, .50, .82], top: [.01, 1.42, .02], side: [.01, .17, 1.34], bow: [-1.28, .30, .02], stern: [1.32, .30, .02] };

export class Viewer {
  constructor(canvas, onSelect) {
    this.canvas = canvas; this.onSelect = onSelect;
    this.parts = [];
    this.visible = new Set(Object.keys(SUBSYSTEMS));
    this.colorBySub = false; this.xray = false; this.selected = null; this.hovered = null;
    this.explode = 0; this.ready = false; this.active = true; this.suja = 2;
    this._cena(); this._eventos(); this._resize(); this._loop();
  }

  _cena() {
    const r = this.renderer = new THREE.WebGLRenderer({ canvas: this.canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
    r.setPixelRatio(Math.min(devicePixelRatio || 1, LEVE ? 1.5 : 2));
    r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.shadowMap.autoUpdate = false;
    r.toneMapping = THREE.NeutralToneMapping; r.localClippingEnabled = true;

    const sc = this.scene = new THREE.Scene();
    sc.environment = studioEnvironment(r); sc.environmentIntensity = .62;
    this.canvas.addEventListener('webglcontextrestored', () => { sc.environment = studioEnvironment(r); this._sombras(); });
    this.camera = new THREE.PerspectiveCamera(34, 1, .02, 60);
    this.camera.position.fromArray(VISTAS.iso);

    const c = this.controls = new OrbitControls(this.camera, this.canvas);
    Object.assign(c, { enableDamping: true, dampingFactor: .075, minDistance: .22, maxDistance: 5, maxPolarAngle: Math.PI * .54, autoRotateSpeed: .8 });
    c.target.set(0, .1, 0);
    c.addEventListener('change', () => this._suja());

    const chave = new THREE.DirectionalLight(0xfff0dc, 2.1);
    chave.position.set(.75, 1.5, .8); chave.castShadow = true;
    chave.shadow.mapSize.set(LEVE ? 1024 : 2048, LEVE ? 1024 : 2048);
    Object.assign(chave.shadow.camera, { left: -.8, right: .8, top: .8, bottom: -.8, near: .1, far: 4 });
    chave.shadow.bias = -.0004; chave.shadow.normalBias = .003; chave.shadow.radius = 3;
    const contra = new THREE.DirectionalLight(0xdfeaff, .8);
    contra.position.set(-.7, .5, -1.2);
    sc.add(chave, contra);

    /* chão que se perde no fundo, sem uma borda a cortar a imagem */
    const chao = this.ground = new THREE.Mesh(new THREE.CircleGeometry(2.2, 64), new THREE.MeshStandardMaterial({ color: 0x39424b, roughness: .95, envMapIntensity: .55, transparent: true, depthWrite: false, alphaMap: halo() }));
    chao.renderOrder = -1;
    chao.rotation.x = -Math.PI / 2; chao.position.y = -.0015; chao.receiveShadow = true; sc.add(chao);

    this.agua = aguaDeEstudio(r, NIVEL); this.agua.malha.visible = false; sc.add(this.agua.malha);
    this.jatos = jatosDeEstudio(NIVEL, LEVE, chave.position); this.jatos.malha.visible = false; sc.add(this.jatos.malha);
    this.ag = agua(-9);
    /* corta pelo casco de bombordo, 1 mm ao lado do eixo: há peças que acabam mesmo em cima dele */
    this.plano = new THREE.Plane(new THREE.Vector3(0, 0, -1), .116);
  }

  _eventos() {
    this.raio = new THREE.Raycaster(); this.pt = new THREE.Vector2();
    const cv = this.canvas;
    cv.addEventListener('pointerdown', e => { this._baixo = { x: e.clientX, y: e.clientY }; });
    cv.addEventListener('pointerup', e => {
      if (this._baixo && Math.hypot(e.clientX - this._baixo.x, e.clientY - this._baixo.y) < 5 && this.ready) this.select(this._acerta(e));
      this._baixo = null;
    });
    /* passar o rato por cima: um teste por imagem chega */
    cv.addEventListener('pointermove', e => { if (e.pointerType === 'mouse' && !this._baixo) this._rato = e; });
    cv.addEventListener('pointerleave', () => { this._rato = null; this._paira(null); });
    addEventListener('resize', () => this._resize());
    if (window.ResizeObserver) new ResizeObserver(() => this._resize()).observe(cv.parentElement);
    try {
      new IntersectionObserver(es => { this.active = es[es.length - 1].isIntersecting; this._suja(); }, { threshold: 0 }).observe(cv);
    } catch { /* sem observador: mantém-se sempre ativo */ }
  }

  async load(fonte) {
    const g = this.group = new THREE.Group();
    for (const p of await modelo(fonte)) {
      const m = material(p.origem, this.ag, !LEVE), o = new THREE.Mesh(p.geo, m);
      o.position.copy(p.pos); o.scale.copy(p.esc);
      o.castShadow = p.mat !== 'vidro' && p.mat !== 'letreiros'; o.receiveShadow = true;
      const d = parte(p.peca);
      this.parts.push({
        o, m, peca: p.peca, mat: p.mat, sub: d ? d.sub : 'structure', casca: CASCA.test(p.peca), miolo: MIOLO.test(p.peca),
        casa: p.pos.clone(), vai: new THREE.Vector3().fromArray(p.afasta), mapa: m.map, vidro: m.transparent,
        corSub: new THREE.Color(SUBSYSTEMS[d ? d.sub : 'structure'].color)
      });
      o.userData.peca = p.peca; g.add(o);
    }
    this.scene.add(g);
    this.ready = true; this._pinta(); this._sombras();
    this.setView('iso', false);
    return true;
  }

  _suja() { this.suja = 2; }
  _sombras() { this.renderer.shadowMap.needsUpdate = true; this._suja(); }

  /* ---------------- seleção ---------------- */
  _acerta(e) {
    const r = this.canvas.getBoundingClientRect();
    this.pt.set((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2);
    this.raio.setFromCamera(this.pt, this.camera);
    /* o que está translúcido ou do lado cortado não tapa o que se quer tocar */
    const alvos = this.parts.filter(p => p.o.visible && !(this.xray && p.casca)).map(p => p.o);
    const h = this.raio.intersectObjects(alvos, false).find(h => !this.corte || this.plano.distanceToPoint(h.point) >= 0);
    return h ? h.object.userData.peca : null;
  }
  _paira(n) {
    if (this.hovered === n) return;
    this.hovered = n; this.canvas.style.cursor = n ? 'pointer' : 'grab'; this._pinta();
  }
  select(nome) { this.selected = nome; this._jatos(); this._pinta(); this.onSelect?.(nome); }

  _pinta() {
    for (const p of this.parts) {
      const m = p.m, sel = this.selected === p.peca;
      const op = this.selected && !sel ? (p.casca ? .05 : .14) : this.xray && p.casca && !sel ? (p.miolo ? .035 : .13) : 1;
      const mapa = this.colorBySub ? null : p.mapa, t = op < 1 || p.vidro;
      if (m.map !== mapa || m.transparent !== t) m.needsUpdate = true;
      m.map = mapa; m.transparent = t; m.opacity = op; m.depthWrite = op >= 1 && !p.vidro;
      m.color.set(this.colorBySub ? p.corSub : 0xffffff);
      m.userData.liso.value = this.colorBySub ? 1 : 0;
      m.emissive.setHex(sel ? 0x1c4a6c : this.hovered === p.peca && op === 1 ? 0x12283a : 0);
      p.o.castShadow = op === 1 && !p.vidro;
    }
    this._sombras();
  }

  /* ---------------- controlos ---------------- */
  toggleSubsystem(sub, on) {
    on ? this.visible.add(sub) : this.visible.delete(sub);
    this.parts.forEach(p => { p.o.visible = this.visible.has(p.sub); });
    if (this.selected && !this.visible.has(parte(this.selected)?.sub)) this.select(null);
    this._jatos(); this._sombras();
  }
  /* as peças afastam-se e a câmara recua o mesmo tanto, sem mudar de ângulo */
  setExplode(v) {
    const recuo = e => 1 + RECUA * e, c = this.camera.position, t = this.controls.target;
    if (this._anim) this.passo(9);
    c.sub(t).multiplyScalar(recuo(v) / recuo(this.explode));
    t.y += (v - this.explode) * SOBE; c.add(t);
    this.explode = v; this._jatos(); this.ground.position.y = -.0015 - .081 * v;
    this.parts.forEach(p => p.o.position.copy(p.casa).addScaledVector(p.vai, v)); this._sombras();
  }
  setWaterline(on) {
    if (this._anim) this.passo(9);
    const d = on === this.agua.malha.visible ? 0 : on ? ATRAS : -ATRAS;      // com água, a imagem abre para os jatos
    this.camera.position.x += d; this.controls.target.x += d;
    this.agua.malha.visible = on; this.ground.visible = !on; this.ag.uNivel.value = on ? NIVEL : -9; this._jatos(); this._suja();
  }
  /* só com água, o barco inteiro e nada em destaque */
  _jatos() { this.jatos.malha.visible = this.agua.malha.visible && this.explode < .02 && !this.selected && this.visible.has('propulsion'); }
  setSection(on) {
    this.corte = on; this.ag.uCorte.value = on ? 1 : 0;
    this.parts.forEach(p => {
      p.m.clippingPlanes = on ? [this.plano] : null;
      p.m.side = on ? THREE.DoubleSide : THREE.FrontSide; p.m.needsUpdate = true;
      /* a espuma encosta à madeira: no corte tem de ganhar sempre a mesma das duas */
      p.m.polygonOffset = on && p.mat === 'espuma'; p.m.polygonOffsetFactor = p.m.polygonOffsetUnits = -4;
    });
    if (on) this.setView('side');
    this._sombras();
  }
  setColorMode(v) { this.colorBySub = v; this._pinta(); }
  setAutoRotate(v) { this.controls.autoRotate = v; this._suja(); }
  setXray(v) { this.xray = v; this._pinta(); }

  setView(v, anima = true) {
    /* num ecrã estreito os lados cortam: afasta a câmara */
    const k = Math.max(1, 1.36 / this.camera.aspect) * (1 + RECUA * this.explode), alvo = new THREE.Vector3(0, v === 'top' ? .06 : .10, 0);
    const para = new THREE.Vector3().fromArray(VISTAS[v] || VISTAS.iso).sub(alvo).multiplyScalar(k);
    alvo.y += SOBE * this.explode; if (this.agua.malha.visible) alvo.x += ATRAS;
    para.add(alvo);
    if (!anima) { this.camera.position.copy(para); this.controls.target.copy(alvo); this._suja(); return; }
    this._anim = { de: this.camera.position.clone(), para, da: this.controls.target.clone(), alvo, t: 0 };
  }
  reset() { this.select(null); this.setExplode(0); this.setView('iso'); }

  _resize() {
    const p = this.canvas.parentElement, w = p.clientWidth, h = p.clientHeight;
    if (!w || !h) return;
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.jatos.escala(h * this.renderer.getPixelRatio() / (2 * Math.tan(this.camera.fov * Math.PI / 360)));
    this.camera.setViewOffset(w, h, 0, (this.tapado || 0) / 2, w, h);     // também refaz a projeção
    this._suja();
  }
  /* no telemóvel a ficha tapa o fundo da imagem: o barco sobe para o que sobra */
  tapa(px) { this.tapado = px; this._resize(); }

  passo(dt) {
    if (this._anim) {
      const a = this._anim; a.t = Math.min(1, a.t + dt * 1.8);
      const k = 1 - Math.pow(1 - a.t, 3);
      this.camera.position.lerpVectors(a.de, a.para, k); this.controls.target.lerpVectors(a.da, a.alvo, k);
      if (a.t >= 1) this._anim = null;
      this._suja();
    }
    if (this.agua.malha.visible) { this.agua.avanca(dt); this.jatos.avanca(dt); this._suja(); }
    if (this._rato && this.ready) { const e = this._rato; this._rato = null; this._paira(this._acerta(e)); }
    this.controls.update(dt);
  }

  _loop() {
    requestAnimationFrame(() => this._loop());
    if (!this.active || document.hidden || this.parado) { this._last = 0; return; }
    const agora = performance.now(), dt = this._last ? Math.min(.05, (agora - this._last) / 1000) : .016;
    this._last = agora;
    this.passo(dt);
    /* parado não gasta: só se desenha quando alguma coisa mudou */
    if (this.suja > 0) { this.suja--; this.renderer.render(this.scene, this.camera); }
  }
}
