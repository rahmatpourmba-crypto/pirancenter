from PIL import Image, ImageDraw

img = Image.open(r'C:\Users\Admin\Desktop\PiranCenter\header_banner.jpg')
crop = img.crop((340, 245, 610, 300))
# Draw a faint coordinate grid or save as-is
crop.save(r'C:\Users\Admin\Desktop\PiranCenter\debug_badges.png')
print("Saved debug_badges.png:", crop.size)
