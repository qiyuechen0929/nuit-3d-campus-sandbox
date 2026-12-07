import base64
import os

PROJECT_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
VENDOR_DIR = os.path.join(PROJECT_DIR, "web", "vendor")
GLB_PATH = os.path.join(PROJECT_DIR, "web", "assets", "gdnst_campus.glb")
OUT_HTML = os.path.join(PROJECT_DIR, "web", "gdnst_campus_sandbox.html")

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>广东东软学院 · 三维校园实景沙盘</title>
<style>
  :root {
    --paper: rgba(252, 250, 246, 0.90);
    --paper-solid: #fcfaf6;
    --ink: #1b222c;
    --ink-muted: #646e7a;
    --line: rgba(27, 34, 44, 0.12);
    --accent: #9b3b2e;
    --accent-soft: rgba(155, 59, 46, 0.10);
  }
  body.night-ui {
    --paper: rgba(22, 27, 34, 0.86);
    --paper-solid: #161b22;
    --ink: #eef1f5;
    --ink-muted: #93a0b0;
    --line: rgba(255, 255, 255, 0.12);
    --accent: #d97a54;
    --accent-soft: rgba(217, 122, 84, 0.18);
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 100%; height: 100%; overflow: hidden; background: #dfe7ef;
    font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", -apple-system, sans-serif;
    color: var(--ink); user-select: none; scrollbar-width: none;
  }
  #canvas-wrap { position: fixed; inset: 0; }

  /* Minimalist loading curtain */
  #loading {
    position: fixed; inset: 0; z-index: 100; background: #f5f2ec; color: #1b222c;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    transition: opacity 0.45s ease;
  }
  #loading.hidden { opacity: 0; pointer-events: none; }
  .load-bar { width: 120px; height: 2px; background: rgba(27,34,44,0.12); margin-top: 16px; overflow: hidden; position: relative; }
  .load-bar::after { content: ""; position: absolute; inset: 0; width: 45%; background: #9b3b2e; animation: slide 1.1s ease-in-out infinite; }
  @keyframes slide { 0% { transform: translateX(-100%); } 100% { transform: translateX(260%); } }

  /* Top-left Architectural Editorial Masthead */
  .masthead {
    position: fixed; top: 22px; left: 24px; z-index: 20;
    background: var(--paper); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
    border: 1px solid var(--line); border-radius: 6px; padding: 13px 18px;
    transition: background 0.3s, color 0.3s, border-color 0.3s;
  }
  .masthead h1 {
    font-family: "Source Han Serif SC", "Songti SC", "STSong", "SimSun", serif;
    font-size: 20px; font-weight: 700; letter-spacing: 2px; color: var(--ink); line-height: 1.2;
  }
  .masthead .sub {
    font-size: 10px; letter-spacing: 1.8px; text-transform: uppercase; color: var(--ink-muted); margin-top: 4px;
  }

  /* Left Architectural Campus Directory Drawer (Zero scrollbars) */
  #directory {
    position: fixed; top: 104px; left: 24px; width: 238px; z-index: 20;
    background: var(--paper); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
    border: 1px solid var(--line); border-radius: 6px; padding: 12px 10px;
    transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.25s, background 0.3s;
  }
  #directory.hidden { transform: translateX(-275px); opacity: 0; pointer-events: none; }
  .dir-head {
    display: flex; justify-content: space-between; align-items: center;
    padding: 0 6px 8px; margin-bottom: 6px; border-bottom: 1px solid var(--line);
    font-size: 11px; letter-spacing: 1px; color: var(--ink-muted);
  }
  .dir-list { display: flex; flex-direction: column; gap: 2px; overflow: hidden; }
  .dir-item {
    display: flex; align-items: center; gap: 8px; width: 100%;
    padding: 6px 8px; border: none; border-radius: 4px; background: transparent;
    color: var(--ink); font-size: 12px; cursor: pointer; text-align: left;
    transition: background 0.14s, color 0.14s;
  }
  .dir-item:hover { background: var(--accent-soft); }
  .dir-item.active { background: var(--accent); color: #fff; }
  .dir-num { font-size: 10px; font-variant-numeric: tabular-nums; opacity: 0.55; width: 16px; flex-shrink: 0; }
  .dir-name { flex: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .dir-tag { font-size: 10px; opacity: 0.65; flex-shrink: 0; }
  .dir-item.active .dir-num, .dir-item.active .dir-tag { opacity: 0.88; }

  /* Bottom-Center Minimalist Floating Dock */
  .dock {
    position: fixed; bottom: 22px; left: 50%; transform: translateX(-50%); z-index: 25;
    display: flex; align-items: center; gap: 4px;
    background: var(--paper); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
    border: 1px solid var(--line); border-radius: 999px; padding: 5px 7px;
    box-shadow: 0 6px 24px rgba(15, 23, 34, 0.10);
    transition: background 0.3s, border-color 0.3s;
  }
  .dock-btn {
    border: none; background: transparent; color: var(--ink); font-size: 12px; font-weight: 500;
    padding: 6px 13px; border-radius: 999px; cursor: pointer; white-space: nowrap;
    transition: background 0.15s, color 0.15s;
  }
  .dock-btn:hover { background: var(--accent-soft); }
  .dock-btn.active { background: var(--ink); color: var(--paper-solid); }
  .dock-sep { width: 1px; height: 16px; background: var(--line); margin: 0 4px; }

  /* Subtle bottom-right attribution */
  .credit {
    position: fixed; bottom: 10px; right: 16px; z-index: 15;
    font-size: 10px; color: var(--ink-muted); background: var(--paper);
    border: 1px solid var(--line); border-radius: 4px; padding: 3px 8px;
  }
  .credit a { color: var(--ink); text-decoration: none; }
  .credit a:hover { text-decoration: underline; }

  /* Refined Architectural 3D Pin Labels */
  #labels-layer { position: fixed; inset: 0; pointer-events: none; z-index: 10; overflow: hidden; }
  .pin-label {
    position: absolute; transform: translate(-50%, -100%);
    background: var(--paper); border: 1px solid var(--line); color: var(--ink);
    padding: 3px 9px; border-radius: 3px; font-size: 11px; font-weight: 500; letter-spacing: 0.3px;
    white-space: nowrap; box-shadow: 0 2px 8px rgba(0,0,0,0.09); transition: opacity 0.2s;
  }
  .pin-label::after {
    content: ""; position: absolute; left: 50%; bottom: -5px; transform: translateX(-50%);
    width: 5px; height: 5px; border-radius: 50%; background: var(--accent); border: 1px solid #fff;
  }
  .pin-label.focused { background: var(--accent); color: #fff; border-color: var(--accent); }
  #webgl-err { display: none; position: fixed; inset: 0; z-index: 200; background: #f5f2ec; color: #1b222c; align-items: center; justify-content: center; text-align: center; padding: 24px; }
</style>
</head>
<body>
<div id="canvas-wrap"></div>
<div id="labels-layer"></div>

<div id="loading">
  <div style="font-family: 'Songti SC','SimSun',serif; font-size:20px; font-weight:700; letter-spacing:3px;">广东东软学院</div>
  <div style="font-size:11px; color:#646e7a; letter-spacing:1.5px; margin-top:6px;">正在载入全校区三维实景模型</div>
  <div class="load-bar"></div>
</div>

<div id="webgl-err">
  <div>
    <h2 style="margin-bottom:8px;">当前浏览器未启用 WebGL</h2>
    <p style="font-size:13px; color:#646e7a;">请使用新版 Edge、Chrome 或 Firefox 并开启硬件加速后打开。</p>
  </div>
</div>

<div class="masthead">
  <h1>广东东软学院</h1>
  <div class="sub">NEUSOFT INSTITUTE GUANGDONG · 3D CAMPUS</div>
</div>

<div id="directory">
  <div class="dir-head">
    <span>全校建筑导览</span>
    <span style="font-size:10px;">共 12 处</span>
  </div>
  <div class="dir-list" id="dir-list"></div>
</div>

<div class="dock">
  <button class="dock-btn active" id="mode-day">白昼</button>
  <button class="dock-btn" id="mode-dusk">暮色</button>
  <button class="dock-btn" id="mode-night">夜幕</button>
  <div class="dock-sep"></div>
  <button class="dock-btn" id="btn-overview">全校总览</button>
  <button class="dock-btn" id="btn-tour">环绕漫游</button>
  <button class="dock-btn active" id="btn-labels">标牌</button>
  <button class="dock-btn active" id="btn-dir">目录</button>
</div>

<div class="credit">
  底图 <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap (ODbL)</a> · 卫星影像 Esri · <span id="fps-readout">-- FPS</span>
</div>

<script>__THREE_JS__</script>
<script>__ORBIT_CONTROLS_JS__</script>
<script>__GLTF_LOADER_JS__</script>
<script>
const GLB_BASE64 = "__GLB_BASE64__";
const SAT_WIDE_B64 = "__SAT_WIDE_B64__";
const SAT_Z18_B64 = "__SAT_Z18_B64__";

(function () {
  try {
    const tc = document.createElement("canvas");
    if (!tc.getContext("webgl2") && !tc.getContext("webgl")) {
      document.getElementById("webgl-err").style.display = "flex";
      document.getElementById("loading").classList.add("hidden");
      return;
    }
  } catch (e) {
    document.getElementById("webgl-err").style.display = "flex";
    return;
  }

  const wrap = document.getElementById("canvas-wrap");
  const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputEncoding = THREE.sRGBEncoding;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  wrap.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xb6d6ee);
  scene.fog = new THREE.FogExp2(0xc4dced, 0.00024);

  const camera = new THREE.PerspectiveCamera(40, window.innerWidth / window.innerHeight, 1.5, 7000.0);
  // Iconic lakeside panorama capturing Main Campus + Neusoft Town skyline
  const DEFAULT_CAM = { pos: new THREE.Vector3(-340, 185, -255), target: new THREE.Vector3(65, 16, -65) };
  camera.position.copy(DEFAULT_CAM.pos);

  const controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.065;
  controls.maxPolarAngle = Math.PI * 0.486;
  controls.minDistance = 24;
  controls.maxDistance = 2200;
  controls.target.copy(DEFAULT_CAM.target);
  controls.update();

  // Warm Natural Daylight Rig
  const hemiLight = new THREE.HemisphereLight(0xc8e4fa, 0x5d7254, 0.90);
  scene.add(hemiLight);

  const sunLight = new THREE.DirectionalLight(0xfff3dd, 1.72);
  sunLight.position.set(460, 620, 340);
  sunLight.castShadow = true;
  sunLight.shadow.mapSize.width = 2048;
  sunLight.shadow.mapSize.height = 2048;
  sunLight.shadow.camera.near = 50;
  sunLight.shadow.camera.far = 2600;
  const dSh = 950;
  sunLight.shadow.camera.left = -dSh;
  sunLight.shadow.camera.right = dSh;
  sunLight.shadow.camera.top = dSh;
  sunLight.shadow.camera.bottom = -dSh;
  sunLight.shadow.bias = -0.0005;
  scene.add(sunLight);

  const fillLight = new THREE.DirectionalLight(0x9ac8e8, 0.36);
  fillLight.position.set(-450, 280, -400);
  scene.add(fillLight);

  // Sky Dome with Soft Drifting Clouds
  const skyGeo = new THREE.SphereGeometry(4200, 40, 24);
  const skyMat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    uniforms: {
      topColor: { value: new THREE.Color(0x2a76bd) },
      bottomColor: { value: new THREE.Color(0xd2e6f5) },
      cloudColor: { value: new THREE.Color(0xffffff) },
      cloudAlpha: { value: 0.30 },
      uTime: { value: 0.0 },
      offset: { value: 40.0 },
      exponent: { value: 0.62 },
    },
    vertexShader: `
      varying vec3 vWorldPos;
      void main() {
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vWorldPos = wp.xyz;
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: `
      uniform vec3 topColor;
      uniform vec3 bottomColor;
      uniform vec3 cloudColor;
      uniform float cloudAlpha;
      uniform float uTime;
      uniform float offset;
      uniform float exponent;
      varying vec3 vWorldPos;
      float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123); }
      float noise(vec2 p){
        vec2 i = floor(p); vec2 f = fract(p); f = f*f*(3.0-2.0*f);
        return mix(mix(hash(i), hash(i+vec2(1.0,0.0)), f.x), mix(hash(i+vec2(0.0,1.0)), hash(i+vec2(1.0,1.0)), f.x), f.y);
      }
      float fbm(vec2 p){
        float v = 0.0; float a = 0.5;
        for(int i=0;i<4;i++){ v += a*noise(p); p *= 2.04; a *= 0.5; }
        return v;
      }
      void main() {
        vec3 dir = normalize(vWorldPos + vec3(0.0, offset, 0.0));
        float h = max(dir.y, 0.0);
        vec3 sky = mix(bottomColor, topColor, pow(h, exponent));
        if (dir.y > 0.04) {
          vec2 uv = dir.xz / (dir.y + 0.22) * 1.5 + vec2(uTime * 0.007, uTime * 0.003);
          float c = smoothstep(0.50, 0.80, fbm(uv));
          sky = mix(sky, cloudColor, c * cloudAlpha * smoothstep(0.04, 0.28, dir.y));
        }
        gl_FragColor = vec4(sky, 1.0);
      }
    `,
  });
  scene.add(new THREE.Mesh(skyGeo, skyMat));

  // 1024x1024 Architectural Stone-Brick & Glass PBR Textures
  function makeCampusFacadeTex(wallHex, trimHex, windowHex, cols, rows, style) {
    const w = 1024, h = 1024;
    const cD = document.createElement("canvas"); cD.width = w; cD.height = h;
    const g = cD.getContext("2d");
    const cN = document.createElement("canvas"); cN.width = w; cN.height = h;
    const gn = cN.getContext("2d");
    gn.fillStyle = "#000000"; gn.fillRect(0, 0, w, h);

    g.fillStyle = wallHex; g.fillRect(0, 0, w, h);
    let bseed = cols * 97 + rows * 53;
    const brand = () => { bseed = (bseed * 16807) % 2147483647; return (bseed - 1) / 2147483646; };
    for (let y = 0; y < h; y += 12) {
      g.fillStyle = "rgba(0,0,0,0.075)"; g.fillRect(0, y, w, 1.5);
      for (let x = (y % 24 === 0 ? 0 : 16); x < w; x += 32) {
        if (brand() > 0.55) {
          g.fillStyle = brand() > 0.5 ? "rgba(255,255,255,0.045)" : "rgba(0,0,0,0.05)";
          g.fillRect(x, y + 1.5, 30, 10);
        }
      }
    }

    const cw = w / cols, rh = h / rows;
    let seed = cols * 37 + rows * 19;
    const rand = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
    for (let r = 0; r < rows; r++) {
      const y = r * rh;
      g.fillStyle = trimHex; g.fillRect(0, y, w, rh * 0.13);
      g.fillStyle = "rgba(0,0,0,0.12)"; g.fillRect(0, y + rh * 0.13, w, 4);
      for (let c = 0; c < cols; c++) {
        const x = c * cw;
        const padX = cw * 0.15, padY = rh * 0.22;
        const ww = cw - padX * 2, wh = rh * 0.62;
        g.fillStyle = "rgba(20,25,30,0.28)"; g.fillRect(x + padX - 4, y + padY - 4, ww + 8, wh + 8);
        g.fillStyle = "#f2efe9"; g.fillRect(x + padX - 2, y + padY - 2, ww + 4, wh + 4);
        const grad = g.createLinearGradient(x + padX, y + padY, x + padX, y + padY + wh);
        grad.addColorStop(0, "#1c364d"); grad.addColorStop(0.45, windowHex); grad.addColorStop(1, "#3f6d8f");
        g.fillStyle = grad; g.fillRect(x + padX, y + padY, ww, wh);
        g.fillStyle = "rgba(210,238,255,0.22)";
        g.beginPath(); g.moveTo(x + padX, y + padY); g.lineTo(x + padX + ww * 0.65, y + padY); g.lineTo(x + padX, y + padY + wh * 0.55); g.closePath(); g.fill();
        g.fillStyle = "rgba(242,238,230,0.82)";
        g.fillRect(x + padX + ww * 0.5 - 1.5, y + padY, 3, wh);
        g.fillRect(x + padX, y + padY + wh * 0.56, ww, 2.5);
        if (style === "dorm") {
          g.fillStyle = "#f4f4f2"; g.fillRect(x + padX - 6, y + padY - 4, ww + 12, wh + 8);
          g.fillStyle = "#262d33"; g.fillRect(x + padX, y + padY, ww * 0.42, wh);
          g.fillStyle = "rgba(255,255,255,0.14)";
          for (let ly = y + padY + 4; ly < y + padY + wh; ly += 6) g.fillRect(x + padX, ly, ww * 0.42, 1.5);
          g.fillStyle = "#334452"; g.fillRect(x + padX + ww * 0.46, y + padY + wh * 0.50, ww * 0.54, wh * 0.50);
          g.fillStyle = "#d9d7d2"; g.fillRect(x + padX + ww * 0.46, y + padY + wh * 0.50, ww * 0.54, 4);
        }
        if (rand() < (style === "dorm" ? 0.55 : 0.46)) {
          gn.fillStyle = style === "dorm" ? "rgba(255, 204, 122, 0.96)" : "rgba(255, 234, 188, 0.94)";
          gn.fillRect(x + padX + 3, y + padY + 3, ww - 6, wh - 6);
        }
      }
    }
    const map = new THREE.CanvasTexture(cD); map.wrapS = map.wrapT = THREE.RepeatWrapping; map.encoding = THREE.sRGBEncoding; map.anisotropy = 8;
    const emissiveMap = new THREE.CanvasTexture(cN); emissiveMap.wrapS = emissiveMap.wrapT = THREE.RepeatWrapping; emissiveMap.encoding = THREE.sRGBEncoding; emissiveMap.anisotropy = 8;
    return { map, emissiveMap };
  }

  function makeRoofTileTex(baseHex, ridgeHex) {
    const c = document.createElement("canvas"); c.width = 256; c.height = 256;
    const g = c.getContext("2d");
    g.fillStyle = baseHex; g.fillRect(0, 0, 256, 256);
    for (let y = 0; y < 256; y += 16) {
      g.fillStyle = ridgeHex; g.fillRect(0, y, 256, 4);
      g.fillStyle = "rgba(255,255,255,0.08)"; g.fillRect(0, y + 4, 256, 2);
    }
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.encoding = THREE.sRGBEncoding;
    return t;
  }

  function makeLibraryFrontTex() {
    const c = document.createElement("canvas"); c.width = 1024; c.height = 512;
    const g = c.getContext("2d");
    g.fillStyle = "#a69c93"; g.fillRect(0, 0, 1024, 512);
    for (let y = 0; y < 512; y += 12) {
      g.fillStyle = "rgba(0,0,0,0.08)"; g.fillRect(0, y, 1024, 1.5);
      for (let x = (y % 24 === 0 ? 0 : 18); x < 1024; x += 36) {
        g.fillStyle = ((x + y) % 72 === 0) ? "rgba(255,255,255,0.05)" : "rgba(0,0,0,0.05)";
        g.fillRect(x + 1, y + 1.5, 34, 10);
      }
    }
    // Crisp white architectural recessed frame around the title (bing_library_1.jpg)
    g.strokeStyle = "#f2efe9"; g.lineWidth = 6;
    g.strokeRect(72, 68, 880, 210);
    // Golden Calligraphy "圖 書 館"
    g.font = 'bold 92px "STKaiti", "KaiTi", "Songti SC", "SimSun", serif';
    g.textAlign = "center"; g.textBaseline = "middle";
    g.fillStyle = "rgba(50,35,15,0.45)"; g.fillText("圖   書   館", 516, 174);
    g.fillStyle = "#e5be67"; g.fillText("圖   書   館", 512, 170);
    // Signature row of 12 small square windows above the entrance canopy (bing_library_1.jpg!)
    for (let i = 0; i < 12; i++) {
      const wx = 104 + i * 71;
      g.fillStyle = "#e8e3da"; g.fillRect(wx - 3, 332, 34, 34);
      g.fillStyle = "#2b4252"; g.fillRect(wx, 335, 28, 28);
    }
    const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.anisotropy = 8;
    return t;
  }

  function makeRainbowCourtsTex() {
    // 5 side-by-side east-west basketball courts stacked north-to-south (verified from z18 tile_18_213369_113742.jpg!)
    const w = 512, h = 2048;
    const c = document.createElement("canvas"); c.width = w; c.height = h;
    const g = c.getContext("2d");
    // Base coral-peach & soft sky-blue art canvas matching satellite
    g.fillStyle = "#e89872"; g.fillRect(0, 0, w, h);
    // Sweeping rainbow geometric arcs matching tile_18_213369_113742.jpg
    const arcs = [
      { x: 110, y: 180, r: 260, col: "#4c94c8" },
      { x: 460, y: 520, r: 290, col: "#365c96" },
      { x: 420, y: 1050, r: 340, col: "#f2c64b" },
      { x: 100, y: 1080, r: 240, col: "#e98a6c" },
      { x: 240, y: 1620, r: 330, col: "#3c88b8" },
      { x: 260, y: 1960, r: 240, col: "#3fa08c" },
    ];
    arcs.forEach((a) => {
      g.fillStyle = a.col;
      g.beginPath(); g.arc(a.x, a.y, a.r, 0, Math.PI * 2); g.fill();
    });

    // Draw 5 crisp standard east-west basketball court markings!
    g.strokeStyle = "#ffffff";
    g.lineWidth = 5;
    const cellH = h / 5;
    for (let i = 0; i < 5; i++) {
      const y0 = i * cellH + 30;
      const ch = cellH - 60;
      const x0 = 36, cw = w - 72;
      const my = y0 + ch / 2, mx = x0 + cw / 2;
      // Outer boundary
      g.strokeRect(x0, y0, cw, ch);
      // Half-court vertical line & center circle
      g.beginPath(); g.moveTo(mx, y0); g.lineTo(mx, y0 + ch); g.stroke();
      g.beginPath(); g.arc(mx, my, 46, 0, Math.PI * 2); g.stroke();
      // Left (West) 3-point arc & key
      g.strokeRect(x0, my - 52, 108, 104);
      g.beginPath(); g.arc(x0 + 108, my, 40, -Math.PI / 2, Math.PI / 2); g.stroke();
      g.beginPath(); g.arc(x0 + 36, my, 128, -Math.PI * 0.44, Math.PI * 0.44); g.stroke();
      // Right (East) 3-point arc & key
      g.strokeRect(x0 + cw - 108, my - 52, 108, 104);
      g.beginPath(); g.arc(x0 + cw - 108, my, 40, Math.PI / 2, Math.PI * 1.5); g.stroke();
      g.beginPath(); g.arc(x0 + cw - 36, my, 128, Math.PI * 0.56, Math.PI * 1.44); g.stroke();
    }
    const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.anisotropy = 8;
    return t;
  }

  function makeGateSignTex() {
    const c = document.createElement("canvas"); c.width = 1024; c.height = 256;
    const g = c.getContext("2d");
    g.fillStyle = "#3c4146"; g.fillRect(0, 0, 1024, 256);
    for (let y = 0; y < 256; y += 16) {
      g.fillStyle = "rgba(0,0,0,0.22)"; g.fillRect(0, y, 1024, 2);
      for (let x = (y % 32 === 0 ? 0 : 24); x < 1024; x += 48) {
        g.fillStyle = ((x + y) % 96 === 0) ? "rgba(255,255,255,0.06)" : "rgba(0,0,0,0.08)";
        g.fillRect(x + 2, y + 2, 44, 12);
      }
    }
    g.font = 'bold 92px "STKaiti", "KaiTi", "FangSong", "Songti SC", serif';
    g.textAlign = "center"; g.textBaseline = "middle";
    g.fillStyle = "rgba(0,0,0,0.65)"; g.fillText("广  东  东  软  学  院", 516, 134);
    g.fillStyle = "#eef2f6"; g.fillText("广  东  东  软  学  院", 512, 130);
    const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.anisotropy = 8;
    return t;
  }

  // Satellite ground planes & ALL building/sign/court/pitch textures are baked directly inside Blender (.blend & .glb) for 100% parity!

  // Complete Greater GDNST Campus Directory (Main Campus + Neusoft Town + 18MALL + Metro)
  const LANDMARKS = [
    { id: "LM-GATE", name: "东南门校名墙 · D座钟楼", tag: "东南门", target: new THREE.Vector3(172, 10, 80), camPos: new THREE.Vector3(245, 34, 128), labelPos: new THREE.Vector3(175, 22, 80) },
    { id: "LM-CLOCK", name: "H座临湖钟楼 · J5座", tag: "校本部", target: new THREE.Vector3(45, 22, -215), camPos: new THREE.Vector3(-85, 62, -255), labelPos: new THREE.Vector3(52, 44, -228) },
    { id: "LM-AB", name: "A座 / B座 · 5片彩虹篮球场", tag: "临湖区", target: new THREE.Vector3(-42, 4, -325), camPos: new THREE.Vector3(-125, 48, -325), labelPos: new THREE.Vector3(-42, 22, -325) },
    { id: "LM-LIB", name: "图书馆", tag: "校本部", target: new THREE.Vector3(-42.7, 11.5, 37.0), camPos: new THREE.Vector3(-106, 17, -14), labelPos: new THREE.Vector3(-42, 30, 37) },
    { id: "LM-C", name: "C座教学楼", tag: "教学区", target: new THREE.Vector3(41, 14, -57), camPos: new THREE.Vector3(175, 78, 55), labelPos: new THREE.Vector3(41, 32, -57) },
    { id: "LM-STADIUM", name: "400m 田径场 · 三尖峰看台", tag: "运动区", target: new THREE.Vector3(-136.4, 9.0, -100.25), camPos: new THREE.Vector3(-64, 16, -54), labelPos: new THREE.Vector3(-136, 28, -100) },
    { id: "LM-GYM", name: "体育馆", tag: "运动区", target: new THREE.Vector3(-33.5, 7.5, -149.9), camPos: new THREE.Vector3(-68, 12, -96), labelPos: new THREE.Vector3(-33, 22, -150) },
    { id: "LM-ADMIN", name: "行政楼 · 附楼", tag: "校务区", target: new THREE.Vector3(172, 7, -306), camPos: new THREE.Vector3(122, 18, -242), labelPos: new THREE.Vector3(176, 22, -306) },
    { id: "LM-DORMS", name: "E/F座 · J1–J4 / L / P座", tag: "南区", target: new THREE.Vector3(45, 16, 255), camPos: new THREE.Vector3(225, 105, 405), labelPos: new THREE.Vector3(45, 34, 255) },
    { id: "LM-TOWN", name: "东软小镇 1–26栋 · 学一食堂", tag: "东软小镇", target: new THREE.Vector3(730, 18, -610), camPos: new THREE.Vector3(490, 145, -370), labelPos: new THREE.Vector3(705, 44, -520) },
    { id: "LM-MALL", name: "创业 18MALL · IT创业园", tag: "商业区", target: new THREE.Vector3(765, 14, -810), camPos: new THREE.Vector3(960, 115, -620), labelPos: new THREE.Vector3(765, 32, -820) },
    { id: "LM-METRO", name: "南海大学城地铁站", tag: "交通", target: new THREE.Vector3(856, 8, -372), camPos: new THREE.Vector3(980, 72, -240), labelPos: new THREE.Vector3(856, 24, -372) },
  ];

  const nightLitMats = [], waterMats = [], clockMats = [];
  let currentMode = "day", labelsVisible = true, dirVisible = true, focusedLmId = null, tourEnabled = false;

  const dirListEl = document.getElementById("dir-list");
  const labelsLayer = document.getElementById("labels-layer");
  const labelEls = [];

  LANDMARKS.forEach((lm, idx) => {
    const btn = document.createElement("button");
    btn.className = "dir-item";
    btn.dataset.id = lm.id;
    btn.innerHTML = `<span class="dir-num">${String(idx + 1).padStart(2, "0")}</span><span class="dir-name">${lm.name}</span><span class="dir-tag">${lm.tag}</span>`;
    btn.addEventListener("click", () => flyTo(lm.camPos, lm.target, lm.id));
    dirListEl.appendChild(btn);

    const lbl = document.createElement("div");
    lbl.className = "pin-label";
    lbl.textContent = lm.name;
    labelsLayer.appendChild(lbl);
    labelEls.push({ lm, el: lbl });
  });

  let flyState = null;
  function flyTo(destPos, destTarget, lmId) {
    focusedLmId = lmId || null;
    document.querySelectorAll(".dir-item").forEach((b) => b.classList.toggle("active", b.dataset.id === focusedLmId));
    labelEls.forEach(({ lm, el }) => el.classList.toggle("focused", lm.id === focusedLmId));
    flyState = { startPos: camera.position.clone(), startTarget: controls.target.clone(), endPos: destPos.clone(), endTarget: destTarget.clone(), t: 0, duration: 1.15 };
  }

  // Decode & Load Blender 5.0 GLB
  const binStr = atob(GLB_BASE64);
  const bytes = new Uint8Array(binStr.length);
  for (let i = 0; i < binStr.length; i++) bytes[i] = binStr.charCodeAt(i);

  new THREE.GLTFLoader().parse(bytes.buffer, "", (gltf) => {
    const root = gltf.scene;
    root.traverse((obj) => {
      if (!obj.isMesh) return;
      obj.castShadow = true; obj.receiveShadow = true;
      const mat = obj.material; if (!mat) return;
      const mn = mat.name || "";
      if (mat.map) { mat.map.anisotropy = 8; }

      // Keep 100% of Blender's packed textures verbatim; only tune shadow/water/night-glow properties!
      if (mn.includes("Facade_")) {
        mat.emissive = new THREE.Color(0xffd89c); mat.emissiveIntensity = 0.0; nightLitMats.push({ mat, maxE: 0.35 });
      } else if (mn.includes("Sat_") || mn.includes("Rainbow_CourtDeck") || mn.includes("Football_PitchTurf") || mn.includes("Sidewalk_RedBrick") || mn.includes("Lawn") || mn.includes("Forest")) {
        obj.castShadow = false;
      } else if (mn.includes("Lake_Luhu_Water")) {
        mat.color.setHex(0x2d6870); mat.transparent = true; mat.opacity = 0.42; mat.roughness = 0.08; mat.metalness = 0.55; obj.castShadow = false; waterMats.push(mat);
      } else if (mn.includes("Floodlight_Glow") || mn.includes("Clock_Face")) {
        mat.emissive = new THREE.Color(0xfff3d1); mat.emissiveIntensity = 0.22; clockMats.push(mat);
      }
      mat.needsUpdate = true;
    });
    scene.add(root);
    document.getElementById("loading").classList.add("hidden");
  });

  function setMode(mode) {
    currentMode = mode;
    document.body.classList.toggle("night-ui", mode === "night");
    document.getElementById("mode-day").classList.toggle("active", mode === "day");
    document.getElementById("mode-dusk").classList.toggle("active", mode === "dusk");
    document.getElementById("mode-night").classList.toggle("active", mode === "night");
    if (mode === "day") {
      skyMat.uniforms.topColor.value.setHex(0x2a76bd); skyMat.uniforms.bottomColor.value.setHex(0xd2e6f5);
      skyMat.uniforms.cloudColor.value.setHex(0xffffff); skyMat.uniforms.cloudAlpha.value = 0.30;
      scene.fog.color.setHex(0xc4dced); scene.fog.density = 0.00024;
      sunLight.color.setHex(0xfff3dd); sunLight.intensity = 1.72; sunLight.position.set(460, 620, 340);
      hemiLight.color.setHex(0xc8e4fa); hemiLight.groundColor.setHex(0x5d7254); hemiLight.intensity = 0.90;
      renderer.toneMappingExposure = 1.12;
      nightLitMats.forEach((x) => { x.mat.emissiveIntensity = 0.0; });
      clockMats.forEach((m) => { m.emissiveIntensity = 0.22; });
    } else if (mode === "dusk") {
      skyMat.uniforms.topColor.value.setHex(0x2d3f6e); skyMat.uniforms.bottomColor.value.setHex(0xe89970);
      skyMat.uniforms.cloudColor.value.setHex(0xffd2b3); skyMat.uniforms.cloudAlpha.value = 0.34;
      scene.fog.color.setHex(0xc28e7c); scene.fog.density = 0.00032;
      sunLight.color.setHex(0xff9d5c); sunLight.intensity = 1.45; sunLight.position.set(-560, 190, 260);
      hemiLight.color.setHex(0xffcca8); hemiLight.groundColor.setHex(0x3a483a); hemiLight.intensity = 0.68;
      renderer.toneMappingExposure = 1.06;
      nightLitMats.forEach((x) => { x.mat.emissiveIntensity = x.maxE * 0.45; });
      clockMats.forEach((m) => { m.emissiveIntensity = 1.3; });
    } else {
      skyMat.uniforms.topColor.value.setHex(0x080f20); skyMat.uniforms.bottomColor.value.setHex(0x182b4a);
      skyMat.uniforms.cloudColor.value.setHex(0x2d4368); skyMat.uniforms.cloudAlpha.value = 0.22;
      scene.fog.color.setHex(0x111f38); scene.fog.density = 0.00034;
      sunLight.color.setHex(0x8bb4f0); sunLight.intensity = 0.42; sunLight.position.set(-300, 480, -280);
      hemiLight.color.setHex(0x3b5d99); hemiLight.groundColor.setHex(0x0e1824); hemiLight.intensity = 0.48;
      renderer.toneMappingExposure = 1.15;
      nightLitMats.forEach((x) => { x.mat.emissiveIntensity = x.maxE; });
      clockMats.forEach((m) => { m.emissiveIntensity = 2.6; });
    }
  }

  document.getElementById("mode-day").addEventListener("click", () => setMode("day"));
  document.getElementById("mode-dusk").addEventListener("click", () => setMode("dusk"));
  document.getElementById("mode-night").addEventListener("click", () => setMode("night"));
  document.getElementById("btn-overview").addEventListener("click", () => flyTo(DEFAULT_CAM.pos, DEFAULT_CAM.target, null));
  document.getElementById("btn-tour").addEventListener("click", (e) => {
    tourEnabled = !tourEnabled; controls.autoRotate = tourEnabled; controls.autoRotateSpeed = 0.55;
    e.currentTarget.classList.toggle("active", tourEnabled);
  });
  document.getElementById("btn-labels").addEventListener("click", (e) => {
    labelsVisible = !labelsVisible; e.currentTarget.classList.toggle("active", labelsVisible);
    labelsLayer.style.display = labelsVisible ? "block" : "none";
  });
  document.getElementById("btn-dir").addEventListener("click", (e) => {
    dirVisible = !dirVisible; e.currentTarget.classList.toggle("active", dirVisible);
    document.getElementById("directory").classList.toggle("hidden", !dirVisible);
  });

  if (location.hash === "#night") setTimeout(() => setMode("night"), 250);
  else if (location.hash === "#town") setTimeout(() => { const lm = LANDMARKS[9]; camera.position.copy(lm.camPos); controls.target.copy(lm.target); controls.update(); }, 300);
  else if (location.hash === "#metro") setTimeout(() => { const lm = LANDMARKS[11]; camera.position.copy(lm.camPos); controls.target.copy(lm.target); controls.update(); }, 300);
  else if (location.hash === "#mall") setTimeout(() => { const lm = LANDMARKS[10]; camera.position.copy(lm.camPos); controls.target.copy(lm.target); controls.update(); }, 300);
  else if (location.hash === "#library") setTimeout(() => { const lm = LANDMARKS[3]; camera.position.copy(lm.camPos); controls.target.copy(lm.target); controls.update(); }, 300);
  else if (location.hash === "#courts") setTimeout(() => { const lm = LANDMARKS[2]; camera.position.copy(lm.camPos); controls.target.copy(lm.target); controls.update(); }, 300);
  else if (location.hash === "#grandstand") setTimeout(() => { const lm = LANDMARKS[5]; camera.position.copy(lm.camPos); controls.target.copy(lm.target); controls.update(); }, 300);
  else if (location.hash === "#gym") setTimeout(() => { const lm = LANDMARKS[6]; camera.position.copy(lm.camPos); controls.target.copy(lm.target); controls.update(); }, 300);
  else if (location.hash === "#admin") setTimeout(() => { const lm = LANDMARKS[7]; camera.position.copy(lm.camPos); controls.target.copy(lm.target); controls.update(); }, 300);
  else if (location.hash === "#gate") setTimeout(() => { const lm = LANDMARKS[0]; camera.position.copy(lm.camPos); controls.target.copy(lm.target); controls.update(); }, 300);

  window.addEventListener("resize", () => {
    camera.aspect = window.innerWidth / window.innerHeight; camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  });

  let lastTime = performance.now(), elapsed = 0, fpsFrames = 0, fpsTimer = 0;
  const fpsEl = document.getElementById("fps-readout"), projVec = new THREE.Vector3();

  function animate(now) {
    requestAnimationFrame(animate);
    const dt = Math.min(0.1, (now - lastTime) / 1000); lastTime = now; elapsed += dt;

    if (flyState) {
      flyState.t += dt / flyState.duration;
      const raw = Math.min(1.0, flyState.t);
      const ease = raw < 0.5 ? 4 * raw * raw * raw : 1 - Math.pow(-2 * raw + 2, 3) / 2;
      camera.position.lerpVectors(flyState.startPos, flyState.endPos, ease);
      controls.target.lerpVectors(flyState.startTarget, flyState.endTarget, ease);
      if (raw >= 1.0) flyState = null;
    }

    skyMat.uniforms.uTime.value = elapsed;
    waterMats.forEach((m) => { m.roughness = 0.07 + 0.04 * Math.sin(elapsed * 1.8); });

    controls.update();
    renderer.render(scene, camera);

    if (labelsVisible) {
      const w = window.innerWidth, h = window.innerHeight, placed = [];
      labelEls.forEach(({ lm, el }) => {
        projVec.copy(lm.labelPos).project(camera);
        if (projVec.z > 1.0) { el.style.opacity = "0"; return; }
        const sx = (projVec.x * 0.5 + 0.5) * w;
        let sy = (-projVec.y * 0.5 + 0.5) * h;
        for (let k = 0; k < placed.length; k++) {
          if (Math.abs(sx - placed[k].x) < 155 && Math.abs(sy - placed[k].y) < 25) sy = placed[k].y - 26;
        }
        placed.push({ x: sx, y: sy });
        const dist = camera.position.distanceTo(lm.labelPos);
        el.style.left = sx + "px"; el.style.top = sy + "px";
        el.style.opacity = (lm.id === focusedLmId || dist < 1750) ? "1" : "0.22";
      });
    }

    fpsFrames++; fpsTimer += dt;
    if (fpsTimer >= 0.6) { fpsEl.textContent = Math.round(fpsFrames / fpsTimer) + " FPS"; fpsFrames = 0; fpsTimer = 0; }
  }
  requestAnimationFrame(animate);
})();
</script>
</body>
</html>
"""


def main():
    with open(os.path.join(VENDOR_DIR, "three.min.js"), "r", encoding="utf-8") as f:
        three_js = f.read()
    with open(os.path.join(VENDOR_DIR, "OrbitControls.js"), "r", encoding="utf-8") as f:
        orbit_js = f.read()
    with open(os.path.join(VENDOR_DIR, "GLTFLoader.js"), "r", encoding="utf-8") as f:
        gltf_js = f.read()
    with open(GLB_PATH, "rb") as f:
        glb_b64 = base64.b64encode(f.read()).decode("ascii")
    with open(os.path.join(PROJECT_DIR, "web", "assets", "gdnst_sat_wide.jpg"), "rb") as f:
        sat_wide_b64 = base64.b64encode(f.read()).decode("ascii")
    with open(os.path.join(PROJECT_DIR, "web", "assets", "gdnst_sat_z18.jpg"), "rb") as f:
        sat_z18_b64 = base64.b64encode(f.read()).decode("ascii")

    html = (
        HTML_TEMPLATE
        .replace("__THREE_JS__", three_js)
        .replace("__ORBIT_CONTROLS_JS__", orbit_js)
        .replace("__GLTF_LOADER_JS__", gltf_js)
        .replace("__GLB_BASE64__", glb_b64)
        .replace("__SAT_WIDE_B64__", sat_wide_b64)
        .replace("__SAT_Z18_B64__", sat_z18_b64)
    )
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[Built Editorial Offline Campus HTML] {OUT_HTML} ({os.path.getsize(OUT_HTML) / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
