p = r'C:\Users\Admin\Desktop\PiranCenter\styles.css'
with open(p, 'r', encoding='utf-8') as f:
    css = f.read()

old_card = """.bank-card-visual {
  background: linear-gradient(135deg, #A62626, #781717);
  color: #FFFFFF;
  padding: 18px 20px;
  border-radius: 12px;
  margin-bottom: 18px;
  box-shadow: 0 8px 20px rgba(166, 38, 38, 0.25);
  position: relative;
  overflow: hidden;
}"""

new_card = """.bank-card-visual {
  background: linear-gradient(135deg, #0072BC 0%, #004E92 55%, #002F6C 100%);
  color: #FFFFFF;
  padding: 18px 20px;
  border-radius: 14px;
  border: 1px solid rgba(125, 211, 252, 0.4);
  margin-bottom: 18px;
  box-shadow: 0 10px 24px rgba(0, 78, 146, 0.38);
  position: relative;
  overflow: hidden;
}"""

old_btn = """.btn-copy-card {
  background: #FFFFFF;
  color: var(--brand-red);
  border: none;
  padding: 5px 12px;
  border-radius: 6px;
  font-weight: 800;
  font-size: 0.78rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 4px;
  transition: all 0.2s;
}

.btn-copy-card:hover {
  background: #FEE2E2;
}"""

new_btn = """.btn-copy-card {
  background: #FFFFFF;
  color: #004E92;
  border: none;
  padding: 5px 12px;
  border-radius: 6px;
  font-weight: 800;
  font-size: 0.78rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 4px;
  transition: all 0.2s;
}

.btn-copy-card:hover {
  background: #E0F2FE;
}"""

for old_s, new_s, label in [(old_card, new_card, 'old_card'), (old_btn, new_btn, 'old_btn')]:
    old_crlf = old_s.replace('\n', '\r\n')
    if old_s in css:
        css = css.replace(old_s, new_s, 1)
    elif old_crlf in css:
        css = css.replace(old_crlf, new_s.replace('\n', '\r\n'), 1)
    else:
        raise RuntimeError(f"{label} not found in styles.css!")

with open(p, 'w', encoding='utf-8') as f:
    f.write(css)

print("Patched .bank-card-visual to Bank Keshavarzi Blue successfully!")
