#!/usr/bin/env python3
"""
Smart Remote Web - Input Daemon
Daemon Python qui reçoit les commandes depuis Node.js via stdin
et exécute les actions système (souris, clavier)
Version améliorée avec gestion d'erreurs robuste
"""

import sys
import json
import logging
from pynput.mouse import Controller as MouseController, Button
from pynput.keyboard import Controller as KeyboardController, Key

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='🐍 [Python] %(levelname)s: %(message)s',
    stream=sys.stderr
)

class InputDaemon:
    """Daemon de contrôle des inputs système"""
    
    def __init__(self):
        """Initialisation des contrôleurs"""
        try:
            self.mouse = MouseController()
            self.keyboard = KeyboardController()
            logging.info("Daemon démarré - En attente de commandes...")
        except Exception as e:
            logging.error(f"Erreur lors de l'initialisation: {e}")
            sys.exit(1)
    
    def handle_command(self, command):
        """
        Traite une commande reçue depuis Node.js
        
        Args:
            command (dict): Commande au format JSON
        """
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
            
            elif cmd_type == 'keyboard_hotkey':
                self.keyboard_hotkey(command['keys'])
            
            else:
                logging.warning(f"Type de commande inconnu: {cmd_type}")
        
        except KeyError as e:
            logging.error(f"Paramètre manquant dans la commande: {e}")
        except Exception as e:
            logging.error(f"Erreur lors du traitement: {e}")
    
    def mouse_move(self, dx, dy):
        """
        Déplace la souris de façon relative
        
        Args:
            dx (int): Déplacement horizontal
            dy (int): Déplacement vertical
        """
        try:
            current_pos = self.mouse.position
            new_x = current_pos[0] + dx
            new_y = current_pos[1] + dy
            self.mouse.position = (new_x, new_y)
            logging.debug(f"Souris déplacée: ({dx}, {dy})")
        except Exception as e:
            logging.error(f"Erreur déplacement souris: {e}")
    
    def mouse_click(self, button='left'):
        """
        Effectue un clic
        
        Args:
            button (str): 'left' ou 'right'
        """
        try:
            btn = Button.left if button == 'left' else Button.right
            self.mouse.click(btn)
            logging.debug(f"Clic {button}")
        except Exception as e:
            logging.error(f"Erreur clic souris: {e}")
    
    def mouse_double_click(self, button='left'):
        """
        Effectue un double clic
        
        Args:
            button (str): 'left' ou 'right'
        """
        try:
            btn = Button.left if button == 'left' else Button.right
            self.mouse.click(btn, 2)
            logging.debug(f"Double clic {button}")
        except Exception as e:
            logging.error(f"Erreur double clic: {e}")
    
    def mouse_scroll(self, dx, dy):
        """
        Effectue un scroll
        
        Args:
            dx (int): Scroll horizontal
            dy (int): Scroll vertical
        """
        try:
            self.mouse.scroll(dx, dy)
            logging.debug(f"Scroll: dx={dx}, dy={dy}")
        except Exception as e:
            logging.error(f"Erreur scroll: {e}")
    
    def keyboard_type(self, text):
        """
        Tape du texte
        
        Args:
            text (str): Texte à taper
        """
        try:
            self.keyboard.type(text)
            logging.debug(f"Texte tapé: {text[:20]}{'...' if len(text) > 20 else ''}")
        except Exception as e:
            logging.error(f"Erreur frappe clavier: {e}")
    
    def keyboard_press(self, key_name):
        """
        Presse une touche spéciale
        
        Args:
            key_name (str): Nom de la touche (enter, esc, tab, etc.)
        """
        try:
            # Mapping des touches spéciales
            key_map = {
                'enter': Key.enter,
                'return': Key.enter,
                'esc': Key.esc,
                'escape': Key.esc,
                'tab': Key.tab,
                'space': Key.space,
                'backspace': Key.backspace,
                'delete': Key.delete,
                'up': Key.up,
                'down': Key.down,
                'left': Key.left,
                'right': Key.right,
                'home': Key.home,
                'end': Key.end,
                'page_up': Key.page_up,
                'page_down': Key.page_down,
                'shift': Key.shift,
                'ctrl': Key.ctrl,
                'alt': Key.alt,
                'cmd': Key.cmd,
                'f1': Key.f1,
                'f2': Key.f2,
                'f3': Key.f3,
                'f4': Key.f4,
                'f5': Key.f5,
                'f6': Key.f6,
                'f7': Key.f7,
                'f8': Key.f8,
                'f9': Key.f9,
                'f10': Key.f10,
                'f11': Key.f11,
                'f12': Key.f12,
            }
            
            key = key_map.get(key_name.lower())
            
            if key:
                self.keyboard.press(key)
                self.keyboard.release(key)
                logging.debug(f"Touche pressée: {key_name}")
            else:
                logging.warning(f"Touche inconnue: {key_name}")
        
        except Exception as e:
            logging.error(f"Erreur pression touche: {e}")
    
    def keyboard_hotkey(self, keys):
        """
        Exécute une combinaison de touches (hotkey)
        
        Args:
            keys (list): Liste de touches (ex: ['ctrl', 'c'])
        """
        try:
            key_map = {
                'ctrl': Key.ctrl,
                'shift': Key.shift,
                'alt': Key.alt,
                'cmd': Key.cmd,
            }
            
            # Presser toutes les touches
            pressed_keys = []
            for key_name in keys:
                key = key_map.get(key_name.lower(), key_name)
                self.keyboard.press(key)
                pressed_keys.append(key)
            
            # Relâcher toutes les touches (dans l'ordre inverse)
            for key in reversed(pressed_keys):
                self.keyboard.release(key)
            
            logging.debug(f"Hotkey exécuté: {'+'.join(keys)}")
        
        except Exception as e:
            logging.error(f"Erreur hotkey: {e}")
    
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
                    logging.debug(f"Ligne reçue: {line}")
        
        except KeyboardInterrupt:
            logging.info("Arrêt du daemon (SIGINT)")
        except EOFError:
            logging.info("Arrêt du daemon (EOF)")
        except Exception as e:
            logging.error(f"Erreur fatale: {e}")
            sys.exit(1)
        finally:
            logging.info("Daemon arrêté proprement")

def main():
    """Point d'entrée principal"""
    try:
        daemon = InputDaemon()
        daemon.run()
    except Exception as e:
        logging.error(f"Erreur fatale au démarrage: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()