#!/usr/bin/env python3
"""
Smart Remote Web - Input Daemon (Kernel Level)
Utilise /dev/uinput pour fonctionner sur X11 ET Wayland
"""

import sys
import json
import logging
import time
from evdev import UInput, ecodes as e

# Configuration du logging
logging.basicConfig(
    level=logging.DEBUG,
    format=' [Python/Kernel] %(levelname)s: %(message)s',
    stream=sys.stderr
)

class InputDaemonKernel:
    """Daemon de contrôle via /dev/uinput (kernel)"""
    
    def __init__(self):
        """Initialisation des dispositifs virtuels"""
        try:
            # Créer un dispositif souris virtuel
            self.mouse = UInput({
                e.EV_REL: [e.REL_X, e.REL_Y, e.REL_WHEEL, e.REL_HWHEEL],
                e.EV_KEY: [e.BTN_LEFT, e.BTN_RIGHT, e.BTN_MIDDLE],
            }, name='smart-remote-mouse')
            
            # Créer un dispositif clavier virtuel
            # Inclure toutes les touches
            keyboard_keys = list(range(e.KEY_ESC, e.KEY_KPDOT + 1))
            self.keyboard = UInput({
                e.EV_KEY: keyboard_keys,
            }, name='smart-remote-keyboard')
            
            logging.info("Daemon kernel démarré - En attente de commandes...")
            logging.info("Mode: Accès direct au kernel (/dev/uinput)")
        except PermissionError:
            logging.error(" Permission refusée pour /dev/uinput")
            logging.error("Solutions:")
            logging.error("  1. sudo usermod -a -G input $USER")
            logging.error("  2. Créer /etc/udev/rules.d/99-uinput.rules")
            logging.error("  3. Se déconnecter/reconnecter")
            sys.exit(1)
        except Exception as err:
            logging.error(f"Erreur lors de l'initialisation: {err}")
            sys.exit(1)
    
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
        except KeyError as err:
            logging.error(f"Paramètre manquant: {err}")
        except Exception as err:
            logging.error(f"Erreur lors du traitement: {err}")
    
    def mouse_move(self, dx, dy):
        """Déplace la souris de façon relative"""
        try:
            # Envoyer le mouvement relatif directement au kernel
            self.mouse.write(e.EV_REL, e.REL_X, dx)
            self.mouse.write(e.EV_REL, e.REL_Y, dy)
            self.mouse.syn()  # Synchroniser
            logging.debug(f"Souris déplacée: ({dx}, {dy})")
        except Exception as error:
            logging.error(f"Erreur déplacement souris: {error}")
    
    def mouse_click(self, button='left'):
        """Effectue un clic"""
        try:
            btn = e.BTN_LEFT if button == 'left' else e.BTN_RIGHT
            
            # Press
            self.mouse.write(e.EV_KEY, btn, 1)
            self.mouse.syn()
            
            time.sleep(0.01)  # 10ms
            
            # Release
            self.mouse.write(e.EV_KEY, btn, 0)
            self.mouse.syn()
            
            logging.debug(f"Clic {button}")
        except Exception as error:
            logging.error(f"Erreur clic souris: {error}")
    
    def mouse_double_click(self, button='left'):
        """Effectue un double clic"""
        try:
            self.mouse_click(button)
            time.sleep(0.05)
            self.mouse_click(button)
            logging.debug(f"Double clic {button}")
        except Exception as error:
            logging.error(f"Erreur double clic: {error}")
    
    def mouse_scroll(self, dx, dy):
        """Effectue un scroll"""
        try:
            if dy != 0:
                self.mouse.write(e.EV_REL, e.REL_WHEEL, dy)
            if dx != 0:
                self.mouse.write(e.EV_REL, e.REL_HWHEEL, dx)
            self.mouse.syn()
            logging.debug(f"Scroll: dx={dx}, dy={dy}")
        except Exception as error:
            logging.error(f"Erreur scroll: {error}")
    
    def keyboard_type(self, text):
        """Tape du texte"""
        try:
            for char in text:
                keycode = self._char_to_keycode(char)
                if keycode:
                    # Gérer Shift pour majuscules et symboles
                    if isinstance(keycode, tuple):
                        # Appuyer sur Shift
                        self.keyboard.write(e.EV_KEY, keycode[0], 1)
                        self.keyboard.syn()
                        time.sleep(0.01)
                        
                        # Appuyer sur la touche
                        self.keyboard.write(e.EV_KEY, keycode[1], 1)
                        self.keyboard.syn()
                        time.sleep(0.02)
                        
                        # Relâcher la touche
                        self.keyboard.write(e.EV_KEY, keycode[1], 0)
                        self.keyboard.syn()
                        time.sleep(0.01)
                        
                        # Relâcher Shift
                        self.keyboard.write(e.EV_KEY, keycode[0], 0)
                        self.keyboard.syn()
                    else:
                        # Touche simple
                        self.keyboard.write(e.EV_KEY, keycode, 1)
                        self.keyboard.syn()
                        time.sleep(0.02)
                        
                        self.keyboard.write(e.EV_KEY, keycode, 0)
                        self.keyboard.syn()
                    
                    time.sleep(0.02)
                else:
                    logging.warning(f"Caractère non supporté: {repr(char)}")
            
            logging.debug(f"Texte tapé: {text[:20]}{'...' if len(text) > 20 else ''}")
        except Exception as error:
            logging.error(f"Erreur frappe clavier: {error}")
    
    def _char_to_keycode(self, char):
        """Convertit un caractère en keycode"""
        # Mapping complet des caractères
        mapping = {
            # Lettres minuscules
            'a': e.KEY_A, 'b': e.KEY_B, 'c': e.KEY_C, 'd': e.KEY_D,
            'e': e.KEY_E, 'f': e.KEY_F, 'g': e.KEY_G, 'h': e.KEY_H,
            'i': e.KEY_I, 'j': e.KEY_J, 'k': e.KEY_K, 'l': e.KEY_L,
            'm': e.KEY_M, 'n': e.KEY_N, 'o': e.KEY_O, 'p': e.KEY_P,
            'q': e.KEY_Q, 'r': e.KEY_R, 's': e.KEY_S, 't': e.KEY_T,
            'u': e.KEY_U, 'v': e.KEY_V, 'w': e.KEY_W, 'x': e.KEY_X,
            'y': e.KEY_Y, 'z': e.KEY_Z,
            
            # Lettres majuscules (nécessitent Shift)
            'A': (e.KEY_LEFTSHIFT, e.KEY_A),
            'B': (e.KEY_LEFTSHIFT, e.KEY_B),
            'C': (e.KEY_LEFTSHIFT, e.KEY_C),
            'D': (e.KEY_LEFTSHIFT, e.KEY_D),
            'E': (e.KEY_LEFTSHIFT, e.KEY_E),
            'F': (e.KEY_LEFTSHIFT, e.KEY_F),
            'G': (e.KEY_LEFTSHIFT, e.KEY_G),
            'H': (e.KEY_LEFTSHIFT, e.KEY_H),
            'I': (e.KEY_LEFTSHIFT, e.KEY_I),
            'J': (e.KEY_LEFTSHIFT, e.KEY_J),
            'K': (e.KEY_LEFTSHIFT, e.KEY_K),
            'L': (e.KEY_LEFTSHIFT, e.KEY_L),
            'M': (e.KEY_LEFTSHIFT, e.KEY_M),
            'N': (e.KEY_LEFTSHIFT, e.KEY_N),
            'O': (e.KEY_LEFTSHIFT, e.KEY_O),
            'P': (e.KEY_LEFTSHIFT, e.KEY_P),
            'Q': (e.KEY_LEFTSHIFT, e.KEY_Q),
            'R': (e.KEY_LEFTSHIFT, e.KEY_R),
            'S': (e.KEY_LEFTSHIFT, e.KEY_S),
            'T': (e.KEY_LEFTSHIFT, e.KEY_T),
            'U': (e.KEY_LEFTSHIFT, e.KEY_U),
            'V': (e.KEY_LEFTSHIFT, e.KEY_V),
            'W': (e.KEY_LEFTSHIFT, e.KEY_W),
            'X': (e.KEY_LEFTSHIFT, e.KEY_X),
            'Y': (e.KEY_LEFTSHIFT, e.KEY_Y),
            'Z': (e.KEY_LEFTSHIFT, e.KEY_Z),
            
            # Chiffres
            '0': e.KEY_0, '1': e.KEY_1, '2': e.KEY_2, '3': e.KEY_3,
            '4': e.KEY_4, '5': e.KEY_5, '6': e.KEY_6, '7': e.KEY_7,
            '8': e.KEY_8, '9': e.KEY_9,
            
            # Symboles
            ' ': e.KEY_SPACE,
            '\n': e.KEY_ENTER,
            '\t': e.KEY_TAB,
            '.': e.KEY_DOT,
            ',': e.KEY_COMMA,
            ';': e.KEY_SEMICOLON,
            ':': (e.KEY_LEFTSHIFT, e.KEY_SEMICOLON),
            '/': e.KEY_SLASH,
            '?': (e.KEY_LEFTSHIFT, e.KEY_SLASH),
            '-': e.KEY_MINUS,
            '_': (e.KEY_LEFTSHIFT, e.KEY_MINUS),
            '=': e.KEY_EQUAL,
            '+': (e.KEY_LEFTSHIFT, e.KEY_EQUAL),
            '[': e.KEY_LEFTBRACE,
            ']': e.KEY_RIGHTBRACE,
            '{': (e.KEY_LEFTSHIFT, e.KEY_LEFTBRACE),
            '}': (e.KEY_LEFTSHIFT, e.KEY_RIGHTBRACE),
            '\\': e.KEY_BACKSLASH,
            '|': (e.KEY_LEFTSHIFT, e.KEY_BACKSLASH),
            '\'': e.KEY_APOSTROPHE,
            '"': (e.KEY_LEFTSHIFT, e.KEY_APOSTROPHE),
            '`': e.KEY_GRAVE,
            '~': (e.KEY_LEFTSHIFT, e.KEY_GRAVE),
            '!': (e.KEY_LEFTSHIFT, e.KEY_1),
            '@': (e.KEY_LEFTSHIFT, e.KEY_2),
            '#': (e.KEY_LEFTSHIFT, e.KEY_3),
            '$': (e.KEY_LEFTSHIFT, e.KEY_4),
            '%': (e.KEY_LEFTSHIFT, e.KEY_5),
            '^': (e.KEY_LEFTSHIFT, e.KEY_6),
            '&': (e.KEY_LEFTSHIFT, e.KEY_7),
            '*': (e.KEY_LEFTSHIFT, e.KEY_8),
            '(': (e.KEY_LEFTSHIFT, e.KEY_9),
            ')': (e.KEY_LEFTSHIFT, e.KEY_0),
        }
        return mapping.get(char)
    
    def keyboard_press(self, key_name):
        """Presse une touche spéciale"""
        try:
            key_map = {
                'enter': e.KEY_ENTER,
                'return': e.KEY_ENTER,
                'esc': e.KEY_ESC,
                'escape': e.KEY_ESC,
                'tab': e.KEY_TAB,
                'space': e.KEY_SPACE,
                'backspace': e.KEY_BACKSPACE,
                'delete': e.KEY_DELETE,
                'up': e.KEY_UP,
                'down': e.KEY_DOWN,
                'left': e.KEY_LEFT,
                'right': e.KEY_RIGHT,
                'home': e.KEY_HOME,
                'end': e.KEY_END,
                'pageup': e.KEY_PAGEUP,
                'pagedown': e.KEY_PAGEDOWN,
            }
            
            key = key_map.get(key_name.lower())
            if key:
                # Press
                self.keyboard.write(e.EV_KEY, key, 1)
                self.keyboard.syn()
                time.sleep(0.02)
                
                # Release
                self.keyboard.write(e.EV_KEY, key, 0)
                self.keyboard.syn()
                
                logging.debug(f"Touche pressée: {key_name}")
            else:
                logging.warning(f"Touche inconnue: {key_name}")
        except Exception as error:
            logging.error(f"Erreur pression touche: {error}")
    
    def run(self):
        """Boucle principale"""
        logging.info("Prêt à recevoir des commandes")
        try:
            for line in sys.stdin:
                line = line.strip()
                if not line:
                    continue
                try:
                    command = json.loads(line)
                    self.handle_command(command)
                except json.JSONDecodeError as err:
                    logging.error(f"JSON invalide: {err}")
        except KeyboardInterrupt:
            logging.info("Arrêt du daemon (SIGINT)")
        except EOFError:
            logging.info("Arrêt du daemon (EOF)")
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Nettoyage propre"""
        logging.info("Nettoyage...")
        if hasattr(self, 'mouse'):
            self.mouse.close()
        if hasattr(self, 'keyboard'):
            self.keyboard.close()
        logging.info("Daemon arrêté proprement")

def main():
    try:
        daemon = InputDaemonKernel()
        daemon.run()
    except Exception as err:
        logging.error(f"Erreur fatale au démarrage: {err}")
        sys.exit(1)

if __name__ == '__main__':
    main()