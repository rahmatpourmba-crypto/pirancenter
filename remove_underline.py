p = r'C:\Users\Admin\Desktop\PiranCenter\styles.css'
with open(p, 'r', encoding='utf-8') as f:
    css = f.read()

old = """.hero-headline .highlight-gradient {
  color: var(--brand-red);
  border-bottom: 3px solid var(--brand-red);
  padding-bottom: 2px;
}"""

new = """.hero-headline .highlight-gradient {
  color: var(--brand-red);
}"""

old_crlf = old.replace('\n', '\r\n')
if old in css:
    css = css.replace(old, new, 1)
elif old_crlf in css:
    css = css.replace(old_crlf, new.replace('\n', '\r\n'), 1)
else:
    raise RuntimeError("Target CSS block not found!")

with open(p, 'w', encoding='utf-8') as f:
    f.write(css)

print("Removed underline from .highlight-gradient successfully!")
