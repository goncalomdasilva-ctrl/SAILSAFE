/* SAILSAFE — o modelo 3D, lido uma vez e partilhado pelo palco e pelo
   visualizador. Cada nó do GLB chama-se peça__material (ver build_model.py). */
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

let promessa = null;

/* devolve [{ peca, mat, geo, origem, pos, esc, afasta }]; afasta: para onde
   a peça vai na vista explodida, em metros */
export function modelo(fonte) {
  return promessa || (promessa = (async () => {
    const l = new GLTFLoader();
    /* as três texturas pequenas entram por <img>: assim o modelo também abre
       a partir do ficheiro único e em páginas que não deixam usar fetch */
    l.register(p => { p.textureLoader = new THREE.TextureLoader(p.options.manager); return { name: 'imagens' }; });
    const g = fonte instanceof ArrayBuffer
      ? await new Promise((ok, mal) => l.parse(fonte, '', ok, mal))
      : await l.loadAsync(fonte);
    const v = [];
    g.scene.traverse(o => {
      if (!o.isMesh) return;
      const [peca, mat] = o.name.split('__');
      v.push({ peca, mat, geo: o.geometry, origem: o.material, pos: o.position, esc: o.scale,
               afasta: o.userData.afasta || [0, 0, 0] });
    });
    return v;
  })());
}

/* caixa que envolve uma peça, em metros */
export function envolvente(partes) {
  const b = new THREE.Box3(), c = new THREE.Box3(), m = new THREE.Matrix4(), q = new THREE.Quaternion();
  for (const p of partes) {
    if (!p.geo.boundingBox) p.geo.computeBoundingBox();
    b.union(c.copy(p.geo.boundingBox).applyMatrix4(m.compose(p.pos, q, p.esc)));
  }
  return b;
}

/* Junta várias malhas do mesmo material numa só: em vez de cem ordens de
   desenho por imagem ficam dez, que é o que mais custa a um telemóvel.
   As que vêm ao espelho (escala z negativa) viram-se aqui. */
export function funde(partes) {
  let nv = 0, ni = 0;
  for (const p of partes) { nv += p.geo.attributes.position.count; ni += p.geo.index.count; }
  const uv0 = partes[0].geo.attributes.uv, U = uv0.normalized ? Uint16Array : Int16Array;
  const P = new Int16Array(nv * 4), N = new Int8Array(nv * 4), T = new U(nv * 2), I = new Uint32Array(ni);
  let v = 0, i = 0;
  for (const p of partes) {
    const s = p.esc.z < 0 ? -1 : 1, a = p.geo.attributes, n = a.position.count, x = p.geo.index.array;
    const le = (at, k, c) => { const d = at.data || at, w = d.stride || at.itemSize, o = at.offset || 0; return d.array[k * w + o + c]; };
    for (let k = 0; k < n; k++) {
      const j = (v + k) * 4;
      P[j] = le(a.position, k, 0); P[j + 1] = le(a.position, k, 1); P[j + 2] = s * le(a.position, k, 2);
      N[j] = le(a.normal, k, 0); N[j + 1] = le(a.normal, k, 1); N[j + 2] = s * le(a.normal, k, 2);
      T[(v + k) * 2] = le(a.uv, k, 0); T[(v + k) * 2 + 1] = le(a.uv, k, 1);
    }
    for (let k = 0; k < x.length; k += 3) {
      I[i++] = v + x[k]; I[i++] = v + x[k + (s < 0 ? 2 : 1)]; I[i++] = v + x[k + (s < 0 ? 1 : 2)];
    }
    v += n;
  }
  const g = new THREE.BufferGeometry(), b = (M, arr, w) => new THREE.InterleavedBuffer(arr, w);
  g.setAttribute('position', new THREE.InterleavedBufferAttribute(b(0, P, 4), 3, 0, false));
  g.setAttribute('normal', new THREE.InterleavedBufferAttribute(b(0, N, 4), 3, 0, true));
  g.setAttribute('uv', new THREE.BufferAttribute(T, 2, uv0.normalized));
  g.setIndex(new THREE.BufferAttribute(I, 1));
  return g;
}
