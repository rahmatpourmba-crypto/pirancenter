p = r'C:\Users\Admin\Desktop\PiranCenter\worker_d1_full.js'
with open(p, 'r', encoding='utf-8') as f:
    w = f.read()

bad_snips = [
    ('window._piranSelectedImageDataUrl = "";', 'window._piranSelectedImageDataUrl = \\"\\";'),
    ('window._piranSelectedImageDataUrl = "";\\n', 'window._piranSelectedImageDataUrl = \\"\\";\\n'),
    ('if (inp) inp.value = "";', 'if (inp) inp.value = \\"\\";')
]
for b, g in bad_snips:
    w = w.replace(b, g)

with open(p, 'w', encoding='utf-8') as f:
    f.write(w)
print("Fixed escaped quotes in worker_d1_full.js!")
