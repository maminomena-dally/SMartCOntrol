/**
 * Smart Remote Web - Input Controller
 * Gère la communication avec le daemon Python via Child Process
 * Version améliorée avec gestion d'erreurs robuste
 */

import { spawn } from 'child_process';
import path from 'path';
import { fileURLToPath } from 'url';
import config from '../config/config.js';
import Logger from '../utils/logger.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const logger = new Logger('InputController');

class InputController {
  constructor() {
    this.pythonProcess = null;
    this.isReady = false;
    this.commandQueue = [];
  }

  /**
   * Démarre le daemon Python
   */
  async start() {
    return new Promise((resolve, reject) => {
      const pythonPath = path.join(__dirname, config.python.venvPath);
      const scriptPath = path.join(__dirname, config.python.scriptPath);

      logger.info('Démarrage du daemon Python...');
      logger.debug(`Python: ${pythonPath}`);
      logger.debug(`Script: ${scriptPath}`);

      this.pythonProcess = spawn(pythonPath, [scriptPath], {
        stdio: ['pipe', 'pipe', 'pipe']
      });

      // Écouter les logs Python (stderr)
      this.pythonProcess.stderr.on('data', (data) => {
        const message = data.toString().trim();
        if (message) {
          console.log(message);
        }
      });

      // Écouter stdout
      this.pythonProcess.stdout.on('data', (data) => {
        logger.debug(`[Python stdout]: ${data.toString().trim()}`);
      });

      // Gestion des erreurs
      this.pythonProcess.on('error', (error) => {
        logger.error('Erreur Python process', error);
        this.isReady = false;
        reject(error);
      });

      // Gestion de la fermeture
      this.pythonProcess.on('close', (code) => {
        if (code !== 0) {
          logger.warn(`Daemon Python fermé avec code: ${code}`);
        }
        this.isReady = false;
      });

      // Attendre que Python soit prêt
      const readyTimeout = setTimeout(() => {
        if (!this.isReady) {
          logger.error('Timeout: Python daemon non démarré');
          reject(new Error('Python daemon startup timeout'));
        }
      }, config.python.startupTimeout);

      this.pythonProcess.stderr.once('data', () => {
        clearTimeout(readyTimeout);
        this.isReady = true;
        logger.success('Daemon Python prêt');
        
        // Traiter les commandes en attente
        this.processQueue();
        
        resolve();
      });
    });
  }

  /**
   * Envoie une commande au daemon Python
   */
  sendCommand(command) {
    if (!this.isReady || !this.pythonProcess) {
      logger.warn('Daemon Python non prêt, mise en file d\'attente');
      this.commandQueue.push(command);
      return false;
    }

    try {
      const json = JSON.stringify(command) + '\n';
      this.pythonProcess.stdin.write(json);
      return true;
    } catch (error) {
      logger.error('Erreur envoi commande', error);
      return false;
    }
  }

  /**
   * Traite la file d'attente des commandes
   */
  processQueue() {
    if (this.commandQueue.length > 0) {
      logger.info(`Traitement de ${this.commandQueue.length} commandes en attente`);
      while (this.commandQueue.length > 0) {
        const command = this.commandQueue.shift();
        this.sendCommand(command);
      }
    }
  }

  /**
   * Déplace la souris
   */
  moveMouse(dx, dy) {
    return this.sendCommand({
      type: 'mouse_move',
      dx: Math.round(dx),
      dy: Math.round(dy)
    });
  }

  /**
   * Effectue un clic
   */
  click(button = 'left') {
    return this.sendCommand({
      type: 'click',
      button
    });
  }

  /**
   * Effectue un double clic
   */
  doubleClick(button = 'left') {
    return this.sendCommand({
      type: 'double_click',
      button
    });
  }

  /**
   * Effectue un scroll
   */
  scroll(dx, dy) {
    return this.sendCommand({
      type: 'scroll',
      dx: Math.round(dx),
      dy: Math.round(dy)
    });
  }

  /**
   * Tape du texte
   */
  typeText(text) {
    return this.sendCommand({
      type: 'keyboard_type',
      text
    });
  }

  /**
   * Presse une touche spéciale
   */
  pressKey(key) {
    return this.sendCommand({
      type: 'keyboard_press',
      key
    });
  }

  /**
   * Arrête proprement le daemon Python
   */
  stop() {
    if (this.pythonProcess) {
      logger.info('Arrêt du daemon Python...');
      this.pythonProcess.kill('SIGTERM');
      this.pythonProcess = null;
      this.isReady = false;
      this.commandQueue = [];
    }
  }
}

export default InputController;