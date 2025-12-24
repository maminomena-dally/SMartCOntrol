/**
 * Configuration client
 */

export const CONFIG = {
  // WebSocket
  websocket: {
    reconnectDelay: 2000, // 2 secondes
    reconnectAttempts: 5,
    pingInterval: 30000, // 30 secondes
  },

  // Trackpad
  trackpad: {
    sensitivity: 1.5,
    minMovement: 1, // pixels minimum
    tapThreshold: 200, // ms pour considérer un tap
    doubleTapThreshold: 300, // ms entre deux taps
  },

  // Vibration
  haptics: {
    enabled: true,
    tap: 10, // ms
    click: 15,
    doubleClick: [10, 50, 10],
    scroll: 5,
  },

  // UI
  ui: {
    fadeTimeout: 3000, // Temps avant que l'overlay disparaisse
    statusUpdateInterval: 5000,
  },

  // Debug
  debug: false, // Mettre à true pour les logs détaillés
};

/**
 * Obtient la configuration depuis localStorage
 */
export function loadConfig() {
  try {
    const saved = localStorage.getItem('smart-remote-config');
    if (saved) {
      const parsed = JSON.parse(saved);
      Object.assign(CONFIG, parsed);
    }
  } catch (error) {
    console.warn('Impossible de charger la configuration:', error);
  }
}

/**
 * Sauvegarde la configuration dans localStorage
 */
export function saveConfig() {
  try {
    localStorage.setItem('smart-remote-config', JSON.stringify(CONFIG));
  } catch (error) {
    console.warn('Impossible de sauvegarder la configuration:', error);
  }
}

/**
 * Réinitialise la configuration par défaut
 */
export function resetConfig() {
  localStorage.removeItem('smart-remote-config');
  location.reload();
}