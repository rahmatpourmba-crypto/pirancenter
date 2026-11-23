import re

# 1. Update index.html
with open(r"C:\Users\Admin\Desktop\PiranCenter\index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = html.replace("بانک ملی ایران / شتاب", "بانک کشاورزی ایران / شتاب")
html = html.replace("۶۰۳۷ ۹۹۷۵ ۱۲۳۴ ۵۶۷۸", "۶۰۳۷ ۷۰۱۶ ۱۶۹۳ ۹۵۵۶")
html = html.replace("مدیریت سامانه پیران‌سنتر", "عبدالباسط رحمت‌پور")

with open(r"C:\Users\Admin\Desktop\PiranCenter\index.html", "w", encoding="utf-8") as f:
    f.write(html)
print("index.html updated successfully!")

# 2. Update app.js
with open(r"C:\Users\Admin\Desktop\PiranCenter\app.js", "r", encoding="utf-8") as f:
    js = f.read()

js = js.replace('const cardNum = "6037997512345678";', 'const cardNum = "6037701616939556";')
js = js.replace('۶۰۳۷-۹۹۷۵-۱۲۳۴-۵۶۷۸\\nبانک ملی به نام مدیریت پیران‌سنتر', '۶۰۳۷-۷۰۱۶-۱۶۹۳-۹۵۵۶\\nبانک کشاورزی به نام عبدالباسط رحمت‌پور')
js = js.replace('۶۰۳۷-۹۹۷۵-۱۲۳۴-۵۶۷۸\nبانک ملی به نام مدیریت پیران‌سنتر', '۶۰۳۷-۷۰۱۶-۱۶۹۳-۹۵۵۶\nبانک کشاورزی به نام عبدالباسط رحمت‌پور')
js = js.replace('۶۰۳۷-۹۹۷۵-۱۲۳۴-۵۶۷۸', '۶۰۳۷-۷۰۱۶-۱۶۹۳-۹۵۵۶')
js = js.replace('989141441234', '989141688217')
js = js.replace('سلام مدیریت پیران‌سنتر', 'سلام آقای رحمت‌پور (مدیریت پیران‌سنتر)')

with open(r"C:\Users\Admin\Desktop\PiranCenter\app.js", "w", encoding="utf-8") as f:
    f.write(js)
print("app.js updated successfully!")
