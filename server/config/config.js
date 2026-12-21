/**
 * Configuration centralisée du serveur
 */

import dotenv from 'dotenv';
import crypto from 'crypto';

dotenv.config();

export default {
  // Serveur HTTP
  server: {
    port: process.env.PORT || 5000,
    host: process.env.HOST || '0.0.0.0',
  },

  // Sécurité
  security: {
    sessionToken: crypto.randomBytes(32).toString('hex'),
  },

  // WebSocket
  websocket: {
    pingInterval: 30000, // 30 secondes
  },

  // Python daemon
  python: {
    venvPath: process.platform === 'win32'
      ? '../../python/venv/Scripts/python.exe'
      : '../../python/venv/bin/python',
    scriptPath: '../../python/input_daemon.py',
    startupTimeout: 5000, // 5 secondes
  },

  // QR Code
  qrcode: {
    width: 400,
    margin: 2,
    errorCorrectionLevel: 'M',
  },

  // Logs
  logs: {
    level: process.env.LOG_LEVEL || 'info',
    colors: true,
  },
};