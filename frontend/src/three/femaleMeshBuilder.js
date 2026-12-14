import { BODY_MESH_DATA } from './bodyMeshData';

const pid = (name) => BODY_MESH_DATA.parts.indexOf(name);

const cross = (a, b) => [
  a[1] * b[2] - a[2] * b[1],
  a[2] * b[0] - a[0] * b[2],
  a[0] * b[1] - a[1] * b[0],
];

const catmullRom = (p0, p1, p2, p3, t) => {
  const t2 = t * t;
  const t3 = t2 * t;
  return (
    0.5 *
    (2 * p1 +
      (-p0 + p2) * t +
      (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 +
      (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
  );
};

export function buildFemaleMeshArrays() {
  const V = [];
  const Q = [];
  const F = [];

  function tube(K, nSeg, fn, step = 0.035) {
    const R = [];
    const n = K.length;
    for (let i = 0; i < n - 1; i++) {
      const a = K[Math.max(i - 1, 0)];
      const b = K[i];
      const c = K[i + 1];
      const d = K[Math.min(i + 2, n - 1)];
      const m = Math.max(
        1,
        Math.round(Math.hypot(c[0] - b[0], c[1] - b[1], c[2] - b[2]) / step)
      );
      for (let k = 0; k < m; k++) {
        R.push({
          v: [0, 1, 2, 3, 4].map((q) => catmullRom(a[q], b[q], c[q], d[q], k / m)),
          s: i,
        });
      }
    }
    R.push({ v: K[n - 1].slice(0, 5), s: n - 2 });

    const base = V.length / 3;
    R.forEach((r, i) => {
      const p = R[Math.max(i - 1, 0)].v;
      const q = R[Math.min(i + 1, R.length - 1)].v;
      let t = [q[0] - p[0], q[1] - p[1], q[2] - p[2]];
      const l = Math.hypot(...t) || 1;
      t = t.map((x) => x / l);
      const ref = Math.abs(t[2]) > 0.9 ? [0, 1, 0] : [0, 0, 1];
      let u = cross(ref, t);
      const ul = Math.hypot(...u) || 1;
      u = u.map((x) => x / ul);
      const w = cross(t, u);
      for (let j = 0; j < nSeg; j++) {
        const th = (j / nSeg) * 6.283185;
        const cs = Math.cos(th) * r.v[3];
        const sn = Math.sin(th) * r.v[4];
        V.push(
          r.v[0] + u[0] * cs + w[0] * sn,
          r.v[1] + u[1] * cs + w[1] * sn,
          r.v[2] + u[2] * cs + w[2] * sn
        );
      }
    });

    for (let i = 0; i < R.length - 1; i++) {
      for (let j = 0; j < nSeg; j++) {
        const j2 = (j + 1) % nSeg;
        const a = base + i * nSeg + j;
        const b = base + i * nSeg + j2;
        const c = base + (i + 1) * nSeg + j2;
        const d = base + (i + 1) * nSeg + j;
        Q.push(a, b, c, d);
        let mx = 0;
        let my = 0;
        let mz = 0;
        [a, b, c, d].forEach((x) => {
          mx += V[x * 3] / 4;
          my += V[x * 3 + 1] / 4;
          mz += V[x * 3 + 2] / 4;
        });
        F.push(fn(R[i].s, mx, my, mz, R[i].v[2]));
      }
    }
    return [base, V.length / 3];
  }

  const keyId = (K, pre = '') => (s) => pid(pre + K[s][5]);

  // Head & Neck
  const head = tube(
    [
      [0, 1, 0, 0.001, 0.001],
      [0, 0.99, 0, 0.04, 0.05],
      [0, 0.96, 0, 0.075, 0.09],
      [0, 0.9, 0.01, 0.095, 0.115],
      [0, 0.83, 0.015, 0.098, 0.12],
      [0, 0.77, 0.02, 0.085, 0.105],
      [0, 0.73, 0.02, 0.062, 0.075],
      [0, 0.7, 0, 0.05, 0.055],
    ].map((k) => [...k, 'head']),
    28,
    () => pid('head'),
    0.03
  );

  tube(
    [
      [0, 0.74, 0, 0.052, 0.056],
      [0, 0.66, 0, 0.054, 0.058],
      [0, 0.6, 0, 0.06, 0.065],
    ],
    20,
    () => pid('neck')
  );

  // Female torso tuned to match reference silhouette (hourglass waist + fuller hips)
  const torso = tube(
    [
      [0, 0.67, 0, 0.06, 0.065],
      [0, 0.635, 0, 0.15, 0.085],
      [0, 0.6, 0, 0.25, 0.1],
      [0, 0.55, 0, 0.27, 0.115],
      [0, 0.46, 0, 0.245, 0.125],
      [0, 0.38, 0, 0.21, 0.11],
      [0, 0.29, 0, 0.172, 0.092],
      [0, 0.18, 0, 0.188, 0.1],
      [0, 0.08, 0, 0.238, 0.118],
      [0, -0.02, 0, 0.268, 0.128],
      [0, -0.1, 0, 0.25, 0.115],
      [0, -0.15, 0, 0.2, 0.09],
    ],
    40,
    (s, x, y, z, cz) => {
      const f = z > cz;
      return pid(
        f
          ? y > 0.36
            ? 'chest'
            : y > 0.12
            ? 'abdomen'
            : 'pelvis'
          : y > 0.3
          ? 'upperback'
          : y > 0
          ? 'lowerback'
          : 'glutes'
      );
    },
    0.028
  );

  const A = [
    [0.25, 0.58, 0, 0.072, 0.072, 'shoulder'],
    [0.31, 0.47, 0, 0.062, 0.062, 'upperarm'],
    [0.38, 0.37, 0, 0.055, 0.055, 'upperarm'],
    [0.45, 0.29, 0, 0.048, 0.048, 'elbow'],
    [0.49, 0.22, 0.01, 0.05, 0.048, 'forearm'],
    [0.55, 0.11, 0.03, 0.042, 0.04, 'forearm'],
    [0.6, 0.03, 0.04, 0.027, 0.029, 'wrist'],
    [0.63, -0.02, 0.045, 0.035, 0.017, 'hand'],
    [0.66, -0.1, 0.05, 0.038, 0.016, 'hand'],
    [0.675, -0.17, 0.05, 0.029, 0.013, 'hand'],
    [0.68, -0.2, 0.05, 0.001, 0.001, 'hand'],
  ];

  const Lg = (x) => [
    [x * 0.115, -0.04, 0, 0.112, 0.125, 'thigh'],
    [x * 0.108, -0.2, 0.005, 0.105, 0.112, 'thigh'],
    [x * 0.098, -0.36, 0, 0.096, 0.098, 'thigh'],
    [x * 0.092, -0.5, 0, 0.07, 0.073, 'knee'],
    [x * 0.09, -0.6, -0.005, 0.068, 0.076, 'lowerleg'],
    [x * 0.088, -0.7, -0.015, 0.064, 0.078, 'lowerleg'],
    [x * 0.086, -0.82, -0.01, 0.048, 0.054, 'lowerleg'],
    [x * 0.085, -0.92, -0.005, 0.039, 0.043, 'ankle'],
    [x * 0.085, -0.965, 0, 0.039, 0.044, 'ankle'],
  ];

  const Ft = (x) => [
    [x * 0.085, -0.958, -0.05, 0.037, 0.039, 'foot'],
    [x * 0.085, -0.972, 0.02, 0.043, 0.029, 'foot'],
    [x * 0.085, -0.982, 0.1, 0.049, 0.02, 'foot'],
    [x * 0.087, -0.988, 0.17, 0.043, 0.012, 'foot'],
    [x * 0.088, -0.99, 0.205, 0.012, 0.008, 'foot'],
    [x * 0.088, -0.99, 0.215, 0.001, 0.001, 'foot'],
  ];

  [1, -1].forEach((sx) => {
    const pre = sx > 0 ? 'L_' : 'R_';
    const arm = A.map((k) => [k[0] * sx, k[1], k[2], k[3], k[4], k[5]]);
    const leg = Lg(sx);
    const ft = Ft(sx);
    tube(arm, 24, keyId(arm, pre), 0.03);
    tube(leg, 28, keyId(leg, pre), 0.035);
    tube(ft, 16, keyId(ft, pre), 0.025);
  });

  // Shaping: bust, glutes, nose, ears
  const g2 = (dx, dy, s) => Math.exp(-(dx * dx + dy * dy) / (2 * s * s));
  for (let v = torso[0]; v < torso[1]; v++) {
    const x = V[v * 3];
    const y = V[v * 3 + 1];
    const z = V[v * 3 + 2];
    if (z > 0.03) {
      [-1, 1].forEach((sx) => {
        V[v * 3 + 2] += 0.068 * g2(x - sx * 0.095, y - 0.43, 0.052);
      });
    }
    if (z < -0.02) {
      V[v * 3 + 2] -= 0.055 * g2(Math.abs(x) - 0.1, y + 0.04, 0.07);
    }
  }
  for (let v = head[0]; v < head[1]; v++) {
    const x = V[v * 3];
    const y = V[v * 3 + 1];
    const z = V[v * 3 + 2];
    if (z > 0.07) {
      V[v * 3 + 2] += 0.035 * g2(x, (y - 0.82) * 0.5, 0.02);
    }
    if (Math.abs(x) > 0.07) {
      V[v * 3] += Math.sign(x) * 0.02 * g2(z, y - 0.84, 0.03);
    }
  }

  return {
    P: Float32Array.from(V),
    idx: Uint16Array.from(Q),
    fp: Uint8Array.from(F),
  };
}
