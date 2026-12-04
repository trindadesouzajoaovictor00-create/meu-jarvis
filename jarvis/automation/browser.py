from urllib.parse import urlparse
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

ALLOWED_HOSTS = {
    "google.com", "www.google.com", "wikipedia.org", "www.wikipedia.org",
    "developer.mozilla.org", "python.org", "www.python.org",
    "github.com", "www.github.com", "instagram.com", "www.instagram.com",
    "tiktok.com", "www.tiktok.com",
}

def inspect_public_page(url: str) -> dict:
    """Open a public HTTPS page in a disposable headless browser and return a short text extract."""
    parsed = urlparse(url)
    host = (parsed.hostname or '').lower()
    if parsed.scheme != 'https' or host not in ALLOWED_HOSTS:
        raise ValueError("Por segurança, só aceito HTTPS em domínios previamente autorizados.")
    if parsed.username or parsed.password or parsed.port:
        raise ValueError("URL com credenciais ou porta personalizada não é permitida.")
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            page = browser.new_page(java_script_enabled=True, viewport={'width': 1280, 'height': 800})
            def guard_request(route):
                target = urlparse(route.request.url)
                if target.scheme == 'https' and (target.hostname or '').lower() in ALLOWED_HOSTS:
                    route.continue_()
                else:
                    route.abort()
            page.route('**/*', guard_request)
            try:
                response = page.goto(url, wait_until='domcontentloaded', timeout=20000)
                if (urlparse(page.url).hostname or '').lower() not in ALLOWED_HOSTS:
                    raise ValueError('O site tentou redirecionar para um domínio não autorizado.')
                page.wait_for_timeout(1000)
                title = page.title()[:250]
                text = ' '.join(page.locator('body').inner_text(timeout=5000).split())[:6000]
                return {'ok': True, 'url': page.url, 'title': title, 'text': text,
                        'http_status': response.status if response else None,
                        "note": "Navegação pública somente para leitura. Nenhuma conta foi acessada ou mensagem enviada."}
            finally:
                browser.close()
    except PlaywrightTimeoutError:
        raise RuntimeError("A página demorou demais para responder.")
    except Exception as exc:
        if 'Executable doesn\'t exist' in str(exc) or 'browserType.launch' in str(exc):
            raise RuntimeError("O Chromium do Playwright ainda não foi instalado neste Codespace.") from exc
        raise RuntimeError("Não foi possível abrir a página no navegador remoto.") from exc
