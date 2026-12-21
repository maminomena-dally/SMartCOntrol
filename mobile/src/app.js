/**
 * SmartCTRL pour Android : liste des PC associés, appairage par QR code,
 * puis ouverture de la télécommande servie par le PC.
 */

import {
  CapacitorBarcodeScanner,
  CapacitorBarcodeScannerAndroidScanningLibrary,
  CapacitorBarcodeScannerTypeHint,
} from '@capacitor/barcode-scanner';
import { PairingError, locate, pairWith, remoteURL, tokenAccepted } from './discovery.js';

const STORAGE_KEY = 'smartctrl-pcs';
const AUTO_CONNECT_KEY = 'smartctrl-auto-connected';

const $ = (id) => document.getElementById(id);

// --- PC enregistrés ---------------------------------------------------------

function loadPCs() {
  try {
    const pcs = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]');
    return Array.isArray(pcs) ? pcs : [];
  } catch (error) {
    return [];
  }
}

function savePCs(pcs) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(pcs));
}

function upsertPC(pc) {
  const pcs = loadPCs().filter((p) => p.id !== pc.id);
  pcs.unshift(pc);
  savePCs(pcs);
}

function removePC(id) {
  savePCs(loadPCs().filter((p) => p.id !== id));
  render();
}

// --- Affichage --------------------------------------------------------------

const PC_ICON = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
  stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="12" rx="2"/>
  <path d="M8 20h8M12 16v4"/></svg>`;

function render() {
  const pcs = loadPCs().sort((a, b) => (b.lastUsed || 0) - (a.lastUsed || 0));
  $('empty').hidden = pcs.length > 0;
  $('pcs').hidden = pcs.length === 0;
  $('add').textContent = pcs.length ? 'Ajouter un autre PC' : "Scanner le QR code d'un PC";

  const list = $('pc-list');
  list.replaceChildren();
  for (const pc of pcs) {
    const item = document.createElement('li');
    item.className = 'pc';

    const connectButton = document.createElement('button');
    connectButton.type = 'button';
    connectButton.className = 'pc-connect';
    connectButton.innerHTML = `<span class="pc-icon" aria-hidden="true">${PC_ICON}</span>
      <span><span class="pc-name"></span><span class="hint">Toucher pour contrôler</span></span>`;
    connectButton.querySelector('.pc-name').textContent = pc.name;
    connectButton.addEventListener('click', () => connect(pc));

    const removeButton = document.createElement('button');
    removeButton.type = 'button';
    removeButton.className = 'pc-remove';
    removeButton.textContent = '✕';
    removeButton.setAttribute('aria-label', `Oublier ${pc.name}`);
    removeButton.addEventListener('click', () => {
      if (confirm(`Oublier « ${pc.name} » ? Il faudra rescanner son QR code.`)) {
        removePC(pc.id);
      }
    });

    item.append(connectButton, removeButton);
    list.append(item);
  }
}

let cancelled = false;

function showStatus(title, message, { busy = true, closeLabel = 'Annuler' } = {}) {
  $('overlay-title').textContent = title;
  $('overlay-message').textContent = message;
  $('spinner').hidden = !busy;
  $('overlay-close').textContent = closeLabel;
  $('overlay').hidden = false;
}

function showProblem(title, message) {
  showStatus(title, message, { busy: false, closeLabel: 'OK' });
}

function hideStatus() {
  $('overlay').hidden = true;
}

// --- Actions ----------------------------------------------------------------

async function connect(pc) {
  cancelled = false;
  showStatus(`Connexion à ${pc.name}`, 'Recherche du PC sur le Wi-Fi…');

  const host = await locate(pc, {
    onScan: () => showStatus(
      `Connexion à ${pc.name}`,
      "L'adresse du PC a changé : recherche sur le réseau (quelques secondes)…"
    ),
  });
  if (cancelled) return;
  if (!host) {
    showProblem(
      'PC introuvable',
      "Vérifiez que SmartCTRL est lancé sur le PC et que le téléphone est sur le même Wi-Fi. " +
      "Sur un autre réseau, rescannez le QR code du PC."
    );
    return;
  }

  const current = { ...pc, host, lastUsed: Date.now() };
  if (!(await tokenAccepted(current))) {
    showProblem(
      'Téléphone retiré',
      `« ${pc.name} » ne reconnaît plus ce téléphone. Scannez à nouveau son QR code.`
    );
    return;
  }
  if (cancelled) return;
  upsertPC(current);
  window.location.href = remoteURL(current);
}

async function addPC() {
  let scan;
  try {
    scan = await CapacitorBarcodeScanner.scanBarcode({
      hint: CapacitorBarcodeScannerTypeHint.QR_CODE,
      scanInstructions: 'Visez le QR code affiché sur le PC',
      android: { scanningLibrary: CapacitorBarcodeScannerAndroidScanningLibrary.ZXING },
    });
  } catch (error) {
    // Scan annulé (retour) ou caméra refusée
    if (!/cancel/i.test(String(error && error.message))) {
      showProblem('Caméra indisponible', "Autorisez l'accès à la caméra pour scanner le QR code.");
    }
    return;
  }

  cancelled = false;
  showStatus('Association', 'Connexion au PC…');
  try {
    const pc = await pairWith(scan.ScanResult, loadPCs());
    if (cancelled) return;
    upsertPC(pc);
    render();
    await connect(pc);
  } catch (error) {
    const message = error instanceof PairingError ? error.message : "L'association a échoué.";
    showProblem('Association impossible', message);
  }
}

// --- Démarrage --------------------------------------------------------------

$('add').addEventListener('click', addPC);
$('overlay-close').addEventListener('click', () => {
  cancelled = true;
  hideStatus();
});

render();

// Au lancement de l'application : connexion directe au dernier PC utilisé.
// (Pas au retour depuis la télécommande, sinon on ne pourrait plus changer de PC.)
const pcs = loadPCs().sort((a, b) => (b.lastUsed || 0) - (a.lastUsed || 0));
if (pcs.length && !sessionStorage.getItem(AUTO_CONNECT_KEY)) {
  sessionStorage.setItem(AUTO_CONNECT_KEY, '1');
  connect(pcs[0]);
}
