/**
 * Dialogue avec SmartCTRL sur le PC : appairage, et recherche du PC sur le Wi-Fi
 * quand son adresse IP a changé (il est reconnu par son identifiant permanent).
 *
 * Sans dépendance à Capacitor : testé avec Node contre un vrai serveur.
 */

const HEALTH_TIMEOUT = 1500;  // ms, adresse connue
const SCAN_TIMEOUT = 1200;    // ms par adresse lors de la recherche
const SCAN_PARALLEL = 128;

export class PairingError extends Error {}

async function fetchJSON(url, { timeout = HEALTH_TIMEOUT, ...options } = {}) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeout);
  try {
    const response = await fetch(url, { ...options, signal: controller.signal });
    const body = await response.json().catch(() => ({}));
    return { status: response.status, body };
  } finally {
    clearTimeout(timer);
  }
}

const base = (host, port) => `http://${host}:${port}`;

/** Le PC à cette adresse, s'il s'agit bien de SmartCTRL (sinon null) */
export async function health(host, port, timeout = HEALTH_TIMEOUT) {
  try {
    const { status, body } = await fetchJSON(`${base(host, port)}/api/health`, { timeout });
    return status === 200 && body.app === 'smartctrl' ? body : null;
  } catch (error) {
    return null;
  }
}

/** Lit le QR code affiché par le PC : http://IP:PORT/remote?pair=CODE */
export function parsePairingURL(text) {
  let url;
  try {
    url = new URL(text);
  } catch (error) {
    return null;
  }
  const code = url.searchParams.get('pair');
  if (url.protocol !== 'http:' || url.pathname !== '/remote' || !code) {
    return null;
  }
  return { host: url.hostname, port: Number(url.port) || 80, code };
}

/**
 * Associe ce téléphone au PC du QR code. `known` : PC déjà enregistrés
 * (un PC déjà associé garde sa place : seul son jeton change).
 */
export async function pairWith(qrText, known = []) {
  const target = parsePairingURL(qrText);
  if (!target) {
    throw new PairingError('Ce QR code ne vient pas de SmartCTRL.');
  }
  const info = await health(target.host, target.port, 4000);
  if (!info) {
    throw new PairingError('PC injoignable. Vérifiez que le téléphone est sur le même Wi-Fi que le PC.');
  }
  const previous = known.find((pc) => pc.id === info.server_id);
  let result;
  try {
    result = await fetchJSON(`${base(target.host, target.port)}/api/pair`, {
      timeout: 5000,
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ code: target.code, previous: previous ? previous.token : null }),
    });
  } catch (error) {
    throw new PairingError('PC injoignable. Vérifiez que le téléphone est sur le même Wi-Fi que le PC.');
  }
  if (result.status !== 200) {
    throw new PairingError('Ce QR code a expiré. Rechargez la page du QR code sur le PC, puis rescannez-le.');
  }
  return {
    id: result.body.server_id,
    name: info.name || 'PC',
    host: target.host,
    port: target.port,
    token: result.body.token,
    lastUsed: Date.now(),
  };
}

/** Adresses du même réseau (/24) que `host`, les plus proches d'abord */
export function neighbours(host) {
  const parts = host.split('.').map(Number);
  if (parts.length !== 4 || parts.some((n) => !Number.isInteger(n) || n < 0 || n > 255)) {
    return [];
  }
  const prefix = parts.slice(0, 3).join('.');
  const last = parts[3];
  const result = [];
  for (let d = 1; d < 255; d++) {
    for (const n of [last - d, last + d]) {
      if (n >= 1 && n <= 254) result.push(`${prefix}.${n}`);
    }
  }
  return result;
}

/**
 * Adresse actuelle du PC : la dernière connue, sinon recherche sur le même
 * réseau (box qui a attribué une autre adresse). null si introuvable.
 */
export async function locate(pc, { onScan } = {}) {
  const here = await health(pc.host, pc.port);
  if (here && here.server_id === pc.id) {
    return pc.host;
  }
  if (onScan) onScan();

  const queue = neighbours(pc.host);
  let found = null;
  async function worker() {
    while (!found && queue.length) {
      const host = queue.shift();
      const info = await health(host, pc.port, SCAN_TIMEOUT);
      if (info && info.server_id === pc.id) {
        found = host;
      }
    }
  }
  await Promise.all(Array.from({ length: SCAN_PARALLEL }, worker));
  return found;
}

/** Le PC accepte-t-il encore ce téléphone ? (false s'il l'a retiré) */
export async function tokenAccepted(pc) {
  try {
    const { status } = await fetchJSON(
      `${base(pc.host, pc.port)}/api/info?token=${encodeURIComponent(pc.token)}`
    );
    return status !== 401;
  } catch (error) {
    return true; // réseau : on laisse la télécommande afficher l'erreur
  }
}

/** Page de la télécommande, servie par le PC */
export function remoteURL(pc) {
  return `${base(pc.host, pc.port)}/remote?token=${encodeURIComponent(pc.token)}`;
}
