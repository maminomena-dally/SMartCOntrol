/**
 * Route de génération du QR code
 */

import express from 'express';
import QRCode from 'qrcode';
import config from '../config/config.js';
import { getLocalIP, buildURL } from '../utils/network.js';
import Logger from '../utils/logger.js';

const router = express.Router();
const logger = new Logger('QR');

/**
 * Page d'accueil avec QR code
 */
router.get('/', async (req, res) => {
  try {
    const localIP = getLocalIP();
    const remoteURL = buildURL(
      localIP,
      config.server.port,
      '/remote',
      { token: config.security.sessionToken }
    );
    
    logger.info(`Génération QR code pour: ${remoteURL}`);
    
    const qrCodeDataURL = await QRCode.toDataURL(remoteURL, {
      width: config.qrcode.width,
      margin: config.qrcode.margin,
      errorCorrectionLevel: config.qrcode.errorCorrectionLevel,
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
            animation: fadeIn 0.5s ease-in;
          }
          @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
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
            animation: pulse 2s infinite;
          }
          @keyframes pulse {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.02); }
          }
          .qr-code {
            display: block;
            width: ${config.qrcode.width}px;
            height: ${config.qrcode.width}px;
          }
          .instructions {
            font-size: 1.1rem;
            line-height: 1.8;
            opacity: 0.95;
            margin-bottom: 20px;
          }
          .status {
            display: inline-block;
            padding: 8px 16px;
            background: #10b981;
            border-radius: 20px;
            font-weight: bold;
            margin-top: 20px;
            animation: blink 2s infinite;
          }
          @keyframes blink {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.7; }
          }
          .info {
            margin-top: 30px;
            padding: 20px;
            background: rgba(255, 255, 255, 0.05);
            border-radius: 10px;
            font-size: 0.9rem;
            text-align: left;
          }
          .info-item {
            margin: 8px 0;
            display: flex;
            justify-content: space-between;
            align-items: center;
          }
          .info-label {
            font-weight: bold;
            opacity: 0.8;
          }
          .info-value {
            font-family: monospace;
            background: rgba(0, 0, 0, 0.2);
            padding: 4px 8px;
            border-radius: 4px;
          }
        </style>
      </head>
      <body>
        <div class="container">
          <h1>Smart Remote Web</h1>
          <p class="subtitle">Transformez votre smartphone en télécommande</p>
          
          <div class="qr-container">
            <img src="${qrCodeDataURL}" alt="QR Code" class="qr-code">
          </div>
          
          <div class="instructions">
            <strong>Scannez ce QR code</strong> avec votre smartphone<br>
            L'interface de contrôle s'ouvrira automatiquement<br>
            Glissez votre doigt pour contrôler la souris
          </div>
          
          <div class="status">● SERVEUR ACTIF</div>
          
          <div class="info">
            <div class="info-item">
              <span class="info-label">Adresse locale:</span>
              <span class="info-value">${localIP}:${config.server.port}</span>
            </div>
            <div class="info-item">
              <span class="info-label">URL complète:</span>
              <span class="info-value">${remoteURL.substring(0, 40)}...</span>
            </div>
            <div class="info-item">
              <span class="info-label">Session Token:</span>
              <span class="info-value">${config.security.sessionToken.substring(0, 16)}...</span>
            </div>
          </div>
        </div>
      </body>
      </html>
    `);
  } catch (error) {
    logger.error('Erreur génération QR code', error);
    res.status(500).send('Erreur lors de la génération du QR code');
  }
});

export default router;