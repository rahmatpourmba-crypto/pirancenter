import os

base = r'C:\Users\Admin\Desktop\PiranCenter'

# 1. Patch worker_d1_full.js: add /sw.js and improve /manifest.json
worker_path = os.path.join(base, 'worker_d1_full.js')
with open(worker_path, 'r', encoding='utf-8') as f:
    w = f.read()

old_manifest = """    // ----------------- PWA MANIFEST -----------------
    if (url.pathname === '/manifest.json') {
      const manifest = {
        name: "پیران‌سنتر | ویترین همیشه بازِ بازار پیرانشهر",
        short_name: "پیران سنتر",
        start_url: "/","""

new_manifest = """    // ----------------- PWA SERVICE WORKER -----------------
    if (url.pathname === '/sw.js') {
      const swCode = `const CACHE_NAME = 'pirancenter-pwa-v1';
self.addEventListener('install', () => { self.skipWaiting(); });
self.addEventListener('activate', (e) => { e.waitUntil(clients.claim()); });
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET') return;
  e.respondWith(fetch(e.request).catch(() => caches.match(e.request)));
});`;
      return new Response(swCode, {
        headers: {
          'Content-Type': 'application/javascript; charset=utf-8',
          'Cache-Control': 'no-cache'
        }
      });
    }

    // ----------------- PWA MANIFEST -----------------
    if (url.pathname === '/manifest.json') {
      const manifest = {
        id: "/",
        name: "پیران‌سنتر | ویترین همیشه بازِ بازار پیرانشهر",
        short_name: "پیران‌سنتر",
        start_url: "/",
        scope: "/","""

if old_manifest in w:
    w = w.replace(old_manifest, new_manifest, 1)
elif old_manifest.replace('\n', '\r\n') in w:
    w = w.replace(old_manifest.replace('\n', '\r\n'), new_manifest.replace('\n', '\r\n'), 1)
else:
    raise RuntimeError("old_manifest not found in worker_d1_full.js")

with open(worker_path, 'w', encoding='utf-8') as f:
    f.write(w)
print("Patched worker_d1_full.js with /sw.js and enhanced manifest!")

# 2. Patch index.html: add Install WebApp button in .nav-actions
index_path = os.path.join(base, 'index.html')
with open(index_path, 'r', encoding='utf-8') as f:
    html = f.read()

target_nav = '<button class="btn-pay-nav" onclick="openModal(\'payModal\')">'
install_btn = """<button id="btnPwaInstall" class="btn-pwa-nav" onclick="installPwaApp()" title="نصب مستقیم به صورت وب‌اپلیکیشن روی گوشی">
          <i class="fas fa-mobile-alt"></i>
          <span>نصب وب‌اپ</span>
        </button>
        <button class="btn-pay-nav" onclick="openModal('payModal')">"""

assert target_nav in html, "target_nav not found in index.html"
if 'btnPwaInstall' not in html:
    html = html.replace(target_nav, install_btn, 1)
    with open(index_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print("Patched index.html with btnPwaInstall!")

# 3. Patch styles.css: style .btn-pwa-nav for desktop & mobile
css_path = os.path.join(base, 'styles.css')
with open(css_path, 'r', encoding='utf-8') as f:
    css = f.read()

pwa_css = """

/* PWA Install Button */
.btn-pwa-nav {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: linear-gradient(135deg, #059669 0%, #047857 100%);
  color: #FFFFFF;
  border: none;
  padding: 8px 13px;
  border-radius: 9px;
  font-size: 0.84rem;
  font-weight: 700;
  cursor: pointer;
  box-shadow: 0 3px 10px rgba(5, 150, 105, 0.3);
  transition: all 0.2s ease;
}

.btn-pwa-nav:hover {
  transform: translateY(-1px);
  box-shadow: 0 5px 14px rgba(5, 150, 105, 0.45);
}

@media (max-width: 768px) {
  .btn-pwa-nav {
    padding: 7px 9px;
    font-size: 0.75rem;
    gap: 4px;
  }
}

@media (max-width: 420px) {
  .btn-pwa-nav span {
    display: none;
  }
}
"""

if '.btn-pwa-nav' not in css:
    css = css + pwa_css.replace('\n', '\r\n')
    with open(css_path, 'w', encoding='utf-8') as f:
        f.write(css)
    print("Patched styles.css with .btn-pwa-nav!")

# 4. Patch app.js: register /sw.js, listen for beforeinstallprompt, and define installPwaApp()
app_path = os.path.join(base, 'app.js')
with open(app_path, 'r', encoding='utf-8') as f:
    js = f.read()

pwa_js = """

// PWA Service Worker & 1-Click Install Handler
window._deferredPwaPrompt = null;

if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js').catch(err => console.warn('SW reg:', err));
  });
}

window.addEventListener('beforeinstallprompt', (e) => {
  e.preventDefault();
  window._deferredPwaPrompt = e;
});

window.addEventListener('appinstalled', () => {
  window._deferredPwaPrompt = null;
  const btn = document.getElementById('btnPwaInstall');
  if (btn) btn.style.display = 'none';
});

window.addEventListener('DOMContentLoaded', () => {
  const isStandalone = window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone;
  if (isStandalone) {
    const btn = document.getElementById('btnPwaInstall');
    if (btn) btn.style.display = 'none';
  }
});

window.installPwaApp = async function() {
  if (window._deferredPwaPrompt) {
    window._deferredPwaPrompt.prompt();
    const { outcome } = await window._deferredPwaPrompt.userChoice;
    if (outcome === 'accepted') {
      window._deferredPwaPrompt = null;
    }
    return;
  }
  const ua = navigator.userAgent.toLowerCase();
  const isIos = /iphone|ipad|ipod/.test(ua);
  if (isIos) {
    alert('📲 راهنمای نصب در آیفون (iOS):\\n\\n۱. در پایین مرورگر سافاری روی آیکون اشتراک‌گذاری (مربع با فلش رو به بالا) بزنید.\\n۲. گزینه «Add to Home Screen» (افزودن به صفحه اصلی) را انتخاب و تایید کنید.\\n\\nاپلیکیشن پیران‌سنتر با آیکون رسمی روی صفحه گوشی شما نصب می‌شود!');
  } else {
    alert('📲 راهنمای نصب وب‌اپلیکیشن پیران‌سنتر:\\n\\n۱. روی منوی سه نقطه (⋮) در بالای مرورگر Chrome بزنید.\\n۲. گزینه «Install app» یا «Add to Home screen» (نصب برنامه / افزودن به صفحه اصلی) را انتخاب کنید.\\n\\n(نکته: اگر از داخل تلگرام یا اینستاگرام باز کرده‌اید، ابتدا گزینه Open in Chrome را بزنید.)');
  }
};
"""

if 'installPwaApp' not in js:
    js = js + pwa_js.replace('\n', '\r\n')
    with open(app_path, 'w', encoding='utf-8') as f:
        f.write(js)
    print("Patched app.js with PWA service worker & installPwaApp!")
