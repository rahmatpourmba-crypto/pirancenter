import base64

with open(r'C:\Users\Admin\Desktop\PiranCenter\header_banner.jpg', 'rb') as f:
    b64_banner = base64.b64encode(f.read()).decode('utf-8')
with open(r'C:\Users\Admin\Desktop\PiranCenter\header_banner_b64.txt', 'w', encoding='utf-8') as f:
    f.write(b64_banner)

with open(r'C:\Users\Admin\Desktop\PiranCenter\app_icon_512.png', 'rb') as f:
    b64_icon = base64.b64encode(f.read()).decode('utf-8')
with open(r'C:\Users\Admin\Desktop\PiranCenter\app_icon_b64.txt', 'w', encoding='utf-8') as f:
    f.write(b64_icon)

print("header_banner_b64:", len(b64_banner), "bytes")
print("app_icon_b64:", len(b64_icon), "bytes")
