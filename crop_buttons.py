from PIL import Image

img = Image.open(r'C:\Users\Admin\Desktop\PiranCenter\header_banner.jpg')
crop = img.crop((310, 195, 620, 295))
crop.save(r'C:\Users\Admin\Desktop\PiranCenter\debug_buttons.png')
print("Saved debug_buttons.png:", crop.size)
