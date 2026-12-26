/* SAILSAFE — materiais do modelo.

   O GLB traz as cores numa paleta e diz o acabamento de cada malha pelo nome
   do material (peça__material). O que não cabe numa paleta calcula-se aqui,
   na placa gráfica: o veio do contraplacado e as folhas nos bordos, os furos
   da placa perfurada, o grão da espuma. Sem uma única imagem descarregada. */
import * as THREE from 'three';

/* Ruído que se repete sem emendas. Serve a madeira, as nuvens, a costa e a
   espuma. R: manchas largas · G: manchas finas · B: grão · A: renda de espuma
   (os bordos das células, como as bolhas que se juntam à superfície). */
let RUIDO = null;
export function ruido() {
  if (RUIDO) return RUIDO;
  const n = 256, a = new Uint8Array(n * n * 4);
  let s = 7;
  const az = () => (s = (s * 16807) % 2147483647) / 2147483647;
  /* ruído de gradiente com m células por lado */
  const camada = m => {
    const g = Float32Array.from({ length: m * m }, () => az() * 6.2832), gx = g.map(Math.cos), gy = g.map(Math.sin), k = m / n;
    return (x, y) => {
      const X = x * k, Y = y * k, i0 = Math.floor(X), j0 = Math.floor(Y), u = X - i0, v = Y - j0;
      const i = (i0 % m + m) % m, j = (j0 % m + m) % m, I = (i + 1) % m, J = (j + 1) % m;
      const p = u * u * u * (u * (u * 6 - 15) + 10), q = v * v * v * (v * (v * 6 - 15) + 10);
      const c = (a, b, dx, dy) => gx[b * m + a] * dx + gy[b * m + a] * dy;
      const t = c(i, j, u, v) * (1 - p) + c(I, j, u - 1, v) * p, w = c(i, J, u, v - 1) * (1 - p) + c(I, J, u - 1, v - 1) * p;
      return t * (1 - q) + w * q;
    };
  };
  const o = [4, 8, 16, 32, 64, 128].map(camada), d1 = camada(8), d2 = camada(8);
  /* renda: pontos à mesma distância de dois centros */
  const renda = (m, f) => {
    const px = Float32Array.from({ length: m * m }, az), py = Float32Array.from({ length: m * m }, az);
    return (x, y) => {
      const X = x * m / n, Y = y * m / n, i = Math.floor(X), j = Math.floor(Y);
      let a = 9, b = 9;
      for (let dj = -1; dj < 2; dj++) for (let di = -1; di < 2; di++) {
        const k = (((j + dj) % m + m) % m) * m + ((i + di) % m + m) % m;
        const d = Math.hypot(i + di + px[k] - X, j + dj + py[k] - Y);
        if (d < a) { b = a; a = d; } else if (d < b) b = d;
      }
      return Math.exp(-(b - a) * f);
    };
  };
  const r = [renda(7, 5.2), renda(16, 4.2), renda(34, 3)];
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const i = (y * n + x) * 4, f = o.map(c => c(x, y));
    a[i]     = 255 * Math.max(0, Math.min(1, .5 + (f[0] + f[1] * .55 + f[2] * .32 + f[3] * .18 + f[4] * .1) * .62));
    a[i + 1] = 255 * Math.max(0, Math.min(1, .5 + (f[3] * .6 + f[4] * .75 + f[5] * .6) * .62));
    a[i + 2] = 255 * az();
    const X = x + d1(x, y) * 13 + f[3] * 4, Y = y + d2(x, y) * 13 + f[4] * 3;
    a[i + 3] = 255 * Math.min(1, r[0](X, Y) * .62 + r[1](X, Y) * (.36 + f[2] * .4) + r[2](X, Y) * .16);
  }
  RUIDO = new THREE.DataTexture(a, n, n, THREE.RGBAFormat);
  RUIDO.wrapS = RUIDO.wrapT = THREE.RepeatWrapping;
  RUIDO.magFilter = THREE.LinearFilter;
  RUIDO.minFilter = THREE.LinearMipmapLinearFilter;
  RUIDO.generateMipmaps = true;
  RUIDO.anisotropy = 2;
  RUIDO.needsUpdate = true;
  return RUIDO;
}

/* Nível da água para as peças submersas (o palco e o visualizador têm cada
   um o seu): abaixo dele a cor do casco perde-se na da água. */
export const agua = (nivel = -9) => ({
  uNivel: { value: nivel }, uTinta: { value: new THREE.Color(0.010, 0.070, 0.085) }, uCorte: { value: 0 }
});

const CORPO = {
  /* contraplacado: veio na face, folhas no bordo. uv em 1/20 mm; bordo quando
     v < −1000 mm, e aí v conta os milímetros da espessura */
  madeira: `
    float bordo = step(vQ2.y, -1000.);
    vec2 q = vQ2;
    float on = texture2D(uRuido, vec2(q.x * .0007, q.y * .0016)).r - .5;
    float v1 = texture2D(uRuido, vec2(q.x * .0006, q.y * .0062 + on * .16)).r - .5;
    float v2 = texture2D(uRuido, vec2(q.x * .0012 + .31, q.y * .0270 + on * .30)).r - .5;
    float v3 = texture2D(uRuido, vec2(q.x * .0045, q.y * .046 + on * .5)).g - .5;
    vec3 k = mix(vec3(.695, .475, .340), vec3(.805, .600, .435), clamp(.5 + v1 * 1.5, 0., 1.)) * (1. + v2 * .17 + v3 * .20);
    if (bordo > .5) {
      float e = q.y + 1600., z = mod(e, 4.), fw = clamp(1.35 - fwidth(e) * 1.5, 0., 1.);
      float miolo = smoothstep(.95, 1.15, z) * smoothstep(3.05, 2.85, z);
      k = mix(vec3(.70, .49, .33), vec3(.80, .60, .43), texture2D(uRuido, vec2(q.x * .05, e * .21)).g);
      k *= mix(1., mix(.94, .62, miolo) * (1. - .34 * smoothstep(.2, .05, min(abs(z - 1.05), abs(z - 2.95)))), fw) * mix(.84, 1., fw);
    }
    diffuseColor.rgb = pow(k, vec3(2.2));`,
  /* placa: pistas finas por baixo do verniz */
  placa: `
    { vec2 q = plano(vQ, vN0); float fw = fwidth(q.x) + fwidth(q.y), b = texture2D(uRuido, floor(q / 5.) * .137).b;
      vec2 l = b > .5 ? q.xy : q.yx;
      diffuseColor.rgb *= 1. + .35 * step(.35, b) * smoothstep(.36, .3, abs(fract(l.x / 1.27) - .5)) * clamp(1.2 - fw * 2., 0., 1.); }`,
  /* placa perfurada: ilhas de cobre a 2,54 mm */
  perfurada: `
    { vec2 q = plano(vQ, vN0), h = (fract(q / 2.54) - .5) * 2.54; float d = length(h), fw = fwidth(q.x) + fwidth(q.y);
      float an = smoothstep(.95 + fw, .85 - fw, d) * .85 * clamp(1.6 - fw, 0., 1.);
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.60, .32, .09), an) * (1. - .8 * smoothstep(.5 + fw, .4 - fw, d) * clamp(1.6 - fw, 0., 1.)); }`,
  /* espuma: grão miúdo */
  espuma: `diffuseColor.rgb *= .92 + .16 * texture2D(uRuido, plano(vQ, vN0) * .031).b;`
};

/* Acrescenta o corpo da peça e a parte submersa a um material do three.js */
function veste(m, qual, ag) {
  const corpo = CORPO[qual] ? `if (uLiso < .5) {${CORPO[qual]}}` : '', liso = m.userData.liso = { value: 0 };
  m.onBeforeCompile = sh => {
    sh.uniforms.uRuido = { value: ruido() };
    sh.uniforms.uNivel = ag.uNivel; sh.uniforms.uTinta = ag.uTinta; sh.uniforms.uCorte = ag.uCorte; sh.uniforms.uLiso = liso;
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', `#include <common>
        varying vec3 vQ, vN0; varying vec2 vQ2; varying vec3 vM;`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        vQ = position * .05; vN0 = normal; vQ2 = uv * .05; vM = (modelMatrix * vec4(position, 1.)).xyz;`);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>
        varying vec3 vQ, vN0; varying vec2 vQ2; varying vec3 vM;
        uniform sampler2D uRuido; uniform float uNivel, uCorte, uLiso; uniform vec3 uTinta;
        vec2 plano(vec3 q, vec3 n) { vec3 a = abs(n); return a.y > a.x && a.y > a.z ? q.xz : a.x > a.z ? q.yz : q.xy; }`)
      .replace('#include <color_fragment>', `#include <color_fragment>\n${corpo}`)
      /* debaixo de água: a cor perde-se com o caminho que a luz faz até ao olho */
      .replace('#include <opaque_fragment>', `#include <opaque_fragment>
        /* corte: pelo rasgo vê-se o avesso da peça; pintado liso, lê-se como secção cheia */
        if (uCorte > .5 && !gl_FrontFacing) gl_FragColor.rgb = diffuseColor.rgb * .85 + .03;
        if (vM.y < uNivel) {
          float fundo = uNivel - vM.y, desce = max(.06, abs(normalize(cameraPosition - vM).y));
          vec3 t = exp(-vec3(9., 3.4, 3.) * fundo * (1. + 1. / desce) * .75);
          gl_FragColor.rgb = gl_FragColor.rgb * t * .8 + uTinta * (1. - t);
        }`);
  };
  m.customProgramCacheKey = () => 'ss-' + qual;
  return m;
}

/* Um material novo para uma malha do GLB. `rico` liga o verniz da madeira,
   que é o que mais pesa: fica de fora no telemóvel. */
export function material(origem, ag, rico) {
  const nome = origem.name, base = { name: nome, envMapIntensity: 1 };
  if (nome === 'madeira') {
    const M = rico ? THREE.MeshPhysicalMaterial : THREE.MeshStandardMaterial;
    return veste(new M(Object.assign(base, { roughness: rico ? .55 : .42 },
      rico ? { clearcoat: .55, clearcoatRoughness: .22 } : {})), nome, ag);
  }
  const m = new THREE.MeshStandardMaterial(Object.assign(base, {
    map: origem.map, roughness: origem.roughness, metalness: origem.metalness,
    roughnessMap: origem.roughnessMap, metalnessMap: origem.metalnessMap
  }));
  if (nome === 'vidro') { m.transparent = true; m.depthWrite = false; }
  return veste(m, nome, ag);
}

/* Ambiente de estúdio do visualizador: softboxes num recinto claro. */
export function studioEnvironment(renderer) {
  const s = new THREE.Scene();
  const box = new THREE.BoxGeometry();
  box.deleteAttribute('uv');
  const luz = (cor, k, pos, tam, lado = THREE.FrontSide) => {
    const m = new THREE.Mesh(box, new THREE.MeshBasicMaterial({ side: lado }));
    m.material.color.setHex(cor).multiplyScalar(k);
    m.position.fromArray(pos); m.scale.fromArray(tam); s.add(m);
  };
  luz(0xffffff, 0.62, [0, 0, 0], [22, 13, 22], THREE.BackSide);      // recinto
  luz(0xb9c6d1, 0.55, [0, -6.4, 0], [22, 0.6, 22]);                  // chão frio
  luz(0xffffff, 7.5, [ 0,  6.2,  0], [7, 0.4, 5]);                   // softboxes
  luz(0xfff2e2, 5.0, [-5,  3.4,  3], [0.4, 4, 5]);
  luz(0xdcecff, 4.2, [ 5,  2.6, -4], [0.4, 3, 6]);
  luz(0xffffff, 3.0, [ 0,  1.2,  7], [6, 3, 0.4]);
  luz(0xffd9b0, 2.2, [ 3, -1.5, -6], [5, 2, 0.4]);
  const pm = new THREE.PMREMGenerator(renderer);
  const t = pm.fromScene(s, 0.02).texture;
  pm.dispose(); s.traverse(o => o.material && o.material.dispose()); box.dispose();
  return t;
}
