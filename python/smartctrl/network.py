"""
Utilitaires réseau
"""

import socket


def get_local_ip():
    """
    Obtient l'IP locale de la machine sur le réseau principal

    Utilise l'interface de la route par défaut (aucun paquet n'est envoyé),
    ce qui évite de choisir une carte virtuelle (VirtualBox, WSL, Hyper-V...)
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(('10.255.255.255', 1))
            ip = sock.getsockname()[0]
            if not ip.startswith('127.'):
                return ip
    except OSError:
        pass

    try:
        ip = socket.gethostbyname(socket.gethostname())
        if not ip.startswith('127.'):
            return ip
    except OSError:
        pass

    return 'localhost'
