"""
Appairage persistant des téléphones

Le QR code contient un code d'appairage temporaire. En le scannant, le téléphone
l'échange contre un jeton qui lui est propre et qu'il garde (localStorage) : il
se reconnecte ensuite sans rescanner, même après un redémarrage du PC.

Le PC ne garde qu'une empreinte SHA-256 de chaque jeton (devices.json), et peut
retirer un appareil à tout moment.
"""

import hashlib
import hmac
import json
import logging
import os
import secrets
import sys
import time

logger = logging.getLogger('smartctrl.pairing')

CODE_TTL = 10 * 60  # secondes de validité d'un code d'appairage

# (motif dans le User-Agent, nom affiché) : le premier qui correspond l'emporte
_SYSTEMS = [
    ('iPhone', 'iPhone'), ('iPad', 'iPad'), ('Android', 'Android'),
    ('Windows', 'Windows'), ('Mac OS X', 'Mac'), ('CrOS', 'Chromebook'), ('Linux', 'Linux'),
]
_BROWSERS = [
    ('SamsungBrowser', 'Samsung Internet'), ('EdgA', 'Edge'), ('Edg/', 'Edge'),
    ('FxiOS', 'Firefox'), ('Firefox', 'Firefox'), ('OPR', 'Opera'),
    ('CriOS', 'Chrome'), ('Chrome', 'Chrome'), ('Safari', 'Safari'),
]


def device_name(user_agent):
    """Nom lisible d'un appareil d'après son navigateur, ex. « Android · Chrome »"""
    ua = user_agent or ''
    system = next((name for key, name in _SYSTEMS if key in ua), 'Appareil')
    browser = next((name for key, name in _BROWSERS if key in ua), None)
    return f'{system} · {browser}' if browser else system


def _hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


class Pairing:
    def __init__(self, path):
        self.path = path
        self.devices = []
        # Identifiant permanent du PC : l'application Android le reconnaît
        # même quand son adresse IP change
        self.server_id = None
        self._codes = {}  # code -> expiration (time.monotonic)
        self._load()

    # --- Stockage -----------------------------------------------------------

    def _load(self):
        try:
            data = json.loads(self.path.read_text(encoding='utf-8'))
            self.devices = [d for d in data.get('devices', []) if d.get('id') and d.get('token_sha256')]
            self.server_id = data.get('server_id') if isinstance(data.get('server_id'), str) else None
        except FileNotFoundError:
            self.devices = []
        except (OSError, ValueError, AttributeError) as err:
            logger.error(f'Liste des appareils illisible ({self.path}) : {err}')
            self.devices = []
        if not self.server_id:
            self.server_id = secrets.token_hex(8)
            self._save()

    def _save(self):
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix('.tmp')
            data = {'server_id': self.server_id, 'devices': self.devices}
            tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')
            if sys.platform != 'win32':
                os.chmod(tmp, 0o600)
            os.replace(tmp, self.path)
        except OSError as err:
            logger.error(f'Impossible d\'enregistrer les appareils ({self.path}) : {err}')

    # --- Codes d'appairage (QR code) ----------------------------------------

    def new_code(self):
        now = time.monotonic()
        self._codes = {c: exp for c, exp in self._codes.items() if exp > now}
        code = secrets.token_urlsafe(16)
        self._codes[code] = now + CODE_TTL
        return code

    def _code_valid(self, code):
        expires = self._codes.get(code or '')
        return expires is not None and expires > time.monotonic()

    # --- Appareils ----------------------------------------------------------

    def pair(self, code, user_agent='', previous_token=None):
        """
        Échange un code valide contre un jeton d'appareil (None si le code est
        invalide ou expiré). Un téléphone déjà associé qui rescanne garde sa
        place dans la liste : seul son jeton change.
        """
        if not self._code_valid(code):
            return None
        token = secrets.token_urlsafe(32)
        now = int(time.time())
        device = self.find(previous_token) if previous_token else None
        if device is None:
            device = {'id': secrets.token_hex(8), 'paired_at': now}
            self.devices.append(device)
        device.update(name=device_name(user_agent), token_sha256=_hash(token), last_seen=now)
        self._save()
        logger.info(f"Appareil associé : {device['name']}")
        return token, device

    def find(self, token):
        """Appareil correspondant à ce jeton, ou None"""
        if not token:
            return None
        digest = _hash(token)
        for device in self.devices:
            if hmac.compare_digest(device['token_sha256'], digest):
                return device
        return None

    def touch(self, device):
        """Note la dernière connexion de l'appareil"""
        device['last_seen'] = int(time.time())
        self._save()

    def forget(self, device_id):
        before = len(self.devices)
        self.devices = [d for d in self.devices if d['id'] != device_id]
        if len(self.devices) == before:
            return False
        self._save()
        logger.info('Appareil retiré')
        return True
