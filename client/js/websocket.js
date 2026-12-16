/**
 * Gestion WebSocket avec reconnexion automatique
 */

import { CONFIG } from './config.js';
import { logger, buildWebSocketURL } from './utils.js';

class WebSocketManager {
  constructor(token, onConnect, onDisconnect, onWarning, onFatal) {
    this.token = token;
    this.wsUrl = buildWebSocketURL(token);
    this.ws = null;
    this.isConnected = false;
    this.reconnectAttempts = 0;
    this.reconnectTimer = null;
    this.pingInterval = null;
    
    // Callbacks
    this.onConnect = onConnect;
    this.onDisconnect = onDisconnect;
    this.onWarning = onWarning;
    this.onFatal = onFatal;
    
    logger.info('WebSocketManager initialisé');
    logger.log('URL:', this.wsUrl);
  }

  /**
   * Connexion au WebSocket
   */
  connect() {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      logger.warn('WebSocket déjà connecté');
      return;
    }

    logger.info('Connexion au WebSocket...');
    
    try {
      this.ws = new WebSocket(this.wsUrl);
      
      this.ws.onopen = () => this.handleOpen();
      this.ws.onclose = (event) => this.handleClose(event);
      this.ws.onerror = (error) => this.handleError(error);
      this.ws.onmessage = (event) => this.handleMessage(event);
      
    } catch (error) {
      logger.error('Erreur création WebSocket:', error);
      this.handleClose();
    }
  }

  /**
   * Gestion de l'ouverture de connexion
   */
  handleOpen() {
    logger.info(' WebSocket connecté');
    this.isConnected = true;
    this.reconnectAttempts = 0;
    
    // Lancer le ping keepalive
    this.startPing();
    
    // Callback
    if (this.onConnect) {
      this.onConnect();
    }
  }

  /**
   * Gestion de la fermeture de connexion
   */
  handleClose(event) {
    logger.warn(' WebSocket déconnecté');
    this.isConnected = false;
    
    // Arrêter le ping
    this.stopPing();
    
    // Callback
    if (this.onDisconnect) {
      this.onDisconnect();
    }
    
    // Jeton refusé (1008) : inutile de réessayer, il faut rescanner le QR code
    if (event && event.code === 1008) {
      logger.error('Connexion refusée par le serveur:', event.reason);
      if (this.onFatal) {
        this.onFatal(
          'Téléphone non reconnu',
          'Ce téléphone a été retiré sur le PC. Scannez à nouveau le QR code affiché sur le PC.',
          true
        );
      }
      return;
    }
    
    // Tentative de reconnexion
    this.attemptReconnect();
  }

  /**
   * Gestion des erreurs
   */
  handleError(error) {
    logger.error('Erreur WebSocket:', error);
  }

  /**
   * Gestion des messages reçus
   */
  handleMessage(event) {
    try {
      const data = JSON.parse(event.data);
      logger.log('Message reçu:', data);
      
      switch (data.type) {
        case 'connected':
          logger.info('Serveur confirme la connexion');
          break;
        
        case 'pong':
          logger.log('Pong reçu');
          break;
        
        case 'error':
          logger.error('Erreur serveur:', data.message);
          break;

        case 'warning':
          logger.warn('Avertissement serveur:', data.message);
          if (this.onWarning) {
            this.onWarning(data.message);
          }
          break;
        
        default:
          logger.log('Message non géré:', data);
      }
    } catch (error) {
      logger.error('Erreur parsing message:', error);
    }
  }

  /**
   * Envoie une commande
   */
  send(command) {
    if (!this.isConnected || this.ws.readyState !== WebSocket.OPEN) {
      logger.warn('WebSocket non connecté, commande ignorée');
      return false;
    }

    try {
      this.ws.send(JSON.stringify(command));
      return true;
    } catch (error) {
      logger.error('Erreur envoi commande:', error);
      return false;
    }
  }

  /**
   * Démarrage du ping keepalive
   */
  startPing() {
    this.stopPing(); // Clear any existing interval
    
    this.pingInterval = setInterval(() => {
      if (this.isConnected) {
        this.send({ type: 'ping' });
      }
    }, CONFIG.websocket.pingInterval);
    
    logger.log('Ping keepalive démarré');
  }

  /**
   * Arrêt du ping
   */
  stopPing() {
    if (this.pingInterval) {
      clearInterval(this.pingInterval);
      this.pingInterval = null;
      logger.log('Ping keepalive arrêté');
    }
  }

  /**
   * Tentative de reconnexion
   */
  attemptReconnect() {
    if (this.reconnectAttempts >= CONFIG.websocket.reconnectAttempts) {
      logger.error('Nombre maximum de tentatives de reconnexion atteint');
      if (this.onFatal) {
        this.onFatal(
          'Connexion perdue',
          'Vérifiez que SmartCTRL est lancé sur le PC et que le téléphone est sur le même Wi-Fi.',
          false
        );
      }
      return;
    }

    this.reconnectAttempts++;
    logger.info(
      `Tentative de reconnexion ${this.reconnectAttempts}/${CONFIG.websocket.reconnectAttempts}...`
    );

    this.reconnectTimer = setTimeout(() => {
      this.connect();
    }, CONFIG.websocket.reconnectDelay);
  }

  /**
   * Fermeture propre
   */
  close() {
    logger.info('Fermeture WebSocket...');
    
    this.stopPing();
    
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer);
      this.reconnectTimer = null;
    }
    
    if (this.ws) {
      // Fermeture volontaire : ne pas déclencher de reconnexion
      this.ws.onclose = null;
      this.ws.close();
      this.ws = null;
    }
    
    this.isConnected = false;
  }
}

export default WebSocketManager;