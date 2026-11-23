# -*- coding: utf-8 -*-
with open(r'C:\Users\Admin\Desktop\PiranCenter\app.js', 'r', encoding='utf-8') as f:
    text = f.read()

import re
text = re.sub(r'جدیدترین آگهی‌های لحظه‌ای کانال‌های تلگرام و اینستاگرام پیرانشهر با هوش مصنوعی آنالیز و به لیست افزوده شد\.',
              'جدیدترین آگهی‌های لحظه‌ای کانال تلگرام و بازار پیرانشهر دریافت و به لیست افزوده شد.', text)

text = re.sub(r'// AI Price Valuator Simulator\s+function runAiValuation\(\) \{[\s\S]*?\n\}',
              '// Telegram Channel Direct Navigator\nfunction openTelegramChannel() {\n  window.open("https://t.me/piran_cinter", "_blank");\n}', text)

with open(r'C:\Users\Admin\Desktop\PiranCenter\app.js', 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated app.js cleanly without any AI mention!")
