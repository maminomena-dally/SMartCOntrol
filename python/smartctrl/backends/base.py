"""
Interface commune des backends de contrôle souris/clavier
"""

import logging

logger = logging.getLogger('smartctrl.input')


class InputBackend:
    """Backend de base : route les commandes JSON vers les méthodes spécifiques à l'OS"""

    name = 'base'

    def handle_command(self, command):
        """
        Traite une commande reçue depuis le client

        Retourne un avertissement à transmettre au client, ou None
        """
        try:
            cmd_type = command.get('type')

            if cmd_type == 'mouse_move':
                return self.mouse_move(round(command['dx']), round(command['dy']))
            elif cmd_type == 'click':
                return self.mouse_click(command.get('button', 'left'))
            elif cmd_type == 'double_click':
                return self.mouse_double_click(command.get('button', 'left'))
            elif cmd_type == 'scroll':
                return self.mouse_scroll(round(command['dx']), round(command['dy']))
            elif cmd_type == 'keyboard_type':
                return self.keyboard_type(str(command['text']))
            elif cmd_type == 'keyboard_press':
                return self.keyboard_press(str(command['key']))
            else:
                logger.warning(f"Type de commande inconnu: {cmd_type}")
        except KeyError as err:
            logger.error(f"Paramètre manquant: {err}")
        except Exception as err:
            logger.error(f"Erreur lors du traitement ({command.get('type')}): {err}")
        return None

    def mouse_move(self, dx, dy):
        raise NotImplementedError

    def mouse_click(self, button='left'):
        raise NotImplementedError

    def mouse_double_click(self, button='left'):
        raise NotImplementedError

    def mouse_scroll(self, dx, dy):
        raise NotImplementedError

    def keyboard_type(self, text):
        raise NotImplementedError

    def keyboard_press(self, key_name):
        raise NotImplementedError

    def close(self):
        """Libère les ressources"""
