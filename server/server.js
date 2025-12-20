/**
 * Smart Remote Web - Serveur Principal
 * Node.js + Express + WebSocket
 */

import express from 'express';
import { WebSocketServer } from 'ws';
import QRCode from 'qrcode';
import crypto from 'crypto';
import path from 'path';
import { fileURLToPath } from 'url';
import os from 'os';
import InputController from './controllers/input-controller.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();
const PORT = process.env.PORT || 5000;

// Token de sécurité (généré à chaque démarrage)
const SESSION_TOKEN = crypto.randomBytes(32).toString('hex');

// Instance du contrôleur d'input
const inputController = new InputController();

// Middleware
app.use(express.json());
app.use(express.static(path.join(__dirname, '../client')));

/**
 * Obtient l'IP locale
 */
function getLocalIP() {
  const interfaces = os.networkInterfaces();
  for (const name of Object.keys(interfaces)) {
    for (const iface of interfaces[name]) {
      if (iface.family === 'IPv4' && !iface.internal) {
        return iface.address;
      }
    }
  }
  return 'localhost';
}

/**
 * Route principale - Affiche le QR code
 */
app.get('/', async (req, res) => {
  const localIP = getLocalIP();
  const url = `http://${localIP}:${PORT}/remote?token=${SESSION_TOKEN}`;
  
  try {
    const qrCodeDataURL = await QRCode.toDataURL(url, {
      width: 400,
      margin: 2
    });
    
    res.send(`
      <!DOCTYPE html>
      <html lang="fr">
      <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Smart Remote Web - Pairing</title>
        <style>
          * { margin: 0; padding: 0; box-sizing: border-box; }
          body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            padding: 20px;
          }
          .container {
            text-align: center;
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            padding: 40px;
            border-radius: 20px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
          }
          h1 {
            font-size: 2.5rem;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
          }
          .subtitle {
            font-size: 1.2rem;
            opacity: 0.9;
            margin-bottom: 30px;
          }
          .qr-container {
            background: white;
            padding: 20px;
            border-radius: 15px;
            display: inline-block;
            margin-bottom: 30px;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
          }
          .qr-code {
            display: block;
            width: 400px;
            height: 400px;
          }
          .instructions {
            font-size: 1.1rem;
            line-height: 1.8;
            opacity: 0.95;
          }
          .info {
            margin-top: 30px;
            padding: 20px;
            background: rgba(255, 255, 255, 0.05);
            border-radius: 10px;
            font-size: 0.9rem;
          }
          .status {
            display: inline-block;
            padding: 8px 16px;
            background: #10b981;
            border-radius: 20px;
            font-weight: bold;
            margin-top: 20px;
          }
        </style>
      </head>
      <body>
        <div class="container">
          <h1>🎮 Smart Remote Web</h1>
          <p class="subtitle">Transformez votre smartphone en télécommande</p>
          
          <div class="qr-container">
            <img src="${qrCodeDataURL}" alt="QR Code" class="qr-code">
          </div>
          
          <div class="instructions">
            📱 <strong>Scannez ce QR code</strong> avec votre smartphone<br>
            🎯 L'interface de contrôle s'ouvrira automatiquement<br>
            ✨ Déplacez votre doigt pour contrôler la souris
          </div>
          
          <div class="status">● SERVEUR ACTIF</div>
          
          <div class="info">
            <strong>Adresse locale:</strong> ${url}<br>
            <strong>Port:</strong> ${PORT}<br>
            <strong>Session Token:</strong> ${SESSION_TOKEN.substring(0, 16)}...
          </div>
        </div>
      </body>
      </html>
    `);
  } catch (error) {
    res.status(500).send('Erreur lors de la génération du QR code');
  }
});

/**
 * Route de la télécommande (interface mobile)
 */
app.get('/remote', (req, res) => {
  const token = req.query.token;
  
  if (token !== SESSION_TOKEN) {
    return res.status(403).send('Token invalide. Scannez le QR code à nouveau.');
  }
  
  res.sendFile(path.join(__dirname, '../client/index.html'));
});

/**
 * Démarrage du serveur HTTP
 */
const server = app.listen(PORT, '0.0.0.0', async () => {
  console.log('\n╔════════════════════════════════════════╗');
  console.log('║   🚀 SMART REMOTE WEB - SERVEUR       ║');
  console.log('╚════════════════════════════════════════╝\n');
  console.log(`✅ Serveur démarré sur le port ${PORT}`);
  console.log(`🌐 IP locale: ${getLocalIP()}`);
  console.log(`🔑 Token de session: ${SESSION_TOKEN.substring(0, 16)}...`);
  console.log(`\n📱 Ouvrez http://${getLocalIP()}:${PORT} sur ce PC`);
  console.log('   puis scannez le QR code avec votre smartphone\n');
  
  // Démarrer le daemon Python
  try {
    await inputController.start();
  } catch (error) {
    console.error('❌ Impossible de démarrer le daemon Python:', error);
    console.error('   Vérifiez que Python et les dépendances sont installés');
    process.exit(1);
  }
});

/**
 * WebSocket Server
 */
const wss = new WebSocketServer({ server });

wss.on('connection', (ws, req) => {
  const url = new URL(req.url, `http://${req.headers.host}`);
  const token = url.searchParams.get('token');
  
  // Ignorer les requêtes sans token (favicon, etc.)
  if (!token) {
    console.log('⚠️ Connexion WebSocket sans token (ignorée)');
    ws.close(1008, 'Token manquant');
    return;
  }
  
  console.log('🔍 Tentative de connexion WebSocket');
  console.log('   Token reçu:', token.substring(0, 16) + '...');
  console.log('   Token attendu:', SESSION_TOKEN.substring(0, 16) + '...');
  
  // Vérification du token
  if (token !== SESSION_TOKEN) {
    console.log('❌ Connexion refusée: token invalide');
    ws.close(1008, 'Token invalide');
    return;
  }
  
  console.log('✅ Client connecté via WebSocket');
  
  ws.on('message', (data) => {
    try {
      const command = JSON.parse(data.toString());
      
      // Routage des commandes
      switch (command.type) {
        case 'mouse_move':
          inputController.moveMouse(command.dx, command.dy);
          break;
        
        case 'click':
          inputController.click(command.button);
          break;
        
        case 'double_click':
          inputController.doubleClick(command.button);
          break;
        
        case 'scroll':
          inputController.scroll(command.dx, command.dy);
          break;
        
        case 'keyboard_type':
          inputController.typeText(command.text);
          break;
        
        case 'ping':
          ws.send(JSON.stringify({ type: 'pong' }));
          break;
        
        default:
          console.warn(`⚠️ Commande inconnue: ${command.type}`);
      }
    } catch (error) {
      console.error('❌ Erreur traitement message:', error);
    }
  });
  
  ws.on('close', () => {
    console.log('🔌 Client déconnecté');
  });
  
  ws.on('error', (error) => {
    console.error('❌ Erreur WebSocket:', error);
  });
});

/**
 * Arrêt propre du serveur
 */
process.on('SIGINT', () => {
  console.log('\n🛑 Arrêt du serveur...');
  inputController.stop();
  server.close(() => {
    console.log('✅ Serveur arrêté proprement');
    process.exit(0);
  });
});

process.on('SIGTERM', () => {
  console.log('\n🛑 Signal SIGTERM reçu');
  inputController.stop();
  server.close(() => {
    process.exit(0);
  });
});