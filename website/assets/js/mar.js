/* SAILSAFE — céu e mar.

   Tudo calculado na placa gráfica, sem uma única fotografia:
   · céu procedural a 360º (gradiente, sol, nuvens, costa ao longe). A mesma
     função pinta o fundo e o que a água reflete, por isso o horizonte bate
     sempre certo, para onde quer que se olhe;
   · ondas miúdas: uma soma de ondas com a velocidade que a física lhes dá
     (ω² = gk + σk³/ρ), refeita a cada imagem numa textura pequena que se
     repete. Lê-se a três escalas e rodada, para a repetição não se notar;
   · vaga: seis ondas maiores que mexem a malha e também o barco;
   · esteira de Kelvin calculada uma vez, pela teoria linear, para um
     catamarã deste tamanho;
   · reflexo verdadeiro do barco, desenhado ao espelho;
   · espuma e água arejada atrás dos jatos, presas à água e não ao barco. */
import * as THREE from 'three';
import { ruido } from './materials.js';

const TAU = Math.PI * 2, G = 9.81;
const SOL_ALTO = 33 * Math.PI / 180;                  // altura do sol
export const NIVEL = 0.0382;                          // calado de referência (6,2 kg)

const sorteio = s => () => (s = (s * 16807) % 2147483647) / 2147483647;

/* ------------------------------------------------------------------ céu -- */
const CEU = /* glsl */`
uniform sampler2D uRuido; uniform vec3 uSol; uniform float uT;
const vec3 HOR = vec3(.73,.83,.89), MEIO = vec3(.34,.57,.79), ZEN = vec3(.090,.27,.56);
vec3 serra(vec3 c, float a, float y, float alto, vec3 perto, vec3 longe) {       // uma linha de montes na bruma
  return mix(c, mix(longe, perto, smoothstep(0., .05, y)), smoothstep(1., -1., (y - alto) / max(fwidth(y), .0006)));
}
vec3 ceu(vec3 d, float nuvens) {
  float h = max(d.y, 0.);
  vec3 c = mix(mix(HOR, MEIO, 1. - exp(-h * 8.)), ZEN, 1. - exp(-h * 1.5));
  float s = max(dot(d, uSol), 0.), s2 = s * s, s4 = s2 * s2;
  c += vec3(1., .82, .58) * (s4 * .10 + pow(s, 40.) * .22);
  if (nuvens > 0. && h > .004) {
    vec2 q = d.xz / (h + .13);
    float a = textureLod(uRuido, q * .036 + uT * .0005, 1.).r - .5;
    float n = .5 + a * .95 + (textureLod(uRuido, q * .101 - uT * .0004 + a * .16, 1.).r - .5) * .55 + (texture2D(uRuido, q * .34 + .3 + a * .2).r - .5) * .28;
    float v = smoothstep(.46, .74, n) * smoothstep(.0, .085, h) * nuvens;
    c = mix(c, vec3(.93, .955, .98) + vec3(.12, .09, .04) * s4 - .13 * smoothstep(.68, 1., n), v * .82);
  }
  if (d.y < .06) {                                     // costa ao longe, com muita bruma
    float a = atan(d.z, d.x) * .15915494;
    float g1 = textureLod(uRuido, vec2(a * 3., .13), 0.).r - .5, g2 = textureLod(uRuido, vec2(a * 5., .77), 0.).r - .5;
    float f1 = textureLod(uRuido, vec2(a * 14., .61), 0.).r - .5, f2 = textureLod(uRuido, vec2(a * 26., .21), 0.).r - .5;
    c = mix(c, serra(c, a, d.y, .016 + g1 * .085 + f1 * .010, vec3(.47, .62, .73), HOR * .93), .85);
    c = mix(c, serra(c, a, d.y, -.002 + g2 * .060 + f2 * .010, vec3(.31, .47, .56), vec3(.55, .67, .74)), .85);
  }
  return c;
}`;
/* O mesmo céu num mapa redondo (o horizonte é a borda do disco), com níveis de
   desfoque: cada ponto da água lê daqui o que reflete em vez de refazer a conta. */
const FRAG_MAPA = /* glsl */`
${CEU} varying vec2 vU;
void main() {
  vec2 p = (vU * 2. - 1.) * 1.04; float r = dot(p, p);
  gl_FragColor = vec4(ceu(r < 1. ? vec3(2. * p.x, 1. - r, 2. * p.y) / (1. + r) : vec3(p.x, 0., p.y) / sqrt(r), .8), 1.);
}`;

/* triângulo que tapa o ecrã todo */
const TELA = new THREE.BufferGeometry();
TELA.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));

class Passe {                                          // um cálculo para uma textura
  constructor(frag, uniforms) {
    this.u = uniforms;
    const m = new THREE.Mesh(TELA, new THREE.ShaderMaterial({
      uniforms, depthTest: false, depthWrite: false, fragmentShader: frag,
      vertexShader: 'varying vec2 vU; void main() { vU = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }'
    }));
    m.frustumCulled = false;
    this.cena = new THREE.Scene(); this.cena.add(m);
    this.cam = new THREE.Camera();
  }
  corre(r, alvo) {
    const a = r.getRenderTarget();
    r.setRenderTarget(alvo); r.render(this.cena, this.cam); r.setRenderTarget(a);
  }
}

/* --------------------------------------------------------- ondas miúdas -- */
const NO = 24;                                         // ondas por camada
const DECL = .6;                                       // declive que cabe na textura
const CAMADAS = [                                      // lado (m), rodada (rad), declive médio, canais
  { L: 1.55, a: .30, k: 1.00, b: 0 },
  { L: 6.10, a: -.75, k: .62, b: 0 },
  { L: 0.47, a: 1.05, k: .80, b: 1 }
];
function espectro(n, k0, k1, abre, rms, az) {
  const v = [];
  for (let volta = 0; v.length < n && volta < 4000; volta++) {
    const k = k0 * Math.pow(k1 / k0, (v.length + az()) / n), a = (az() + az() + az() - 1.5) * abre;
    const x = Math.round(k * Math.cos(a)), z = Math.round(k * Math.sin(a));
    if ((!x && !z) || v.some(w => w.x === x && w.z === z)) continue;
    v.push({ x, z, s: Math.pow(k0 / k, .42), f: az() * TAU });           // quanto mais curta a onda, menos inclina
  }
  const q = rms * Math.sqrt(2 / v.reduce((a, w) => a + w.s * w.s, 0));
  v.forEach(w => { w.s *= q; });
  return v;
}
const FRAG_ONDAS = /* glsl */`
uniform vec4 uW[${NO * 2}]; varying vec2 vU;
vec2 declive(int o, vec2 p) {
  vec2 S = vec2(0.); float J = 1.;
  for (int i = 0; i < ${NO}; i++) { vec4 w = uW[o + i]; float f = dot(w.xy, p) * ${TAU.toFixed(6)} + w.w; S += w.xy * (inversesqrt(dot(w.xy, w.xy)) * w.z * cos(f)); J -= 1.25 * w.z * sin(f); }
  return S / max(J, .4);                               // cristas mais agudas do que as covas, como na água
}
void main() { gl_FragColor = clamp(vec4(declive(0, vU), declive(${NO}, vU)) / ${(2 * DECL).toFixed(3)} + .5, 0., 1.); }`;

/* Pequeno espelho de água para o visualizador: as mesmas ondas, num disco. */
export function aguaDeEstudio(r, nivel, raio = .95) {
  const az = sorteio(7), ondas = [espectro(NO, 2, 12, 3, .055, az), espectro(NO, 3, 20, 3, .035, az)];
  const W = Array.from({ length: NO * 2 }, () => new THREE.Vector4()), L = .8;
  const alvo = new THREE.WebGLRenderTarget(256, 256, { depthBuffer: false, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping,
    minFilter: THREE.LinearMipmapLinearFilter, generateMipmaps: true, anisotropy: 4 });
  const passe = new Passe(FRAG_ONDAS.replace(/gl_FragColor[^;]*;/, `vec2 s = declive(0, vU) + declive(${NO}, vU); gl_FragColor = vec4(normalize(vec3(-s.x, s.y, 1.)) * .5 + .5, 1.);`), { uW: { value: W } });
  const g = new THREE.CircleGeometry(raio, 72).rotateX(-Math.PI / 2), uv = g.attributes.uv, p = g.attributes.position;
  for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / L, -p.getZ(i) / L);
  const m = new THREE.MeshPhysicalMaterial({ color: 0x0f5a68, roughness: .04, normalMap: alvo.texture, normalScale: new THREE.Vector2(.8, .8),
    transparent: true, depthWrite: false, envMapIntensity: .8 });
  m.onBeforeCompile = s => {                           // desvanece na borda e vê-se através dela de cima
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vR;').replace('#include <begin_vertex>', `#include <begin_vertex>\nvR = position.xz / ${raio.toFixed(3)};`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vR;')
      .replace('#include <opaque_fragment>', 'diffuseColor.a = mix(.62, .97, pow(1. - abs(dot(normal, normalize(vViewPosition))), 2.)) * smoothstep(1., .62, length(vR));\n#include <opaque_fragment>');
  };
  const o = new THREE.Mesh(g, m); o.position.y = nivel; o.renderOrder = 10; o.receiveShadow = true;
  let t = 0;
  return { malha: o, avanca(dt) {
    t += dt;
    ondas.forEach((v, b) => v.forEach((w, i) => { const k = TAU * Math.hypot(w.x, w.z) / L; W[b * NO + i].set(w.x, w.z, w.s, (w.f - Math.sqrt(G * k + 7.4e-5 * k * k * k) * t) % TAU); }));
    passe.corre(r, alvo);
  } };
}

/* ------------------------------------------------------ esteira de Kelvin --
   Ondas que acompanham o barco: cada direção θ traz um só comprimento de onda,
   k = g / (U² cos²θ). Soma-se a proa e a popa dos dois cascos. */
const EST = { x0: -.55, x1: 6.2, z1: 2.1, U: 1.55 };
const FRAG_ESTEIRA = /* glsl */`
varying vec2 vU; uniform float uN;
void main() {
  vec2 p = vec2(mix(${EST.x0.toFixed(3)}, ${EST.x1.toFixed(3)}, vU.x), vU.y * ${EST.z1.toFixed(3)});
  float k0 = ${(G / EST.U / EST.U).toFixed(4)}; vec3 r = vec3(0.);
  for (float i = 0.; i < uN; i++) {
    float t = mix(-1.42, 1.42, (i + .5) / uN), c = cos(t), s = sin(t), k = k0 / (c * c);
    float a = exp(-k * .030) / c * sin(k * c * .055 + .35) * 2. / uN;
    vec2 d = vec2(c, s);
    for (int j = 0; j < 4; j++) {
      vec2 o = vec2(j < 2 ? -.33 : .41, (j & 1) == 0 ? .117 : -.117);
      float x = p.x - o.x, f = k * dot(p - o, d), e = a * (j < 2 ? 1. : -.72) * smoothstep(-.02, .22, x);
      r += e * vec3(k * d * cos(f), sin(f));
    }
  }
  float some = smoothstep(1., .82, vU.x) * smoothstep(1., .82, vU.y);
  gl_FragColor = clamp(vec4(r.xy * .020, r.z * .040, 0.) * some / ${(2 * DECL).toFixed(3)} + .5, 0., 1.);
}`;

/* --------------------------------------------------------------- a água -- */
const COMUM = /* glsl */`
#define NG 6
uniform vec4 uG[NG]; uniform float uNivel, uForca, uT; uniform vec3 uBarco; uniform sampler2D uEsteira;
float casco(vec2 q) {                                  // distância à linha de água do casco mais próximo
  vec2 h = vec2(q.x, abs(abs(q.y) - .117));
  float corpo = max(max(h.x - .3965, -.2075 - h.x), h.y - .058);
  return min(corpo, max(dot(h - vec2(-.4075, .003), vec2(-.2652, .9642)), h.x + .2075));
}
float sombra(vec2 q, vec2 s) {                         // o barco tapa o sol: s = deslocamento por metro de altura
  float a = min(casco(q + s * .045), casco(q + s * .105)); vec2 c = abs(q + s * .19 - vec2(-.066, 0.)) - vec2(.095, .075);
  vec2 t = abs(vec2(abs(q.x + s.x * .13 + .055) - .115, q.y + s.y * .13)) - vec2(.014, .165);
  return smoothstep(.022, -.012, min(min(a, max(c.x, c.y)), max(t.x, t.y)));
}
vec4 esteira(vec2 q, float lod) {
  vec2 u = vec2((q.x - ${EST.x0.toFixed(3)}) / ${(EST.x1 - EST.x0).toFixed(3)}, abs(q.y) / ${EST.z1.toFixed(3)});
  if (u.x < 0. || u.x > 1. || u.y > 1.) return vec4(0.);
  vec4 r = (lod < 0. ? texture2D(uEsteira, u) : textureLod(uEsteira, u, lod)) - .5;
  r.y *= sign(q.y);
  return r * ${(2 * DECL).toFixed(3)} * uForca;
}
uniform sampler2D uRuido; uniform float uCaminho;
/* água branca atrás dos jatos: quanto há em cada ponto, e o relevo que ferve
   nela. A textura vai presa à água e esticada no sentido do barco. */
float larg(float sp) { return .040 + .105 * pow(sp, .72); }
float jatos(vec2 q) {
  float s = q.x - .40, sp = max(s, 0.), g = (abs(q.y) - .117) / larg(sp);
  return exp(-g * g) * exp(-sp * .50) * smoothstep(-.03, .02, s) * mix(.34, 1., smoothstep(.10, .27, s)) * uForca;     // cheia só onde o jato cai
}
vec2 presa(vec2 q) { return vec2((q.x + uCaminho) * .42, q.y) / .62; }
float ferve(vec2 q, float lod) {
  vec2 w = presa(q); float t = uT * .35;
  return textureLod(uRuido, w * .55 + vec2(t * .21, t * .13), lod).r + textureLod(uRuido, w * 1.15 - vec2(t * .17, t * .23), lod).r * .6 - .8;
}
float cova(vec2 q) {                                   // atrás da popa a água abre, e logo a seguir levanta-se
  float s = q.x - .40, l = (abs(q.y) - .117) / (.052 + .05 * max(s, 0.));
  float a = (s - .10) / .13, b = (s - .60) / .24;       // nada de pow() com base negativa: há placas que não o aceitam
  return uForca * exp(-l * l) * (-.044 * exp(-a * a) + .020 * exp(-b * b));
}
/* o jato: sai do bocal (medido no modelo) e cai como qualquer água atirada */
const vec3 BOCAL = vec3(.5005, .020, .117);
vec3 vJato() { return vec3(3.3, .74, 0.) * sqrt(max(uForca, .02)); }
vec3 noJato(float t, float lado) { return vec3(BOCAL.xy, BOCAL.z * lado) + vJato() * t - vec3(0., 4.9 * t * t, 0.); }`;
const VERT_AGUA = /* glsl */`
${COMUM}
uniform mat4 uInv; uniform vec3 uOlho;
varying vec3 vP; varying vec2 vS;
void main() {
  /* a malha é uma grelha no ecrã projetada na água: fica sempre fina ao pé
     de quem olha e chega ao horizonte sem costura */
  float x = position.x * 2.5 - 1.25;
  vec4 a = uInv * vec4(x, -1.7, 1., 1.), b = uInv * vec4(x, 1.25, 1., 1.);
  vec3 da = a.xyz / a.w - uOlho, db = b.xyz / b.w - uOlho;
  float t = da.y >= 0. ? 0. : db.y < 0. ? 1. : da.y / (da.y - db.y);
  vec3 d = mix(da, db, t * position.y);
  vec2 v = d.xz * ((uNivel - uOlho.y) / min(d.y, -1e-5 * length(d)));
  float L = length(v);
  v *= min(1., 1500. / L);
  vec2 p = uOlho.xz + v, q = p - uBarco.xy;
  float h = 0., some = 1. / (1. + L * L * .0016); vec2 S = vec2(0.);
  for (int i = 0; i < NG; i++) { vec4 w = uG[i]; float f = dot(w.xy, p) + w.w; h += w.z * sin(f); S += w.xy * w.z * cos(f); }
  h *= some; S *= some;
  if (L < 9.) h += esteira(q, 1.).z + cova(q) + jatos(q) * ferve(q, 1.) * .045;
  vP = vec3(p.x, uNivel + h, p.y); vS = S;
  gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.);
}`;
const FRAG_AGUA = /* glsl */`
${COMUM}
uniform sampler2D uOndas, uReflexo, uCeu; uniform vec3 uSol; uniform mat4 uMR; uniform vec3 uOlho; uniform mat2 uRumo;
uniform mat2 uA[3]; uniform vec2 uO[3]; uniform vec3 uK; uniform float uTemReflexo;
varying vec3 vP; varying vec2 vS;
const vec3 FUNDA = vec3(.010, .085, .110), CLARA = vec3(.020, .150, .165);       // cor da água
vec3 ceu(vec3 d, float nivel) { return textureLod(uCeu, d.xz / (1. + d.y) * .480769 + .5, nivel).rgb; }
const float VAR = .0150;                               // variância dos declives de todas as ondas miúdas
/* leitura suave de perto: a interpolação normal deixa ver a grelha da textura */
vec4 onda(vec2 p, float peg) {
  vec4 a = texture2D(uOndas, p); if (peg > .62) return a;
  float n = float(textureSize(uOndas, 0).x); vec2 q = p * n - .5, i = floor(q), f = q - i, f2 = f * f, f3 = f2 * f;
  vec2 w0 = (1. - f) * (1. - f) * (1. - f) / 6., w1 = (4. - 6. * f2 + 3. * f3) / 6., w3 = f3 / 6., w2 = 1. - w0 - w1 - w3;
  vec2 g0 = w0 + w1, g1 = w2 + w3, h0 = (i - .5 + w1 / g0) / n, h1 = (i + 1.5 + w3 / g1) / n;
  vec4 b = g0.y * (g0.x * textureLod(uOndas, h0, 0.) + g1.x * textureLod(uOndas, vec2(h1.x, h0.y), 0.))
         + g1.y * (g0.x * textureLod(uOndas, vec2(h0.x, h1.y), 0.) + g1.x * textureLod(uOndas, h1, 0.));
  return mix(b, a, smoothstep(.34, .62, peg));
}
void main() {
  vec3 V = uOlho - vP; float dist = length(V); V /= dist;
  vec2 q = vP.xz - uBarco.xy;
  /* --- declive da superfície --- */
  vec2 S = vS;
  vec2 fx = dFdx(vP.xz), fy = dFdy(vP.xz); float peg = sqrt(max(length(fx) * length(fy), 1e-9));      // metros por pixel
  float tx = float(textureSize(uOndas, 0).x);
  vec4 o0 = onda(uA[0] * vP.xz + uO[0], peg * tx / 1.55), o1 = texture2D(uOndas, uA[1] * vP.xz + uO[1]), o2 = onda(uA[2] * vP.xz + uO[2], peg * tx / .47);
  float d = casco(q), perto = smoothstep(4., .7, dist);
  if (d < -.004) discard;                              // dentro do casco não há água
  /* esteira e zona dos jatos */
  float s = q.x - .40, l = abs(q.y) - .117, sp = max(s, 0.);
  float jato = 0., ar = 0.;
  if (s > -.03) { float g = l / (larg(sp) * 1.7); jato = jatos(q); ar = exp(-g * g) * exp(-sp * .20) * smoothstep(-.03, .05, s) * uForca; }
  float agita = 1. + 1.6 * ar;
  S += (o0.xy - .5) * uA[0] * uK.x + (o1.xy - .5) * uA[1] * uK.y + ((o2.zw - .5) * uA[2] * uK.z) * agita;
  S += esteira(q, -1.).xy;
  /* --- espuma --- */
  float cobre = 0., risco = 0.;
  float proa = q.x + .405, pp = max(proa, 0.);
  if (uForca > .02 && dist < 40.) {
    /* bigodes: duas cristas de cada casco, a abrir para trás */
    float meia = min(.058, .003 + pp * .275), lado = abs(l) - meia;
    float c1 = .006 + .085 * pp, b1 = (lado - c1) / (.007 + .040 * pp);
    float bigode = exp(-b1 * b1) * exp(-pp * 1.55) * smoothstep(-.01, .05, proa) * 1.25;
    float junto = exp(-max(d, 0.) * 75.) * smoothstep(-.02, .10, proa) * smoothstep(.55, .30, q.x) * .75;
    float dens = max(max(bigode, junto) * uForca * uForca, jato * (.45 + .95 * exp(-sp * 1.1)));
    dens = max(dens, ar * .34);
    if (dens > .04) {
      vec2 w = presa(q);
      /* perto dos jatos a espuma ainda corre mais do que a água: duas cópias
         desfasadas que se revezam, para nunca se esticar */
      float corre = 1.1 * exp(-sp * 1.6) * step(0., s) * uForca, c = fract(uT * 1.7), e = fract(c + .5);
      vec2 f = vec2(corre * .40, 0.);
      float renda = texture2D(uRuido, w - f * c).a;
      if (corre > .02) renda = mix(renda, texture2D(uRuido, w - f * e).a, abs(2. * c - 1.));
      float mancha = textureLod(uRuido, w * .37, 1.).r - .5, fina = texture2D(uRuido, w * vec2(2.7, 2.3) - f * c * 2.).a;
      float p = renda * .62 + mancha * .85 + fina * .20;
      cobre = smoothstep(0., .32, p - mix(.86, -.34, dens));
      risco = renda * .6 + fina * .25;
    }
  }
  vec3 n = normalize(vec3(-S.x, 1., -S.y));
  if (cobre > .01) {                                   // a espuma tem altura própria
    vec3 px = dFdx(vec3(vP.x, uNivel, vP.z)), py = dFdy(vec3(vP.x, uNivel, vP.z)), r1 = cross(py, n), r2 = cross(n, px); float det = dot(px, r1), al = (risco + .6 * cobre) * .0020 + jato * ferve(q, 0.) * .045;
    vec3 gr = sign(det) * (dFdx(al) * r1 + dFdy(al) * r2);
    n = normalize(mix(n, normalize(abs(det) * n - gr), cobre * perto));
  }
  float nv = dot(n, V);
  if (nv < .02) { n = normalize(n + V * (.02 - nv)); nv = .02; }
  /* --- o que já não se distingue ao longe conta como superfície áspera --- */
  float var = VAR * clamp(log2(peg / .004) / 9., 0., 1.) * agita + .00035;
  /* --- reflexo do céu e do barco --- */
  float sig = sqrt(var), F = .02 + .98 * pow(1. - nv, 5. * exp(-2.69 * sig)) / (1. + 22.7 * pow(sig, 1.5));
  vec3 R = reflect(-V, n); R.y = abs(R.y) + sig * 1.1; R = normalize(R);
  vec3 Rm = vec3(uRumo * R.xz, R.y).xzy;
  vec3 refl = ceu(Rm, clamp(log2(130. * sig), 0., 3.5));
  if (uTemReflexo > .5 && dist < 12.) {
    float t = clamp(d * .9 + .05, .04, .45);
    vec4 u = uMR * vec4(vP + reflect(-V, n) * t, 1.);
    if (u.w > 0.) { vec2 k = u.xy / u.w; vec4 b = texture2D(uReflexo, k, clamp(sig * 14., 0., 3.)) * step(abs(k.x - .5), .5) * step(abs(k.y - .5), .5); refl = refl * (1. - min(b.a, 1.)) + b.rgb; }
  }
  /* --- cor da água: funda, mais clara na crista contra a luz e onde há ar --- */
  vec3 Lb = vec3(uSol.xz * uRumo, uSol.y).xzy;         // o sol, no referencial do barco
  float crista = clamp((vP.y - uNivel) * 14. + .45, 0., 1.), contra = pow(max(dot(V.xz, -Lb.xz), 0.), 2.);
  vec3 agua = mix(FUNDA, CLARA, crista) + vec3(.02, .11, .10) * contra * crista * (1. - n.y) * 6.;
  agua *= clamp(1. + 2.4 * dot(n.xz, Lb.xz) + .8 * dot(n.xz, V.xz), .5, 2.);      // cada onda deixa entrar mais ou menos sol
  float sm = dot(q, q) < .95 ? sombra(q, Lb.xz / Lb.y) : 0.;
  agua *= (.62 + .38 * smoothstep(-.02, .14, d)) * (1. - .42 * sm);
  agua = mix(agua, vec3(.23, .47, .48), clamp(ar * .75 + jato * .3, 0., .8));
  vec3 c = mix(agua, refl, F);
  /* --- brilho do sol --- */
  vec3 H = normalize(Lb + V); float nh = max(dot(n, H), 1e-3), c2 = nh * nh, ve = var + .0016;
  float D = exp(-(1. - c2) / (c2 * 2. * ve)) / (6.2832 * ve * c2 * c2);
  c += vec3(3.1, 2.85, 2.45) * min(D * (.02 + .98 * pow(1. - max(dot(Lb, H), 0.), 5.)) / (4. * max(nv, .06)), 9.) * (1. - cobre);
  /* --- espuma por cima --- */
  vec3 branca = vec3(.50, .56, .61) * (.72 + .28 * n.y) + vec3(.62, .58, .50) * max(dot(n, Lb), 0.) * (1. - .85 * sm);
  c = mix(c, branca * (.74 + .42 * risco), cobre * .96);
  /* --- bruma ao longe --- */
  if (dist > 18.) c = mix(c, ceu(vec3(uRumo * normalize(-V.xz), .004).xzy, 0.) * .96, 1. - exp(-dist * dist / 60000.));
  /* junto ao casco deixa ver a parte que está dentro de água */
  float ve_se = (1. - F) * smoothstep(.20, .03, d) * (1. - cobre) * .75 * step(dist, 6.);
  gl_FragColor = vec4(c, 1. - ve_se);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

/* ---------------------------------------------------------- água dos jatos --
   Dois tubos por bocal, um dentro do outro: o fio de água e a névoa à volta.
   position = (ao longo, ângulo, lado), casca = 0 fio, 1 névoa. */
const DURA = .175;                                     // segundos de voo desenhados
const VERT_JATO = /* glsl */`
${COMUM}
attribute float casca;
varying vec3 vN, vW; varying vec2 vC; varying float vF, vK, vL;
void main() {
  float s = position.x, t = s * ${DURA.toFixed(3)}, a = position.y, lado = position.z;
  vec3 c = noJato(t, lado), T = normalize(vJato() - vec3(0., 9.8 * t, 0.)), U = normalize(vec3(-T.y, T.x, 0.));
  vec3 n = cos(a) * U + sin(a) * vec3(0., 0., 1.);
  float r = mix(.0092 + .026 * s * sqrt(s), .0110 + .050 * s, casca);
  float g = textureLod(uRuido, vec2(s * .55 - uT * 2.3 + lado * .31, a * .159 + casca * .37), 1.).r - .5;
  r *= 1. + g * (.25 + 1.3 * s);
  c.z += (textureLod(uRuido, vec2(s * .3 - uT * 1.3, lado * .27), 2.).r - .5) * .03 * s;
  vec4 w = modelMatrix * vec4(c + n * r, 1.);
  vec2 q = w.xz - uBarco.xy; float h = 0.;
  for (int i = 0; i < NG; i++) { vec4 o = uG[i]; h += o.z * sin(dot(o.xy, w.xz) + o.w); }
  vF = smoothstep(-.010, .006, w.y - uNivel - h - cova(q));   // o que já entrou na água deixa de se ver
  vN = mat3(modelMatrix) * n; vW = w.xyz; vC = vec2(s, a * .159155); vK = casca; vL = lado;
  gl_Position = projectionMatrix * viewMatrix * w;
}`;
const FRAG_JATO = /* glsl */`
uniform sampler2D uRuido; uniform float uT, uForca; uniform vec3 uSolB;
varying vec3 vN, vW; varying vec2 vC; varying float vF, vK, vL;
void main() {
  vec3 n = normalize(vN), V = normalize(cameraPosition - vW); if (dot(n, V) < 0.) discard; float nv = clamp(dot(n, V), 0., 1.), s = vC.x;
  /* riscos esticados, a correr à velocidade da água */
  vec2 w = vec2(s * .50 - uT * ${(.50 / DURA).toFixed(3)} + vL * .23, vC.y);
  float risca = texture2D(uRuido, w * vec2(1., 2.)).a, fina = texture2D(uRuido, w * vec2(2., 5.) + .37).a, m = texture2D(uRuido, w + .61).r;
  float p = risca * .55 + fina * .45, cheio = mix(1.25, .55, s) - vK * .62;
  float a = smoothstep(0., .45, p + cheio - .62 + (m - .5) * .8) * smoothstep(0., mix(.35, .85, vK), nv);
  a *= vF * (1. - smoothstep(mix(.80, .60, vK), 1., s)) * smoothstep(.04, .25, uForca) * mix(.97, .55, vK);
  if (a < .004) discard;
  float luz = max(dot(n, normalize(uSolB)) * .6 + .4, 0.);
  vec3 c = mix(vec3(.40, .60, .66), vec3(.60, .67, .72), smoothstep(.32, .74, p + s * .22)) * (.70 + .30 * n.y) + vec3(.52, .48, .41) * luz * (.30 + 1.0 * p);
  gl_FragColor = vec4(c, a);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

/* ------------------------------------------------------------- salpicos -- */
const VERT_GOTAS = /* glsl */`
${COMUM}
attribute vec4 semente; uniform float uPx; varying float vA;
float h(float x) { return fract(sin(x * 91.345) * 47453.545); }
void main() {
  float ciclo = mix(.26, .52, semente.x), n = floor(uT / ciclo + semente.w * 7.), t = fract(uT / ciclo + semente.w * 7.) * ciclo;
  float a = h(semente.y * 13. + n), b = h(semente.z * 17. + n * 1.7), c = h(semente.w * 29. + n * 2.3);
  float lado = semente.y < .5 ? -1. : 1.; vec3 p, v;
  if (semente.x > .58) {                               // soltam-se do próprio jato e seguem com ele
    float o = a * .11; p = noJato(o, lado); p.y -= uNivel; p.yz += (vec2(b, c) - .5) * (.012 + o * .30);
    v = vJato() * (.8 + .3 * c) + vec3(0., (b - .30) * .75 - 9.8 * o, (c - .5) * .8);
  } else if (semente.x > .20) {                        // nascem onde o jato cai e a água branca se levanta
    float s = a * a * .55;
    p = vec3(.70 + s, .012 + .02 * smoothstep(0., .4, s), lado * .117 + (b - .5) * (.03 + s * .16));
    v = vec3(.9 + c * 1.2, .25 + .85 * b * c, (a - .5) * .42);
  } else {                                             // das proas
    p = vec3(-.36 + a * .10, .008, lado * .117 + sign(b - .5) * (.012 + a * .03));
    v = vec3(1.1 + c * .5, .16 + .34 * c, sign(b - .5) * (.12 + .22 * a));
  }
  p += v * t * (.35 + .65 * uForca); p.y -= 4.9 * t * t;
  vA = smoothstep(0., .03, t) * smoothstep(ciclo, ciclo * .7, t) * smoothstep(-.004, .004, p.y) * smoothstep(.05, .5, uForca) * (.35 + .5 * c);
  vec4 m = viewMatrix * vec4(p + vec3(uBarco.x, uNivel, uBarco.y), 1.);
  gl_Position = projectionMatrix * m;
  gl_PointSize = clamp(uPx * mix(.0014, .0046, c * c) / -m.z, 1., 18.);
}`;
const FRAG_GOTAS = /* glsl */`
varying float vA;
void main() {
  float r = length(gl_PointCoord - .5) * 2.; if (r > 1.) discard;
  gl_FragColor = vec4(vec3(.93, .96, .98), vA * (1. - r * r));
  #include <colorspace_fragment>
}`;

const VAGA = [                                         // comprimento (m), direção (rad), altura (m)
  [4.30, -.25, .0105], [2.90, .40, .0085], [2.05, -.62, .0060], [1.45, .15, .0044], [1.05, .80, .0030], [.78, -.35, .0021]
];

/* o jato e os salpicos, com os valores (u) da cena onde entram */
function aguaDosJatos(u, leve, az) {
  /* salpicos: a posição sai da fórmula, o processador não toca em nenhuma gota */
  const ng = leve ? 420 : 1100, sem = new Float32Array(ng * 4).map(() => az()), gg = new THREE.BufferGeometry();
  gg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(ng * 3), 3));
  gg.setAttribute('semente', new THREE.BufferAttribute(sem, 4));
  const uPx = { value: 800 };
  const gotas = new THREE.Points(gg, new THREE.ShaderMaterial({
    uniforms: { ...u, uPx: uPx },
    vertexShader: VERT_GOTAS, fragmentShader: FRAG_GOTAS, transparent: true, depthWrite: false
  }));
  gotas.frustumCulled = false; gotas.renderOrder = 12;
  /* água a sair dos bocais: quem monta a cena prende-a ao barco */
  const na = leve ? 26 : 44, nr = leve ? 12 : 20, pj = [], cj = [], ij = [];
  for (const casca of [0, 1]) for (const lado of [-1, 1]) {
    const b0 = cj.length;
    for (let i = 0; i <= na; i++) for (let k = 0; k <= nr; k++) { pj.push(i / na, k / nr * TAU, lado); cj.push(casca); }
    for (let i = 0; i < na; i++) for (let k = 0; k < nr; k++) { const a = b0 + i * (nr + 1) + k, b = a + nr + 1; ij.push(a, a + 1, b, a + 1, b + 1, b); }
  }
  const gj = new THREE.BufferGeometry();
  gj.setAttribute('position', new THREE.Float32BufferAttribute(pj, 3)); gj.setAttribute('casca', new THREE.Float32BufferAttribute(cj, 1)); gj.setIndex(ij);
  const jato = new THREE.Mesh(gj, new THREE.ShaderMaterial({
    uniforms: u, vertexShader: VERT_JATO, fragmentShader: FRAG_JATO, transparent: true, depthWrite: false, side: THREE.DoubleSide
  }));
  jato.frustumCulled = false; jato.renderOrder = 11;
  return { jato, gotas, uPx };
}

/* Jatos para o visualizador: o barco está parado num espelho de água lisa. */
export function jatosDeEstudio(nivel, leve, sol) {
  const u = {
    uT: { value: 0 }, uRuido: { value: ruido() }, uForca: { value: .9 }, uNivel: { value: nivel }, uBarco: { value: new THREE.Vector3() },
    uG: { value: VAGA.map(() => new THREE.Vector4()) }, uEsteira: { value: null }, uCaminho: { value: 0 }, uSolB: { value: sol }
  }, { jato, gotas, uPx } = aguaDosJatos(u, leve, sorteio(11)), malha = new THREE.Group();
  malha.add(jato, gotas);
  return { malha, avanca(dt) { u.uT.value += dt; }, escala(px) { uPx.value = px; } };
}

export class Mar {
  /* leve: caminho para telemóvel (menos resolução nos cálculos auxiliares) */
  constructor(renderer, cena, leve) {
    this.r = renderer; this.leve = leve; this.t = 40;
    this.pos = [0, 0]; this.rumo = 0; this.imagem = 0;
    const az = sorteio(20261226);
    const meio = renderer.extensions.has('EXT_color_buffer_float') || renderer.extensions.has('EXT_color_buffer_half_float');
    const alvo = (w, h, rep, mips = true, fino = true) => {
      const t = new THREE.WebGLRenderTarget(w, h, {
        type: fino && meio ? THREE.HalfFloatType : THREE.UnsignedByteType, depthBuffer: false,
        wrapS: rep ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping, wrapT: rep ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping,
        magFilter: THREE.LinearFilter, minFilter: mips ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter,
        generateMipmaps: mips, anisotropy: mips ? Math.min(2, renderer.capabilities.getMaxAnisotropy()) : 1
      });
      return t;
    };
    /* ondas miúdas */
    this.ondas = [espectro(NO, 2, 32, 1.25, .080, az), espectro(NO, 3, 28, 2.1, .070, az)];
    this.W = Array.from({ length: NO * 2 }, () => new THREE.Vector4());
    this.tOndas = alvo(leve ? 128 : 256, leve ? 128 : 256, true, true, false);
    this.pOndas = new Passe(FRAG_ONDAS, { uW: { value: this.W } });
    /* esteira, uma só vez */
    this.tEsteira = alvo(leve ? 256 : 512, leve ? 128 : 256, false); this.tEsteira.texture.anisotropy = 1;
    this.pEsteira = new Passe(FRAG_ESTEIRA, { uN: { value: leve ? 160 : 260 } });
    this.refaz();
    /* reflexo do barco */
    this.tReflexo = new THREE.WebGLRenderTarget(64, 64, {
      type: meio ? THREE.HalfFloatType : THREE.UnsignedByteType, generateMipmaps: true,
      minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter
    });
    this.camR = new THREE.PerspectiveCamera(); this.camR.layers.set(1);
    this.MR = new THREE.Matrix4();

    this.sol = new THREE.Vector3(Math.cos(SOL_ALTO), Math.sin(SOL_ALTO), 0);          // no mundo: azimute 0
    this.solB = new THREE.Vector3().copy(this.sol);                                    // visto do barco
    const uSol = { value: this.sol }, uT = { value: 0 }, uRuido = { value: ruido() };
    this.tCeu = alvo(leve ? 256 : 512, leve ? 256 : 512, false); this.tCeu.texture.anisotropy = 1;
    this.pCeu = new Passe(FRAG_MAPA, { uSol, uT, uRuido });

    /* céu */
    const uInvC = { value: new THREE.Matrix4() }, uRumo = { value: new THREE.Matrix2() };
    const uAgua = { value: new THREE.Color(.05, .15, .18) };
    this.ceu = new THREE.Mesh(TELA, new THREE.ShaderMaterial({
      uniforms: { uSol, uT, uRuido, uInv: uInvC, uRumo, uAgua, uTudo: { value: 0 } }, depthWrite: false,
      vertexShader: 'uniform mat4 uInv; varying vec3 vD; void main() { vec4 a = uInv * vec4(position.xy, 1., 1.); vD = a.xyz / a.w - cameraPosition; gl_Position = vec4(position.xy, 1., 1.); }',
      fragmentShader: `${CEU} uniform mat2 uRumo; uniform vec3 uAgua; uniform float uTudo; varying vec3 vD;
        void main() {
          vec3 d = normalize(vD); d.xz = uRumo * d.xz;
          vec3 c = vec3(.0085, .069, .083);             // por baixo do horizonte está sempre água à frente
          if (d.y > -.02 || uTudo > .5) {
            vec3 e = ceu(vec3(d.x, max(d.y, 0.), d.z), 1.);
            if (uTudo > .5) c = mix(e, uAgua, smoothstep(.0, -.10, d.y));         // para a luz do barco
            else c = mix(e + vec3(9., 7.6, 5.6) * smoothstep(.99955, .99978, dot(d, uSol)), c, smoothstep(-.004, -.02, d.y));
          }
          gl_FragColor = vec4(c, 1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`
    }));
    this.ceu.frustumCulled = false; this.ceu.renderOrder = 5;
    this.ceu.onBeforeRender = (r, s, c) => uInvC.value.multiplyMatrices(c.matrixWorld, c.projectionMatrixInverse);
    cena.add(this.ceu);

    /* água */
    const nx = leve ? 84 : 150, ny = leve ? 72 : 130, geo = new THREE.BufferGeometry(), v = [], ix = [];
    for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) v.push(i / nx, j / ny, 0);
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = j * (nx + 1) + i; ix.push(a, a + 1, a + nx + 2, a, a + nx + 2, a + nx + 1); }
    geo.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); geo.setIndex(ix);
    const u = this.u = {
      uSol, uT, uRuido, uRumo, uInv: { value: new THREE.Matrix4() }, uOlho: { value: new THREE.Vector3() },
      uG: { value: VAGA.map(() => new THREE.Vector4()) }, uNivel: { value: NIVEL }, uForca: { value: 1 }, uBarco: { value: new THREE.Vector3() },
      uEsteira: { value: this.tEsteira.texture }, uOndas: { value: this.tOndas.texture }, uCeu: { value: this.tCeu.texture }, uReflexo: { value: this.tReflexo.texture },
      uMR: { value: this.MR }, uTemReflexo: { value: 0 },
      uA: { value: new Float32Array(CAMADAS.length * 4) }, uO: { value: CAMADAS.map(() => new THREE.Vector2()) },
      uK: { value: new THREE.Vector3(...CAMADAS.map(c => c.k * c.L * 2 * DECL)) },
      uCaminho: { value: 0 }
    };
    this.agua = new THREE.Mesh(geo, new THREE.ShaderMaterial({ uniforms: u, vertexShader: VERT_AGUA, fragmentShader: FRAG_AGUA, transparent: true, depthWrite: false }));
    this.agua.frustumCulled = false; this.agua.renderOrder = 10;
    cena.add(this.agua);
    const ag = aguaDosJatos({ ...u, uSolB: { value: this.solB } }, leve, az);
    this.uPx = ag.uPx; this.jato = ag.jato;              // quem monta a cena prende o jato ao barco
    cena.add(ag.gotas);
  }

  /* o que só se calcula uma vez (e outra, se o telemóvel deitar fora a memória gráfica) */
  refaz() { this.pEsteira.corre(this.r, this.tEsteira); this.quandoCeu = -99; }

  /* luz do céu para os materiais do barco */
  ambiente() {
    const s = new THREE.Scene(), u = this.ceu.material.uniforms, pm = new THREE.PMREMGenerator(this.r);
    const pai = this.ceu.parent; u.uTudo.value = 1; u.uRumo.value.identity(); s.add(this.ceu);
    const t = pm.fromScene(s, .012).texture;
    u.uTudo.value = 0; pai.add(this.ceu); pm.dispose();
    return t;
  }

  /* sol: azimute do sol visto do barco, em graus · U: velocidade (m/s) */
  avanca(dt, { sol, U, forca, bx, bz }) {
    const u = this.u; this.t += dt; u.uT.value = this.t;
    this.rumo = -sol * Math.PI / 180;
    const c = Math.cos(this.rumo), s = Math.sin(this.rumo);
    this.pos[0] -= U * c * dt; this.pos[1] -= U * s * dt;
    u.uRumo.value.set(c, -s, s, c);
    this.solB.set(this.sol.x * c + this.sol.z * s, this.sol.y, -this.sol.x * s + this.sol.z * c);
    u.uForca.value = forca; u.uBarco.value.set(bx, bz, 0);
    /* camadas de ondas miúdas: rodadas, escaladas e agarradas à água */
    CAMADAS.forEach((k, i) => {
      const a = this.rumo + k.a, x = Math.cos(k.a) * this.pos[0] - Math.sin(k.a) * this.pos[1], z = Math.sin(k.a) * this.pos[0] + Math.cos(k.a) * this.pos[1];
      u.uA.value.set([Math.cos(a) / k.L, Math.sin(a) / k.L, -Math.sin(a) / k.L, Math.cos(a) / k.L], i * 4);      // por colunas
      u.uO.value[i].set((x / k.L) % 1, (z / k.L) % 1);
    });
    /* a espuma fica na água, o barco é que anda; ao fim de 100 mosaicos todas
       as leituras dão uma volta certa, e recomeça-se sem se notar */
    this.caminho = ((this.caminho || 0) - U * dt) % (.62 / .42 * 100);
    u.uCaminho.value = this.caminho;
    /* fases das ondas: cada comprimento à sua velocidade */
    this.ondas.forEach((o, b) => o.forEach((w, i) => {
      const L = b ? .47 : 2.4, k = TAU * Math.hypot(w.x, w.z) / L;
      this.W[b * NO + i].set(w.x, w.z, w.s, (w.f - Math.sqrt(G * k + 7.4e-5 * k * k * k) * this.t) % TAU);
    }));
    VAGA.forEach(([L, a, h], i) => {
      const k = TAU / L, kx = k * Math.cos(a), kz = k * Math.sin(a);
      u.uG.value[i].set(kx * c + kz * s, -kx * s + kz * c, h, (kx * this.pos[0] + kz * this.pos[1] - Math.sqrt(G * k) * this.t + i * 1.9) % TAU);
    });
  }

  /* altura da vaga num ponto: é ela que levanta e inclina o barco */
  altura(x, z) {
    let h = 0;
    for (const w of this.u.uG.value) h += w.z * Math.sin(w.x * x + w.y * z + w.w);
    return h;
  }

  /* antes de desenhar a cena: refaz as ondas e o reflexo do barco */
  prepara(cena, cam, alto) {
    const r = this.r, u = this.u;
    this.pOndas.corre(r, this.tOndas);
    if (!(Math.abs(this.t - this.quandoCeu) < 3)) { this.quandoCeu = this.t; this.pCeu.corre(r, this.tCeu); }      // as nuvens andam devagar
    u.uOlho.value.copy(cam.position);
    u.uInv.value.multiplyMatrices(cam.matrixWorld, cam.projectionMatrixInverse);
    this.uPx.value = alto * cam.projectionMatrix.elements[5] * .5;
    this.imagem++;
    if (this.leve && this.imagem % 2 === 0) return;     // no telemóvel, o reflexo refaz-se imagem sim, imagem não
    const v = this.camR, n = NIVEL;
    const olho = cam.position, alvo = this._a || (this._a = new THREE.Vector3());
    cam.getWorldDirection(alvo).add(olho);
    v.position.set(olho.x, 2 * n - olho.y, olho.z);
    v.up.set(0, 1, 0).applyQuaternion(cam.quaternion); v.up.y *= -1;
    v.lookAt(alvo.x, 2 * n - alvo.y, alvo.z);
    v.updateMatrixWorld();
    v.projectionMatrix.copy(cam.projectionMatrix);
    this.MR.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(v.projectionMatrix).multiply(v.matrixWorldInverse);
    /* plano de corte à superfície: o que está debaixo de água não se reflete */
    const pl = (this._p || (this._p = new THREE.Plane())).setComponents(0, 1, 0, -(n - .004)).applyMatrix4(v.matrixWorldInverse);
    const e = v.projectionMatrix.elements, qx = (Math.sign(pl.normal.x) + e[8]) / e[0], qy = (Math.sign(pl.normal.y) + e[9]) / e[5], qw = (1 + e[10]) / e[14];
    const k = 2 / (pl.normal.x * qx + pl.normal.y * qy - pl.normal.z + pl.constant * qw);
    e[2] = pl.normal.x * k; e[6] = pl.normal.y * k; e[10] = pl.normal.z * k + 1; e[14] = pl.constant * k;
    v.projectionMatrixInverse.copy(v.projectionMatrix).invert();
    const a = r.getRenderTarget(), sombra = r.shadowMap.needsUpdate; r.shadowMap.needsUpdate = false;
    r.setRenderTarget(this.tReflexo); r.clear(); r.render(cena, v); r.setRenderTarget(a);
    r.shadowMap.needsUpdate = sombra;
    u.uTemReflexo.value = 1;
  }

  tamanho(w, h) {
    const k = this.leve ? .42 : .6;
    this.tReflexo.setSize(Math.max(64, Math.round(w * k)), Math.max(64, Math.round(h * k)));
  }
}
