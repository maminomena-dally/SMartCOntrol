/**
 * Gestionnaire WebSocket centralisé
 */

import { WebSocketServer } from 'ws';
import { verifyWSToken } from '../middlewares/auth.js';
import Logger from '../utils/logger.js';
import config from '../config/config.js';

const logger = new Logger('WebSocket');

class WebSocketHandler {
  constructor(server, inputController) {
    this.wss = new WebSocketServer({ server });
    this.inputController = inputController;
    this.clients = new Set();
    
    this.setupWebSocketServer();
  }

  setupWebSocketServer() {
    this.wss.on('connection', (ws, req) => {
      this.handleConnection(ws, req);
    });

    logger.info('WebSocket server initialisé');
  }

  handleConnection(ws, req) {
    // Extraire et vérifier le token
    const url = new URL(req.url, `http://${req.headers.host}`);
    const token = url.searchParams.get('token');
    
    const tokenCheck = verifyWSToken(token);
    
    if (!tokenCheck.valid) {
      logger.warn(`Connexion refusée: ${tokenCheck.reason}`);
      ws.close(1008, tokenCheck.reason);
      return;
    }
    
    logger.success('Client connecté via WebSocket');
    this.clients.add(ws);
    
    // Envoyer un message de bienvenue
    ws.send(JSON.stringify({
      type: 'connected',
      message: 'Connexion établie avec succès',
      timestamp: Date.now(),
    }));
    
    // Écouter les messages
    ws.on('message', (data) => {
      this.handleMessage(ws, data);
    });
    
    // Gestion de la déconnexion
    ws.on('close', () => {
      logger.info('Client déconnecté');
      this.clients.delete(ws);
    });
    
    // Gestion des erreurs
    ws.on('error', (error) => {
      logger.error('Erreur WebSocket', error);
      this.clients.delete(ws);
    });
  }

  handleMessage(ws, data) {
    try {
      const command = JSON.parse(data.toString());
      
      // Routage des commandes
      switch (command.type) {
        case 'mouse_move':
          this.inputController.moveMouse(command.dx, command.dy);
          break;
        
        case 'click':
          this.inputController.click(command.button);
          break;
        
        case 'double_click':
          this.inputController.doubleClick(command.button);
          break;
        
        case 'scroll':
          this.inputController.scroll(command.dx, command.dy);
          break;
        
        case 'keyboard_type':
          this.inputController.typeText(command.text);
          break;
        
        case 'keyboard_press':
          this.inputController.pressKey(command.key);
          break;
        
        case 'ping':
          ws.send(JSON.stringify({ 
            type: 'pong',
            timestamp: Date.now(),
          }));
          break;
        
        default:
          logger.warn(`Commande inconnue: ${command.type}`);
          ws.send(JSON.stringify({
            type: 'error',
            message: `Commande inconnue: ${command.type}`,
          }));
      }
    } catch (error) {
      logger.error('Erreur traitement message', error);
      ws.send(JSON.stringify({
        type: 'error',
        message: error.message,
      }));
    }
  }

  broadcast(message) {
    const data = JSON.stringify(message);
    this.clients.forEach((client) => {
      if (client.readyState === 1) { // OPEN
        client.send(data);
      }
    });
  }

  close() {
    logger.info('Fermeture du serveur WebSocket');
    this.clients.forEach((client) => {
      client.close(1001, 'Serveur arrêté');
    });
    this.wss.close();
  }
}

export default WebSocketHandler;