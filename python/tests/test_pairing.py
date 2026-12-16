import asyncio

import pytest
from aiohttp import WSMsgType

from smartctrl import server
from smartctrl.pairing import Pairing, device_name
from test_server import run

ANDROID_UA = ('Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 '
              '(KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')


@pytest.fixture
def pairing(tmp_path):
    return Pairing(tmp_path / 'devices.json')


async def pair(client, code, previous=None):
    r = await client.post('/api/pair', json={'code': code, 'previous': previous},
                          headers={'User-Agent': ANDROID_UA})
    return r.status, await r.json()


def test_appairage_puis_connexion(pairing):
    result = {}

    async def scenario(client):
        status, body = await pair(client, pairing.new_code())
        assert status == 200
        assert body['name'] == 'Android · Chrome'
        token = result['token'] = body['token']

        async with client.ws_connect(f'/?token={token}') as ws:
            assert (await ws.receive_json())['type'] == 'connected'
        info = await (await client.get(f'/api/info?token={token}')).json()
        assert info['device'] == 'Android · Chrome'

    run(scenario, pairing=pairing)

    # Survit à un redémarrage : le fichier est relu, et le jeton n'y est pas en clair
    assert Pairing(pairing.path).find(result['token']) is not None
    assert result['token'] not in pairing.path.read_text(encoding='utf-8')


def test_code_invalide_ou_expire(pairing):
    async def scenario(client):
        assert (await pair(client, 'faux'))[0] == 403
        assert (await client.post('/api/pair', data='pas du json')).status == 400
        for body in ([1], {'code': 123}, {'code': {}}, {'code': 'x', 'previous': []}):
            assert (await client.post('/api/pair', json=body)).status == 400

        code = pairing.new_code()
        pairing._codes[code] = 0  # expiré
        assert (await pair(client, code))[0] == 403

    run(scenario, pairing=pairing)
    assert pairing.devices == []


def test_rescan_garde_le_meme_appareil(pairing):
    async def scenario(client):
        _, first = await pair(client, pairing.new_code())
        _, second = await pair(client, pairing.new_code(), previous=first['token'])
        assert len(pairing.devices) == 1
        assert pairing.find(first['token']) is None
        assert pairing.find(second['token']) is not None

    run(scenario, pairing=pairing)


def test_retirer_un_appareil_le_deconnecte(pairing):
    async def scenario(client):
        _, body = await pair(client, pairing.new_code())
        device_id = pairing.devices[0]['id']

        # La page du PC liste le téléphone
        assert 'Android · Chrome' in await (await client.get('/')).text()

        async with client.ws_connect(f"/?token={body['token']}") as ws:
            await ws.receive_json()
            r = await client.post(f'/devices/{device_id}/forget', allow_redirects=False)
            assert r.status == 303
            msg = await asyncio.wait_for(ws.receive(), 3)
            # Code reçu par le téléphone : 1008 = « ne plus réessayer, rescanner »
            assert (msg.type, msg.data) == (WSMsgType.CLOSE, 1008)

        async with client.ws_connect(f"/?token={body['token']}") as ws:
            await ws.receive()
            assert ws.close_code == 1008

    run(scenario, pairing=pairing)
    assert pairing.devices == []


def test_retrait_refuse_depuis_un_autre_site(pairing):
    async def scenario(client):
        await pair(client, pairing.new_code())
        device_id = pairing.devices[0]['id']
        r = await client.post(f'/devices/{device_id}/forget', allow_redirects=False,
                              headers={'Origin': 'http://site-malveillant.example'})
        assert r.status == 403

    run(scenario, pairing=pairing)
    assert len(pairing.devices) == 1


def test_qr_reserve_au_pc(monkeypatch):
    async def scenario(client):
        # Nom de domaine dans Host : tentative de « DNS rebinding »
        r = await client.get('/', headers={'Host': 'site-malveillant.example:5000'})
        assert r.status == 403
        assert 'data:image/png' not in await r.text()

        # Requête venant d'un autre appareil du réseau
        monkeypatch.setattr(server, 'is_local_request', lambda request: False)
        r = await client.get('/qr')
        assert r.status == 403
        assert 'data:image/png' not in await r.text()

    run(scenario)


def test_fichier_appareils_corrompu(tmp_path):
    path = tmp_path / 'devices.json'
    path.write_text('{pas du json', encoding='utf-8')
    assert Pairing(path).devices == []


@pytest.mark.parametrize('ua, name', [
    (ANDROID_UA, 'Android · Chrome'),
    ('Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 '
     '(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1', 'iPhone · Safari'),
    ('Mozilla/5.0 (Linux; Android 13; SAMSUNG SM-S911B) AppleWebKit/537.36 (KHTML, like Gecko) '
     'SamsungBrowser/23.0 Chrome/115.0.0.0 Mobile Safari/537.36', 'Android · Samsung Internet'),
    ('', 'Appareil'),
])
def test_nom_appareil(ua, name):
    assert device_name(ua) == name


def test_identifiant_du_pc_permanent(pairing):
    async def scenario(client):
        health = await (await client.get('/api/health')).json()
        assert health['server_id'] == pairing.server_id
        assert health['name']
        _, body = await pair(client, pairing.new_code())
        assert body['server_id'] == pairing.server_id

    run(scenario, pairing=pairing)
    assert Pairing(pairing.path).server_id == pairing.server_id


def test_cors_pour_l_application_android_seulement(pairing):
    async def scenario(client):
        app = {'Origin': 'http://localhost'}
        r = await client.options('/api/pair', headers={**app, 'Access-Control-Request-Method': 'POST'})
        assert r.status == 204
        assert r.headers['Access-Control-Allow-Origin'] == 'http://localhost'
        r = await client.get('/api/health', headers=app)
        assert r.headers['Access-Control-Allow-Origin'] == 'http://localhost'

        # Un autre site, ou une page hors de /api/, n'y a pas droit
        r = await client.get('/api/health', headers={'Origin': 'http://site-malveillant.example'})
        assert 'Access-Control-Allow-Origin' not in r.headers
        r = await client.get('/remote', headers=app)
        assert 'Access-Control-Allow-Origin' not in r.headers

    run(scenario, pairing=pairing)
