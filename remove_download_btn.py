import numpy as np
from PIL import Image, ImageDraw, ImageFilter

img = Image.open(r'C:\Users\Admin\Desktop\PiranCenter\header_banner.jpg').convert('RGB')
arr = np.array(img, dtype=np.float32)

# Erase green "دانلود اپلیکیشن" button: x in [308, 450], y in [209, 254]
x0, x1 = 308, 450
y0, y1 = 209, 254
slope = -0.315

out = arr.copy()
h, w, _ = arr.shape

for y in range(y0, y1):
    for x in range(x0, x1):
        t_back = 1.0
        while True:
            bx = int(round(x - t_back))
            by = int(round(y - slope * t_back))
            if bx < x0 or bx >= x1 or by < y0 or by >= y1:
                bx = max(0, min(w - 1, bx))
                by = max(0, min(h - 1, by))
                break
            t_back += 1.0

        t_fwd = 1.0
        while True:
            fx = int(round(x + t_fwd))
            fy = int(round(y + slope * t_fwd))
            if fx < x0 or fx >= x1 or fy < y0 or fy >= y1:
                fx = max(0, min(w - 1, fx))
                fy = max(0, min(h - 1, fy))
                break
            t_fwd += 1.0

        alpha = t_back / (t_back + t_fwd)
        out[y, x] = (1.0 - alpha) * arr[by, bx] + alpha * arr[fy, fx]

res_img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

mask = Image.new('L', img.size, 0)
draw = ImageDraw.Draw(mask)
draw.rectangle([x0 + 2, y0 + 2, x1 - 3, y1 - 3], fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(radius=1.5))

final_img = Image.composite(res_img, img, mask)
final_img.save(r'C:\Users\Admin\Desktop\PiranCenter\header_banner_v4.jpg', quality=95)
print("Saved header_banner_v4.jpg successfully!")
