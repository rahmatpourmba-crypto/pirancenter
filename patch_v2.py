p = r'C:\Users\Admin\Desktop\PiranCenter\index.html'
with open(p, 'r', encoding='utf-8') as f:
    s = f.read()
s = s.replace('/header_banner.jpg"', '/header_banner.jpg?v=2"')
with open(p, 'w', encoding='utf-8') as f:
    f.write(s)
print("Updated index.html to ?v=2")
