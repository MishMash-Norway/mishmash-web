import * as THREE from '/assets/js/lib/three/three.module.min.js';

const canvas = document.getElementById('webxr-canvas');
const status = document.getElementById('webxr-status');
const enterButton = document.getElementById('webxr-enter');
const kioskButton = document.getElementById('webxr-kiosk');
const kioskRequested = new URLSearchParams(window.location.search).get('kiosk') === '1';
let kioskActive = kioskRequested;
const people = Array.isArray(window.WEBXR_PEOPLE) ? window.WEBXR_PEOPLE : [];
const projects = Array.isArray(window.WEBXR_PROJECTS) ? window.WEBXR_PROJECTS : [];

const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.xr.enabled = true;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xf7f4eb);

const camera = new THREE.PerspectiveCamera(55, 1, 0.1, 100);
camera.position.set(0, 2.2, 10);

scene.add(new THREE.HemisphereLight(0xffffff, 0x231f20, 2));
const root = new THREE.Group();
scene.add(root);

const wpColours = {
  WP1: 0x9a90cf, WP2: 0xb3e297, WP3: 0xa5cbed,
  WP4: 0xefadb2, WP5: 0xd1e422, WP6: 0xee5648, WP7: 0x594aab,
};

function firstWp(wps) {
  const values = Array.isArray(wps) ? wps : [];
  return values.find((wp) => /^WP[1-7]$/.test(wp)) || 'WP1';
}

function labelSprite(text, color) {
  const el = document.createElement('canvas');
  el.width = 512;
  el.height = 128;
  const ctx = el.getContext('2d');
  ctx.fillStyle = '#231f20';
  ctx.fillRect(0, 0, el.width, el.height);
  ctx.fillStyle = color;
  ctx.fillRect(0, 0, 12, el.height);
  ctx.fillStyle = '#ffffff';
  ctx.font = '40px sans-serif';
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  ctx.fillText(text.slice(0, 28), 28, 64);
  const texture = new THREE.CanvasTexture(el);
  texture.colorSpace = THREE.SRGBColorSpace;
  const material = new THREE.SpriteMaterial({ map: texture, transparent: true, depthTest: true });
  const sprite = new THREE.Sprite(material);
  sprite.scale.set(3.4, 0.85, 1);
  return sprite;
}

const nodes = [];
const maxPeople = 180;
people.slice(0, maxPeople).forEach((person, i) => {
  const wp = firstWp(person.wps);
  const angle = i * 2.399963;
  const radius = 3.2 + (i % 7) * 0.42;
  const y = ((i % 11) - 5) * 0.65;
  const position = new THREE.Vector3(Math.cos(angle) * radius, y, Math.sin(angle) * radius);
  const geometry = new THREE.SphereGeometry(0.12, 12, 12);
  const material = new THREE.MeshStandardMaterial({ color: wpColours[wp] || 0x231f20, roughness: 0.55 });
  const node = new THREE.Mesh(geometry, material);
  node.position.copy(position);
  node.userData = person;
  root.add(node);
  nodes.push(node);

  if (i % 18 === 0) {
    const label = labelSprite(person.name || 'Person', `#${(wpColours[wp] || 0x231f20).toString(16).padStart(6, '0')}`);
    label.position.copy(position).add(new THREE.Vector3(0, 0.45, 0));
    root.add(label);
  }
});

projects.slice(0, 45).forEach((project, i) => {
  const wp = firstWp(project.wps);
  const angle = i * 2.399963 + 0.7;
  const radius = 7.2;
  const y = ((i % 9) - 4) * 0.9;
  const position = new THREE.Vector3(Math.cos(angle) * radius, y, Math.sin(angle) * radius);
  const geometry = new THREE.BoxGeometry(0.36, 0.36, 0.36);
  const material = new THREE.MeshStandardMaterial({ color: wpColours[wp] || 0x231f20, roughness: 0.45 });
  const node = new THREE.Mesh(geometry, material);
  node.position.copy(position);
  node.userData = project;
  root.add(node);
  nodes.push(node);

  if (i % 7 === 0) {
    const label = labelSprite(project.name || 'Project', `#${(wpColours[wp] || 0x231f20).toString(16).padStart(6, '0')}`);
    label.position.copy(position).add(new THREE.Vector3(0, 0.55, 0));
    root.add(label);
  }
});

const ringGeometry = new THREE.TorusGeometry(5.2, 0.015, 8, 128);
const ringMaterial = new THREE.MeshBasicMaterial({ color: 0x231f20, transparent: true, opacity: 0.32 });
const ring = new THREE.Mesh(ringGeometry, ringMaterial);
ring.rotation.x = Math.PI / 2;
scene.add(ring);

let dragging = false;
let previousX = 0;
let previousY = 0;
canvas.addEventListener('pointerdown', (event) => {
  dragging = true;
  previousX = event.clientX;
  previousY = event.clientY;
  canvas.setPointerCapture(event.pointerId);
});
canvas.addEventListener('pointermove', (event) => {
  if (!dragging) return;
  root.rotation.y += (event.clientX - previousX) * 0.005;
  root.rotation.x += (event.clientY - previousY) * 0.003;
  previousX = event.clientX;
  previousY = event.clientY;
});
canvas.addEventListener('pointerup', () => { dragging = false; });

function resize() {
  const rect = canvas.getBoundingClientRect();
  renderer.setSize(rect.width, rect.height, false);
  camera.aspect = rect.width / Math.max(rect.height, 1);
  camera.updateProjectionMatrix();
}
window.addEventListener('resize', resize);
resize();

let previousFrame = performance.now();
function animate(now) {
  const delta = Math.min(now - previousFrame, 50);
  previousFrame = now;
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (kioskActive && !reduceMotion) root.rotation.y += delta * 0.00008;
  renderer.render(scene, camera);
}
renderer.setAnimationLoop(animate);

async function checkWebXR() {
  if (!navigator.xr) {
    status.textContent = 'Headset view is not available in this browser. The flat view remains usable.';
    return;
  }
  const supported = await navigator.xr.isSessionSupported('immersive-vr');
  if (supported) {
    enterButton.disabled = false;
    status.textContent = 'Headset view is available.';
  } else {
    status.textContent = 'No immersive headset is available here. The flat view remains usable.';
  }
}

enterButton.addEventListener('click', async () => {
  try {
    const session = await navigator.xr.requestSession('immersive-vr', { requiredFeatures: ['local-floor'] });
    await renderer.xr.setSession(session);
    status.textContent = 'Immersive view started.';
  } catch (error) {
    status.textContent = 'The headset view could not start.';
    console.error(error);
  }
});

function setKiosk(active) {
  kioskActive = active;
  kioskButton.setAttribute('aria-pressed', active ? 'true' : 'false');
  kioskButton.textContent = active ? 'Exit kiosk mode' : 'Kiosk mode';
  document.documentElement.classList.toggle('webxr-kiosk', active);
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (active && reduceMotion) {
    status.textContent = 'Kiosk mode: slow rotation is paused for reduced motion.';
  } else {
    status.textContent = active ? 'Kiosk mode: the scene rotates slowly.' : 'Kiosk mode off.';
  }
  resize();
}

kioskButton.addEventListener('click', async () => {
  const next = !kioskActive;
  setKiosk(next);
  if (next && document.documentElement.requestFullscreen) {
    try { await document.documentElement.requestFullscreen(); } catch (error) { console.warn(error); }
  } else if (!next && document.fullscreenElement && document.exitFullscreen) {
    try { await document.exitFullscreen(); } catch (error) { console.warn(error); }
  }
});

if (kioskRequested) setKiosk(true);

checkWebXR();
