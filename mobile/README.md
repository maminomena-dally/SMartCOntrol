# SmartCTRL pour Android

Application Android (Capacitor) : elle garde la liste des PC associés, **retrouve le
PC sur le Wi-Fi même si son adresse IP a changé**, puis ouvre la télécommande servie
par le PC (la même interface que dans le navigateur).

```
src/discovery.js   appairage, recherche du PC sur le réseau (sans Capacitor, testable avec Node)
src/app.js         écran d'accueil : liste des PC, scan du QR code
www/               page de l'application (www/app.js est généré par « npm run build »)
android/           projet Android généré par Capacitor
make_icons.py      icône et écran de démarrage, à partir du logo de python/smartctrl/icon.py
```

## Fonctionnement

1. **Ajouter un PC** : l'application scanne le QR code du PC (`/remote?pair=CODE`),
   l'échange contre un jeton (`POST /api/pair`) et retient l'identifiant permanent
   du PC (`server_id` de `/api/health`).
2. **Se connecter** : elle essaie la dernière adresse connue, puis, si le PC n'y
   répond plus, interroge `/api/health` sur tout le réseau local (/24) et reconnaît
   le PC à son `server_id` (quelques secondes au plus).
3. Elle ouvre `http://IP:PORT/remote?token=...` : la télécommande du PC.

Au lancement, l'application se connecte directement au dernier PC utilisé.
Le bouton retour d'Android ramène à la liste des PC.

## Construire l'APK

Prérequis : Node.js 24+ (exigé par Capacitor 9), JDK 21+ et le SDK Android (`ANDROID_HOME`).

```bash
cd mobile
npm ci
npm run sync                          # esbuild + copie dans le projet Android
cd android && ./gradlew assembleDebug # → app/build/outputs/apk/debug/app-debug.apk
```

La version de l'application est celle du serveur (`__version__` dans
`python/smartctrl/__init__.py`).

## Publication signée

À chaque tag `v*`, GitHub Actions construit l'APK et le joint à la release.
Pour que les mises à jour s'installent par-dessus l'ancienne version, l'APK doit
toujours être signé avec la même clé. Créez-la une seule fois et gardez-la en lieu sûr :

```bash
keytool -genkeypair -v -keystore smartctrl.keystore -alias smartctrl \
        -keyalg RSA -keysize 2048 -validity 10000
```

Puis ajoutez ces secrets au dépôt (Settings → Secrets and variables → Actions) :

| Secret | Valeur |
|---|---|
| `ANDROID_KEYSTORE_BASE64` | contenu de `smartctrl.keystore` en base64 (`base64 -w0 smartctrl.keystore`) |
| `ANDROID_KEYSTORE_PASSWORD` | mot de passe du keystore |
| `ANDROID_KEY_ALIAS` | `smartctrl` |
| `ANDROID_KEY_PASSWORD` | mot de passe de la clé |

Sans ces secrets, l'APK publié est signé avec une clé de débogage : il s'installe,
mais chaque nouvelle version demandera de désinstaller la précédente.
