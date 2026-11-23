with open(r'C:\Users\Admin\Desktop\PiranCenter\index_bundled.html', 'r', encoding='utf-8') as f:
    html = f.read()

print("Length:", len(html))
print("Count of backticks:", html.count('`'))
print("Count of backslashes:", html.count('\\'))
print("Count of ${:", html.count('${'))
