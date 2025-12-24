/**
 * Routes principales de l'application
 */

import express from 'express';
import path from 'path';
import { fileURLToPath } from 'url';
import { verifyToken } from '../middlewares/auth.js';
import Logger from '../utils/logger.js';

const router = express.Router();
const logger = new Logger('Routes');

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

/**
 * Route racine - Affiche le QR code
 */
router.get('/', (req, res) => {
  logger.info('Accès à la page d\'accueil (QR code)');
  res.redirect('/qr');
});

/**
 * Route de la télécommande (interface mobile)
 * Protégée par token
 */
router.get('/remote', verifyToken, (req, res) => {
  logger.info('Accès à l\'interface de contrôle');
  res.sendFile(path.join(__dirname, '../../client/index.html'));
});

/**
 * Route API - Informations serveur
 */
router.get('/api/info', verifyToken, (req, res) => {
  res.json({
    status: 'online',
    version: '1.0.0',
    timestamp: new Date().toISOString(),
  });
});

/**
 * Route API - Health check
 */
router.get('/api/health', (req, res) => {
  res.json({
    status: 'ok',
    uptime: process.uptime(),
  });
});

export default router;