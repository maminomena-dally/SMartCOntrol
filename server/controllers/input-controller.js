/**
 * Smart Remote Web - Input Controller
 * Gère la communication avec le daemon Python via Child Process
 */

import { spawn } from 'child_process';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

class InputController {
  constructor() {
    this.pythonProcess = null;
    this.isReady = false;
  }

  /**
   * Démarre le daemon Python
   */
  start() {
    return new Promise((resolve, reject) => {
      const pythonPath = path.join(__dirname, '../../python/venv/bin/python');
      const scriptPath = path.join(__dirname, '../../python/input_daemon.py');

      console.log('🚀 Démarrage du daemon Python...');
      console.log(`   Python: ${pythonPath}`);
      console.log(`   Script: ${scriptPath}`);

      this.pythonProcess = spawn(pythonPath, [scriptPath], {
        stdio: ['pipe', 'pipe', 'pipe']
      });

      // Écouter les logs Python (stderr)
      this.pythonProcess.stderr.on('data', (data) => {
        console.log(data.toString().trim());
      });

      // Écouter stdout (si besoin de retours)
      this.pythonProcess.stdout.on('data', (data) => {
        console.log(`[Python stdout]: ${data.toString().trim()}`);
      });

      // Gestion des erreurs
      this.pythonProcess.on('error', (error) => {
        console.error('❌ Erreur Python:', error);
        reject(error);
      });

      // Gestion de la fermeture
      this.pythonProcess.on('close', (code) => {
        console.log(`⚠️ Daemon Python fermé (code: ${code})`);
        this.isReady = false;
      });

      // Attendre que Python soit prêt
      this.pythonProcess.stderr.once('data', () => {
        this.isReady = true;
        console.log('✅ Daemon Python prêt');
        resolve();
      });

      // Timeout de 5 secondes
      setTimeout(() => {
        if (!this.isReady) {
          reject(new Error('Timeout: Python daemon non démarré'));
        }
      }, 5000);
    });
  }

  /**
   * Envoie une commande au daemon Python
   */
  sendCommand(command) {
    if (!this.isReady || !this.pythonProcess) {
      console.error('❌ Daemon Python non prêt');
      return false;
    }

    try {
      const json = JSON.stringify(command) + '\n';
      this.pythonProcess.stdin.write(json);
      return true;
    } catch (error) {
      console.error('❌ Erreur envoi commande:', error);
      return false;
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
      console.log('🛑 Arrêt du daemon Python...');
      this.pythonProcess.kill('SIGTERM');
      this.pythonProcess = null;
      this.isReady = false;
    }
  }
}

export default InputController; 