import os

base = r'C:\Users\Admin\Desktop\PiranCenter'

# 1. Add install prompt banner styles to styles.css
css_path = os.path.join(base, 'styles.css')
with open(css_path, 'r', encoding='utf-8') as f:
    css = f.read()

toast_css = """

/* Auto PWA Install Suggestion Banner */
.pwa-suggest-toast {
  position: fixed;
  bottom: 14px;
  left: 12px;
  right: 12px;
  max-width: 460px;
  margin: 0 auto;
  z-index: 999;
  background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
  color: #FFFFFF;
  border: 1px solid rgba(16, 185, 129, 0.45);
  border-radius: 14px;
  padding: 10px 12px;
  display: flex;
  align-items: center;
  gap: 10px;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.38);
  animation: pwaSlideUp 0.35s ease-out;
}

@keyframes pwaSlideUp {
  from { transform: translateY(30px); opacity: 0; }
  to { transform: translateY(0); opacity: 1; }
}

.pwa-suggest-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  flex-shrink: 0;
  object-fit: cover;
}

.pwa-suggest-text {
  flex: 1;
  min-width: 0;
}

.pwa-suggest-text strong {
  display: block;
  font-size: 0.82rem;
  font-weight: 800;
  color: #FFFFFF;
}

.pwa-suggest-text span {
  display: block;
  font-size: 0.72rem;
  color: #CBD5E1;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.pwa-suggest-btn {
  background: linear-gradient(135deg, #10B981 0%, #059669 100%);
  color: #FFFFFF;
  border: none;
  padding: 7px 12px;
  border-radius: 9px;
  font-size: 0.76rem;
  font-weight: 800;
  cursor: pointer;
  white-space: nowrap;
  flex-shrink: 0;
}

.pwa-suggest-close {
  background: rgba(255, 255, 255, 0.1);
  color: #CBD5E1;
  border: none;
  width: 24px;
  height: 24px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}
"""

if '.pwa-suggest-toast' not in css:
    css = css + toast_css.replace('\n', '\r\n')
    with open(css_path, 'w', encoding='utf-8') as f:
        f.write(css)
    print("Patched styles.css with .pwa-suggest-toast!")

# 2. Add auto-suggestion logic in app.js
app_path = os.path.join(base, 'app.js')
with open(app_path, 'r', encoding='utf-8') as f:
    js = f.read()

toast_js = """

// Auto-suggest Web App install while browsing (if not already installed or recently dismissed)
window.showPwaSuggestToast = function() {
  const isStandalone = window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone;
  if (isStandalone) return;
  const dismissedAt = Number(localStorage.getItem('piran_pwa_dismissed') || '0');
  if (Date.now() - dismissedAt < 24 * 60 * 60 * 1000) return;
  if (document.getElementById('piranInstallToast')) return;

  const toast = document.createElement('div');
  toast.id = 'piranInstallToast';
  toast.className = 'pwa-suggest-toast';
  toast.innerHTML = `
    <img src="/app_icon_512.png" alt="پیران‌سنتر" class="pwa-suggest-icon">
    <div class="pwa-suggest-text">
      <strong>نصب وب‌اپلیکیشن پیران‌سنتر</strong>
      <span>دسترسی سریع با آیکون اختصاصی روی صفحه گوشی</span>
    </div>
    <button type="button" class="pwa-suggest-btn" onclick="installPwaApp()">نصب فوری</button>
    <button type="button" class="pwa-suggest-close" onclick="dismissPwaSuggest()" aria-label="بستن">&times;</button>
  `;
  document.body.appendChild(toast);
};

window.dismissPwaSuggest = function() {
  localStorage.setItem('piran_pwa_dismissed', String(Date.now()));
  const el = document.getElementById('piranInstallToast');
  if (el) el.remove();
};

window.addEventListener('appinstalled', () => {
  const el = document.getElementById('piranInstallToast');
  if (el) el.remove();
});

window.addEventListener('load', () => {
  setTimeout(window.showPwaSuggestToast, 3500);
});
"""

if 'showPwaSuggestToast' not in js:
    js = js + toast_js.replace('\n', '\r\n')
    with open(app_path, 'w', encoding='utf-8') as f:
        f.write(js)
    print("Patched app.js with showPwaSuggestToast!")
