/**
 * Smart Remote Web - Serveur Principal
 * Architecture modulaire et professionnelle
 */

import express from 'express';
import path from 'path';
import { fileURLToPath } from 'url';
import config from './config/config.js';
import Logger from './utils/logger.js';
import { getLocalIP } from './utils/network.js';
import InputController from './controllers/input-controller.js';
import WebSocketHandler from './websocket/handler.js';
import qrRoutes from './routes/qr.js';
import mainRoutes from './routes/index.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const logger = new Logger('Server');

// Instance Express
const app = express();

// Middleware
app.use(express.json());

// Routes (AVANT le static middleware)
app.use('/', qrRoutes);
app.use('/', mainRoutes);

// Static files (APRÈS les routes)
app.use(express.static(path.join(__dirname, '../client')));

// Gestion 404
app.use((req, res) => {
  res.status(404).send(`
    <!DOCTYPE html>
    <html lang="fr">
    <head>
      <meta charset="UTF-8">
      <meta name="viewport" content="width=device-width, initial-scale=1.0">
      <title>404 - Page non trouvée</title>
      <style>
        body {
          font-family: -apple-system, sans-serif;
          display: flex;
          justify-content: center;
          align-items: center;
          height: 100vh;
          margin: 0;
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          color: white;
          text-align: center;
        }
        h1 { font-size: 4rem; margin-bottom: 20px; }
        p { font-size: 1.5rem; }
      </style>
    </head>
    <body>
      <div>
        <h1>404</h1>
        <p>Page non trouvée</p>
      </div>
    </body>
    </html>
  `);
});

// Gestion erreurs
app.use((err, req, res, next) => {
  logger.error('Erreur serveur', err);
  res.status(500).send('Erreur interne du serveur');
});

/**
 * Initialisation et démarrage
 */
async function startServer() {
  try {
    // Banner
    logger.banner('🚀 SMART REMOTE WEB');
    
    // Informations système
    const localIP = getLocalIP();
    logger.info(`IP locale: ${localIP}`);
    logger.info(`Port: ${config.server.port}`);
    logger.info(`Token: ${config.security.sessionToken.substring(0, 16)}...`);
    
    // Démarrer Input Controller
    const inputController = new InputController();
    await inputController.start();
    
    // Démarrer serveur HTTP
    const server = app.listen(config.server.port, config.server.host, () => {
      logger.success(`Serveur HTTP démarré sur ${config.server.host}:${config.server.port}`);
      logger.info(`\n📱 Ouvrez http://${localIP}:${config.server.port} sur ce PC`);
      logger.info('   puis scannez le QR code avec votre smartphone\n');
    });
    
    // Démarrer WebSocket
    const wsHandler = new WebSocketHandler(server, inputController);
    
    // Gestion arrêt propre
    const shutdown = () => {
      logger.info('\n🛑 Arrêt du serveur...');
      
      wsHandler.close();
      inputController.stop();
      
      server.close(() => {
        logger.success('Serveur arrêté proprement');
        process.exit(0);
      });
      
      // Force quit après 5 secondes
      setTimeout(() => {
        logger.warn('Force quit');
        process.exit(1);
      }, 5000);
    };
    
    process.on('SIGINT', shutdown);
    process.on('SIGTERM', shutdown);
    
  } catch (error) {
    logger.error('Erreur fatale lors du démarrage', error);
    process.exit(1);
  }
}

// Démarrage
startServer();