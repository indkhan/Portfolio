import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { projects } from "../data/site";
import { chartScreen } from "./chart-screen";

/* One belt, six suitcases, one desk. Everything is baked in Blender (see
   /blender), so materials are unlit and the only work here is motion. */

const CASES = [
  "mughalsarai",
  "tripoli",
  "delhi",
  "jazan",
  "saarbruecken",
  "empty",
] as const;
const STEP = 6.4;
/** The empty case waits further down the belt, on its own. */
const slot = (i: number) => (i === LAST ? i + 2 : i) * STEP;
const OPEN = THREE.MathUtils.degToRad(-102);
const LAST = CASES.length - 1; // the empty one
const DESK = new THREE.Vector3(0, 0, -400);
const NIGHT = "#16203a";

const SKY: Record<string, string> = {
  hero: "#ffcf94",
  mughalsarai: "#ffcb8f",
  tripoli: "#a3dfe8",
  delhi: "#f7a9a0",
  jazan: "#c9a0d8",
  saarbruecken: "#bcd9cf",
  empty: "#c9d3ff",
};

type Shot = {
  target: THREE.Vector3;
  az: number;
  el: number;
  dist: number;
  sx: number;
  sy: number;
  sky: THREE.Color;
};
type Pop = {
  node: THREE.Object3D;
  delay: number;
  kick: number;
  base: THREE.Vector3;
  anim: string | null;
};
type Case = {
  group: THREE.Group;
  lid: THREE.Object3D[];
  pops: Pop[];
  open: number;
  speed: number;
};

const clamp = THREE.MathUtils.clamp;
const lerp = THREE.MathUtils.lerp;
const smooth = (t: number) => t * t * (3 - 2 * t);
const backOut = (t: number) =>
  1 + 2.2 * Math.pow(t - 1, 3) + 1.2 * Math.pow(t - 1, 2);

export async function start() {
  const canvas = document.querySelector<HTMLCanvasElement>("#stage")!;
  const small = () => innerWidth < 800 || innerWidth / innerHeight < 0.95;
  const lite = matchMedia("(pointer: coarse)").matches || innerWidth < 800;

  const renderer = new THREE.WebGLRenderer({
    canvas,
    antialias: true,
    powerPreference: "high-performance",
  });
  renderer.setPixelRatio(Math.min(devicePixelRatio, lite ? 1.6 : 1.75));
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(SKY.hero);
  scene.fog = new THREE.Fog(SKY.hero, 20, 44);
  const camera = new THREE.PerspectiveCamera(30, 1, 0.5, 90);

  /* ---------- loading ---------- */
  const gltf = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const textures = new THREE.TextureLoader();
  const size = lite ? 1024 : 2048;
  const map = async (url: string) => {
    const t = await textures.loadAsync(url);
    t.colorSpace = THREE.SRGBColorSpace;
    t.flipY = false;
    t.anisotropy = 8;
    renderer.initTexture(t);
    return t;
  };

  /** Belts dissolve into the background towards the floor. */
  const sink = (m: THREE.MeshBasicMaterial) => {
    m.onBeforeCompile = (s) => {
      s.vertexShader = s.vertexShader
        .replace("#include <common>", "#include <common>\nvarying float vY;")
        .replace(
          "#include <fog_vertex>",
          "#include <fog_vertex>\nvY = (modelMatrix * vec4(transformed, 1.0)).y;",
        );
      s.fragmentShader = s.fragmentShader
        .replace("#include <common>", "#include <common>\nvarying float vY;")
        .replace(
          "#include <fog_fragment>",
          "#include <fog_fragment>\ngl_FragColor.rgb = mix(fogColor, gl_FragColor.rgb, smoothstep(-0.62, -0.16, vY));",
        );
    };
    return m;
  };

  const line = new THREE.Group();
  scene.add(line);
  const cases: Case[] = [];

  async function loadCase(name: string, i: number) {
    const [g, tex] = await Promise.all([
      gltf.loadAsync(`/world/${name}.glb`),
      map(`/world/${name}-${size}.webp`),
    ]);
    const mat = new THREE.MeshBasicMaterial({ map: tex });
    const group = g.scene as THREE.Group;
    const c: Case = { group, lid: [], pops: [], open: 0, speed: 0 };
    for (const node of [...group.children]) {
      const mesh = node as THREE.Mesh;
      if (node.name === "belt") node.scale.x = 1.004; // hide the joins
      mesh.material =
        node.name === "belt"
          ? sink(new THREE.MeshBasicMaterial({ map: tex }))
          : mat;
      if (node.name.startsWith("lid")) c.lid.push(node);
      if (/^(pop|anim)_/.test(node.name)) {
        c.pops.push({
          node,
          delay: clamp(
            (node.position.x + 2) / 4 + (node.position.z + 1) * 0.12,
            0,
            1,
          ),
          kick: 0,
          base: node.position.clone(),
          anim: node.name.startsWith("anim_") ? node.name.slice(5) : null,
        });
      }
    }
    group.position.x = slot(i);
    group.userData.index = i;
    line.add(group);
    cases[i] = c;
  }

  async function loadBelt() {
    const [g, tex] = await Promise.all([
      gltf.loadAsync("/world/blank.glb"),
      map("/world/blank-1024.webp"),
    ]);
    const mat = sink(new THREE.MeshBasicMaterial({ map: tex }));
    const mesh = g.scene.children[0] as THREE.Mesh;
    for (const i of [-6, -5, -4, -3, -2, -1, 5, 6, 8, 9, 10]) {
      const m = new THREE.Mesh(mesh.geometry, mat);
      m.position.x = i * STEP;
      m.scale.x = 1.004;
      line.add(m);
    }
  }

  /* ---------- the desk ---------- */
  const desk = new THREE.Group();
  desk.position.copy(DESK);
  desk.visible = false;
  scene.add(desk);
  const glow = { value: new THREE.Color(projects[0].glow) };
  const glowTarget = new THREE.Color(projects[0].glow);
  const blank = new THREE.DataTexture(new Uint8Array([8, 9, 12, 255]), 1, 1);
  blank.needsUpdate = true;
  const screenMat = new THREE.ShaderMaterial({
    uniforms: { a: { value: blank }, b: { value: blank }, t: { value: 1 } },
    vertexShader:
      "varying vec2 u; void main(){ u = vec2(uv.x, 1. - uv.y); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }",
    fragmentShader: `uniform sampler2D a, b; uniform float t; varying vec2 u;
      void main(){
        float k = u.y + t;
        vec3 c = k < 1. ? texture2D(a, vec2(u.x, k)).rgb : texture2D(b, vec2(u.x, k - 1.)).rgb;
        c = mix(vec3(.004), c, smoothstep(0., .006, abs(k - 1.) + step(.999, t) + step(t, .001)));
        gl_FragColor = vec4(c, 1.);
        #include <colorspace_fragment>
      }`,
  });
  const screens = projects.map((p) => {
    if (!p.video) {
      const chart = chartScreen();
      return {
        video: null as HTMLVideoElement | null,
        tex: chart.texture as THREE.Texture,
        source: chart.canvas as CanvasImageSource,
        draw: chart.draw,
        restart: chart.restart,
      };
    }
    const video = document.createElement("video");
    Object.assign(video, {
      muted: true,
      loop: true,
      playsInline: true,
      preload: "none",
    });
    video.src = p.video;
    const tex = new THREE.VideoTexture(video);
    tex.colorSpace = THREE.SRGBColorSpace;
    return {
      video,
      tex: tex as THREE.Texture,
      source: video as CanvasImageSource,
      draw: null,
      restart: null,
    };
  });
  let deskState: "idle" | "loading" | "ready" = "idle";
  async function loadDesk() {
    if (deskState !== "idle") return;
    deskState = "loading";
    const [g, base, lit, ...photos] = await Promise.all([
      gltf.loadAsync("/world/room.glb"),
      map(`/world/room-${size}.webp`),
      map("/world/glow-1024.webp"),
      map("/world/photo-0.webp"),
      map("/world/photo-1.webp"),
      map("/world/photo-2.webp"),
    ]);
    const mat = new THREE.MeshBasicMaterial({ map: base, fog: false });
    mat.onBeforeCompile = (s) => {
      s.uniforms.lit = { value: lit };
      s.uniforms.glow = glow;
      s.fragmentShader = s.fragmentShader
        .replace(
          "#include <common>",
          "#include <common>\nuniform sampler2D lit; uniform vec3 glow;",
        )
        .replace(
          "#include <map_fragment>",
          "#include <map_fragment>\ndiffuseColor.rgb += texture2D(lit, vMapUv).rgb * glow;",
        );
    };
    for (const node of [...g.scene.children]) {
      const mesh = node as THREE.Mesh;
      if (node.name === "screen") mesh.material = screenMat;
      else if (node.name.startsWith("photo")) {
        mesh.material = new THREE.MeshBasicMaterial({
          map: photos[+node.name.slice(5)],
          color: "#8a7f86",
          fog: false,
        });
      } else mesh.material = mat;
      desk.add(node);
    }
    deskState = "ready";
  }

  let playing = -1;
  function show(i: number) {
    if (i === playing) return;
    const next = screens[i];
    if (playing >= 0) screenMat.uniforms.a.value = screens[playing].tex;
    screenMat.uniforms.b.value = next.tex;
    screenMat.uniforms.t.value = playing >= 0 ? 0 : 1;
    playing = i;
    glowTarget.set(projects[i].glow);
    next.restart?.();
    screens.forEach((s, k) =>
      k === i ? s.video?.play().catch(() => {}) : s.video?.pause(),
    );
    // have the neighbour ready so the next scroll does not show an empty screen
    const after = screens[i + 1]?.video;
    if (after) after.preload = "auto";
  }
  function hush() {
    if (playing < 0) return;
    screens.forEach((s) => s.video?.pause());
    screenMat.uniforms.a.value = screenMat.uniforms.b.value;
    playing = -1;
  }
  const probe = document.createElement("canvas");
  probe.width = probe.height = 4;
  const probeCtx = probe.getContext("2d", { willReadFrequently: true })!;
  const sampled = new THREE.Color();
  function sampleGlow() {
    const s = screens[playing];
    if (!s || (s.video && s.video.readyState < 2)) return;
    probeCtx.drawImage(s.source, 0, 0, 4, 4);
    const d = probeCtx.getImageData(0, 0, 4, 4).data;
    let r = 0,
      g = 0,
      b = 0;
    for (let i = 0; i < d.length; i += 4) {
      r += d[i];
      g += d[i + 1];
      b += d[i + 2];
    }
    sampled.setRGB(r / 4080, g / 4080, b / 4080, THREE.SRGBColorSpace);
    // dark footage still lights the room a little, in the project's own colour
    glowTarget.set(projects[playing].glow).multiplyScalar(0.16).add(sampled);
  }

  /* ---------- camera ---------- */
  const FOV = 30;
  const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
  const fit = (w: number, fw: number, h: number, fh: number) => {
    const t = Math.tan(THREE.MathUtils.degToRad(FOV / 2));
    return Math.max(w / (2 * t * camera.aspect * fw), h / (2 * t * fh));
  };
  function shot(name: string): Shot {
    const m = small();
    if (name === "hero") {
      const s = { sky: new THREE.Color(SKY.hero), sx: 0, sy: 0 };
      return m
        ? {
            ...s,
            target: V(1.9, 1.3, 0),
            az: -0.62,
            el: 0.36,
            dist: fit(5.6, 0.98, 4, 0.42),
            sx: 0.02,
            sy: 0.2,
          }
        : {
            ...s,
            target: V(5.4, 1.2, 0),
            az: -0.6,
            el: 0.17,
            dist: fit(13, 0.9, 5.4, 0.52),
            sx: 0,
            sy: 0.19,
          };
    }
    if (name.startsWith("desk")) {
      const i = +name.slice(4);
      const sky = new THREE.Color(NIGHT);
      const sway = [0.16, -0.1, 0.24, 0.05, 0.2, -0.04][i];
      const el = [0.12, 0.2, 0.1, 0.26, 0.14, 0.18][i];
      return m
        ? {
            sky,
            target: V(0, 1.1, DESK.z),
            az: sway * 0.6,
            el,
            dist: fit(2.95, 0.96, 1.7, 0.36),
            sx: 0,
            sy: -0.24,
          }
        : {
            sky,
            target: V(0.1, 1.05, DESK.z),
            az: sway,
            el,
            dist: fit(3.1, 0.5, 2.1, 0.62),
            sx: 0.17,
            sy: -0.02,
          };
    }
    const i = CASES.indexOf(name as (typeof CASES)[number]);
    const az = [0.24, -0.2, 0.2, -0.16, 0.2, 0.22][i];
    const sky = new THREE.Color(SKY[name]);
    return m
      ? {
          sky,
          target: V(slot(i), 1.75, 0),
          az: az * 0.8,
          el: 0.36,
          dist: fit(4.7, 0.94, 4.3, 0.56),
          sx: 0,
          sy: name === "empty" ? 0.2 : -0.17,
        }
      : {
          sky,
          target: V(slot(i), 1.75, 0),
          az,
          el: 0.3,
          dist: fit(4.8, 0.52, 4.2, 0.8),
          sx: 0.19,
          sy: 0.02,
        };
  }

  const marks = [...document.querySelectorAll<HTMLElement>("[data-shot]")].map(
    (el) => ({
      el,
      name: el.dataset.shot!,
      at: 0,
      top: 0,
      bottom: 0,
      shot: null as unknown as Shot,
    }),
  );
  function layout() {
    const w = canvas.clientWidth,
      h = canvas.clientHeight;
    renderer.setSize(w, h, false);
    camera.fov = FOV;
    camera.aspect = w / h;
    for (const k of marks) {
      const r = k.el.getBoundingClientRect();
      k.top = r.top + scrollY;
      k.bottom = r.bottom + scrollY;
      k.at = k.name === "hero" ? 0 : (k.top + k.bottom) / 2 - innerHeight / 2;
      k.shot = shot(k.name);
    }
  }

  const now = {
    target: V(0, 0, 0),
    az: 0,
    el: 0,
    dist: 20,
    sx: 0,
    sy: 0,
    sky: new THREE.Color(),
  };
  const isDesk = (n: string) => n.startsWith("desk");
  let focus = 0; // fractional index into marks
  function aim(y: number) {
    let i = 0;
    while (i < marks.length - 1 && marks[i + 1].at <= y) i++;
    const a = marks[i],
      b = marks[Math.min(i + 1, marks.length - 1)];
    const raw = b.at > a.at ? clamp((y - a.at) / (b.at - a.at), 0, 1) : 0;
    const cut =
      isDesk(a.name) !== isDesk(b.name) ||
      (a.name === "saarbruecken" && !isDesk(b.name));
    const t = cut
      ? raw > 0.5
        ? 1
        : 0
      : smooth(clamp((raw - 0.18) / 0.64, 0, 1));
    focus = i + (b === a ? 0 : t);
    const p = a.shot,
      q = b.shot;
    now.target.lerpVectors(p.target, q.target, t);
    now.az = lerp(p.az, q.az, t);
    now.el = lerp(p.el, q.el, t);
    now.dist =
      lerp(p.dist, q.dist, t) *
      (1 + (isDesk(a.name) ? 0.05 : 0.1) * Math.sin(Math.PI * t));
    now.sx = lerp(p.sx, q.sx, t);
    now.sy = lerp(p.sy, q.sy, t);
    now.sky.copy(p.sky).lerp(q.sky, t);
    return t > 0.5 ? b.name : a.name;
  }

  /* ---------- pointer ---------- */
  const mouse = new THREE.Vector2(),
    eased = new THREE.Vector2(),
    ray = new THREE.Raycaster();
  addEventListener(
    "pointermove",
    (e) => {
      if (e.pointerType !== "touch")
        mouse.set(
          (e.clientX / innerWidth) * 2 - 1,
          1 - (e.clientY / innerHeight) * 2,
        );
    },
    { passive: true },
  );
  /** Poke anything in a suitcase and it hops. In the opening view a case takes you to its chapter. */
  addEventListener("click", (e) => {
    const on = e.target as HTMLElement;
    if (on.closest("a, button, .sheet, .tag, .note") || !visible) return;
    ray.setFromCamera(
      new THREE.Vector2(
        (e.clientX / innerWidth) * 2 - 1,
        1 - (e.clientY / innerHeight) * 2,
      ),
      camera,
    );
    const hit = ray
      .intersectObjects(line.children, true)
      .find((h) => h.object.name !== "belt" && h.object.visible);
    if (!hit) return;
    let top: THREE.Object3D = hit.object;
    while (top.parent && top.parent !== line) top = top.parent;
    const index = top.userData.index as number | undefined;
    if (index === undefined) return;
    if (focus < 0.3 && index < LAST) {
      document
        .getElementById(CASES[index])
        ?.scrollIntoView({ behavior: "smooth", block: "center" });
      return;
    }
    const pop = cases[index].pops.find((p) => p.node === hit.object);
    for (const p of pop ? [pop] : cases[index].pops) p.kick = 1;
  });

  /* ---------- motion ---------- */
  let ride = 0; // 0..1, suitcases arriving
  function animate(c: Case, i: number, time: number, dt: number) {
    const near =
      1 -
      clamp(
        Math.abs(focus - (i === LAST ? marks.length - 1 : i + 1)) * 1.7 - 0.45,
        0,
        1,
      );
    const hero =
      focus < 0.35 && i < LAST ? clamp((ride - 0.42 - i * 0.09) * 9, 0, 1) : 0;
    const want = Math.max(near > 0.4 ? 1 : 0, hero > 0.5 ? 1 : 0);
    c.speed += ((want - c.open) * 26 - c.speed * 8.6) * dt;
    c.open += c.speed * dt;
    for (const l of c.lid) l.rotation.x = OPEN * Math.max(0, c.open);
    for (const p of c.pops) {
      const k = clamp((c.open - 0.3 - p.delay * 0.32) / 0.38, 0, 1);
      const grow = k <= 0 ? 0 : backOut(k);
      p.node.visible = k > 0.01;
      if (!p.node.visible) continue;
      p.kick = Math.max(0, p.kick - dt * 1.5);
      const hop = Math.sin(p.kick * Math.PI * 3) * p.kick;
      p.node.scale.set(
        lerp(0.6, 1, k) - hop * 0.12,
        Math.max(0.001, grow) * (1 + hop * 0.22),
        lerp(0.6, 1, k) - hop * 0.12,
      );
      if (p.anim) wander(p, time);
    }
  }
  function wander(p: Pop, t: number) {
    const n = p.node,
      b = p.base,
      a = p.anim!;
    if (a.startsWith("kite")) {
      const s = +a.slice(4) * 2.1;
      n.position.set(
        b.x + Math.sin(t * 0.7 + s) * 0.12,
        b.y + Math.sin(t * 1.1 + s) * 0.09,
        b.z,
      );
      n.rotation.z = Math.sin(t * 0.9 + s) * 0.22;
    } else if (a.startsWith("gull")) {
      const s = +a.slice(4) * 2.6 + t * 0.55;
      n.position.set(
        b.x + Math.cos(s) * 0.75,
        b.y + Math.sin(t * 1.3 + s) * 0.05,
        b.z + Math.sin(s) * 0.3,
      );
      n.rotation.set(0, -s - Math.PI / 2, 0);
    } else if (a === "boat") {
      n.position.set(
        b.x + Math.sin(t * 0.22) * 0.55,
        b.y + Math.sin(t * 1.4) * 0.012,
        b.z,
      );
      n.rotation.set(
        Math.sin(t * 1.1) * 0.05,
        0,
        Math.sin(t * 1.4 + 1) * 0.035,
      );
    } else if (a === "rickshaw") {
      const u = (t * 0.09) % 2,
        back = u > 1,
        k = smooth(back ? 2 - u : u);
      n.position.set(
        -1.35 + 2.7 * k,
        b.y + Math.abs(Math.sin(t * 13)) * 0.008,
        b.z + (back ? -0.14 : 0.12),
      );
      n.rotation.y = back ? Math.PI : 0;
    } else if (a === "express") {
      const u = (t * 0.075) % 2,
        k = smooth(clamp((u > 1 ? 2 - u : u) * 1.35 - 0.17, 0, 1));
      n.position.x = lerp(-0.42, 0.42, k);
    } else if (a === "train") {
      // pulls out, waits, comes back
      const u = (t * 0.1) % 2,
        k = smooth(clamp((u > 1 ? 2 - u : u) * 1.35 - 0.17, 0, 1));
      n.position.x = lerp(-0.86, 0.86, k);
    } else if (a.startsWith("camel")) {
      const s = +a.slice(5) * 1.7;
      n.rotation.z = Math.sin(t * 1.2 + s) * 0.025;
      n.position.x = b.x + Math.sin(t * 0.16 + s) * 0.09;
    } else if (a === "plane") {
      n.position.set(
        b.x + Math.sin(t * 0.5) * 0.5,
        b.y + 0.75 + Math.sin(t * 0.9) * 0.16,
        b.z + Math.cos(t * 0.5) * 0.25,
      );
      n.rotation.set(
        Math.sin(t * 0.5) * 0.25,
        Math.sin(t * 0.33) * 0.5,
        0.12 + Math.cos(t * 0.9) * 0.12,
      );
    }
  }

  /* ---------- loop ---------- */
  let visible = true,
    last = performance.now(),
    y = scrollY,
    clock = 0,
    tick = 0;
  function frame(ms: number) {
    requestAnimationFrame(frame);
    const dt = Math.min(0.04, (ms - last) / 1000);
    last = ms;
    const gap = scrollY - y;
    y =
      Math.abs(gap) > innerHeight * 2.5
        ? scrollY
        : y + gap * (1 - Math.exp(-dt * 9));
    visible = marks.some(
      (k) => k.bottom > scrollY && k.top < scrollY + innerHeight,
    );
    if (!visible || document.hidden) {
      hush();
      return;
    }
    clock += dt;
    const name = aim(y);
    const atDesk = isDesk(name);
    desk.visible = atDesk;
    line.visible = !atDesk;

    if (atDesk) {
      if (deskState === "idle") loadDesk();
      show(+name.slice(4));
      const u = screenMat.uniforms.t;
      u.value = Math.min(1, u.value + dt * 1.9);
      screens[playing].draw?.(dt);
      if (++tick % 12 === 0) sampleGlow();
      glow.value.lerp(glowTarget, 1 - Math.exp(-dt * 4));
    } else {
      hush();
      ride = Math.min(1, ride + dt / 2.6);
      line.position.x = STEP * 2.6 * Math.pow(1 - clamp(ride / 0.62, 0, 1), 3);
      cases.forEach((c, i) => animate(c, i, clock, dt));
    }

    eased.lerp(mouse, 1 - Math.exp(-dt * 4));
    const az = now.az + eased.x * 0.07,
      el = now.el - eased.y * 0.035;
    camera.position.set(
      now.target.x + Math.sin(az) * Math.cos(el) * now.dist,
      now.target.y + Math.sin(el) * now.dist,
      now.target.z + Math.cos(az) * Math.cos(el) * now.dist,
    );
    camera.lookAt(now.target);
    const w = canvas.clientWidth,
      h = canvas.clientHeight;
    camera.setViewOffset(w, h, -now.sx * w, -now.sy * h, w, h);
    (scene.background as THREE.Color).copy(now.sky);
    const fog = scene.fog as THREE.Fog;
    fog.color.copy(now.sky);
    fog.near = now.dist + 5;
    fog.far = now.dist + 30;
    renderer.render(scene, camera);
  }

  await Promise.all([loadBelt(), ...CASES.slice(0, LAST).map(loadCase)]);
  layout();
  new ResizeObserver(layout).observe(document.body);
  addEventListener("resize", layout);
  document.fonts?.ready.then(layout);
  aim(y);
  canvas.classList.add("ready");
  last = performance.now();
  requestAnimationFrame(frame);

  // The rest arrives once the opening is on its way.
  const idle =
    window.requestIdleCallback ?? ((f: () => void) => setTimeout(f, 1200));
  idle(() => loadCase("empty", LAST).then(loadDesk));
}
