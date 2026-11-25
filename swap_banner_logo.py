import numpy as np
from PIL import Image, ImageDraw, ImageFilter

def render_pirancenter_logo(size=172):
    S = 4  # 4x supersampling for crisp anti-aliasing
    W = 512 * S
    img = Image.new('RGBA', (W, W), (0, 0, 0, 0))

    # 1. Create diagonal red gradient (#C53030 -> #8E1F1F)
    y_idx, x_idx = np.mgrid[0:W, 0:W]
    t = (x_idx + y_idx) / (2.0 * W)
    r = (197 * (1 - t) + 142 * t).astype(np.uint8)
    g = (48 * (1 - t) + 31 * t).astype(np.uint8)
    b = (48 * (1 - t) + 31 * t).astype(np.uint8)
    a = np.full((W, W), 255, dtype=np.uint8)
    grad = Image.fromarray(np.stack([r, g, b, a], axis=-1), 'RGBA')

    # Mask for rounded rect (24, 24, 488, 488), rx=110
    badge_mask = Image.new('L', (W, W), 0)
    md = ImageDraw.Draw(badge_mask)
    md.rounded_rectangle([24*S, 24*S, 488*S, 488*S], radius=110*S, fill=255)

    # Subtle drop shadow
    shadow = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([24*S, 32*S, 488*S, 496*S], radius=110*S, fill=(0, 0, 0, 120))
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=14*S))
    img = Image.alpha_composite(img, shadow)

    badge = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    badge.paste(grad, (0, 0), badge_mask)
    img = Image.alpha_composite(img, badge)

    draw = ImageDraw.Draw(img)

    # 2. Inner border (36, 36, 476, 476), rx=98
    draw.rounded_rectangle([36*S, 36*S, 476*S, 476*S], radius=98*S, outline=(255, 255, 255, 42), width=4*S)

    # 3. Chimney (320,175 -> 320,130 -> 350,130 -> 350,200)
    pts_chim = [(320*S, 175*S), (320*S, 130*S), (350*S, 130*S), (350*S, 200*S)]
    draw.line(pts_chim, fill=(255, 255, 255, 255), width=20*S, joint='curve')
    for px, py in pts_chim:
        draw.ellipse([px-10*S, py-10*S, px+10*S, py+10*S], fill=(255, 255, 255, 255))

    # 4. House Roof (140,220 -> 256,120 -> 372,220)
    pts_roof = [(140*S, 220*S), (256*S, 120*S), (372*S, 220*S)]
    draw.line(pts_roof, fill=(255, 255, 255, 255), width=28*S, joint='curve')
    for px, py in pts_roof:
        draw.ellipse([px-14*S, py-14*S, px+14*S, py+14*S], fill=(255, 255, 255, 255))

    # 5. Car Silhouette (smooth cubic bezier approximation)
    def cubic(p0, p1, p2, p3, steps=24):
        res = []
        for i in range(steps + 1):
            u = i / steps
            v = 1 - u
            x = v**3*p0[0] + 3*v**2*u*p1[0] + 3*v*u**2*p2[0] + u**3*p3[0]
            y = v**3*p0[1] + 3*v**2*u*p1[1] + 3*v*u**2*p2[1] + u**3*p3[1]
            res.append((x*S, y*S))
        return res

    car_pts = []
    car_pts += cubic((150, 330), (170, 300), (210, 260), (256, 260))
    car_pts += cubic((256, 260), (302, 260), (342, 300), (362, 330))
    car_pts.append((375*S, 350*S))
    car_pts += cubic((375, 350), (380, 360), (372, 370), (360, 370), 8)
    car_pts.append((152*S, 370*S))
    car_pts += cubic((152, 370), (140, 370), (132, 360), (137, 350), 8)
    draw.polygon(car_pts, fill=(255, 255, 255, 255))

    # 6. Car Windshield Cutout
    wind_pts = []
    wind_pts += cubic((190, 325), (205, 295), (230, 280), (256, 280))
    wind_pts += cubic((256, 280), (282, 280), (307, 295), (322, 325))
    draw.polygon(wind_pts, fill=(166, 38, 38, 255))

    # 7. Wheels
    for cx, cy in [(190, 365), (322, 365)]:
        draw.ellipse([(cx-30)*S, (cy-30)*S, (cx+30)*S, (cy+30)*S], fill=(255, 255, 255, 255))
        draw.ellipse([(cx-22)*S, (cy-22)*S, (cx+22)*S, (cy+22)*S], fill=(31, 41, 55, 255))
        draw.ellipse([(cx-8)*S, (cy-8)*S, (cx+8)*S, (cy+8)*S], fill=(255, 255, 255, 255))

    # 8. Horizon Base Lines
    draw.rounded_rectangle([104*S, 389*S, 408*S, 401*S], radius=6*S, fill=(255, 255, 255, 204))
    draw.rounded_rectangle([166*S, 416*S, 346*S, 424*S], radius=4*S, fill=(255, 255, 255, 128))

    return img.resize((size, size), Image.Resampling.LANCZOS)


# Load clean banner
banner = Image.open(r'C:\Users\Admin\Desktop\PiranCenter\header_banner.jpg').convert('RGBA')
arr = np.array(banner, dtype=np.float32)

# Erase old glossy square logo box: x in [88, 252], y in [48, 212]
# Interpolate horizontally from x=87 and x=253 (smooth dark navy gradient)
x0, x1 = 88, 252
y0, y1 = 48, 212
out = arr.copy()
for y in range(y0, y1):
    left_px = arr[y, x0 - 1]
    right_px = arr[y, x1]
    for x in range(x0, x1):
        alpha = (x - x0) / float(x1 - x0)
        out[y, x] = (1.0 - alpha) * left_px + alpha * right_px

clean_bg = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')

# Feather border slightly
mask = Image.new('L', banner.size, 0)
md = ImageDraw.Draw(mask)
md.rectangle([x0 + 2, y0 + 2, x1 - 3, y1 - 3], fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(radius=2.0))
banner_no_logo = Image.composite(clean_bg, banner, mask)

# Render and paste red PiranCenter logo centered at (170, 130)
logo = render_pirancenter_logo(172)
paste_x = 170 - 172 // 2
paste_y = 130 - 172 // 2
banner_no_logo.alpha_composite(logo, (paste_x, paste_y))

final_banner = banner_no_logo.convert('RGB')
final_banner.save(r'C:\Users\Admin\Desktop\PiranCenter\header_banner_v3.jpg', quality=95)
print("Saved header_banner_v3.jpg successfully!")
