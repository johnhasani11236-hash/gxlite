import webview

GX_BAR_JS = """
(function() {
    // 1. ADBLOCK: CSS per nascondere banner e annunci video istantaneamente
    if (!document.getElementById('gx-adblock-css')) {
        const style = document.createElement('style');
        style.id = 'gx-adblock-css';
        style.textContent = `
            /* Nasconde banner classici e sponsorizzati */
            ins.adsbygoogle, [id^="google_ads_"], [class*="ad-banner"], [class*="ad-container"],
            iframe[src*="doubleclick"], iframe[src*="googlesyndication"],
            /* Nasconde annunci su YouTube */
            ytd-ad-slot-renderer, ytd-banner-promo-renderer, #masthead-ad,
            .ytp-ad-module, .ytp-ad-overlay-container, ytd-promoted-sparkles-web-renderer {
                display: none !important;
            }
        `;
        document.documentElement.appendChild(style);
    }

    // 2. ADBLOCK: Blocca richieste verso domini pubblicitari e tracker
    const blockedDomains = [
        'doubleclick.net', 'googlesyndication.com', 'google-analytics.com',
        'adservice.google', 'taboola.com', 'outbrain.com', 'criteo.com', 'amazon-adsystem.com'
    ];
    const origFetch = window.fetch;
    window.fetch = function(resource, init) {
        const url = (typeof resource === 'string') ? resource : (resource && resource.url) || '';
        if (blockedDomains.some(d => url.includes(d))) {
            return Promise.reject(new Error('Blocked by GX AdBlock'));
        }
        return origFetch.apply(this, arguments);
    };

    // 3. ADBLOCK VIDEO: Accelera e clicca "Salta annuncio" in automatico
    setInterval(() => {
        const skipBtn = document.querySelector('.ytp-ad-skip-button, .ytp-ad-skip-button-modern, .ytp-skip-ad-button');
        if (skipBtn) skipBtn.click();
        const adShowing = document.querySelector('.ad-showing');
        const video = document.querySelector('video');
        if (adShowing && video && isFinite(video.duration)) {
            video.currentTime = video.duration;
        }
    }, 500);

    // 4. INTERFACCIA BARRA GX
    if (document.getElementById('gx-lite-bar')) return;

    const bar = document.createElement('div');
    bar.id = 'gx-lite-bar';
    bar.style.cssText = 'position:fixed;top:0;left:0;width:100%;height:42px;background:#16141c;border-bottom:2px solid #fa1e4e;display:flex;align-items:center;gap:8px;padding:0 12px;z-index:2147483647;box-sizing:border-box;font-family:sans-serif;';

    function makeBtn(text, action) {
        const b = document.createElement('button');
        b.textContent = text;
        b.style.cssText = 'background:#1d1a26;color:#fa1e4e;border:1px solid #fa1e4e;border-radius:4px;padding:4px 10px;cursor:pointer;font-weight:bold;font-size:12px;';
        b.onclick = action;
        return b;
    }

    bar.appendChild(makeBtn('◀', () => history.back()));
    bar.appendChild(makeBtn('▶', () => history.forward()));
    bar.appendChild(makeBtn('↻', () => location.reload()));
    bar.appendChild(makeBtn('🏠', () => location.href = 'https://duckduckgo.com'));
    bar.appendChild(makeBtn('YouTube', () => location.href = 'https://youtube.com'));
    bar.appendChild(makeBtn('Discord', () => location.href = 'https://discord.com'));
    bar.appendChild(makeBtn('Twitch', () => location.href = 'https://twitch.tv'));

    const input = document.createElement('input');
    input.type = 'text';
    input.value = location.href;
    input.style.cssText = 'flex:1;background:#0f0e13;color:#fff;border:1px solid #332e42;border-radius:4px;padding:5px 10px;font-size:13px;outline:none;';
    input.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            let val = input.value.trim();
            if (!val.startsWith('http')) {
                val = (val.includes('.') && !val.includes(' '))
                    ? 'https://' + val
                    : 'https://duckduckgo.com' + encodeURIComponent(val);
            }
            location.href = val;
        }
    });
    bar.appendChild(input);

    const badge = document.createElement('span');
    badge.textContent = '🛡️ AdBlock';
    badge.style.cssText = 'color:#00f0ff;font-size:12px;font-weight:bold;padding:0 6px;';
    bar.appendChild(badge);

    document.documentElement.style.paddingTop = '42px';
    document.documentElement.appendChild(bar);
})();
"""

def on_loaded(window):
    window.evaluate_js(GX_BAR_JS)

window = webview.create_window("GX Lite - Zero AI", "https://duckduckgo.com", width=1280, height=760, background_color="#0f0e13")
window.events.loaded += on_loaded
webview.start(private_mode=False)
