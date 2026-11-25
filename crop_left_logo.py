from PIL import Image

img = Image.open(r'C:\Users\Admin\Desktop\PiranCenter\header_banner.jpg')
crop = img.crop((60, 30, 280, 240))
crop.save(r'C:\Users\Admin\Desktop\PiranCenter\debug_left_logo.png')
print("Saved debug_left_logo.png:", crop.size)
