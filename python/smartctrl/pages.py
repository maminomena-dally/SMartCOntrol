"""
Pages HTML générées par le serveur (QR code, erreurs)
"""

from html import escape

BASE_STYLE = """
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    background: __BACKGROUND__;
    color: white;
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 100vh;
    padding: 20px;
    text-align: center;
  }
  .container {
    padding: 40px;
    background: rgba(255, 255, 255, 0.1);
    backdrop-filter: blur(10px);
    border-radius: 20px;
  }
"""

PURPLE = 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
RED = 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)'


def _document(title, style, body):
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{escape(title)}</title>
  <style>{style}</style>
</head>
<body>
{body}
</body>
</html>"""


def message_page(title, heading, message, background=PURPLE, with_button=True):
    """Page simple : titre + message (+ bouton retour)"""
    style = BASE_STYLE.replace('__BACKGROUND__', background) + """
  h1 { font-size: 3rem; margin-bottom: 20px; }
  p { font-size: 1.2rem; margin-bottom: 30px; }
  button {
    padding: 12px 30px;
    font-size: 1rem;
    background: white;
    color: #667eea;
    border: none;
    border-radius: 10px;
    cursor: pointer;
    font-weight: bold;
  }
"""
    button = (
        '<button onclick="window.location.href=\'/\'">Retour à l\'accueil</button>'
        if with_button else ''
    )
    body = f"""<div class="container">
  <h1>{escape(heading)}</h1>
  <p>{message}</p>
  {button}
</div>"""
    return _document(title, style, body)


def qr_page(qr_data_uri, address):
    """Page d'accueil avec le QR code d'appairage"""
    style = BASE_STYLE.replace('__BACKGROUND__', PURPLE) + """
  .container {
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
    animation: fadeIn 0.5s ease-in;
  }
  @keyframes fadeIn {
    from { opacity: 0; transform: translateY(20px); }
    to { opacity: 1; transform: translateY(0); }
  }
  h1 {
    font-size: 2.5rem;
    margin-bottom: 10px;
    text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
  }
  .subtitle { font-size: 1.2rem; opacity: 0.9; margin-bottom: 30px; }
  .qr-container {
    background: white;
    padding: 20px;
    border-radius: 15px;
    display: inline-block;
    margin-bottom: 30px;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
    animation: pulse 2s infinite;
  }
  @keyframes pulse {
    0%, 100% { transform: scale(1); }
    50% { transform: scale(1.02); }
  }
  .qr-code { display: block; width: min(400px, 70vw); height: auto; image-rendering: pixelated; }
  .instructions { font-size: 1.1rem; line-height: 1.8; opacity: 0.95; margin-bottom: 20px; }
  .status {
    display: inline-block;
    padding: 8px 16px;
    background: #10b981;
    border-radius: 20px;
    font-weight: bold;
    margin-top: 20px;
    animation: blink 2s infinite;
  }
  @keyframes blink {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.7; }
  }
  .info {
    margin-top: 30px;
    padding: 20px;
    background: rgba(255, 255, 255, 0.05);
    border-radius: 10px;
    font-size: 0.9rem;
    text-align: left;
  }
  .info-item { margin: 8px 0; display: flex; justify-content: space-between; align-items: center; gap: 12px; }
  .info-label { font-weight: bold; opacity: 0.8; }
  .info-value {
    font-family: monospace;
    background: rgba(0, 0, 0, 0.2);
    padding: 4px 8px;
    border-radius: 4px;
  }
"""
    body = f"""<div class="container">
  <h1>SmartCTRL</h1>
  <p class="subtitle">Transformez votre smartphone en télécommande</p>

  <div class="qr-container">
    <img src="{qr_data_uri}" alt="QR Code" class="qr-code">
  </div>

  <div class="instructions">
    <strong>Scannez ce QR code</strong> avec votre smartphone<br>
    L'interface de contrôle s'ouvrira automatiquement<br>
    Glissez votre doigt pour contrôler la souris
  </div>

  <div class="status">● SERVEUR ACTIF</div>

  <div class="info">
    <div class="info-item">
      <span class="info-label">Adresse locale:</span>
      <span class="info-value">{escape(address)}</span>
    </div>
  </div>
</div>"""
    return _document('SmartCTRL - Pairing', style, body)
