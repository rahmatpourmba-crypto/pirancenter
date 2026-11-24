with open(r'C:\Users\Admin\Desktop\PiranCenter\index.html', 'r', encoding='utf-8') as f:
    html = f.read()

print("Contains header_banner.jpg?", "header_banner.jpg" in html)
print("Contains app_icon_512.png?", "app_icon_512.png" in html)

# Find hero section
idx = html.find('class="hero')
if idx != -1:
    print("Hero section snippet:")
    print(html[idx:idx+500])
else:
    print("Hero class not found, checking other header classes...")
    idx2 = html.find('<header')
    print(html[idx2:idx2+500])
