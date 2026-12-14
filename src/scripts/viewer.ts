// The 3D view of a part, drawn as a line drawing: white faces, ink edges with
// hidden lines removed, and a heavier outline. Pointing at a piece highlights it
// and its table row; clicking keeps it highlighted. Models come from scripts/draw-parts.py (see pack there).
import {
  BufferAttribute, BufferGeometry, Color, DoubleSide, InstancedBufferAttribute, InstancedBufferGeometry,
  LinearFilter, Mesh, MeshBasicMaterial, NearestFilter, OrthographicCamera, PlaneGeometry, Scene,
  ShaderMaterial, Vector2, Vector3, WebGLRenderer, WebGLRenderTarget,
} from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

interface Head {
  q: number;
  radius: number;
  view: [number, number, number];
  pieces: { id: string; bought: boolean; vertices: number; faces: number; sharp: number; soft: number }[];
}

interface Piece {
  id: string;
  mesh: Mesh<BufferGeometry, MeshBasicMaterial>;
  idMaterial: ShaderMaterial;
  row: HTMLElement | null;
}

const PAPER = new Color(0xffffff);
const TINT = new Color(0xd9d9d9);
const INK = new Color(0x111111);
const ID_WIDTH = 280; // pixels across the small picture used to find visible pieces

async function load(url: string) {
  const res = await fetch(url);
  if (!res.ok || !res.body) throw new Error(`${url}: ${res.status}`);
  const buf = await new Response(res.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const size = new DataView(buf).getUint32(0, true);
  const head: Head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, size)));
  let at = 4 + size;
  const table = (rows: number, cols: number) => {
    const n = rows * cols;
    const b = new Uint8Array(buf, at, n * 4);
    at += n * 4;
    const out = new Int32Array(n);
    let v = 0;
    for (let i = 0; i < n; i++) {
      const d = (b[i] | (b[n + i] << 8) | (b[2 * n + i] << 16) | (b[3 * n + i] << 24)) >>> 0;
      v += d & 1 ? -((d + 1) / 2) : d / 2;
      // stored column by column; wanted row by row
      out[(i % rows) * cols + Math.floor(i / rows)] = v;
    }
    return out;
  };
  return {
    head,
    pieces: head.pieces.map((p) => ({
      ...p,
      position: Float32Array.from(table(p.vertices, 3), (v) => v * head.q),
      index: table(p.faces, 3),
      sharpEdges: table(p.sharp, 2),
      softEdges: table(p.soft, 4),
    })),
  };
}

// One quad per edge, widened on screen to a width in device pixels. Soft edges are dropped unless the
// surface turns away there.
function edgeGeometry(position: Float32Array, sharp: Int32Array, soft: Int32Array) {
  const n = sharp.length / 2 + soft.length / 4;
  const ends = new Float32Array(n * 6);
  const sides = new Float32Array(n * 6);
  const isSoft = new Float32Array(n);
  const put = (to: Float32Array, at: number, v: number) => to.set(position.subarray(v * 3, v * 3 + 3), at);
  let e = 0;
  for (let i = 0; i < sharp.length; i += 2, e++) {
    put(ends, e * 6, sharp[i]);
    put(ends, e * 6 + 3, sharp[i + 1]);
  }
  for (let i = 0; i < soft.length; i += 4, e++) {
    put(ends, e * 6, soft[i]);
    put(ends, e * 6 + 3, soft[i + 1]);
    put(sides, e * 6, soft[i + 2]);
    put(sides, e * 6 + 3, soft[i + 3]);
    isSoft[e] = 1;
  }
  const g = new InstancedBufferGeometry();
  g.setAttribute('position', new BufferAttribute(new Float32Array([0, -1, 0, 1, -1, 0, 1, 1, 0, 0, 1, 0]), 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  const split = (src: Float32Array, o: number) => {
    const out = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) out.set(src.subarray(i * 6 + o, i * 6 + o + 3), i * 3);
    return new InstancedBufferAttribute(out, 3);
  };
  g.setAttribute('a', split(ends, 0));
  g.setAttribute('b', split(ends, 3));
  g.setAttribute('c', split(sides, 0));
  g.setAttribute('d', split(sides, 3));
  g.setAttribute('soft', new InstancedBufferAttribute(isSoft, 1));
  g.instanceCount = n;
  return g;
}

const edgeMaterial = (width: number, size: { value: Vector2 }, lift: { value: number }) =>
  new ShaderMaterial({
    uniforms: { size, lift, width: { value: width }, ink: { value: INK } },
    side: DoubleSide,
    vertexShader: /* glsl */ `
      attribute vec3 a, b, c, d;
      attribute float soft;
      uniform vec2 size;
      uniform float lift, width;
      vec4 clip(vec3 p) { return projectionMatrix * modelViewMatrix * vec4(p, 1.0); }
      float side(vec2 p, vec2 q, vec2 r) { return (q.x - p.x) * (r.y - p.y) - (q.y - p.y) * (r.x - p.x); }
      void main() {
        vec4 p = clip(a), q = clip(b);
        vec2 P = p.xy * size, Q = q.xy * size;
        if (soft > 0.5 && side(P, Q, clip(c).xy * size) * side(P, Q, clip(d).xy * size) <= 0.0) {
          gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
          return;
        }
        vec2 along = Q - P;
        float len = length(along);
        along = len > 1e-4 ? along / len : vec2(1.0, 0.0);
        vec2 off = vec2(-along.y, along.x) * position.y + along * (position.x * 2.0 - 1.0) * 0.6;
        gl_Position = mix(p, q, position.x);
        gl_Position.xy += off * width / size;
        gl_Position.z -= lift;
      }`,
    fragmentShader: /* glsl */ `
      uniform vec3 ink;
      void main() {
        gl_FragColor = vec4(ink, 1.0);
        #include <colorspace_fragment>
      }`,
  });

const flat = (n: number) =>
  new ShaderMaterial({
    uniforms: { n: { value: n / 255 } },
    side: DoubleSide,
    vertexShader: 'void main() { gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform float n; void main() { gl_FragColor = vec4(n, 1.0, 0.0, 1.0); }',
  });

export async function start(root: HTMLElement) {
  const stage = root.querySelector<HTMLElement>('.stage')!;
  const { head, pieces: data } = await load(root.dataset.model!);

  const renderer = new WebGLRenderer({ antialias: true, alpha: true });
  // Fail here, so that the plain drawing stays, rather than show a broken view.
  renderer.debug.onShaderError = () => { throw new Error('a shader did not compile'); };
  const canvas = renderer.domElement;
  const size = { value: new Vector2(1, 1) }; // in device pixels
  const lift = { value: 0 };
  const scene = new Scene();
  const camera = new OrthographicCamera(-1, 1, 1, -1, 0.1, head.radius * 8);
  const home = new Vector3(...head.view).multiplyScalar(head.radius * 4);
  camera.up.set(0, 0, 1);
  camera.position.copy(home);

  const ratio = Math.min(window.devicePixelRatio || 1, 2);
  const printedEdges = edgeMaterial(1.05 * ratio, size, lift);
  const boughtEdges = edgeMaterial(0.75 * ratio, size, lift);
  const edges: Mesh[] = [];
  const pieces: Piece[] = data.map((p, i) => {
    const g = new BufferGeometry();
    g.setAttribute('position', new BufferAttribute(p.position, 3));
    g.setIndex(new BufferAttribute(new Uint32Array(p.index.buffer), 1));
    const mesh = new Mesh(
      g,
      new MeshBasicMaterial({
        color: PAPER, side: DoubleSide, toneMapped: false, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1,
      }),
    );
    const line = new Mesh(edgeGeometry(p.position, p.sharpEdges, p.softEdges), p.bought ? boughtEdges : printedEdges);
    line.frustumCulled = false;
    line.renderOrder = 1;
    edges.push(line);
    scene.add(mesh, line);
    const row = root.querySelector<HTMLElement>(`[data-piece="${p.id}"]`);
    return { id: p.id, mesh, idMaterial: flat(i + 1), row };
  });

  // The outline: ink wherever the paper is within a pixel or so of the part.
  const mask = new WebGLRenderTarget(1, 1, { minFilter: LinearFilter, magFilter: LinearFilter });
  const outline = new Mesh(
    new PlaneGeometry(2, 2),
    new ShaderMaterial({
      uniforms: { mask: { value: mask.texture }, size, ink: { value: INK }, reach: { value: 1.3 * ratio } },
      transparent: true,
      depthTest: false,
      depthWrite: false,
      vertexShader: 'varying vec2 at; void main() { at = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
      fragmentShader: /* glsl */ `
        uniform sampler2D mask;
        uniform vec2 size;
        uniform vec3 ink;
        uniform float reach;
        varying vec2 at;
        void main() {
          float near = 0.0;
          for (int i = 0; i < 16; i++) {
            float t = float(i) * 0.3926991;
            vec2 d = vec2(cos(t), sin(t)) / size;
            near = max(near, max(texture2D(mask, at + d * reach).g, texture2D(mask, at + d * reach * 0.5).g));
          }
          gl_FragColor = vec4(ink, near);
          #include <colorspace_fragment>
        }`,
    }),
  );
  outline.frustumCulled = false;
  const outlineScene = new Scene().add(outline);

  // A small picture of which piece is in front at each point.
  const ids = new WebGLRenderTarget(1, 1, { minFilter: NearestFilter, magFilter: NearestFilter });
  let idPixels = new Uint8Array(4);
  let idsRead = false;

  const controls = new OrbitControls(camera, canvas);
  controls.enablePan = false;
  controls.minZoom = 0.8;
  controls.maxZoom = 8;
  controls.rotateSpeed = 0.8;
  // Leave up-and-down swipes to the page, and only zoom with the wheel when
  // the person means to (pinch on a trackpad, or ctrl / cmd).
  canvas.style.touchAction = 'pan-y';
  canvas.addEventListener('wheel', (e) => { if (!e.ctrlKey && !e.metaKey) e.stopImmediatePropagation(); }, { capture: true });

  let active: Piece | null = null;
  function highlight(p: Piece | null) {
    if (p === active) return;
    for (const [q, on] of [[active, false], [p, true]] as const) {
      q?.row?.classList.toggle('on', on);
      q?.mesh.material.color.copy(on ? TINT : PAPER);
    }
    active = p;
    draw();
  }
  function pieceAt(e: MouseEvent) {
    if (!idsRead) renderer.readRenderTargetPixels(ids, 0, 0, ids.width, ids.height, idPixels);
    idsRead = true;
    const b = canvas.getBoundingClientRect();
    const x = Math.floor(((e.clientX - b.left) / b.width) * ids.width);
    const y = Math.floor((1 - (e.clientY - b.top) / b.height) * ids.height);
    const p = pieces[idPixels[(y * ids.width + x) * 4] - 1];
    return p?.row ? p : null;
  }
  // A click keeps a piece highlighted; pointing at another shows that one meanwhile.
  let chosen: Piece | null = null;
  const choose = (p: Piece | null) => {
    chosen = p === chosen ? null : p;
    highlight(chosen);
  };
  for (const p of pieces) {
    p.row?.addEventListener('pointerenter', () => highlight(p));
    p.row?.addEventListener('pointerleave', () => highlight(chosen));
    p.row?.addEventListener('click', () => choose(p));
  }
  canvas.addEventListener('pointermove', (e) => {
    if (e.buttons || e.pointerType === 'touch') return;
    highlight(pieceAt(e) ?? chosen);
  });
  canvas.addEventListener('pointerleave', () => highlight(chosen));
  // The end of a drag is also a click; only count those that stayed put.
  let down = [0, 0];
  canvas.addEventListener('pointerdown', (e) => (down = [e.clientX, e.clientY]));
  canvas.addEventListener('click', (e) => {
    if (Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 5) choose(pieceAt(e));
  });

  let width = 0;
  let height = 0;
  let queued = false;
  function draw() {
    if (queued) return;
    queued = true;
    requestAnimationFrame(() => {
      queued = false;
      render();
    });
  }

  function render() {
    if (!width) return;
    // Lift the lines about a pixel towards the viewer, so faces don't cut into them.
    const mmPerPixel = (camera.right - camera.left) / camera.zoom / width;
    lift.value = (2 * (mmPerPixel * 1.1 + 0.02)) / (camera.far - camera.near);
    camera.updateMatrixWorld();

    const paper = pieces.map((p) => p.mesh.material);
    edges.forEach((e) => (e.visible = false));
    pieces.forEach((p) => ((p.mesh as Mesh).material = p.idMaterial));
    renderer.setClearColor(0, 0);
    for (const target of [mask, ids]) {
      renderer.setRenderTarget(target);
      renderer.clear();
      renderer.render(scene, camera);
    }
    renderer.setRenderTarget(null);
    pieces.forEach((p, i) => (p.mesh.material = paper[i]));
    edges.forEach((e) => (e.visible = true));

    renderer.autoClear = false;
    renderer.clear();
    renderer.render(outlineScene, camera);
    renderer.render(scene, camera);
    idsRead = false;
  }

  function resize() {
    width = stage.clientWidth;
    height = stage.clientHeight;
    if (!width || !height) return;
    renderer.setPixelRatio(ratio);
    renderer.setSize(width, height);
    size.value.set(width * ratio, height * ratio);
    mask.setSize(width * ratio, height * ratio);
    ids.setSize(ID_WIDTH, Math.round((ID_WIDTH * height) / width));
    idPixels = new Uint8Array(ids.width * ids.height * 4);
    // The part fits whichever way it is turned.
    const perPixel = (head.radius * 2.04) / Math.min(height, width);
    camera.right = (width / 2) * perPixel;
    camera.top = (height / 2) * perPixel;
    camera.left = -camera.right;
    camera.bottom = -camera.top;
    camera.updateProjectionMatrix();
    draw();
  }

  const reset = root.querySelector<HTMLButtonElement>('[data-do="reset"]')!;
  const zoom = (by: number) => {
    camera.zoom = Math.min(controls.maxZoom, Math.max(controls.minZoom, camera.zoom * by));
    camera.updateProjectionMatrix();
    reset.disabled = false;
    draw();
  };
  root.querySelector('[data-do="in"]')!.addEventListener('click', () => zoom(1.3));
  root.querySelector('[data-do="out"]')!.addEventListener('click', () => zoom(1 / 1.3));
  reset.addEventListener('click', () => {
    camera.position.copy(home);
    camera.zoom = 1;
    camera.updateProjectionMatrix();
    controls.update();
    reset.disabled = true;
  });
  reset.disabled = true;
  controls.addEventListener('start', () => (reset.disabled = false));
  controls.addEventListener('change', draw);

  canvas.tabIndex = 0;
  canvas.setAttribute('role', 'img');
  canvas.setAttribute('aria-label', `${root.dataset.title}, 3D drawing. Arrow keys turn it, plus and minus zoom.`);
  canvas.addEventListener('keydown', (e) => {
    const turn = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
    if (turn) {
      const r = camera.position.length();
      const round = Math.atan2(camera.position.y, camera.position.x) + turn[0] * 0.15;
      const down = Math.min(Math.PI - 0.01, Math.max(0.01, Math.acos(camera.position.z / r) + turn[1] * 0.15));
      camera.position.set(Math.sin(down) * Math.cos(round), Math.sin(down) * Math.sin(round), Math.cos(down)).multiplyScalar(r);
      controls.update();
      reset.disabled = false;
    } else if (e.key === '+' || e.key === '=') zoom(1.3);
    else if (e.key === '-') zoom(1 / 1.3);
    else return;
    e.preventDefault();
  });

  controls.update();
  resize();
  render();
  stage.append(canvas);
  new ResizeObserver(resize).observe(stage);
  root.classList.add('live');
}
