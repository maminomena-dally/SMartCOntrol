"""
Pages HTML générées par le serveur (QR code, erreurs)

Fond uni et couleurs alignés sur le client (client/css/variables.css).
Polices système uniquement : les pages doivent s'afficher sans Internet.
"""

from html import escape

BASE_STYLE = """
  :root {
    --bg: #0f172a;
    --surface: #1e293b;
    --border: #334155;
    --primary: #6366f1;
    --primary-dark: #4f46e5;
    --success: #10b981;
    --error: #ef4444;
    --text: #f8fafc;
    --text-secondary: #cbd5e1;
    --text-muted: #94a3b8;
    --font-sans: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Ubuntu,
                 'Helvetica Neue', sans-serif;
    --font-mono: 'SF Mono', 'Cascadia Code', Consolas, 'Roboto Mono', monospace;
  }
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html { color-scheme: dark; }
  body {
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 32px 16px;
    background: var(--bg);
    color: var(--text);
    font-family: var(--font-sans);
    line-height: 1.5;
    -webkit-font-smoothing: antialiased;
  }
  .brand {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    font-weight: 700;
    font-size: 1.125rem;
    letter-spacing: -0.01em;
  }
  .logo {
    display: grid;
    place-items: center;
    width: 36px;
    height: 36px;
    border-radius: 10px;
    background: var(--primary);
  }
  .logo svg { width: 20px; height: 20px; }
"""

LOGO_SVG = """<span class="logo" aria-hidden="true">
  <svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
    <rect x="6" y="2" width="12" height="20" rx="3"/>
    <path d="M10 18h4"/>
    <path d="M12 6.5v5"/>
  </svg>
</span>"""

ICONS = {
    'info': '<path d="M12 8v4M12 16h.01"/><circle cx="12" cy="12" r="9"/>',
    'error': '<path d="M15 9l-6 6M9 9l6 6"/><circle cx="12" cy="12" r="9"/>',
}


def _document(title, style, body):
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#0f172a">
  <title>{escape(title)}</title>
  <style>{BASE_STYLE}{style}</style>
</head>
<body>
{body}
</body>
</html>"""


def message_page(title, heading, message, tone='info', with_button=True):
    """Page simple : icône + titre + message (+ bouton retour). tone : info | error"""
    color = 'var(--error)' if tone == 'error' else 'var(--primary)'
    style = f"""
  .card {{
    width: 100%;
    max-width: 420px;
    padding: 40px 32px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 20px;
    text-align: center;
  }}
  .icon {{
    display: grid;
    place-items: center;
    width: 56px;
    height: 56px;
    margin: 0 auto 20px;
    border-radius: 16px;
    background: color-mix(in srgb, {color} 15%, transparent);
    color: {color};
  }}
  .icon svg {{ width: 28px; height: 28px; }}
  h1 {{ font-size: 1.5rem; letter-spacing: -0.02em; margin-bottom: 8px; }}
  p {{ color: var(--text-secondary); }}
  a.button {{
    display: inline-block;
    margin-top: 28px;
    padding: 12px 24px;
    border-radius: 10px;
    background: var(--primary);
    color: #fff;
    font-weight: 600;
    text-decoration: none;
    transition: background 150ms ease;
  }}
  a.button:hover {{ background: var(--primary-dark); }}
  a.button:focus-visible {{ outline: 2px solid var(--text); outline-offset: 3px; }}
"""
    icon = ICONS.get(tone, ICONS['info'])
    button = '<a class="button" href="/">Retour à l\'accueil</a>' if with_button else ''
    body = f"""<main class="card">
  <div class="icon" aria-hidden="true">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">{icon}</svg>
  </div>
  <h1>{escape(heading)}</h1>
  <p>{message}</p>
  {button}
</main>"""
    return _document(title, style, body)


def qr_page(qr_data_uri, address):
    """Page d'accueil avec le QR code d'appairage"""
    style = """
  .layout {
    width: 100%;
    max-width: 960px;
    display: grid;
    grid-template-columns: 1fr auto;
    align-items: center;
    gap: 64px;
  }
  h1 {
    margin: 28px 0 12px;
    font-size: clamp(1.75rem, 3.5vw, 2.5rem);
    line-height: 1.15;
    letter-spacing: -0.03em;
  }
  .lead { color: var(--text-secondary); font-size: 1.0625rem; max-width: 34ch; }
  .steps { list-style: none; margin-top: 36px; display: grid; gap: 20px; }
  .steps li { display: flex; gap: 16px; align-items: flex-start; }
  .num {
    flex: none;
    display: grid;
    place-items: center;
    width: 32px;
    height: 32px;
    border-radius: 50%;
    border: 1px solid var(--border);
    color: var(--primary);
    font-weight: 700;
    font-size: 0.875rem;
  }
  .steps strong { display: block; font-weight: 600; }
  .steps span.hint { color: var(--text-muted); font-size: 0.9375rem; }

  .qr-card {
    width: 360px;
    padding: 28px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 24px;
  }
  .qr-frame {
    padding: 16px;
    background: #fff;
    border-radius: 16px;
  }
  .qr-frame img {
    display: block;
    width: 100%;
    height: auto;
    image-rendering: pixelated;
  }
  .status {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-top: 20px;
    font-size: 0.9375rem;
    font-weight: 600;
  }
  .dot {
    position: relative;
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: var(--success);
  }
  .dot::after {
    content: '';
    position: absolute;
    inset: 0;
    border-radius: 50%;
    background: var(--success);
    animation: ping 2s ease-out infinite;
  }
  @keyframes ping {
    from { transform: scale(1); opacity: 0.6; }
    to { transform: scale(2.6); opacity: 0; }
  }
  .address {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    margin-top: 16px;
    padding-top: 16px;
    border-top: 1px solid var(--border);
    font-size: 0.875rem;
    color: var(--text-muted);
    white-space: nowrap;
  }
  .address code {
    font-family: var(--font-mono);
    color: var(--text-secondary);
    font-size: 0.875rem;
  }

  @media (max-width: 760px) {
    .layout { grid-template-columns: 1fr; gap: 40px; justify-items: center; }
    .intro { width: 100%; max-width: 360px; }
    .qr-card { width: 100%; max-width: 360px; order: -1; }
    h1 { margin-top: 20px; }
  }
  @media (prefers-reduced-motion: reduce) {
    .dot::after { animation: none; }
  }
"""
    body = f"""<main class="layout">
  <section class="intro">
    <div class="brand">{LOGO_SVG}SmartCTRL</div>
    <h1>Contrôlez ce PC depuis votre téléphone</h1>
    <p class="lead">Votre smartphone devient une souris et un clavier sans fil.</p>
    <ol class="steps">
      <li>
        <span class="num">1</span>
        <div>
          <strong>Connectez le téléphone au même Wi-Fi</strong>
          <span class="hint">Aucune connexion Internet n'est nécessaire.</span>
        </div>
      </li>
      <li>
        <span class="num">2</span>
        <div>
          <strong>Scannez le QR code</strong>
          <span class="hint">Avec l'appareil photo du téléphone.</span>
        </div>
      </li>
      <li>
        <span class="num">3</span>
        <div>
          <strong>Glissez le doigt pour déplacer la souris</strong>
          <span class="hint">Touchez pour cliquer, ouvrez le clavier pour écrire.</span>
        </div>
      </li>
    </ol>
  </section>

  <section class="qr-card" aria-label="QR code d'appairage">
    <div class="qr-frame">
      <img src="{qr_data_uri}" alt="QR code à scanner avec le téléphone">
    </div>
    <div class="status"><span class="dot" aria-hidden="true"></span>Serveur actif</div>
    <div class="address">
      <span>Adresse locale</span>
      <code>{escape(address)}</code>
    </div>
  </section>
</main>"""
    return _document('SmartCTRL', style, body)
