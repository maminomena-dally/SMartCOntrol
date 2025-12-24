/**
 * Utilitaires client
 */

import { CONFIG } from './config.js';

/**
 * Logger avec niveaux
 */
export const logger = {
  log(...args) {
    if (CONFIG.debug) {
      console.log('[SmartRemote]', ...args);
    }
  },
  
  info(...args) {
    console.info('[SmartRemote]', ...args);
  },
  
  warn(...args) {
    console.warn('[SmartRemote]', ...args);
  },
  
  error(...args) {
    console.error('[SmartRemote]', ...args);
  },
};

/**
 * Vibration haptique
 */
export function vibrate(pattern) {
  if (!CONFIG.haptics.enabled) return;
  
  if (!navigator.vibrate) {
    logger.log('Vibration API non disponible');
    return;
  }
  
  try {
    if (typeof pattern === 'number') {
      navigator.vibrate(pattern);
    } else if (Array.isArray(pattern)) {
      navigator.vibrate(pattern);
    }
  } catch (error) {
    logger.error('Erreur vibration:', error);
  }
}

/**
 * Obtient le token depuis l'URL
 */
export function getTokenFromURL() {
  const urlParams = new URLSearchParams(window.location.search);
  return urlParams.get('token');
}

/**
 * Vérifie si le token est présent
 */
export function verifyToken() {
  const token = getTokenFromURL();
  
  if (!token) {
    logger.error('Token manquant dans l\'URL');
    // Attendre un peu avant de rediriger pour que le message soit visible
    setTimeout(() => {
      alert('❌ Token manquant. Veuillez scanner le QR code à nouveau.');
      window.location.href = '/';
    }, 100);
    return false;
  }
  
  return token;
}

/**
 * Construit l'URL WebSocket
 */
export function buildWebSocketURL(token) {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  return `${protocol}//${window.location.host}?token=${token}`;
}

/**
 * Debounce function
 */
export function debounce(func, wait) {
  let timeout;
  return function executedFunction(...args) {
    const later = () => {
      clearTimeout(timeout);
      func(...args);
    };
    clearTimeout(timeout);
    timeout = setTimeout(later, wait);
  };
}

/**
 * Throttle function
 */
export function throttle(func, limit) {
  let inThrottle;
  return function(...args) {
    if (!inThrottle) {
      func.apply(this, args);
      inThrottle = true;
      setTimeout(() => inThrottle = false, limit);
    }
  };
}

/**
 * Calcule la distance entre deux points
 */
export function distance(x1, y1, x2, y2) {
  return Math.sqrt(Math.pow(x2 - x1, 2) + Math.pow(y2 - y1, 2));
}

/**
 * Clamp une valeur entre min et max
 */
export function clamp(value, min, max) {
  return Math.min(Math.max(value, min), max);
}

/**
 * Formate un timestamp en durée lisible
 */
export function formatDuration(ms) {
  const seconds = Math.floor(ms / 1000);
  const minutes = Math.floor(seconds / 60);
  const hours = Math.floor(minutes / 60);
  
  if (hours > 0) {
    return `${hours}h ${minutes % 60}m`;
  } else if (minutes > 0) {
    return `${minutes}m ${seconds % 60}s`;
  } else {
    return `${seconds}s`;
  }
}

/**
 * Détecte si on est sur mobile
 */
export function isMobile() {
  return /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(
    navigator.userAgent
  );
}

/**
 * Détecte si on est sur iOS
 */
export function isIOS() {
  return /iPad|iPhone|iPod/.test(navigator.userAgent) && !window.MSStream;
}

/**
 * Demande le plein écran
 */
export function requestFullscreen() {
  const elem = document.documentElement;
  
  if (elem.requestFullscreen) {
    elem.requestFullscreen();
  } else if (elem.webkitRequestFullscreen) {
    elem.webkitRequestFullscreen();
  } else if (elem.msRequestFullscreen) {
    elem.msRequestFullscreen();
  }
}

/**
 * Quitte le plein écran
 */
export function exitFullscreen() {
  if (document.exitFullscreen) {
    document.exitFullscreen();
  } else if (document.webkitExitFullscreen) {
    document.webkitExitFullscreen();
  } else if (document.msExitFullscreen) {
    document.msExitFullscreen();
  }
}

/**
 * Empêche le scroll (iOS)
 */
export function preventScroll() {
  document.body.style.overflow = 'hidden';
  document.body.style.position = 'fixed';
  document.body.style.width = '100%';
  document.body.style.height = '100%';
}

/**
 * Active le wake lock (empêche la mise en veille)
 */
export async function requestWakeLock() {
  if ('wakeLock' in navigator) {
    try {
      const wakeLock = await navigator.wakeLock.request('screen');
      logger.info('Wake lock activé');
      return wakeLock;
    } catch (error) {
      logger.error('Impossible d\'activer le wake lock:', error);
    }
  }
  return null;
}