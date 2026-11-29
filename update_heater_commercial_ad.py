# -*- coding: utf-8 -*-
import os
import shutil
import base64
import json
import urllib.request
from PIL import Image

ai_img_path = r"C:\Users\Admin\.gemini\antigravity\brain\cbf985c5-0073-4635-9c13-b65f4cadaaf5\portable_heater_cylinder_showcase_1795983761174.jpg"
real_img_path = r"C:\Users\Admin\.gemini\antigravity\brain\cbf985c5-0073-4635-9c13-b65f4cadaaf5\.user_uploaded\media_1795979663768_915b6760.jpg"
showcase_path = r"C:\Users\Admin\.gemini\antigravity\brain\cbf985c5-0073-4635-9c13-b65f4cadaaf5\heater_commercial_showcase.jpg"

# 1. Copy to artifact path
shutil.copyfile(ai_img_path, showcase_path)

# 2. Copy to Downloads for user
downloads_dir = r"C:\Users\Admin\Downloads"
dl_ad1 = os.path.join(downloads_dir, "بخاری_هیتر_وارداتی_پیرانشهر.jpg")
dl_ad2 = os.path.join(downloads_dir, "تبلیغ_بخاری_کپسول_تلگرام.jpg")
shutil.copyfile(ai_img_path, dl_ad1)
shutil.copyfile(ai_img_path, dl_ad2)
print("Copied to Downloads successfully.")

# 3. Prepare Base64 versions
# AI showcase as primary image (resized to max 900)
im_ai = Image.open(ai_img_path).convert("RGB")
im_ai.thumbnail((900, 900), Image.Resampling.LANCZOS)
tmp_ai = ai_img_path + ".thumb.jpg"
im_ai.save(tmp_ai, "JPEG", quality=86)
with open(tmp_ai, "rb") as f:
    b64_ai = "data:image/jpeg;base64," + base64.b64encode(f.read()).decode("utf-8")
os.remove(tmp_ai)

# Real street photo as secondary image
im_real = Image.open(real_img_path).convert("RGB")
im_real.thumbnail((800, 800), Image.Resampling.LANCZOS)
tmp_real = real_img_path + ".real.jpg"
im_real.save(tmp_real, "JPEG", quality=82)
with open(tmp_real, "rb") as f:
    b64_real = "data:image/jpeg;base64," + base64.b64encode(f.read()).decode("utf-8")
os.remove(tmp_real)

# Real close-up crop as third image
w, h = im_real.size
crop_box = (int(w * 0.05), int(h * 0.28), int(w * 0.85), int(h * 0.72))
im_crop = im_real.crop(crop_box)
im_crop.thumbnail((800, 800), Image.Resampling.LANCZOS)
tmp_crop = real_img_path + ".crop.jpg"
im_crop.save(tmp_crop, "JPEG", quality=82)
with open(tmp_crop, "rb") as f:
    b64_crop = "data:image/jpeg;base64," + base64.b64encode(f.read()).decode("utf-8")
os.remove(tmp_crop)

print(f"Base64 sizes - AI: {len(b64_ai)}, Real: {len(b64_real)}, Crop: {len(b64_crop)}")

# 4. Update the listing in D1 database via /api/listings/update
url_update = "https://pirancenter.shahramsade87.workers.dev/api/listings/update"
headers = {
    "Content-Type": "application/json; charset=utf-8",
    "User-Agent": "Mozilla/5.0"
}

update_payload = {
    "authCode": "piran1403",
    "id": "p_1795979803169",
    "title": "بخاری و هیترهای وارداتی اصل مرزی (فوق‌العاده کم‌مصرف و گرمایش عالی)",
    "category": "استوک و معاوضه",
    "neighborhood": "پیرانشهر (بازارچه و مرکز شهر - ارسال سراسری)",
    "price": 0,
    "priceFormatted": "توافقی (قیمت منصفانه)",
    "specs": "وارداتی مرزی ژاپن/کره | فوق‌العاده کم‌مصرف و پربازده | مناسب منازل، باغ، مغازه، کارگاه و سفر | سیستم ایمنی استاندارد",
    "description": "فروش انواع بخاری و هیترهای پرتابل نفتی/گازی وارداتی مرزی با بازدهی حرارتی فوق‌العاده، بسیار کم‌مصرف، سبک و مقرون‌به‌صرفه به همراه کپسول‌های گاز مسافرتی و شعله‌های پرقدرت. مناسب برای مصارف خانگی، مغازه، ویلا، باغ، کارگاه و کمپینگ. دارای سیستم ایمنی قطع خودکار. موجود با قیمت استثنایی و کاملاً توافقی. موقعیت: پیرانشهر (تحویل حضوری بازارچه و ارسال سریع به سراسر ایران).",
    "phone": "09357958217",
    "whatsapp": "989357958217",
    "image": b64_ai,
    "images": [b64_ai, b64_real, b64_crop],
    "urgent": 1
}

req = urllib.request.Request(url_update, data=json.dumps(update_payload).encode("utf-8"), headers=headers, method="POST")
with urllib.request.urlopen(req) as resp:
    res = json.loads(resp.read().decode("utf-8"))
    print(f"Update response: status={resp.status}, body={res}")
