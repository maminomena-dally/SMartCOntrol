/**
 * Gestion de l'interface utilisateur
 */

import { logger } from './utils.js';

class UI {
  constructor() {
    this.elements = {
      statusText: document.getElementById('status-text'),
      statusDot: document.querySelector('.status-dot'),
      errorOverlay: document.getElementById('error-overlay'),
      touchIndicator: document.getElementById('touch-indicator'),
      trackpad: document.getElementById('trackpad'),
    };
    
    this.isTrackpadActive = false;
  }

  /**
   * Met à jour le statut de connexion
   */
  setConnectionStatus(connected) {
    if (connected) {
      this.elements.statusText.textContent = 'Connecté';
      this.elements.statusDot.classList.remove('disconnected');
      this.hideError();
    } else {
      this.elements.statusText.textContent = 'Déconnecté';
      this.elements.statusDot.classList.add('disconnected');
      this.showError(
        ' Connexion perdue',
        'Impossible de se connecter au serveur'
      );
    }
  }

  /**
   * Affiche l'overlay d'erreur (canRetry : afficher le bouton « Reconnecter »)
   */
  showError(title, message, canRetry = true) {
    const errorContent = this.elements.errorOverlay.querySelector('.error-content');
    errorContent.querySelector('h2').textContent = title;
    errorContent.querySelector('p').textContent = message;
    // « Reconnecter » ne sert à rien tant que le téléphone n'est pas associé
    errorContent.querySelector('button').hidden = !canRetry;
    this.elements.errorOverlay.classList.add('show');
    logger.error(title, message);
  }

  /**
   * Cache l'overlay d'erreur
   */
  hideError() {
    this.elements.errorOverlay.classList.remove('show');
  }

  /**
   * Affiche l'indicateur de toucher
   */
  showTouchIndicator(x, y) {
    this.elements.touchIndicator.style.left = `${x}px`;
    this.elements.touchIndicator.style.top = `${y}px`;
    this.elements.touchIndicator.classList.add('active');
    
    if (!this.isTrackpadActive) {
      this.isTrackpadActive = true;
      this.elements.trackpad.classList.add('active');
    }
  }

  /**
   * Cache l'indicateur de toucher
   */
  hideTouchIndicator() {
    this.elements.touchIndicator.classList.remove('active');
    
    if (this.isTrackpadActive) {
      this.isTrackpadActive = false;
      this.elements.trackpad.classList.remove('active');
    }
  }

  /**
   * Met à jour la position de l'indicateur
   */
  updateTouchIndicator(x, y) {
    this.elements.touchIndicator.style.left = `${x}px`;
    this.elements.touchIndicator.style.top = `${y}px`;
  }

  /**
   * Affiche une notification temporaire
   */
  showToast(message, duration = 2000) {
    // Créer l'élément toast
    const toast = document.createElement('div');
    toast.className = 'toast';
    toast.textContent = message;
    toast.style.cssText = `
      position: fixed;
      bottom: 100px;
      left: 50%;
      transform: translateX(-50%);
      width: max-content;
      max-width: calc(100vw - 32px);
      text-align: center;
      background: rgba(0, 0, 0, 0.9);
      color: white;
      padding: 12px 24px;
      border-radius: 8px;
      font-size: 0.9rem;
      z-index: 10000;
      animation: slideUp 0.3s ease;
    `;
    
    document.body.appendChild(toast);
    
    // Supprimer après la durée
    setTimeout(() => {
      toast.style.animation = 'fadeOut 0.3s ease';
      setTimeout(() => toast.remove(), 300);
    }, duration);
  }

  /**
   * Affiche un effet de feedback visuel sur un bouton
   */
  buttonFeedback(buttonElement) {
    buttonElement.style.transform = 'scale(0.95)';
    setTimeout(() => {
      buttonElement.style.transform = '';
    }, 100);
  }

  /**
   * Active/désactive le mode plein écran
   */
  toggleFullscreen() {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen().catch((err) => {
        logger.error('Erreur fullscreen:', err);
      });
    } else {
      document.exitFullscreen();
    }
  }

  /**
   * Initialise les animations CSS
   */
  initAnimations() {
    // Ajouter les keyframes pour les animations
    const style = document.createElement('style');
    style.textContent = `
      @keyframes slideUp {
        from {
          opacity: 0;
          transform: translateX(-50%) translateY(20px);
        }
        to {
          opacity: 1;
          transform: translateX(-50%) translateY(0);
        }
      }
      
      @keyframes fadeOut {
        from {
          opacity: 1;
        }
        to {
          opacity: 0;
        }
      }
    `;
    document.head.appendChild(style);
  }
}

export default UI;