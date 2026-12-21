/**
 * Smart Remote Web - Application principale
 * Point d'entrée de l'application client
 */

import { CONFIG, loadConfig } from './config.js';
import { logger, vibrate, preventScroll, requestWakeLock } from './utils.js';
import { obtainToken, forgetToken } from './auth.js';
import UI from './ui.js';
import WebSocketManager from './websocket.js';
import GestureHandler from './gestures.js';

class SmartRemoteApp {
  constructor() {
    this.ui = null;
    this.ws = null;
    this.gestureHandler = null;
    this.wakeLock = null;
    this.token = null;
    
    logger.info('Smart Remote Web - Initialisation');
  }

  /** Initialisation de l'application */
  async init() {
    try {
      // Charger la configuration
      loadConfig();
      
      // Initialiser l'UI
      this.ui = new UI();
      this.ui.initAnimations();

      // Jeton de ce téléphone (appairage par QR code, puis gardé en mémoire)
      const auth = await obtainToken();
      if (auth.error) {
        this.ui.setConnectionStatus(false);
        this.ui.showError(auth.error.title, auth.error.message, false);
        return;
      }
      this.token = auth.token;

      // Empêcher le scroll
      preventScroll();
      
      // Demander le wake lock
      this.wakeLock = await requestWakeLock();
      
      // Initialiser WebSocket
      this.initWebSocket();
      
      // Initialiser les gestes
      this.initGestures();
      
      // Initialiser les boutons
      this.initButtons();
      
      logger.info(' Application initialisée avec succès');
      
    } catch (error) {
      logger.error('Erreur lors de l\'initialisation:', error);
      this.ui.showError(
        ' Erreur d\'initialisation',
        'Impossible de démarrer l\'application'
      );
    }
  }

  /** Initialisation WebSocket */
  initWebSocket() {
    this.ws = new WebSocketManager(
      this.token,
      () => this.handleConnect(),
      () => this.handleDisconnect(),
      (message) => this.ui.showToast(message, 6000),
      (title, message, revoked) => {
        if (revoked) {
          // Le PC ne reconnaît plus ce téléphone : il faudra rescanner
          forgetToken();
        }
        this.ui.showError(title, message, !revoked);
      }
    );
    
    this.ws.connect();
  }

  /** Gestion de la connexion WebSocket */
  handleConnect() {
    logger.info('Application connectée au serveur');
    this.ui.setConnectionStatus(true);
    this.ui.showToast(' Connecté au serveur');
  }

  /** Gestion de la déconnexion WebSocket */
  handleDisconnect() {
    logger.warn('Application déconnectée du serveur');
    this.ui.setConnectionStatus(false);
  }

  /** Initialisation des gestes sur le trackpad */
  initGestures() {
    const trackpad = document.getElementById('trackpad');
    
    this.gestureHandler = new GestureHandler(
      trackpad,
      (dx, dy) => this.handleMouseMove(dx, dy),
      () => this.handleTap(),
      () => this.handleDoubleTap(),
      (dx, dy) => this.handleScroll(dx, dy)
    );
    
    // Callbacks pour l'UI
    this.gestureHandler.setOnTouchStart((x, y) => {
      this.ui.showTouchIndicator(x, y);
    });
    
    this.gestureHandler.setOnTouchMove((x, y) => {
      this.ui.updateTouchIndicator(x, y);
    });
    
    this.gestureHandler.setOnTouchEnd(() => {
      this.ui.hideTouchIndicator();
    });
    
    logger.info('Gestes initialisés');
  }

  /** Initialisation des boutons de clic */
  initButtons() {
    const btnLeft = document.getElementById('btn-left');
    const btnRight = document.getElementById('btn-right');
    const btnKeyboard = document.getElementById('btn-keyboard');
    const hiddenInput = document.getElementById('hidden-input');
    
    btnLeft.addEventListener('click', () => {
      this.handleClick('left');
      this.ui.buttonFeedback(btnLeft);
    });
    
    btnRight.addEventListener('click', () => {
      this.handleClick('right');
      this.ui.buttonFeedback(btnRight);
    });
    
    // Bouton clavier - Ouvre le clavier natif du smartphone
    btnKeyboard.addEventListener('click', () => {
      hiddenInput.focus();
      vibrate(CONFIG.haptics.tap);
    });
    
    // Écouter la saisie sur l'input caché
    let lastValue = '';
    hiddenInput.addEventListener('input', (e) => {
      const value = e.target.value;
      
      // Détecter ce qui a été ajouté
      if (value.length > lastValue.length) {
        const newChar = value.substring(lastValue.length);
        this.handleKeyboardType(newChar);
      }
      // Détecter backspace
      else if (value.length < lastValue.length) {
        this.handleKeyPress('backspace');
      }
      
      lastValue = value;
    });
    
    // Gérer la touche Entrée
    hiddenInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') {
        e.preventDefault();
        this.handleKeyPress('enter');
        hiddenInput.value = '';
        lastValue = '';
      }
    });
    
    logger.info('Boutons initialisés');
  }

  /**
   * Gestion du mouvement de souris
   */
  handleMouseMove(dx, dy) {
    const sent = this.ws.send({
      type: 'mouse_move',
      dx: Math.round(dx),
      dy: Math.round(dy)
    });
    
    if (!sent) {
      logger.warn('Impossible d\'envoyer le mouvement');
    }
  }

  /** Gestion du tap (clic gauche rapide) */
  handleTap() {
    logger.log('Tap → Clic gauche');
    this.handleClick('left');
  }

  /** Gestion du double-tap (double-clic gauche) */
  handleDoubleTap() {
    logger.log('Double tap → Double-clic gauche');
    
    const sent = this.ws.send({
      type: 'double_click',
      button: 'left'
    });
    
    if (sent) {
      vibrate(CONFIG.haptics.doubleClick);
    }
  }

  /**
   * Gestion des clics
   */
  handleClick(button = 'left') {
    const sent = this.ws.send({
      type: 'click',
      button
    });
    
    if (sent) {
      vibrate(CONFIG.haptics.click);
      logger.log(`Clic ${button} envoyé`);
    } else {
      logger.warn('Impossible d\'envoyer le clic');
    }
  }

  /**
   * Gestion du scroll
   */
  handleScroll(dx, dy) {
    const sent = this.ws.send({
      type: 'scroll',
      dx: Math.round(dx),
      dy: Math.round(dy)
    });
    
    if (sent) {
      vibrate(CONFIG.haptics.scroll);
    }
  }

  /**
   * Gestion de la frappe clavier
   */
  handleKeyboardType(text) {
    this.ws.send({
      type: 'keyboard_type',
      text
    });
    logger.log(`Texte envoyé: ${text}`);
  }

  /**
   * Gestion des touches spéciales
   */
  handleKeyPress(key) {
    this.ws.send({
      type: 'keyboard_press',
      key
    });
    logger.log(`Touche pressée: ${key}`);
  }

  /**
   * Nettoyage lors de la fermeture
   */
  cleanup() {
    logger.info('Nettoyage de l\'application...');
    
    if (this.ws) {
      this.ws.close();
    }
    
    if (this.gestureHandler) {
      this.gestureHandler.destroy();
    }
    
    if (this.wakeLock) {
      this.wakeLock.release();
    }
  }
}

// Initialisation au chargement du DOM
document.addEventListener('DOMContentLoaded', async () => {
  const app = new SmartRemoteApp();
  await app.init();
  
  // Nettoyage avant fermeture
  window.addEventListener('beforeunload', () => {
    app.cleanup();
  });
  
  // Exposer l'app globalement pour debugging
  if (CONFIG.debug) {
    window.smartRemoteApp = app;
  }
});

// Gestion des erreurs globales
window.addEventListener('error', (event) => {
  logger.error('Erreur globale:', event.error);
});

window.addEventListener('unhandledrejection', (event) => {
  logger.error('Promise rejetée:', event.reason);
});