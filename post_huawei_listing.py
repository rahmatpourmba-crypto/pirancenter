# -*- coding: utf-8 -*-
import os
import shutil
import base64
import json
import urllib.request
from PIL import Image

ai_img = r"C:\Users\Admin\.gemini\antigravity\brain\cbf985c5-0073-4635-9c13-b65f4cadaaf5\huawei_flagship_showcase_1795984910083.jpg"
real_img1 = r"C:\Users\Admin\.gemini\antigravity\brain\cbf985c5-0073-4635-9c13-b65f4cadaaf5\.user_uploaded\media_1795984757461_3691e8e8.jpg"
real_img2 = r"C:\Users\Admin\.gemini\antigravity\brain\cbf985c5-0073-4635-9c13-b65f4cadaaf5\.user_uploaded\media_1795984770867_36e2c178.jpg"
real_img3 = r"C:\Users\Admin\.gemini\antigravity\brain\cbf985c5-0073-4635-9c13-b65f4cadaaf5\.user_uploaded\media_1795984784522_87227e9f.jpg"

artifact_img = r"C:\Users\Admin\.gemini\antigravity\brain\cbf985c5-0073-4635-9c13-b65f4cadaaf5\huawei_flagship_showcase.jpg"
shutil.copyfile(ai_img, artifact_img)

# 1. Copy to Downloads for user
downloads_dir = r"C:\Users\Admin\Downloads"
dl1 = os.path.join(downloads_dir, "گوشی_هواوی_پرچمدار_پیرانشهر.jpg")
dl2 = os.path.join(downloads_dir, "تبلیغ_موبایل_هواوی_تلگرام.jpg")
shutil.copyfile(ai_img, dl1)
shutil.copyfile(ai_img, dl2)
print("Copied AI commercial visual to Downloads successfully.")

# 2. Encode images
def encode_img(path, max_dim=850, quality=82):
    im = Image.open(path).convert("RGB")
    im.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
    tmp = path + ".tmp.jpg"
    im.save(tmp, "JPEG", quality=quality)
    with open(tmp, "rb") as f:
        b64 = "data:image/jpeg;base64," + base64.b64encode(f.read()).decode("utf-8")
    if os.path.exists(tmp):
        os.remove(tmp)
    return b64

b64_ai = encode_img(ai_img, 900, 85)
b64_real1 = encode_img(real_img1, 750, 80)
b64_real2 = encode_img(real_img2, 750, 80)
b64_real3 = encode_img(real_img3, 750, 80)

print(f"Sizes: AI={len(b64_ai)}, R1={len(b64_real1)}, R2={len(b64_real2)}, R3={len(b64_real3)}")

# 3. Post Listing to Website
url_api = "https://pirancenter.shahramsade87.workers.dev/api/listings"
headers = {
    "Content-Type": "application/json; charset=utf-8",
    "User-Agent": "Mozilla/5.0"
}

listing_data = {
    "title": "فروش گوشی‌های پرچمدار و خاص هواوی (سری Pura 70 و Mate 60 Pro با دوربین خارق‌العاده XMAGE)",
    "category": "کالای دیجیتال و موبایل",
    "neighborhood": "تحویل پیرانشهر و تحویل تمام ایران (ارسال سریع)",
    "price": 0,
    "priceFormatted": "توافقی (قیمت منصفانه مرزی)",
    "specs": "پرچمداران هواوی Pura 70 و Mate 60 Pro | دوربین انقلابی XMAGE با لنز متغیر و پریسکوپ | بدنه لوکس و مقاوم | رنگ‌های سفید صدفی، طلایی و مشکی مات | رجیستر شده با مهلت تست",
    "description": "فروش اختصاصی گوشی‌های سوپر پرچمدار و کمیاب هواوی سری Pura 70 و Mate 60 Pro با پیشرفته‌ترین تکنولوژی تصویربرداری XMAGE، بدنه ارگونومیک فوق‌العاده شیک، باتری با دوام بالا و شارژ فوق‌سریع. موجود در نسخه‌های سفید مرواریدی، شامپاینی لوکس و مشکی مات کربنی. موجود با بهترین قیمت مرزی و شرایط توافقی. امکان تحویل حضوری در پیرانشهر و ارسال تضمینی و فوری با تیپاکس/پست به سراسر ایران.",
    "phone": "09357958217",
    "whatsapp": "989357958217",
    "type": "property",
    "image": b64_ai,
    "images": [b64_ai, b64_real1, b64_real2, b64_real3],
    "urgent": True,
    "source": "ثبت مستقیم در پیران‌سنتر"
}

req = urllib.request.Request(url_api, data=json.dumps(listing_data).encode("utf-8"), headers=headers, method="POST")
with urllib.request.urlopen(req) as resp:
    res = json.loads(resp.read().decode("utf-8"))
    item_id = res.get("item", {}).get("id") or res.get("id")
    print(f"Registered Listing: status={resp.status}, success={res.get('success')}, id={item_id}")
