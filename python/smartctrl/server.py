"""
SmartCTRL - Serveur principal (HTTP + WebSocket)
Remplace le serveur Node.js + daemon Python par un seul processus
"""

import asyncio
import hmac
import ipaddress
import json
import logging
import socket
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from logging.handlers import RotatingFileHandler

import segno
from aiohttp import WSMsgType, web

from smartctrl import __version__, config, pages
from smartctrl.backends import create_backend
from smartctrl.network import get_local_ip
from smartctrl.pairing import Pairing

logger = logging.getLogger('smartctrl.server')

BACKEND_KEY = web.AppKey('backend', object)
EXECUTOR_KEY = web.AppKey('executor', ThreadPoolExecutor)
STARTED_AT_KEY = web.AppKey('started_at', float)
PAIRING_KEY = web.AppKey('pairing', Pairing)
CONNECTIONS_KEY = web.AppKey('connections', dict)

INPUT_COMMANDS = {
    'mouse_move', 'click', 'double_click', 'scroll', 'keyboard_type', 'keyboard_press',
}


def now_ms():
    return int(time.time() * 1000)


def forward_warning(ws, future):
    """Envoie au client l'avertissement éventuel retourné par le backend"""
    if future.cancelled() or future.exception() or ws.closed:
        return
    warning = future.result()
    if warning:
        asyncio.ensure_future(ws.send_json({'type': 'warning', 'message': warning}))


STATIC_DEVICE = {'id': 'static', 'name': 'Jeton fixe (SMARTCTRL_TOKEN)'}


def authenticate(request, token):
    """Appareil correspondant au jeton, ou None s'il est inconnu"""
    if not token:
        return None
    if config.SESSION_TOKEN and hmac.compare_digest(token.encode(), config.SESSION_TOKEN.encode()):
        return STATIC_DEVICE
    return request.app[PAIRING_KEY].find(token)


def is_local_request(request):
    """
    La requête vient-elle de ce PC ? La page du QR code et la liste des appareils
    ne sont montrées qu'à lui : sinon n'importe qui sur le Wi-Fi pourrait s'associer.
    """
    sockname = request.transport.get_extra_info('sockname') if request.transport else None
    if not sockname or request.remote != sockname[0]:
        return False
    # Contre le « DNS rebinding » : un site web ne doit pas pouvoir se faire passer pour le PC
    host = request.url.raw_host or ''
    if host == 'localhost':
        return True
    try:
        ipaddress.ip_address(host.strip('[]'))
        return True
    except ValueError:
        return False


def same_origin(request):
    """Formulaire envoyé depuis la page de SmartCTRL (et non depuis un autre site) ?"""
    origin = request.headers.get('Origin')
    return origin is None or origin == f'{request.scheme}://{request.host}'


def remote_url(code):
    return f'http://{get_local_ip()}:{config.PORT}/remote?pair={code}'


def only_on_this_pc():
    html = pages.message_page(
        'SmartCTRL', 'Scannez le QR code',
        'Le QR code est affiché sur l\'écran du PC : scannez-le avec l\'appareil photo du téléphone.',
        with_button=False,
    )
    return web.Response(status=403, text=html, content_type='text/html')


# ---------------------------------------------------------------------------
# Routes HTTP
# ---------------------------------------------------------------------------

async def index(request):
    """Racine : WebSocket si demandé (le client se connecte sur /), sinon QR code"""
    if request.headers.get('Upgrade', '').lower() == 'websocket':
        return await websocket_handler(request)
    return await qr(request)


async def qr(request):
    if not is_local_request(request):
        return only_on_this_pc()
    pairing = request.app[PAIRING_KEY]
    url = remote_url(pairing.new_code())
    qr_data_uri = segno.make(url, error='m').png_data_uri(scale=10, border=2)
    html = pages.qr_page(qr_data_uri, f'{get_local_ip()}:{config.PORT}', pairing.devices)
    return web.Response(text=html, content_type='text/html', headers={'Cache-Control': 'no-store'})


async def remote(request):
    # Le jeton est gardé par le téléphone (localStorage) : client/js/auth.js
    return web.FileResponse(config.CLIENT_DIR / 'index.html')


async def api_pair(request):
    try:
        body = await request.json()
        code, previous = body.get('code'), body.get('previous')
        if not isinstance(code, str) or not isinstance(previous, (str, type(None))):
            raise ValueError
    except (ValueError, AttributeError):
        return web.json_response({'error': 'requête invalide'}, status=400)

    result = request.app[PAIRING_KEY].pair(code, request.headers.get('User-Agent', ''), previous)
    if result is None:
        logger.warning("Code d'appairage invalide ou expiré")
        return web.json_response({'error': 'code invalide ou expiré'}, status=403)
    token, device = result
    return web.json_response({
        'token': token,
        'name': device['name'],
        'server_id': request.app[PAIRING_KEY].server_id,
    })


async def forget_device(request):
    if not is_local_request(request) or not same_origin(request):
        return only_on_this_pc()
    device_id = request.match_info['device_id']
    if request.app[PAIRING_KEY].forget(device_id):
        # Déconnecter tout de suite le téléphone retiré
        for ws in list(request.app[CONNECTIONS_KEY].get(device_id, ())):
            await ws.close(code=1008, message=b'Appareil retire')
    raise web.HTTPSeeOther('/')


async def api_info(request):
    device = authenticate(request, request.query.get('token'))
    if device is None:
        return web.json_response({'error': 'unauthorized'}, status=401)
    return web.json_response({
        'status': 'online',
        'version': __version__,
        'backend': request.app[BACKEND_KEY].name,
        'device': device['name'],
        'timestamp': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
    })


async def api_health(request):
    return web.json_response({
        'status': 'ok',
        'app': 'smartctrl',
        'version': __version__,
        'uptime': time.monotonic() - request.app[STARTED_AT_KEY],
        # Pour que l'application Android retrouve ce PC sur le réseau
        'server_id': request.app[PAIRING_KEY].server_id,
        'name': socket.gethostname(),
    })


# ---------------------------------------------------------------------------
# WebSocket
# ---------------------------------------------------------------------------

async def websocket_handler(request):
    ws = web.WebSocketResponse(heartbeat=30)
    await ws.prepare(request)

    device = authenticate(request, request.query.get('token'))
    if device is None:
        logger.warning('Connexion refusée : appareil inconnu')
        await ws.close(code=1008, message=b'Appareil inconnu')
        return ws

    logger.info(f"Connecté : {device['name']}")
    if device is not STATIC_DEVICE:
        request.app[PAIRING_KEY].touch(device)
    connections = request.app[CONNECTIONS_KEY].setdefault(device['id'], set())
    connections.add(ws)
    try:
        await serve_commands(request, ws)
    finally:
        connections.discard(ws)
    logger.info(f"Déconnecté : {device['name']}")
    return ws


async def serve_commands(request, ws):
    backend = request.app[BACKEND_KEY]
    executor = request.app[EXECUTOR_KEY]
    loop = asyncio.get_running_loop()

    await ws.send_json({
        'type': 'connected',
        'message': 'Connexion établie avec succès',
        'timestamp': now_ms(),
    })

    async for msg in ws:
        if msg.type != WSMsgType.TEXT:
            continue

        try:
            command = json.loads(msg.data)
            if not isinstance(command, dict):
                raise ValueError('Commande invalide')
        except ValueError as err:
            logger.error(f'Erreur traitement message: {err}')
            await ws.send_json({'type': 'error', 'message': str(err)})
            continue

        cmd_type = command.get('type')
        if cmd_type in INPUT_COMMANDS:
            # Un seul thread : les commandes restent dans l'ordre sans bloquer la boucle
            future = loop.run_in_executor(executor, backend.handle_command, command)
            future.add_done_callback(lambda f, ws=ws: forward_warning(ws, f))
        elif cmd_type == 'ping':
            await ws.send_json({'type': 'pong', 'timestamp': now_ms()})
        else:
            logger.warning(f'Commande inconnue: {cmd_type}')
            await ws.send_json({'type': 'error', 'message': f'Commande inconnue: {cmd_type}'})


# ---------------------------------------------------------------------------
# Application
# ---------------------------------------------------------------------------

def static_file(path):
    async def handler(request):
        return web.FileResponse(path)
    return handler


# Page de l'application Android (Capacitor) : elle appelle l'API du PC depuis cette origine
APP_ORIGINS = {'http://localhost', 'https://localhost'}


@web.middleware
async def app_cors_middleware(request, handler):
    """Autorise l'application Android à appeler /api/* (et seulement elle)"""
    origin = request.headers.get('Origin')
    allowed = origin in APP_ORIGINS and request.path.startswith('/api/')
    if allowed and request.method == 'OPTIONS':
        response = web.Response(status=204)
    else:
        response = await handler(request)
    if allowed:
        response.headers['Access-Control-Allow-Origin'] = origin
        response.headers['Access-Control-Allow-Methods'] = 'GET, POST'
        response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
        response.headers['Vary'] = 'Origin'
    return response


@web.middleware
async def not_found_middleware(request, handler):
    try:
        return await handler(request)
    except web.HTTPNotFound:
        html = pages.message_page('404 - Page non trouvée', '404', 'Page non trouvée', with_button=False)
        return web.Response(status=404, text=html, content_type='text/html')


def create_app(backend, pairing=None):
    app = web.Application(middlewares=[app_cors_middleware, not_found_middleware])
    app[BACKEND_KEY] = backend
    app[PAIRING_KEY] = pairing or Pairing(config.DEVICES_FILE)
    app[CONNECTIONS_KEY] = {}
    app[EXECUTOR_KEY] = ThreadPoolExecutor(max_workers=1, thread_name_prefix='input')
    app[STARTED_AT_KEY] = time.monotonic()

    # Routes (AVANT les fichiers statiques)
    app.router.add_get('/', index)
    app.router.add_get('/qr', qr)
    app.router.add_get('/ws', websocket_handler)
    app.router.add_get('/remote', remote)
    app.router.add_get('/api/info', api_info)
    app.router.add_post('/api/pair', api_pair)
    app.router.add_post('/devices/{device_id}/forget', forget_device)
    app.router.add_get('/api/health', api_health)

    # Fichiers statiques du client
    app.router.add_static('/css', config.CLIENT_DIR / 'css')
    app.router.add_static('/js', config.CLIENT_DIR / 'js')
    for filename in ('index.html', 'manifest.json', 'service-worker.js'):
        app.router.add_get(f'/{filename}', static_file(config.CLIENT_DIR / filename))

    async def on_cleanup(app):
        app[EXECUTOR_KEY].shutdown(wait=True)
        app[BACKEND_KEY].close()
        logger.info('Serveur arrêté proprement')

    app.on_cleanup.append(on_cleanup)
    return app


def setup_logging(log_file=None):
    """Logs vers la console (si elle existe) et, en option, vers un fichier"""
    handlers = []
    # Application de bureau sous Windows : pas de console, sys.stdout vaut None
    if sys.stdout is not None:
        # Windows : une sortie redirigée (fichier, service) est en cp1252 par défaut
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        handlers.append(logging.StreamHandler(sys.stdout))
    if log_file:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(RotatingFileHandler(log_file, maxBytes=1_000_000, backupCount=2, encoding='utf-8'))
    logging.basicConfig(
        level=getattr(logging, config.LOG_LEVEL, logging.INFO),
        format='[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s',
        datefmt='%H:%M:%S',
        handlers=handlers or [logging.NullHandler()],
    )


def log_startup(backend):
    local_ip = get_local_ip()
    logger.info('=' * 50)
    logger.info(f'🚀 SMARTCTRL v{__version__}')
    logger.info('=' * 50)
    logger.info(f'Système: {sys.platform} | Backend: {backend.name}')
    logger.info(f'IP locale: {local_ip} | Port: {config.PORT}')
    logger.info(f'📱 Ouvrez http://127.0.0.1:{config.PORT} sur ce PC puis scannez le QR code')


class ServerThread(threading.Thread):
    """
    Serveur dans un thread dédié (l'application de bureau garde le thread
    principal pour l'icône de la zone de notification)
    """

    def __init__(self, backend):
        super().__init__(name='smartctrl-server', daemon=True)
        self.backend = backend
        self.ready = threading.Event()
        self.error = None
        self._loop = None
        self._stop_event = None

    def run(self):
        self._loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self._loop)
        self._loop.run_until_complete(self._serve())
        self._loop.close()

    async def _serve(self):
        self._stop_event = asyncio.Event()
        # Pas de journal d'accès aiohttp : il écrirait le token (?token=...) en clair
        runner = web.AppRunner(create_app(self.backend), access_log=None)
        await runner.setup()
        try:
            await web.TCPSite(runner, config.HOST, config.PORT).start()
        except OSError as err:
            self.error = err
            self.ready.set()
            await runner.cleanup()
            return
        self.ready.set()
        await self._stop_event.wait()
        await runner.cleanup()

    def stop(self):
        if self._loop and self._stop_event:
            self._loop.call_soon_threadsafe(self._stop_event.set)


def main():
    """Mode console (python -m smartctrl) : serveur Linux, service systemd, développement"""
    setup_logging()

    if not (config.CLIENT_DIR / 'index.html').exists():
        logger.error(f'Client web introuvable: {config.CLIENT_DIR}')
        sys.exit(1)

    try:
        backend = create_backend(config.BACKEND)
    except Exception as err:
        logger.error(f'Impossible d\'initialiser le contrôle souris/clavier: {err}')
        sys.exit(1)

    log_startup(backend)

    try:
        # Pas de journal d'accès aiohttp : il écrirait les jetons (?token=..., ?pair=...) en clair
        web.run_app(create_app(backend), host=config.HOST, port=config.PORT, print=None, access_log=None)
    except OSError as err:
        logger.error(port_in_use_message(err))
        sys.exit(1)


def port_in_use_message(err):
    """Explication lisible quand le serveur ne peut pas écouter sur son port"""
    try:
        url = f'http://127.0.0.1:{config.PORT}/api/health'
        with urllib.request.urlopen(url, timeout=1) as response:
            other = json.load(response)
    except (OSError, ValueError):
        other = {}
    if other.get('app') == 'smartctrl':
        return (f"SmartCTRL {other.get('version', '')} tourne déjà sur le port {config.PORT} "
                "(icône violette de la zone de notification) : quittez-le d'abord, "
                "ou lancez celui-ci sur un autre port (variable PORT).")
    return (f'Le port {config.PORT} est déjà utilisé par un autre programme ({err.strerror}). '
            'Fermez-le, ou choisissez un autre port avec la variable PORT.')


if __name__ == '__main__':
    main()
