/**
 * Détection et gestion des gestes tactiles
 */

import { CONFIG } from './config.js';
import { logger, vibrate, distance } from './utils.js';

class GestureHandler {
  constructor(trackpadElement, onMouseMove, onTap, onDoubleTap, onScroll) {
    this.trackpad = trackpadElement;
    this.onMouseMove = onMouseMove;
    this.onTap = onTap;
    this.onDoubleTap = onDoubleTap;
    this.onScroll = onScroll;
    
    // État du touch
    this.lastTouch = { x: 0, y: 0 };
    this.touchStartTime = 0;
    this.lastTapTime = 0;
    this.touchStartPos = { x: 0, y: 0 };
    
    // État multi-touch (pour scroll)
    this.isTwoFingerGesture = false;
    this.lastTwoFingerPos = { x: 0, y: 0 };
    
    this.init();
  }

  /**
   * Initialisation des event listeners
   */
  init() {
    this.trackpad.addEventListener('touchstart', (e) => this.handleTouchStart(e), { passive: false });
    this.trackpad.addEventListener('touchmove', (e) => this.handleTouchMove(e), { passive: false });
    this.trackpad.addEventListener('touchend', (e) => this.handleTouchEnd(e), { passive: false });
    this.trackpad.addEventListener('touchcancel', (e) => this.handleTouchCancel(e), { passive: false });
    
    logger.info('GestureHandler initialisé');
  }

  /**
   * Gestion du début du touch
   */
  handleTouchStart(e) {
    e.preventDefault();
    
    const touch = e.touches[0];
    
    // Détecter geste à 2 doigts (scroll)
    if (e.touches.length === 2) {
      this.isTwoFingerGesture = true;
      const touch2 = e.touches[1];
      this.lastTwoFingerPos.x = (touch.clientX + touch2.clientX) / 2;
      this.lastTwoFingerPos.y = (touch.clientY + touch2.clientY) / 2;
      logger.log('Geste 2 doigts détecté (scroll)');
      return;
    }
    
    this.isTwoFingerGesture = false;
    this.lastTouch.x = touch.clientX;
    this.lastTouch.y = touch.clientY;
    this.touchStartPos.x = touch.clientX;
    this.touchStartPos.y = touch.clientY;
    this.touchStartTime = Date.now();
    
    logger.log('Touch start:', this.lastTouch);
    
    // Callback pour UI
    if (this.onTouchStart) {
      this.onTouchStart(touch.clientX, touch.clientY);
    }
  }

  /**
   * Gestion du déplacement du touch
   */
  handleTouchMove(e) {
    e.preventDefault();
    
    // Geste à 2 doigts = Scroll
    if (e.touches.length === 2 && this.isTwoFingerGesture) {
      const touch1 = e.touches[0];
      const touch2 = e.touches[1];
      const centerX = (touch1.clientX + touch2.clientX) / 2;
      const centerY = (touch1.clientY + touch2.clientY) / 2;
      
      const dx = centerX - this.lastTwoFingerPos.x;
      const dy = centerY - this.lastTwoFingerPos.y;
      
      // Envoyer scroll (inverser dy pour comportement naturel)
      if (this.onScroll) {
        this.onScroll(Math.round(dx / 10), Math.round(-dy / 10));
      }
      
      this.lastTwoFingerPos.x = centerX;
      this.lastTwoFingerPos.y = centerY;
      return;
    }
    
    // Geste à 1 doigt = Mouvement souris
    const touch = e.touches[0];
    
    // Calculer le déplacement relatif
    const dx = (touch.clientX - this.lastTouch.x) * CONFIG.trackpad.sensitivity;
    const dy = (touch.clientY - this.lastTouch.y) * CONFIG.trackpad.sensitivity;
    
    // Ignorer les mouvements trop petits
    if (Math.abs(dx) < CONFIG.trackpad.minMovement && 
        Math.abs(dy) < CONFIG.trackpad.minMovement) {
      return;
    }
    
    // Envoyer le mouvement
    if (this.onMouseMove) {
      this.onMouseMove(dx, dy);
    }
    
    // Mettre à jour la dernière position
    this.lastTouch.x = touch.clientX;
    this.lastTouch.y = touch.clientY;
    
    // Callback pour UI
    if (this.onTouchMove) {
      this.onTouchMove(touch.clientX, touch.clientY);
    }
  }

  /**
   * Gestion de la fin du touch
   */
  handleTouchEnd(e) {
    e.preventDefault();
    
    const touchDuration = Date.now() - this.touchStartTime;
    const touchDistance = distance(
      this.touchStartPos.x,
      this.touchStartPos.y,
      this.lastTouch.x,
      this.lastTouch.y
    );
    
    logger.log('Touch end - Duration:', touchDuration, 'Distance:', touchDistance);
    
    // Détecter un tap (court et sans mouvement)
    if (touchDuration < CONFIG.trackpad.tapThreshold && touchDistance < 20) {
      this.handleTapDetection();
    }
    
    // Callback pour UI
    if (this.onTouchEnd) {
      this.onTouchEnd();
    }
  }

  /**
   * Détection tap vs double-tap
   */
  handleTapDetection() {
    const now = Date.now();
    const timeSinceLastTap = now - this.lastTapTime;
    
    // Double tap
    if (timeSinceLastTap < CONFIG.trackpad.doubleTapThreshold) {
      logger.log('Double tap détecté');
      vibrate(CONFIG.haptics.doubleClick);
      
      if (this.onDoubleTap) {
        this.onDoubleTap();
      }
      
      // Reset pour éviter triple tap
      this.lastTapTime = 0;
    } 
    // Simple tap
    else {
      logger.log('Tap détecté');
      vibrate(CONFIG.haptics.tap);
      
      if (this.onTap) {
        this.onTap();
      }
      
      this.lastTapTime = now;
    }
  }

  /**
   * Gestion de l'annulation du touch
   */
  handleTouchCancel(e) {
    e.preventDefault();
    logger.warn('Touch cancelled');
    
    if (this.onTouchEnd) {
      this.onTouchEnd();
    }
  }

  /**
   * Enregistre un callback pour touchstart
   */
  setOnTouchStart(callback) {
    this.onTouchStart = callback;
  }

  /**
   * Enregistre un callback pour touchmove
   */
  setOnTouchMove(callback) {
    this.onTouchMove = callback;
  }

  /**
   * Enregistre un callback pour touchend
   */
  setOnTouchEnd(callback) {
    this.onTouchEnd = callback;
  }

  /**
   * Met à jour la sensibilité
   */
  setSensitivity(value) {
    CONFIG.trackpad.sensitivity = value;
    logger.info('Sensibilité mise à jour:', value);
  }

  /**
   * Active/désactive les vibrations
   */
  setHapticsEnabled(enabled) {
    CONFIG.haptics.enabled = enabled;
    logger.info('Vibrations:', enabled ? 'activées' : 'désactivées');
  }

  /**
   * Destruction et nettoyage
   */
  destroy() {
    // Retirer les event listeners si nécessaire
    logger.info('GestureHandler détruit');
  }
}

export default GestureHandler;