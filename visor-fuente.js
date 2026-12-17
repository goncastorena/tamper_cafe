import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import modelUrl from './conjunto_referencia.glb';

const steps = [
  {
    title: 'La base',
    description: 'Una base más alta rodea la plataforma de medición para dar al equipo una apariencia continua.',
    note: 'La plataforma queda separada por una holgura: no debe apoyar en el marco.',
    parts: [['base', [0, 0, -80]]],
  },
  {
    title: 'Guías impresas',
    description: 'Coloca una tuerca en cada guía y fija las cuatro piezas desde la cara inferior de la base.',
    note: 'Las guías reemplazan las varillas metálicas. Son preliminares y no deben rozar ni trabar la plataforma.',
    parts: [
      ['guia_-62_-44', [0, 0, 55]], ['guia_-62_44', [0, 0, 55]],
      ['guia_62_-44', [0, 0, 55]], ['guia_62_44', [0, 0, 55]],
      ['tornillos_guias', [0, 0, -50]],
    ],
  },
  {
    title: 'Columnas',
    description: 'Sujeta las cuatro columnas a la base, con las ranuras de las tuercas orientadas hacia atrás.',
    note: 'Los tornillos simulados son referencias; comprueba sus longitudes en el montaje real.',
    parts: [
      ['columna_-70_-75', [-100, -90, 75]],
      ['columna_70_-75', [100, -90, 75]],
      ['columna_-70_83', [-100, 90, 75]],
      ['columna_70_83', [100, 90, 75]],
      ['tornillos_columnas', [0, 0, 80]],
    ],
  },
  {
    title: 'Pared y puente',
    description: 'Añade la pared posterior y coloca el puente encima de las columnas.',
    note: 'La pared guía los cables y el puente sostiene el mecanismo y la caja superior.',
    parts: [['pared_posterior', [0, 130, 0]], ['puente', [0, 0, 130]], ['tornillos_pared_puente', [0, 0, 80]]],
  },
  {
    title: 'Celdas de carga',
    description: 'Presenta las dos celdas bajo la plataforma. Aquí se muestran como volúmenes de referencia.',
    note: 'Su fijación y deformación requieren las medidas reales; todavía no está resuelta.',
    parts: [['celda_referencia_-45', [0, 0, 80]], ['celda_referencia_45', [0, 0, 80]]],
  },
  {
    title: 'Plataforma',
    description: 'Baja la plataforma sobre las cuatro guías impresas y las dos celdas.',
    note: 'Debe quedar independiente de la base y moverse sin fricción apreciable.',
    parts: [['plataforma', [0, 0, 70]]],
  },
  {
    title: 'Centrador',
    description: 'Atornilla el aro a la plataforma para centrar el portafiltro.',
    note: 'Los tornillos laterales y el diámetro real del portafiltro requieren ajuste.',
    parts: [['centrador', [0, 0, 100]], ['tornillos_centrador', [0, 0, 80]]],
  },
  {
    title: 'Soporte de servos',
    description: 'Fija el soporte reforzado bajo el puente con cuatro tornillos desde arriba, antes de colocar los motores y la caja superior.',
    note: 'Las tuercas entran por detrás. El soporte no está validado para la fuerza de trabajo.',
    parts: [['soporte_servos', [0, -100, 60]], ['tornillos_soporte_servos', [0, 0, 60]]],
  },
  {
    title: 'Los servomotores',
    description: 'Presenta los dos servos verticales con sus ejes hacia el frente y fija sus orejas al soporte.',
    note: 'Los motores y sus orejas son aproximados; hay que medir los ejes y agujeros reales antes de imprimir.',
    parts: [['servo_referencia_-31', [-90, 0, 50]], ['servo_referencia_31', [90, 0, 50]], ['tornillos_servos', [0, -80, 0]]],
  },
  {
    title: 'Cremallera',
    description: 'Presenta la barra dentada en la abertura central del puente.',
    note: 'El movimiento y las holguras se deben comprobar sin energizar los motores.',
    parts: [['cremallera', [0, 0, 190]]],
  },
  {
    title: 'Piñones helicoidales',
    description: 'Presenta cada piñón junto a la cremallera; sus hélices tienen sentidos opuestos.',
    note: 'El acoplamiento a los servos y el engrane no están validados.',
    parts: [['pinon_-31', [-100, 0, 65]], ['pinon_31', [100, 0, 65]]],
  },
  {
    title: 'Rodamientos 608ZZ',
    description: 'Presenta los dos rodamientos en los ejes de referencia de los piñones.',
    note: 'La retención axial y los ejes impresos no están validados.',
    parts: [['rodamiento_-31', [-80, -130, 0]], ['rodamiento_31', [80, -130, 0]]],
  },
  {
    title: 'Soporte de rodamientos',
    description: 'Presenta el soporte delantero y su placa de retención.',
    note: 'Presenta el soporte y su placa de retención sin fijarlos todavía. Inserta las cuatro tuercas por los lados del soporte de servos.',
    parts: [['apoyo_delantero', [0, -130, 0]], ['retencion_rodamientos', [0, -155, 0]]],
  },
  {
    title: 'Cubierta de servos',
    description: 'Con el pistón y el portafiltro retirados, sube la cubierta abierta por detrás alrededor de la transmisión y fíjala desde el frente.',
    note: 'Cuatro tornillos M3 entran por el frente y sujetan también el soporte y la placa de rodamientos. Hazlo antes de colocar la tapa posterior.',
    parts: [['cubierta_motores', [0, 0, -80]], ['tornillos_cubierta_motores', [0, -80, 0]]],
  },
  {
    title: 'El pistón',
    description: 'Introduce el adaptador desde abajo por la abertura de la cubierta y alinéalo con la cremallera.',
    note: 'Coloca primero sus tuercas por detrás y fíjalo con dos tornillos accesibles por el frente. No es una superficie apta para café.',
    parts: [['adaptador', [0, 0, -65]], ['tornillos_piston', [0, -80, 0]]],
  },
  {
    title: 'El portafiltro',
    description: 'El portafiltro se coloca dentro del centrador, alineado con el pistón. Su forma aquí es solo una referencia.',
    note: 'El diámetro real y la concentricidad deben comprobarse antes de imprimir la versión definitiva.',
    parts: [['portafiltro_referencia', [0, 0, 150]], ['mango_referencia', [0, 0, 150]]],
  },
  {
    title: 'Carcasa y electrónica',
    description: 'Coloca la carcasa superior y su bandeja con el NodeMCU y el HX711 simulados.',
    note: 'La electrónica se muestra como referencia: verifica el cableado y los soportes.',
    parts: [
      ['carcasa_superior', [0, 0, 140]],
      ['bandeja_electronica', [0, 0, 115]],
      ['electronica_referencia', [0, 0, 115]],
      ['tornillos_electronica', [0, -80, 0]],
    ],
  },
  {
    title: 'Pantalla frontal',
    description: 'Presenta la pantalla y atornilla su marco en el frente de la carcasa superior.',
    note: 'La pantalla es una simulación; mide tu módulo antes de fabricar el marco.',
    parts: [['panel_frontal', [0, -100, 0]], ['pantalla_referencia', [0, -100, 0]], ['tornillos_pantalla', [0, -80, 0]]],
  },
  {
    title: 'Cubierta de cremallera',
    description: 'Coloca la protección de la barra y sujétala al puente.',
    note: 'Los dos tornillos M3 son largos; confirma su longitud y acceso.',
    parts: [['cubierta_cremallera', [0, 0, 130]], ['tornillos_cremallera', [0, 0, 90]]],
  },
  {
    title: 'Tapa superior',
    description: 'Cierra la caja de la electrónica con la tapa y sus cuatro tornillos.',
    note: 'Comprueba que no se pellizquen cables y que haya ventilación adecuada.',
    parts: [['tapa_superior', [0, 0, 100]], ['tornillos_tapa_superior', [0, 0, 90]]],
  },
  {
    title: 'Tapa posterior',
    description: 'Por último, cierra el canal posterior después de revisar los cables y los tornillos de la cubierta de servos.',
    note: 'Usa «Ver interior» para ocultar cubiertas. La protección real y el cableado siguen sin validar.',
    parts: [['tapa_pared', [0, 120, 0]], ['tornillos_tapa_pared', [0, 0, 90]]],
  },
  {
    title: 'Descenso del pistón',
    description: 'El pistón y la cremallera bajan y regresan para ilustrar el movimiento dentro del portafiltro.',
    note: 'Movimiento visual de 50 mm: no simula giros de engranes, café, fuerza ni funcionamiento seguro.',
    motion: true,
    parts: [],
  },
];

const container = document.getElementById('canvas-container');
const status = document.getElementById('viewer-status');
const play = document.getElementById('play');
const playLabel = document.getElementById('play-label');
const previous = document.getElementById('previous');
const next = document.getElementById('next');
const range = document.getElementById('progress');
range.max = String(steps.length - 1);
document.getElementById('step-count').textContent = `${String(steps.length).padStart(2, '0')} PASOS`;
const reset = document.getElementById('reset-camera');
const toggleInterior = document.getElementById('toggle-interior');
const toggleExploded = document.getElementById('toggle-exploded');
const simulatePiston = document.getElementById('simulate-piston');
const stepList = document.getElementById('step-list');
const stepTitle = document.getElementById('step-title');
const stepNumber = document.getElementById('step-number');
const stepDescription = document.getElementById('step-description');
const stepNote = document.querySelector('#step-note p');
const stepCounter = document.getElementById('step-counter');
const controlsToEnable = [play, previous, next, range, reset, toggleInterior, toggleExploded, simulatePiston];
controlsToEnable.forEach((element) => { element.disabled = true; });

let renderer;
try {
  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
} catch (error) {
  status.textContent = 'No se pudo iniciar la vista 3D. Comprueba que WebGL esté habilitado en tu navegador.';
  console.error('Error al iniciar WebGL:', error);
  throw error;
}
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.25;
container.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(36, 1, 0.1, 3000);
camera.up.set(0, 0, 1);
const cameraPosition = new THREE.Vector3(440, -620, 450);
const cameraTarget = new THREE.Vector3(0, 10, 155);
camera.position.copy(cameraPosition);
const orbit = new OrbitControls(camera, renderer.domElement);
orbit.target.copy(cameraTarget);
orbit.enableDamping = true;
orbit.dampingFactor = 0.08;
orbit.minDistance = 250;
orbit.maxDistance = 1350;
orbit.update();

scene.add(new THREE.HemisphereLight(0xe4f0e2, 0x4c554d, 2.0));
const keyLight = new THREE.DirectionalLight(0xffe6c6, 3.2);
keyLight.position.set(-180, -300, 500);
scene.add(keyLight);
const fillLight = new THREE.DirectionalLight(0xb8d5c7, 1.6);
fillLight.position.set(260, 100, 250);
scene.add(fillLight);
const grid = new THREE.GridHelper(900, 30, 0x50665a, 0x354a40);
grid.rotation.x = Math.PI / 2;
grid.position.z = -2;
grid.material.transparent = true;
grid.material.opacity = 0.3;
scene.add(grid);

const objects = new Map();
let activeStep = 0;
let fraction = 1;
let playing = false;
let ready = false;
let lastTime = 0;
let showingInterior = false;
let exploded = false;
let savedCamera;
const coverNames = new Set(['cubierta_motores', 'tornillos_cubierta_motores', 'cubierta_cremallera', 'tapa_superior', 'tapa_pared', 'tornillos_cremallera', 'tornillos_tapa_superior', 'tornillos_tapa_pared']);
const explodedOffsets = {
  base: [0, 0, -80], puente: [0, 0, 180],
  'columna_-70_-75': [-80, -70, 40], 'columna_70_-75': [80, -70, 40],
  'columna_-70_83': [-80, 70, 40], 'columna_70_83': [80, 70, 40],
  pared_posterior: [0, 150, 0], tapa_pared: [0, 210, 0],
  'celda_referencia_-45': [-100, 0, 35], 'celda_referencia_45': [100, 0, 35],
  'guia_-62_-44': [-80, -60, 25], 'guia_-62_44': [-80, 60, 25],
  'guia_62_-44': [80, -60, 25], 'guia_62_44': [80, 60, 25],
  plataforma: [0, 0, 65], centrador: [0, 0, 120],
  soporte_servos: [0, 70, 120], 'servo_referencia_-31': [-125, 0, 120],
  'servo_referencia_31': [125, 0, 120], 'pinon_-31': [-150, -80, 105],
  'pinon_31': [150, -80, 105], 'rodamiento_-31': [-135, -160, 105],
  'rodamiento_31': [135, -160, 105], apoyo_delantero: [0, -160, 105],
  retencion_rodamientos: [0, -220, 105], cremallera: [0, 0, 260],
  adaptador: [0, -75, 145], portafiltro_referencia: [0, -80, 65],
  mango_referencia: [0, -80, 65], panel_frontal: [0, -160, 300],
  pantalla_referencia: [0, -160, 300], carcasa_superior: [0, 0, 300],
  bandeja_electronica: [0, 100, 245], electronica_referencia: [0, 100, 245],
  cubierta_motores: [0, 0, -80], cubierta_cremallera: [0, 0, 330],
  tapa_superior: [0, 0, 370],
};
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const stepTime = reducedMotion ? 0.2 : 1.8;
const holdTime = reducedMotion ? 0.1 : 0.35;

function box(width, depth, height, color, x, y, z) {
  const mesh = new THREE.Mesh(
    new THREE.BoxGeometry(width, depth, height),
    new THREE.MeshStandardMaterial({ color, roughness: 0.7 }),
  );
  mesh.position.set(x, y, z);
  return mesh;
}

function makeReferenceBasket() {
  const group = new THREE.Group();
  const metal = new THREE.MeshStandardMaterial({ color: 0xbfc6bf, metalness: 0.75, roughness: 0.32, side: THREE.DoubleSide });
  const side = new THREE.Mesh(new THREE.CylinderGeometry(33, 33, 50, 64, 1, true), metal);
  side.rotation.x = Math.PI / 2;
  side.position.z = 59;
  group.add(side);
  const rim = new THREE.Mesh(new THREE.RingGeometry(29, 33, 64), metal);
  rim.position.z = 84.1;
  group.add(rim);
  const bottom = new THREE.Mesh(new THREE.CircleGeometry(29, 64), new THREE.MeshStandardMaterial({ color: 0x56605b, metalness: 0.6, roughness: 0.5 }));
  bottom.position.z = 34.3;
  group.add(bottom);
  return group;
}

function makeReferenceElectronics() {
  const group = new THREE.Group();
  group.add(box(55, 27, 1.8, 0x22544d, -18, 60, 228.9));
  group.add(box(19, 16, 2, 0x9ca5a0, -13, 60, 230.8));
  group.add(box(35, 20, 1.8, 0x487b77, 31, 60, 228.9));
  group.add(box(12, 8, 2, 0x252c29, 31, 60, 230.8));
  return group;
}

function makeReferenceDisplay() {
  const group = new THREE.Group();
  group.add(box(55, 1.6, 32, 0x244b74, 0, -88, 257));
  const canvas = document.createElement('canvas');
  canvas.width = 256;
  canvas.height = 128;
  const context = canvas.getContext('2d');
  if (!context) throw new Error('No se pudo crear la pantalla simulada');
  context.fillStyle = '#081a1e';
  context.fillRect(0, 0, 256, 128);
  context.fillStyle = '#8ed6dd';
  context.font = 'bold 19px sans-serif';
  context.fillText('FUERZA', 14, 30);
  context.fillStyle = '#e6f7f5';
  context.font = 'bold 42px sans-serif';
  context.fillText('0.0 kgf', 14, 82);
  context.fillStyle = '#8ed6dd';
  context.font = '16px sans-serif';
  context.fillText('LISTO', 14, 111);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  const display = new THREE.Mesh(
    new THREE.PlaneGeometry(36, 19),
    new THREE.MeshBasicMaterial({ map: texture }),
  );
  display.rotation.x = Math.PI / 2;
  display.position.set(-8, -94.1, 257);
  group.add(display);
  const buttonMaterial = new THREE.MeshStandardMaterial({ color: 0xc3c9c6, metalness: 0.6, roughness: 0.35 });
  for (const z of [246, 253, 260, 267]) {
    const button = new THREE.Mesh(new THREE.CylinderGeometry(2.1, 2.1, 1.3, 24), buttonMaterial);
    button.position.set(24, -94.3, z);
    group.add(button);
  }
  return group;
}

function addFasteners(root) {
  const metal = new THREE.MeshStandardMaterial({ color: 0xb7bfbb, metalness: 0.8, roughness: 0.3 });
  const slot = new THREE.MeshStandardMaterial({ color: 0x343d39, metalness: 0.3 });
  const groups = new Map();
  function add(name, position, direction, length, explodedOffset) {
    if (!groups.has(name)) {
      const group = new THREE.Group();
      group.name = name;
      groups.set(name, group);
      root.add(group);
    }
    const screw = new THREE.Group();
    screw.position.set(...position);
    screw.userData.installed = screw.position.clone();
    screw.userData.axis = new THREE.Vector3(...direction);
    screw.userData.travel = length + 15;
    screw.userData.explodedOffset = new THREE.Vector3(...explodedOffset);
    screw.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), screw.userData.axis);
    const spinning = new THREE.Group();
    const shaft = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.5, length, 12), metal);
    shaft.position.y = length / 2;
    const head = new THREE.Mesh(new THREE.CylinderGeometry(2.8, 2.8, 2, 16), metal);
    const groove = new THREE.Mesh(new THREE.BoxGeometry(3.5, 0.12, 0.55), slot);
    groove.position.y = -1.02;
    spinning.add(shaft, head, groove);
    screw.add(spinning);
    groups.get(name).add(screw);
  }
  for (const x of [-70, 70]) {
    for (const y of [-75, 83]) {
      for (const dx of [-5, 5]) {
        add('tornillos_columnas', [x + dx, y, 0], [0, 0, 1], 48, explodedOffsets.base);
        add('tornillos_pared_puente', [x + dx, y, 221], [0, 0, -1], 23, explodedOffsets.puente);
      }
    }
  }
  for (const x of [-46, 46]) add('tornillos_pared_puente', [x, 90, 0], [0, 0, 1], 46, explodedOffsets.base);
  for (const x of [-62, 62]) {
    for (const y of [-44, 44]) add('tornillos_guias', [x, y, 2], [0, 0, 1], 17, explodedOffsets[`guia_${x}_${y}`]);
  }
  for (const x of [-30.76, 30.76]) {
    for (const y of [-30.76, 30.76]) add('tornillos_centrador', [x, y, 46], [0, 0, -1], 17, explodedOffsets.centrador);
  }
  for (const x of [-31, 31]) {
    for (const dx of [-5, 5]) {
      for (const z of [152, 200]) add('tornillos_servos', [x + dx, 19, z], [0, -1, 0], 11, explodedOffsets[`servo_referencia_${x}`]);
    }
  }
  for (const x of [-50, 50]) {
    for (const y of [26, 42]) add('tornillos_soporte_servos', [x, y, 220.5], [0, 0, -1], 24, explodedOffsets.puente);
  }
  for (const x of [-10, 10]) add('tornillos_piston', [x, -13.5, 154], [0, 1, 0], 24, explodedOffsets.adaptador);
  for (const x of [-52, 52]) {
    for (const z of [166, 196]) add('tornillos_cubierta_motores', [x, -27, z], [0, 1, 0], 45, explodedOffsets.cubierta_motores);
  }
  for (const x of [-34, 34]) {
    for (const z of [245, 269]) add('tornillos_pantalla', [x, -95, z], [0, 1, 0], 11, explodedOffsets.panel_frontal);
  }
  for (const x of [-48, 48]) add('tornillos_electronica', [x, 60, 228], [0, 0, -1], 17, explodedOffsets.bandeja_electronica);
  for (const sign of [-1, 1]) {
    for (const [x, y] of [[79, -60], [55, 94]]) {
      add('tornillos_electronica', [sign * x, y, 225], [0, 0, -1], 14, explodedOffsets.carcasa_superior);
    }
  }
  for (const x of [-73, 73]) {
    for (const y of [-82, 92]) add('tornillos_tapa_superior', [x, y, 296], [0, 0, -1], 12, explodedOffsets.tapa_superior);
  }
  for (const x of [-49, 49]) {
    for (const z of [59, 185]) add('tornillos_tapa_pared', [x, 100, z], [0, -1, 0], 18, explodedOffsets.tapa_pared);
  }
  for (const x of [-23.5, 23.5]) add('tornillos_cremallera', [x, -1, 312], [0, 0, -1], 102, explodedOffsets.cubierta_cremallera);
}

function setStep(index, progress = 1) {
  if (exploded) setExploded(false);
  activeStep = Math.max(0, Math.min(steps.length - 1, index));
  fraction = progress;
  const step = steps[activeStep];
  const number = String(activeStep + 1).padStart(2, '0');
  stepTitle.textContent = step.title;
  stepNumber.textContent = number;
  stepDescription.textContent = step.description;
  stepNote.textContent = step.note;
  stepCounter.textContent = `${number} / ${String(steps.length).padStart(2, '0')}`;
  range.value = String(activeStep);
  previous.disabled = !ready || activeStep === 0;
  next.disabled = !ready || activeStep === steps.length - 1;
  for (const [index, button] of [...stepList.querySelectorAll('button')].entries()) {
    if (index === activeStep) button.setAttribute('aria-current', 'step');
    else button.removeAttribute('aria-current');
  }
  const activeButton = stepList.querySelector('[aria-current="step"]');
  if (activeButton) {
    const listBounds = stepList.getBoundingClientRect();
    const buttonBounds = activeButton.getBoundingClientRect();
    if (buttonBounds.bottom > listBounds.bottom) stepList.scrollTop += buttonBounds.bottom - listBounds.bottom;
    if (buttonBounds.top < listBounds.top) stepList.scrollTop += buttonBounds.top - listBounds.top;
  }
  updateParts();
}

function updateParts() {
  const t = Math.max(0, Math.min(1, fraction));
  const partProgress = Math.min(1, t / 0.65);
  const screwProgress = Math.max(0, (t - 0.65) / 0.35);
  const eased = 1 - (1 - partProgress) ** 3;
  const screwRemaining = (1 - screwProgress) ** 3;
  steps.forEach((step, index) => {
    for (const [name, offset] of step.parts) {
      const object = objects.get(name);
      if (!object) continue;
      object.visible = (exploded || index <= activeStep) && !(showingInterior && coverNames.has(name));
      const remaining = index === activeStep ? 1 - eased : 0;
      if (name.startsWith('tornillos_')) {
        object.position.set(0, 0, 0);
        for (const screw of object.children) {
          const distance = exploded ? screw.userData.travel + 30 : (index === activeStep ? screw.userData.travel * screwRemaining : 0);
          screw.position.copy(screw.userData.installed).addScaledVector(screw.userData.axis, -distance);
          if (exploded) screw.position.add(screw.userData.explodedOffset);
          screw.children[0].rotation.y = exploded ? 0 : (index === activeStep ? screwRemaining * Math.PI * 6 : 0);
        }
      } else {
        const displacement = exploded ? explodedOffsets[name] : offset.map((value) => value * remaining);
        object.position.set(...displacement);
      }
    }
  });
  if (!exploded && steps[activeStep].motion) {
    const travel = reducedMotion ? 0 : 25 * (1 - Math.cos(2 * Math.PI * t));
    for (const name of ['cremallera', 'adaptador', 'tornillos_piston']) {
      objects.get(name).position.z -= travel;
    }
  }
}

function setExploded(value) {
  if (value === exploded) return;
  if (value) {
    setPlaying(false);
    savedCamera = { position: camera.position.clone(), target: orbit.target.clone() };
    camera.position.set(650, -1000, 820);
    orbit.target.set(0, 0, 300);
  } else {
    camera.position.copy(savedCamera.position);
    orbit.target.copy(savedCamera.target);
  }
  exploded = value;
  toggleExploded.setAttribute('aria-pressed', String(value));
  toggleExploded.textContent = value ? '⊞ Vista ensamblada' : '⊞ Vista explotada';
  orbit.update();
  updateParts();
}

function setPlaying(value) {
  playing = value;
  playLabel.textContent = playing ? 'Pausar montaje' : 'Reproducir montaje';
  play.querySelector('.play-symbol').textContent = playing ? 'Ⅱ' : '▶';
  play.setAttribute('aria-pressed', String(playing));
  lastTime = 0;
}

steps.forEach((step, index) => {
  const item = document.createElement('li');
  const button = document.createElement('button');
  button.type = 'button';
  button.disabled = true;
  const bullet = document.createElement('span');
  bullet.className = 'bullet';
  bullet.textContent = String(index + 1).padStart(2, '0');
  const label = document.createElement('span');
  label.textContent = step.title;
  const arrow = document.createElement('span');
  arrow.className = 'arrow';
  arrow.setAttribute('aria-hidden', 'true');
  arrow.textContent = '↗';
  button.append(bullet, label, arrow);
  button.addEventListener('click', () => { setPlaying(false); setStep(index); });
  item.appendChild(button);
  stepList.appendChild(item);
});

play.addEventListener('click', () => {
  if (exploded) setExploded(false);
  if (playing) {
    setPlaying(false);
    return;
  }
  if (activeStep === steps.length - 1 && fraction >= 1) setStep(activeStep, 0);
  else if (activeStep === 0 && fraction >= 1) setStep(0, 0);
  else if (fraction >= 1) setStep(activeStep + 1, 0);
  setPlaying(true);
});
previous.addEventListener('click', () => { setPlaying(false); setStep(activeStep - 1); });
next.addEventListener('click', () => { setPlaying(false); setStep(activeStep + 1); });
range.addEventListener('input', () => { setPlaying(false); setStep(Number(range.value)); });
reset.addEventListener('click', () => {
  camera.position.copy(exploded ? new THREE.Vector3(650, -1000, 820) : cameraPosition);
  orbit.target.copy(exploded ? new THREE.Vector3(0, 0, 300) : cameraTarget);
  orbit.update();
});
toggleExploded.addEventListener('click', () => setExploded(!exploded));
toggleInterior.addEventListener('click', () => {
  showingInterior = !showingInterior;
  toggleInterior.setAttribute('aria-pressed', String(showingInterior));
  toggleInterior.textContent = showingInterior ? '◫ Ver exterior' : '◫ Ver interior';
  updateParts();
});
simulatePiston.addEventListener('click', () => {
  setPlaying(false);
  setStep(steps.length - 1, 0);
  setPlaying(true);
});

const loader = new GLTFLoader();
loader.load(modelUrl, (model) => {
  const root = model.scene;
  const originalBasket = root.getObjectByName('portafiltro_referencia');
  if (!originalBasket) {
    status.textContent = 'El modelo está incompleto: falta la referencia del portafiltro.';
    console.error('Falta portafiltro_referencia en el modelo');
    return;
  }
  originalBasket.parent.remove(originalBasket);
  const basket = makeReferenceBasket();
  basket.name = 'portafiltro_referencia';
  root.add(basket);
  const electronics = makeReferenceElectronics();
  electronics.name = 'electronica_referencia';
  root.add(electronics);
  const display = makeReferenceDisplay();
  display.name = 'pantalla_referencia';
  root.add(display);
  addFasteners(root);
  const missing = [];
  for (const step of steps) {
    for (const [name] of step.parts) {
      const object = root.getObjectByName(name);
      if (object) objects.set(name, object);
      else missing.push(name);
    }
  }
  if (missing.length) {
    status.textContent = `El modelo está incompleto: faltan ${missing.join(', ')}.`;
    console.error('Componentes ausentes:', missing);
    return;
  }
  for (const name of ['base', 'puente', 'columna_-70_-75', 'columna_70_-75', 'columna_-70_83', 'columna_70_83', 'pared_posterior', 'carcasa_superior', 'cubierta_cremallera']) {
    objects.get(name).traverse((object) => {
      if (object.isMesh && object.material.isMeshStandardMaterial) {
        object.material.metalness = 0.55;
        object.material.roughness = 0.4;
      }
    });
  }
  scene.add(root);
  ready = true;
  status.textContent = '';
  controlsToEnable.forEach((element) => { element.disabled = false; });
  stepList.querySelectorAll('button').forEach((button) => { button.disabled = false; });
  setStep(0);
}, undefined, (error) => {
  status.textContent = 'No se pudo cargar el modelo. Conserva todos los archivos del proyecto juntos.';
  console.error('Error al cargar el modelo:', error);
});

function resize() {
  const width = container.clientWidth;
  const height = container.clientHeight;
  if (!width || !height) return;
  renderer.setSize(width, height, false);
  camera.aspect = width / height;
  const baseFov = THREE.MathUtils.degToRad(36);
  camera.fov = THREE.MathUtils.radToDeg(2 * Math.atan(
    Math.tan(baseFov / 2) * Math.max(1, 0.95 / camera.aspect),
  ));
  camera.updateProjectionMatrix();
}
new ResizeObserver(resize).observe(container);
resize();

function render(time) {
  requestAnimationFrame(render);
  if (playing && ready) {
    const elapsed = lastTime ? Math.min((time - lastTime) / 1000, 0.1) : 0;
    lastTime = time;
    const duration = steps[activeStep].motion && !reducedMotion ? 5 : stepTime;
    fraction += elapsed / duration;
    updateParts();
    if (fraction >= 1 + holdTime / duration) {
      if (activeStep === steps.length - 1) {
        fraction = 1;
        updateParts();
        setPlaying(false);
      } else {
        setStep(activeStep + 1, 0);
      }
    }
  }
  orbit.update();
  renderer.render(scene, camera);
}
requestAnimationFrame(render);
