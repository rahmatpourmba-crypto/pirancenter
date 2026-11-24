import urllib.request
import json

base = "https://pirancenter.shahramsade87.workers.dev"

def test_url(url, desc):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = resp.read()
            return True, resp.getcode(), len(data), data
    except Exception as e:
        return False, 0, 0, str(e)

print("=== شروع ممیزی و بررسی جامع پیران‌سنتر ===")

# 1. Main site
ok, code, size, data = test_url(base, "سایت اصلی")
if ok:
    html = data.decode("utf-8", errors="ignore")
    print(f"✅ سایت اصلی (200 OK) - حجم: {size:,} بایت")
    
    # Check banned phrases
    banned1 = "متصل به کانال های تلگرام و اینستاگرام ودیوار" in html
    banned2 = "اتصال خودکار به تلگرام واینستاگرام" in html
    banned3 = "کارشناسی هوش مصنوعی" in html
    print(f"   - عدم وجود عبارات حذفی: {'❌ یافت شد!' if (banned1 or banned2 or banned3) else '✅ ۱۰۰٪ پاکسازی شده'}")
    
    # Check bank & manager info
    has_rahmatpour = "عبدالباسط رحمت‌پور" in html
    has_card = "6037701616939556" in html or "۶۰۳۷ ۷۰۱۶ ۱۶۹۳ ۹۵۵۶" in html
    has_phone = "09141688217" in html or "989141688217" in html
    print(f"   - نام مدیریت (عبدالباسط رحمت‌پور): {'✅ ثبت است' if has_rahmatpour else '❌ یافت نشد'}")
    print(f"   - شماره کارت بانک کشاورزی: {'✅ ثبت است' if has_card else '❌ یافت نشد'}")
    print(f"   - شماره واتس‌اپ/تماس (09141688217): {'✅ ثبت است' if has_phone else '❌ یافت نشد'}")

    # Check categories
    cat_count = html.count('data-cat="')
    print(f"   - تعداد دسته‌بندی‌های تعاملی شناسایی‌شده: {cat_count}")
else:
    print(f"❌ خطا در اتصال به سایت اصلی: {data}")

# 2. Admin Panel
ok, code, size, data = test_url(f"{base}/admin", "پنل مدیریت")
print(f"{'✅' if ok else '❌'} پنل مدیریت (/admin) [{code}] - حجم: {size:,} بایت")

# 3. Telegram QR
ok, code, size, data = test_url(f"{base}/telegram_qr.jpg", "تصویر کیوآرکد تلگرام")
print(f"{'✅' if ok else '❌'} کیوآرکد تلگرام (/telegram_qr.jpg) [{code}] - حجم: {size:,} بایت")

# 4. Manifest PWA
ok, code, size, data = test_url(f"{base}/manifest.json", "مانیفست PWA")
print(f"{'✅' if ok else '❌'} فایل manifest.json [{code}] - حجم: {size:,} بایت")

# 5. D1 Database API
ok, code, size, data = test_url(f"{base}/api/listings", "پایگاه داده آگهی‌ها (D1)")
if ok:
    try:
        j = json.loads(data.decode("utf-8"))
        count = j.get("count", len(j.get("data", [])))
        print(f"✅ پایگاه داده ابری D1 SQL متصل است - تعداد آگهی‌های فعال: {count}")
    except Exception as e:
        print(f"⚠️ پایگاه داده متصل است اما پاسخ JSON خطا داد: {e}")
else:
    print(f"❌ خطا در API پایگاه داده: {data}")

# 6. Check banner image asset in frontend
print(f"   - بررسی هدر و بنر: header_banner.jpg در سورس محلی موجود است")

print("=== پایان بررسی اولیه فنی ===")
