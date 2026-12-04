import asyncio

import pytest
from aiohttp.test_utils import TestClient, TestServer

from conftest import TOKEN, FakeBackend
from smartctrl import server


def run(scenario, backend=None):
    """Lance un scénario async contre une instance du serveur"""
    backend = backend or FakeBackend()

    async def main():
        async with TestClient(TestServer(server.create_app(backend))) as client:
            await scenario(client)

    asyncio.run(main())
    return backend


# --- HTTP ---------------------------------------------------------------------

@pytest.mark.parametrize('path', ['/', '/qr'])
def test_page_qr(path):
    async def scenario(client):
        r = await client.get(path)
        assert r.status == 200
        assert 'data:image/png;base64' in await r.text()
    run(scenario)


def test_remote_token():
    async def scenario(client):
        assert (await client.get('/remote')).status == 401
        assert (await client.get('/remote?token=faux')).status == 403
        r = await client.get(f'/remote?token={TOKEN}')
        assert r.status == 200
        assert '/js/app.js' in await r.text()
    run(scenario)


def test_api():
    async def scenario(client):
        health = await (await client.get('/api/health')).json()
        assert health['app'] == 'smartctrl'
        assert (await client.get('/api/info')).status == 401
        info = await (await client.get(f'/api/info?token={TOKEN}')).json()
        assert info['backend'] == 'fake'
    run(scenario)


@pytest.mark.parametrize('path', [
    '/index.html', '/manifest.json', '/service-worker.js', '/css/style.css', '/js/app.js',
])
def test_fichiers_client(path):
    async def scenario(client):
        assert (await client.get(path)).status == 200
    run(scenario)


@pytest.mark.parametrize('path', ['/inexistant', '/../server/server.js', '/js/../../README.md'])
def test_404_et_traversal(path):
    async def scenario(client):
        assert (await client.get(path)).status in (403, 404)
    run(scenario)


# --- WebSocket ----------------------------------------------------------------

def test_ws_token_refuse():
    async def scenario(client):
        async with client.ws_connect('/?token=faux') as ws:
            await ws.receive()
            assert ws.close_code == 1008
    run(scenario)


def test_ws_commandes():
    async def scenario(client):
        async with client.ws_connect(f'/?token={TOKEN}') as ws:
            assert (await ws.receive_json())['type'] == 'connected'
            await ws.send_json({'type': 'mouse_move', 'dx': 5, 'dy': -5})
            await ws.send_json({'type': 'click', 'button': 'left'})
            await ws.send_json({'type': 'ping'})
            assert (await ws.receive_json())['type'] == 'pong'
            await ws.send_json({'type': 'inconnue'})
            assert (await ws.receive_json())['type'] == 'error'
            await ws.send_str('pas du json')
            assert (await ws.receive_json())['type'] == 'error'

    backend = run(scenario)
    assert [c['type'] for c in backend.commands] == ['mouse_move', 'click']


def test_ws_avertissement_relaye():
    async def scenario(client):
        async with client.ws_connect(f'/?token={TOKEN}') as ws:
            await ws.receive_json()
            await ws.send_json({'type': 'mouse_move', 'dx': 1, 'dy': 1})
            message = await asyncio.wait_for(ws.receive_json(), 3)
            assert message == {'type': 'warning', 'message': 'bloqué'}
    run(scenario, FakeBackend(warning='bloqué'))


def test_backend_ferme_a_l_arret():
    async def scenario(client):
        pass
    assert run(scenario).closed
