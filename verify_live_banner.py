import urllib.request

base = "https://pirancenter.shahramsade87.workers.dev"

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=12) as r:
        return r.getcode(), r.read()

code, html_bytes = fetch(base)
html = html_bytes.decode("utf-8", errors="ignore")
print(f"Main site [{code}]: {len(html_bytes)} bytes")
print("Has hero-banner-wrap:", "hero-banner-wrap" in html)
print("Has /header_banner.jpg:", "/header_banner.jpg" in html)
print("Has banned phrases:", any(p in html for p in [
    "متصل به کانال های تلگرام و اینستاگرام ودیوار",
    "اتصال خودکار به تلگرام واینستاگرام",
    "کارشناسی هوش مصنوعی"
]))

c_banner, b_banner = fetch(f"{base}/header_banner.jpg")
print(f"/header_banner.jpg [{c_banner}]: {len(b_banner)} bytes, JPEG={b_banner[:2] == b'\\xff\\xd8'}")

c_icon, b_icon = fetch(f"{base}/app_icon_512.png")
print(f"/app_icon_512.png [{c_icon}]: {len(b_icon)} bytes, PNG={b_icon[:4] == b'\\x89PNG'}")

c_qr, b_qr = fetch(f"{base}/telegram_qr.jpg")
print(f"/telegram_qr.jpg [{c_qr}]: {len(b_qr)} bytes, JPEG={b_qr[:2] == b'\\xff\\xd8'}")
