/**
 * Middleware d'authentification par token
 */

import config from '../config/config.js';
import Logger from '../utils/logger.js';

const logger = new Logger('Auth');

/**
 * Vérifie le token dans les paramètres de requête
 */
export function verifyToken(req, res, next) {
  const token = req.query.token;
  
  if (!token) {
    logger.warn('Tentative d\'accès sans token');
    return res.status(401).send(`
      <!DOCTYPE html>
      <html lang="fr">
      <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Accès refusé</title>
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
          .container {
            padding: 40px;
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            border-radius: 20px;
          }
          h1 { font-size: 3rem; margin-bottom: 20px; }
          p { font-size: 1.2rem; margin-bottom: 30px; }
          button {
            padding: 12px 30px;
            font-size: 1rem;
            background: white;
            color: #667eea;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            font-weight: bold;
          }
        </style>
      </head>
      <body>
        <div class="container">
          <h1>Accès refusé</h1>
          <p>Token manquant. Veuillez scanner le QR code.</p>
          <button onclick="window.location.href='/'">Retour à l'accueil</button>
        </div>
      </body>
      </html>
    `);
  }
  
  if (token !== config.security.sessionToken) {
    logger.warn(`Token invalide: ${token.substring(0, 8)}...`);
    return res.status(403).send(`
      <!DOCTYPE html>
      <html lang="fr">
      <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Token invalide</title>
        <style>
          body {
            font-family: -apple-system, sans-serif;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            margin: 0;
            background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
            color: white;
            text-align: center;
          }
          .container {
            padding: 40px;
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            border-radius: 20px;
          }
          h1 { font-size: 3rem; margin-bottom: 20px; }
          p { font-size: 1.2rem; margin-bottom: 30px; }
          button {
            padding: 12px 30px;
            font-size: 1rem;
            background: white;
            color: #ef4444;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            font-weight: bold;
          }
        </style>
      </head>
      <body>
        <div class="container">
          <h1>Token invalide</h1>
          <p>Ce token n'est plus valide.<br>Veuillez scanner à nouveau le QR code.</p>
          <button onclick="window.location.href='/'">Retour à l'accueil</button>
        </div>
      </body>
      </html>
    `);
  }
  
  logger.debug('Token validé avec succès');
  next();
}

/**
 * Vérifie le token WebSocket
 */
export function verifyWSToken(token) {
  if (!token) {
    return { valid: false, reason: 'Token manquant' };
  }
  
  if (token !== config.security.sessionToken) {
    return { valid: false, reason: 'Token invalide' };
  }
  
  return { valid: true };
}