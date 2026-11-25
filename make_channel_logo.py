import base64
from swap_banner_logo import render_pirancenter_logo

logo = render_pirancenter_logo(512)
# Composite on a clean dark/red-matched square or keep crisp PNG
out_path = r'C:\Users\Admin\Desktop\PiranCenter\pirancenter_logo_512.png'
logo.save(out_path, 'PNG')

with open(out_path, 'rb') as f:
    b64 = base64.b64encode(f.read()).decode('utf-8')
with open(r'C:\Users\Admin\Desktop\PiranCenter\channel_logo_b64.txt', 'w', encoding='utf-8') as f:
    f.write(b64)

print("Generated pirancenter_logo_512.png and channel_logo_b64.txt! B64 size:", len(b64))
