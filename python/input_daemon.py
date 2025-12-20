#!/usr/bin/env python3
"""
Smart Remote Web - Input Daemon
Daemon Python qui reçoit les commandes depuis Node.js via stdin
et exécute les actions système (souris, clavier)
"""

import sys
import json
import logging
from pynput.mouse import Controller as MouseController, Button
from pynput.keyboard import Controller as KeyboardController

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='🐍 [Python] %(levelname)s: %(message)s',
    stream=sys.stderr
)

class InputDaemon:
    def __init__(self):
        self.mouse = MouseController()
        self.keyboard = KeyboardController()
        logging.info("Daemon démarré - En attente de commandes...")
    
    def handle_command(self, command):
        """Traite une commande reçue depuis Node.js"""
        try:
            cmd_type = command.get('type')
            
            if cmd_type == 'mouse_move':
                self.mouse_move(command['dx'], command['dy'])
            
            elif cmd_type == 'click':
                self.mouse_click(command.get('button', 'left'))
            
            elif cmd_type == 'double_click':
                self.mouse_double_click(command.get('button', 'left'))
            
            elif cmd_type == 'scroll':
                self.mouse_scroll(command['dx'], command['dy'])
            
            elif cmd_type == 'keyboard_type':
                self.keyboard_type(command['text'])
            
            elif cmd_type == 'keyboard_press':
                self.keyboard_press(command['key'])
            
            else:
                logging.warning(f"Type de commande inconnu: {cmd_type}")
        
        except Exception as e:
            logging.error(f"Erreur lors du traitement: {e}")
    
    def mouse_move(self, dx, dy):
        """Déplace la souris de façon relative"""
        current_pos = self.mouse.position
        new_x = current_pos[0] + dx
        new_y = current_pos[1] + dy
        self.mouse.position = (new_x, new_y)
    
    def mouse_click(self, button='left'):
        """Effectue un clic"""
        btn = Button.left if button == 'left' else Button.right
        self.mouse.click(btn)
        logging.debug(f"Clic {button}")
    
    def mouse_double_click(self, button='left'):
        """Effectue un double clic"""
        btn = Button.left if button == 'left' else Button.right
        self.mouse.click(btn, 2)
        logging.debug(f"Double clic {button}")
    
    def mouse_scroll(self, dx, dy):
        """Effectue un scroll"""
        self.mouse.scroll(dx, dy)
        logging.debug(f"Scroll dx={dx}, dy={dy}")
    
    def keyboard_type(self, text):
        """Tape du texte"""
        self.keyboard.type(text)
        logging.debug(f"Texte tapé: {text[:20]}...")
    
    def keyboard_press(self, key):
        """Presse une touche spéciale (Enter, Esc, etc.)"""
        # TODO: Implémenter les touches spéciales
        logging.debug(f"Touche pressée: {key}")
    
    def run(self):
        """Boucle principale - lit stdin en continu"""
        logging.info("Prêt à recevoir des commandes")
        
        try:
            for line in sys.stdin:
                line = line.strip()
                if not line:
                    continue
                
                try:
                    command = json.loads(line)
                    self.handle_command(command)
                except json.JSONDecodeError as e:
                    logging.error(f"JSON invalide: {e}")
        
        except KeyboardInterrupt:
            logging.info("Arrêt du daemon")
        except Exception as e:
            logging.error(f"Erreur fatale: {e}")
            sys.exit(1)

if __name__ == '__main__':
    daemon = InputDaemon()
    daemon.run()