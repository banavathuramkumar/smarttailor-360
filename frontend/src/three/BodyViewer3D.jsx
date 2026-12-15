import React, { useEffect, useMemo, useRef, useState } from 'react';
import * as THREE from 'three';
import { BODY_MESH_DATA } from './bodyMeshData';
import { buildFemaleMeshArrays } from './femaleMeshBuilder';

export const MEASUREMENT_LINES = [
  { key: 'chest_circumference', label: 'Chest', color: '#3B82F6', parts: [2] },
  { key: 'waist_circumference', label: 'Waist', color: '#10B981', parts: [3] },
  { key: 'hip_circumference', label: 'Hip', color: '#8B5CF6', parts: [6, 7] },
  { key: 'shoulder_width', label: 'Shoulder', color: '#F97316', parts: [8, 19] },
  { key: 'neck_circumference', label: 'Neck', color: '#06B6D4', parts: [1] },
  { key: 'sleeve_length', label: 'Sleeve', color: '#EF4444', parts: [9, 10, 11, 20, 21, 22] },
  { key: 'inseam', label: 'Inseam', color: '#EAB308', parts: [14, 15, 16, 25, 26, 27] },
];

const decodeBase64 = (b64, TypedArray) => {
  const binary = atob(b64);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i++) {
    bytes[i] = binary.charCodeAt(i);
  }
  return new TypedArray(bytes.buffer);
};

function buildBodyGeometries(gender = 'male') {
  let P;
  let idx;
  let fp;
  if (gender === 'female') {
    ({ P, idx, fp } = buildFemaleMeshArrays());
  } else {
    const raw = decodeBase64(BODY_MESH_DATA.pos, Int16Array);
    idx = decodeBase64(BODY_MESH_DATA.idx, Uint16Array);
    fp = decodeBase64(BODY_MESH_DATA.fp, Uint8Array);
    P = Float32Array.from(raw, (v) => v / 30000);
  }

  const tri = [];
  for (let f = 0; f < fp.length; f++) {
    const a = idx[f * 4];
    const b = idx[f * 4 + 1];
    const c = idx[f * 4 + 2];
    const d = idx[f * 4 + 3];
    tri.push(a, b, c);
    if (d !== c) tri.push(a, c, d);
  }

  const tmp = new THREE.BufferGeometry();
  tmp.setAttribute('position', new THREE.BufferAttribute(P, 3));
  tmp.setIndex(tri);
  tmp.computeVertexNormals();
  const N = tmp.attributes.normal.array;
  tmp.dispose();

  const sp = [];
  const sn = [];
  const sid = [];
  const lp = [];
  const ln = [];
  const lid = [];
  const seen = new Map();

  for (let f = 0; f < fp.length; f++) {
    const q = [idx[f * 4], idx[f * 4 + 1], idx[f * 4 + 2], idx[f * 4 + 3]];
    if (q[3] === q[2]) q.pop();
    const pushVert = (v) => {
      sp.push(P[v * 3], P[v * 3 + 1], P[v * 3 + 2]);
      sn.push(N[v * 3], N[v * 3 + 1], N[v * 3 + 2]);
      sid.push(fp[f]);
    };
    for (let t = 1; t < q.length - 1; t++) {
      pushVert(q[0]);
      pushVert(q[t]);
      pushVert(q[t + 1]);
    }
    q.forEach((a, i) => {
      const b = q[(i + 1) % q.length];
      const key = a < b ? a * 65536 + b : b * 65536 + a;
      if (seen.has(key)) return;
      seen.set(key, 1);
      for (const v of [a, b]) {
        lp.push(P[v * 3], P[v * 3 + 1], P[v * 3 + 2]);
        ln.push(N[v * 3], N[v * 3 + 1], N[v * 3 + 2]);
        lid.push(fp[f]);
      }
    });
  }

  const makeGeo = (p, n, id) => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3));
    g.setAttribute('pid', new THREE.Float32BufferAttribute(id, 1));
    return g;
  };

  return {
    solidGeo: makeGeo(sp, sn, sid),
    wireGeo: makeGeo(lp, ln, lid),
  };
}

export default function BodyViewer3D({
  gender = 'male',
  measurementsMap = {},
  unit = 'cm',
  height = 460,
  compact = false,
}) {
  const [selectedKey, setSelectedKey] = useState(null);
  const [showHighlights, setShowHighlights] = useState(true);
  const containerRef = useRef(null);
  const canvasRef = useRef(null);
  const uniformsRef = useRef(null);

  const fmt = (val) => {
    if (val === undefined || val === null || Number.isNaN(Number(val))) return '—';
    const num = Number(val);
    return unit === 'in' ? `${(num / 2.54).toFixed(1)} in` : `${num.toFixed(1)} cm`;
  };

  const activeLine = useMemo(
    () => MEASUREMENT_LINES.find((l) => l.key === selectedKey) || null,
    [selectedKey]
  );

  // Compute subtle anatomical scaling from actual measurements if provided
  const bodyScale = useMemo(() => {
    const chest = Number(measurementsMap?.chest_circumference || 98);
    const hip = Number(measurementsMap?.hip_circumference || 95);
    const chestRatio = Math.min(1.18, Math.max(0.86, chest / 98));
    const hipRatio = Math.min(1.18, Math.max(0.86, hip / 95));
    const avgW = (chestRatio + hipRatio) * 0.5;
    const xScale = gender === 'female' ? avgW * 0.96 : avgW;
    return { x: xScale, y: 1, z: avgW };
  }, [gender, measurementsMap?.chest_circumference, measurementsMap?.hip_circumference]);

  // Update shader highlight uniforms when user clicks a measurement card
  useEffect(() => {
    const U = uniformsRef.current;
    if (!U) return;
    if (!showHighlights || !activeLine) {
      U.sel0.value.set(-10, -10, -10, -10);
      U.sel1.value.set(-10, -10, -10, -10);
      U.selColor.value.set(0.95, 0.55, 0.12);
      return;
    }
    const parts = activeLine.parts;
    U.sel0.value.set(
      parts[0] ?? -10,
      parts[1] ?? -10,
      parts[2] ?? -10,
      parts[3] ?? -10
    );
    U.sel1.value.set(
      parts[4] ?? -10,
      parts[5] ?? -10,
      parts[6] ?? -10,
      parts[7] ?? -10
    );
    const c = new THREE.Color(activeLine.color);
    U.selColor.value.set(c.r, c.g, c.b);
  }, [activeLine, showHighlights]);

  useEffect(() => {
    const canvas = canvasRef.current;
    const container = containerRef.current;
    if (!canvas || !container) return undefined;

    let renderer;
    try {
      renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    } catch {
      return undefined;
    }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setClearColor(0x000000, 0);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(30, 1, 0.05, 50);
    camera.position.set(0, 0.03, 4.15);
    camera.lookAt(0, 0.0, 0);

    const { solidGeo, wireGeo } = buildBodyGeometries(gender);

    const uniforms = {
      sel0: { value: new THREE.Vector4(-10, -10, -10, -10) },
      sel1: { value: new THREE.Vector4(-10, -10, -10, -10) },
      selColor: { value: new THREE.Color('#35d6e8') },
    };
    uniformsRef.current = uniforms;

    const vertexShader = `
      attribute float pid;
      uniform vec4 sel0, sel1;
      varying vec3 n, v;
      varying float s;
      float matchId(float id, vec4 grp) {
        return max(
          max(step(abs(id - grp.x), 0.5), step(abs(id - grp.y), 0.5)),
          max(step(abs(id - grp.z), 0.5), step(abs(id - grp.w), 0.5))
        );
      }
      void main() {
        vec4 m = modelViewMatrix * vec4(position, 1.0);
        v = -m.xyz;
        n = normalMatrix * normal;
        s = max(matchId(pid, sel0), matchId(pid, sel1));
        gl_Position = projectionMatrix * m;
      }
    `;

    const bodyMat = new THREE.ShaderMaterial({
      uniforms,
      vertexShader,
      side: THREE.DoubleSide,
      polygonOffset: true,
      polygonOffsetFactor: 1,
      polygonOffsetUnits: 1,
      fragmentShader: `
        uniform vec3 selColor;
        varying vec3 n, v;
        varying float s;
        void main() {
          float d = abs(dot(normalize(n), normalize(v)));
          float rim = pow(1.0 - d, 2.5);
          vec3 c = mix(vec3(0.035, 0.12, 0.16), vec3(0.05, 0.19, 0.24), d);
          c += vec3(0.18, 0.85, 0.95) * rim * 0.55;
          c = mix(c, selColor, s * 0.65);
          gl_FragColor = vec4(c, 1.0);
        }
      `,
    });

    const linesMat = new THREE.ShaderMaterial({
      uniforms,
      vertexShader,
      transparent: true,
      depthWrite: false,
      fragmentShader: `
        uniform vec3 selColor;
        varying vec3 n, v;
        varying float s;
        void main() {
          float d = abs(dot(normalize(n), normalize(v)));
          vec3 baseWire = vec3(0.30, 0.82, 0.92);
          vec3 c = mix(baseWire, selColor * 1.15, s);
          float a = mix(0.42 + 0.30 * (1.0 - d), 0.95, s);
          gl_FragColor = vec4(c, a);
        }
      `,
    });

    const bodyGroup = new THREE.Group();
    const solidMesh = new THREE.Mesh(solidGeo, bodyMat);
    const wireMesh = new THREE.LineSegments(wireGeo, linesMat);
    bodyGroup.add(solidMesh, wireMesh);
    bodyGroup.scale.set(bodyScale.x, bodyScale.y, bodyScale.z);
    scene.add(bodyGroup);

    const resize = () => {
      const rect = container.getBoundingClientRect();
      const w = Math.max(1, rect.width);
      const h = Math.max(1, rect.height);
      renderer.setSize(w, h, false);
      camera.aspect = w / h;
      const t = Math.tan((camera.fov * Math.PI) / 360);
      const dist = Math.max(2.05 / (2 * t), 1.35 / (2 * t * camera.aspect));
      camera.position.set(0, 0.02, dist);
      camera.lookAt(0, 0, 0);
      camera.updateProjectionMatrix();
    };

    const ro = new ResizeObserver(resize);
    ro.observe(container);
    resize();

    const clock = new THREE.Clock();
    let rafId = 0;
    const animate = () => {
      rafId = requestAnimationFrame(animate);
      const delta = Math.min(clock.getDelta(), 0.05);
      // Strictly vertical Y-axis rotation (no zoom, pan, or tilt)
      bodyGroup.rotation.y += delta * 0.55;
      renderer.render(scene, camera);
    };
    animate();

    return () => {
      cancelAnimationFrame(rafId);
      ro.disconnect();
      solidGeo.dispose();
      wireGeo.dispose();
      bodyMat.dispose();
      linesMat.dispose();
      renderer.dispose();
      uniformsRef.current = null;
    };
  }, [gender, bodyScale.x, bodyScale.y, bodyScale.z]);

  return (
    <div className="relative flex w-full flex-col">
      {/* 3D Canvas Stage — borderless, strictly vertical-axis rotation */}
      <div
        ref={containerRef}
        className="relative flex w-full items-center justify-center overflow-hidden"
        style={{ height }}
      >
        <div
          className="pointer-events-none absolute bottom-4 left-1/2 h-10 w-56 -translate-x-1/2 rounded-full opacity-60 blur-xl"
          style={{ background: 'radial-gradient(ellipse, rgba(53,214,232,0.28), transparent 70%)' }}
        />
        <canvas
          ref={canvasRef}
          className="pointer-events-none block h-full w-full select-none"
          aria-label="3D wireframe human body"
        />

        {!compact && activeLine && (
          <div className="pointer-events-none absolute top-3 left-3 rounded-xl border border-slate-700/80 bg-slate-950/85 px-3.5 py-2 backdrop-blur-md">
            <div className="flex items-center gap-2 text-xs text-slate-300">
              <span
                className="inline-block h-2.5 w-2.5 rounded-full"
                style={{ backgroundColor: activeLine.color }}
              />
              <span>{activeLine.label}</span>
            </div>
            <div className="mt-0.5 text-base font-bold text-white">
              {fmt(measurementsMap[activeLine.key])}
            </div>
          </div>
        )}

        {!compact && (
          <button
            type="button"
            onClick={() => setShowHighlights((s) => !s)}
            className="absolute top-3 right-3 cursor-pointer rounded-lg border border-slate-700/80 bg-slate-900/80 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:border-cyan-400/60 hover:text-white"
          >
            {showHighlights ? 'Hide Highlights' : 'Show Highlights'}
          </button>
        )}
      </div>

      {/* Measurement Legend */}
      {!compact && (
        <div className="mt-3 grid gap-2 [grid-template-columns:repeat(auto-fit,minmax(112px,1fr))]">
          {MEASUREMENT_LINES.map((line) => {
            const isSelected = selectedKey === line.key;
            return (
              <button
                key={line.key}
                type="button"
                onClick={() => setSelectedKey(isSelected ? null : line.key)}
                className={`flex cursor-pointer items-center gap-2 rounded-xl border px-3 py-2 text-left transition ${
                  isSelected
                    ? 'border-cyan-400 bg-cyan-500/15 text-white'
                    : 'border-slate-800 bg-slate-900/70 text-slate-300 hover:border-slate-700 hover:text-white'
                }`}
              >
                <span
                  className="h-2.5 w-2.5 shrink-0 rounded-full"
                  style={{ backgroundColor: line.color }}
                />
                <div className="min-w-0">
                  <div className="truncate text-[11px] font-medium text-slate-400">{line.label}</div>
                  <div className="truncate text-xs font-semibold text-white">
                    {fmt(measurementsMap[line.key])}
                  </div>
                </div>
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
}
