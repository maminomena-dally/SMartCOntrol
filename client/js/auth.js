/**
 * Appairage du téléphone avec le PC
 *
 * Le QR code ouvre /remote?pair=CODE. Ce code temporaire est échangé contre un
 * jeton propre à ce téléphone, gardé dans localStorage : les fois suivantes,
 * /remote suffit (icône sur l'écran d'accueil, favori, rechargement).
 */

import { logger } from './utils.js';

const STORAGE_KEY = 'smartctrl-device-token';

function loadToken() {
  try {
    return localStorage.getItem(STORAGE_KEY);
  } catch (error) {
    return null;
  }
}

function saveToken(token) {
  try {
    localStorage.setItem(STORAGE_KEY, token);
  } catch (error) {
    logger.warn('Impossible d\'enregistrer l\'association (navigation privée ?)');
  }
}

/** Oublie l'association (le PC a retiré ce téléphone) */
export function forgetToken() {
  try {
    localStorage.removeItem(STORAGE_KEY);
  } catch (error) {
    // rien à faire
  }
}

const NOT_PAIRED = {
  title: 'Téléphone non associé',
  message: 'Scannez le QR code affiché sur le PC pour associer ce téléphone.',
};

async function pair(code, previous) {
  const response = await fetch('/api/pair', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ code, previous }),
  });
  if (!response.ok) {
    return null;
  }
  const { token } = await response.json();
  return token;
}

/**
 * Retourne { token } ou { error: { title, message } }
 */
export async function obtainToken() {
  const params = new URLSearchParams(window.location.search);
  const code = params.get('pair');
  const fixedToken = params.get('token'); // SMARTCTRL_TOKEN (développement)
  const saved = loadToken();

  // Ne pas laisser le code ou le jeton dans l'historique ni dans un favori
  if (code || fixedToken) {
    window.history.replaceState(null, '', '/remote');
  }

  if (fixedToken) {
    return { token: fixedToken };
  }

  if (code) {
    try {
      const token = await pair(code, saved);
      if (token) {
        saveToken(token);
        logger.info('Téléphone associé au PC');
        return { token };
      }
    } catch (error) {
      logger.error('Appairage impossible:', error);
      return {
        error: {
          title: 'PC injoignable',
          message: 'Vérifiez que le téléphone est sur le même Wi-Fi que le PC, puis réessayez.',
        },
      };
    }
    // Code expiré, mais téléphone déjà associé : on continue avec l'ancien jeton
    if (saved) {
      return { token: saved };
    }
    return {
      error: {
        title: 'QR code expiré',
        message: 'Scannez à nouveau le QR code affiché sur le PC.',
      },
    };
  }

  if (saved) {
    return { token: saved };
  }
  return { error: NOT_PAIRED };
}
