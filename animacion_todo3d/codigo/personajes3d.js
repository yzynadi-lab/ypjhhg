// personajes3d.js — constructor 3D de los 9 personajes de cuenta (Estilo 2 «Animación todo 3D»).
// Mismo lenguaje visual que «Un paseo en el parque»: cápsulas y esferas, estilo juguete,
// materiales MeshStandardMaterial mate, sombras suaves.
//
// Uso:
//   import { makePersonaje } from './personajes3d.js';
//   import perfiles from '../cuentas/perfiles3d.json' assert { type: 'json' }; // o fetch
//   const { group, head, armL, armR, legL, legR } = makePersonaje(perfil);
//   scene.add(group);
//
// El perfil consume: hair/skin/shirt/pants/shoes/accent (RGB), style (peinado),
// outfit (atuendo) y flags: glasses, freckles, earrings, beard, mustache, prop.
// Identidad fija: colores y accesorios NO se cambian; poses y expresiones sí.

import * as THREE from './vendor/three.module.js';

const rgb = (c) => new THREE.Color(c[0] / 255, c[1] / 255, c[2] / 255);
const lighten = (c, f) => [c[0] + (255 - c[0]) * f, c[1] + (255 - c[1]) * f, c[2] + (255 - c[2]) * f];
const darken = (c, f) => [c[0] * (1 - f), c[1] * (1 - f), c[2] * (1 - f)];

function limbCapsule(r, len, mat) {
  const m = new THREE.Mesh(new THREE.CapsuleGeometry(r, len, 6, 12), mat);
  m.castShadow = true;
  return m;
}
function sphere(r, mat, seg = 12) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(r, seg, seg), mat);
  m.castShadow = true;
  return m;
}

export function makePersonaje(p) {
  const mat = (c, r = 0.85) => new THREE.MeshStandardMaterial({ color: rgb(c), roughness: r });
  const skinM = mat(p.skin, 0.75);
  const hairM = mat(p.hair, 0.9);
  const shirtM = mat(p.shirt, 0.85);
  const pantsM = mat(p.pants, 0.9);
  const shoesM = mat(p.shoes, 0.8);
  const accentM = mat(p.accent, 0.85);
  const darkM = new THREE.MeshStandardMaterial({ color: 0x2b2118, roughness: 0.6 });
  const goldM = new THREE.MeshStandardMaterial({ color: 0xd9b36c, roughness: 0.5, metalness: 0.4 });

  const group = new THREE.Group();
  const body = new THREE.Group();
  group.add(body);

  /* ---------------- torso según outfit ---------------- */
  const addTorso = (capsuleR, capsuleLen, torsoMat, y = 1.02) => {
    const t = limbCapsule(capsuleR, capsuleLen, torsoMat);
    t.position.y = y;
    body.add(t);
    return t;
  };

  let lightShirtM = null;
  if (p.outfit === 'hoodie') {
    addTorso(0.26, 0.42, shirtM);
    const hood = sphere(0.2, shirtM);
    hood.position.set(0, 1.32, -0.22);
    hood.scale.set(1.3, 0.75, 0.7);
    body.add(hood);
    const pocket = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.13, 0.05), mat(darken(p.shirt, 0.12), 0.9));
    pocket.position.set(0, 0.88, 0.235);
    body.add(pocket);
  } else if (p.outfit === 'jacket' || p.outfit === 'denim') {
    lightShirtM = mat(lighten(p.shirt, 0.62), 0.85); // remera clara debajo
    addTorso(0.26, 0.42, shirtM); // la campera es la prenda visible
    // franja central de la remera clara (campera abierta)
    const strip = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.44, 0.06), lightShirtM);
    strip.position.set(0, 1.02, 0.235);
    body.add(strip);
    if (p.outfit === 'denim') {
      [-1, 1].forEach((s) => {
        const collar = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.055, 0.025), mat(lighten(p.shirt, 0.25), 0.8));
        collar.position.set(0.1 * s, 1.275, 0.175);
        collar.rotation.z = -0.55 * s;
        body.add(collar);
      });
    }
  } else if (p.outfit === 'sweater') {
    addTorso(0.275, 0.42, shirtM);
    const collar = new THREE.Mesh(new THREE.TorusGeometry(0.185, 0.035, 8, 20), shirtM);
    collar.position.y = 1.285;
    collar.rotation.x = Math.PI / 2;
    body.add(collar);
  } else if (p.outfit === 'shirt') {
    addTorso(0.26, 0.42, shirtM);
    [-1, 1].forEach((s) => {
      const collar = new THREE.Mesh(new THREE.BoxGeometry(0.085, 0.05, 0.022), mat(lighten(p.shirt, 0.68), 0.8));
      collar.position.set(0.095 * s, 1.275, 0.175);
      collar.rotation.z = -0.55 * s;
      body.add(collar);
    });
  } else if (p.outfit === 'tunica') {
    addTorso(0.26, 0.42, shirtM);
    // falda de la túnica
    const robe = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.44, 0.85, 18), shirtM);
    robe.position.y = 0.52;
    robe.castShadow = true;
    body.add(robe);
    // banda roja al hombro
    const sash = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.75, 0.05), accentM);
    sash.position.set(0.07, 1.06, 0.235);
    sash.rotation.z = -0.5;
    sash.castShadow = true;
    body.add(sash);
    // cordón dorado a la cintura (por fuera de la túnica)
    const cord = new THREE.Mesh(new THREE.TorusGeometry(0.305, 0.026, 8, 24), goldM);
    cord.position.y = 0.9;
    cord.rotation.x = Math.PI / 2;
    body.add(cord);
  } else if (p.outfit === 'traje') {
    // chaleco + saco + corbata
    addTorso(0.26, 0.42, mat(darken(p.shirt, 0.42), 0.85));
    [-1, 1].forEach((s) => {
      const panel = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.46, 0.19), shirtM);
      panel.position.set(0.16 * s, 1.02, 0.02);
      panel.castShadow = true;
      body.add(panel);
    });
    const tie = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.28, 0.02), accentM);
    tie.position.set(0, 1.05, 0.245);
    body.add(tie);
    const knot = sphere(0.042, accentM);
    knot.position.set(0, 1.23, 0.245);
    body.add(knot);
  } else { // tee
    addTorso(0.26, 0.42, shirtM);
  }

  /* ---------------- cabeza ---------------- */
  const head = new THREE.Group();
  head.position.y = 1.62;
  const face = sphere(0.31, skinM, 24);
  head.add(face);

  // pelo base (casquete)
  const hairCap = sphere(0.335, hairM, 24);
  hairCap.position.set(0, 0.055, -0.05);
  hairCap.scale.set(1, 0.92, 1);
  head.add(hairCap);

  const tuft = (x, y, z, rx, ry, rz, r = 0.055, len = 0.12, m = hairM) => {
    const t = limbCapsule(r, len, m);
    t.position.set(x, y, z);
    t.rotation.set(rx, ry, rz);
    head.add(t);
  };
  const puff = (x, y, z, r, sx = 1, sy = 1, sz = 1, m = hairM) => {
    const s = sphere(r, m);
    s.position.set(x, y, z);
    s.scale.set(sx, sy, sz);
    head.add(s);
  };

  switch (p.style) {
    case 'classic': // mechón castaño al frente
      tuft(0.075, 0.245, 0.245, -0.75, 0, -0.5, 0.05, 0.11);
      puff(-0.16, 0.235, 0.175, 0.085, 1.15, 0.7, 0.85);
      break;
    case 'curly': { // rulos negros por todo el casquete
      const rulos = [
        [0, 0.36, 0.05, 0.115], [0.17, 0.31, 0.14, 0.1], [-0.17, 0.31, 0.14, 0.1],
        [0.28, 0.16, 0.05, 0.105], [-0.28, 0.16, 0.05, 0.105], [0.22, 0.08, -0.22, 0.1],
        [-0.22, 0.08, -0.22, 0.1], [0, 0.12, -0.3, 0.11], [0.1, 0.3, -0.12, 0.1],
        [-0.1, 0.3, -0.12, 0.1], [0, 0.28, 0.22, 0.09],
      ];
      rulos.forEach(([x, y, z, r]) => puff(x, y, z, r));
      break;
    }
    case 'long': // melena hasta los hombros, raya al costado
      puff(0, -0.02, -0.23, 0.33, 1.02, 1.35, 0.55);
      [-1, 1].forEach((s) => puff(0.295 * s, -0.13, -0.02, 0.135, 0.72, 1.75, 0.95));
      tuft(0.11, 0.285, 0.19, -0.35, 0, 0.45, 0.05, 0.12);
      break;
    case 'quiff': // rubio hacia arriba
      tuft(0.05, 0.35, 0.16, -1.0, 0, -0.35, 0.07, 0.15);
      tuft(-0.09, 0.335, 0.15, -1.05, 0, 0.25, 0.06, 0.13);
      puff(0, 0.31, -0.1, 0.16, 1.15, 0.8, 1.1);
      break;
    case 'wavy': // ondas cobrizas a los costados
      [-1, 1].forEach((s) => {
        puff(0.27 * s, 0.16, 0.02, 0.105);
        puff(0.3 * s, -0.02, -0.02, 0.1, 1, 1.35, 1);
        puff(0.24 * s, -0.16, 0.0, 0.09, 1, 1.3, 1);
      });
      puff(-0.13, 0.29, 0.19, 0.1, 1.25, 0.8, 0.9);
      puff(0.14, 0.3, 0.18, 0.085, 1.15, 0.75, 0.9);
      break;
    case 'bun': // rodete oscuro atrás
      puff(0, 0.27, -0.3, 0.135);
      puff(0, 0.3, -0.12, 0.17, 1.2, 0.85, 1.15);
      [-1, 1].forEach((s) => puff(0.24 * s, 0.12, 0.05, 0.1, 0.85, 1.1, 1));
      break;
    case 'silver': // canoso, ligeramente entrado
      hairCap.scale.set(0.99, 0.86, 0.98);
      hairCap.position.set(0, 0.075, -0.06);
      [-1, 1].forEach((s) => tuft(0.275 * s, -0.045, 0.1, 0, 0, 0, 0.04, 0.1));
      break;
    case 'nazareno': // melena con raya al medio + barba
      puff(0, -0.02, -0.23, 0.33, 1.02, 1.35, 0.55);
      [-1, 1].forEach((s) => {
        puff(0.295 * s, -0.13, -0.02, 0.135, 0.72, 1.75, 0.95);
        tuft(0.13 * s, 0.215, 0.215, -0.85, 0, -0.85 * s, 0.045, 0.1);
      });
      break;
    case 'alborotado': // melena blanca alborotada
      [
        [0.16, 0.33, 0.12, -0.9, 0, -0.5], [-0.16, 0.33, 0.12, -0.9, 0, 0.5],
        [0.27, 0.2, -0.05, -0.2, 0, -1.1], [-0.27, 0.2, -0.05, -0.2, 0, 1.1],
        [0, 0.38, -0.08, -1.3, 0, 0.15], [0.12, 0.3, -0.24, -0.5, 0, -0.8],
        [-0.12, 0.3, -0.24, -0.5, 0, 0.8],
      ].forEach(([x, y, z, rx, ry, rz]) => tuft(x, y, z, rx, ry, rz, 0.065, 0.15));
      break;
  }

  // cejas
  [-1, 1].forEach((s) => {
    const brow = limbCapsule(0.018, 0.055, hairM);
    brow.position.set(0.115 * s, 0.12, 0.29);
    brow.rotation.z = Math.PI / 2 - 0.18 * s;
    head.add(brow);
  });

  // ojos + brillos + rubor + sonrisa (estilo base)
  [-1, 1].forEach((s) => {
    const eye = sphere(0.042, darkM);
    eye.position.set(0.115 * s, 0.035, 0.285);
    const glint = new THREE.Mesh(new THREE.SphereGeometry(0.016, 8, 8), new THREE.MeshBasicMaterial({ color: 0xffffff }));
    glint.position.set(0.132 * s, 0.058, 0.318);
    const blush = sphere(0.05, new THREE.MeshStandardMaterial({ color: 0xf7a8a0, roughness: 1 }));
    blush.position.set(0.19 * s, -0.055, 0.235);
    blush.scale.set(1, 0.6, 0.5);
    head.add(eye, glint, blush);
  });
  const smile = new THREE.Mesh(new THREE.TorusGeometry(0.075, 0.013, 8, 20, Math.PI), darkM);
  smile.position.set(0, -0.095, 0.283);
  smile.rotation.z = Math.PI;
  head.add(smile);

  /* ---------------- accesorios ---------------- */
  if (p.glasses) { // anteojos redondos
    [-1, 1].forEach((s) => {
      const ring = new THREE.Mesh(new THREE.TorusGeometry(0.077, 0.012, 8, 24), darkM);
      ring.position.set(0.115 * s, 0.035, 0.302);
      head.add(ring);
      const temple = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.2, 8), darkM);
      temple.position.set(0.19 * s, 0.05, 0.2);
      temple.rotation.set(Math.PI / 2, 0, -0.5 * s);
      head.add(temple);
    });
    const bridge = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.009, 0.075, 8), darkM);
    bridge.position.set(0, 0.045, 0.302);
    bridge.rotation.z = Math.PI / 2;
    head.add(bridge);
  }
  if (p.freckles) {
    const freekM = new THREE.MeshStandardMaterial({ color: rgb(darken(p.skin, 0.28)), roughness: 1 });
    [-1, 1].forEach((s) => {
      [[0.175, 0.005], [0.205, -0.02], [0.165, -0.04]].forEach(([x, y]) => {
        const f = sphere(0.009, freekM, 6);
        f.position.set(x * s, y, 0.288);
        head.add(f);
      });
    });
  }
  if (p.earrings) {
    [-1, 1].forEach((s) => {
      const e = new THREE.Mesh(new THREE.TorusGeometry(0.03, 0.008, 8, 16), goldM);
      e.position.set(0.3 * s, -0.035, 0.0);
      e.rotation.y = Math.PI / 2;
      head.add(e);
    });
  }
  if (p.beard) { // barba (mandíbula + mentón), color del pelo
    [[0.175, -0.165, 0.225, 0.08], [-0.175, -0.165, 0.225, 0.08],
     [0.105, -0.235, 0.24, 0.08], [-0.105, -0.235, 0.24, 0.08],
     [0, -0.265, 0.25, 0.09], [0.215, -0.1, 0.185, 0.065], [-0.215, -0.1, 0.185, 0.065]]
      .forEach(([x, y, z, r]) => puff(x, y, z, r, 1, 0.85, 0.62));
  }
  if (p.mustache) {
    [-1, 1].forEach((s) => {
      const m = sphere(0.05, hairM);
      m.position.set(0.058 * s, -0.055, 0.3);
      m.scale.set(1.35, 0.55, 0.6);
      head.add(m);
    });
  }
  body.add(head);

  /* ---------------- brazos y piernas ---------------- */
  const rolled = p.outfit === 'shirt'; // mangas dobladas
  function makeArm(side) {
    const pivot = new THREE.Group();
    pivot.position.set(0.33 * side, 1.3, 0);
    if (rolled) {
      const upper = limbCapsule(0.075, 0.2, shirtM);
      upper.position.y = -0.21;
      const cuff = new THREE.Mesh(new THREE.TorusGeometry(0.077, 0.02, 8, 16), shirtM);
      cuff.position.y = -0.345;
      cuff.rotation.x = Math.PI / 2;
      const fore = limbCapsule(0.065, 0.18, skinM);
      fore.position.y = -0.45;
      pivot.add(upper, cuff, fore);
    } else {
      const arm = limbCapsule(0.075, 0.42, shirtM);
      arm.position.y = -0.3;
      pivot.add(arm);
    }
    const hand = sphere(0.085, skinM);
    hand.position.y = rolled ? -0.62 : -0.58;
    pivot.add(hand);
    pivot.userData.hand = hand;
    body.add(pivot);
    return pivot;
  }
  const armL = makeArm(-1);
  const armR = makeArm(1);

  function makeLeg(side) {
    const pivot = new THREE.Group();
    pivot.position.set(0.14 * side, 0.62, 0);
    const leg = limbCapsule(0.095, 0.36, pantsM);
    leg.position.y = -0.3;
    const shoe = sphere(0.115, shoesM);
    shoe.position.set(0, -0.56, 0.05);
    shoe.scale.set(1, 0.72, 1.3);
    pivot.add(leg, shoe);
    body.add(pivot);
    return pivot;
  }
  const legL = makeLeg(-1);
  const legR = makeLeg(1);

  /* ---------------- progreso: pizarra E=mc² (cuenta 9) ---------------- */
  let board = null;
  if (p.prop === 'pizarra') {
    board = new THREE.Group();
    const frame = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.27, 0.022), mat([107, 74, 51], 0.8));
    const cv = document.createElement('canvas');
    cv.width = 256; cv.height = 192;
    const ctx = cv.getContext('2d');
    ctx.fillStyle = '#20382a';
    ctx.fillRect(0, 0, 256, 192);
    ctx.strokeStyle = '#2e4a38';
    ctx.lineWidth = 6;
    ctx.strokeRect(6, 6, 244, 180);
    ctx.fillStyle = '#f2efe4';
    ctx.font = 'bold 58px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('E=mc²', 128, 100);
    const face = new THREE.Mesh(
      new THREE.BoxGeometry(0.31, 0.22, 0.026),
      new THREE.MeshStandardMaterial({ map: new THREE.CanvasTexture(cv), roughness: 0.85 })
    );
    face.position.z = 0.002;
    board.add(frame, face);
    // se sujeta en la mano izquierda (relativo a la mano)
    board.position.set(0, -0.12, 0.17);
    board.rotation.set(-0.3, 0.18, 0.1);
    armL.userData.hand.add(board);
  }

  return { group, body, head, armL, armR, legL, legR, board };
}
