import re

p = r'C:\Users\Admin\Desktop\PiranCenter\styles.css'
with open(p, 'r', encoding='utf-8') as f:
    css = f.read()

old_tg_pattern = r'/\* Telegram Official Banner \*/[\s\S]*?\.btn-join-tg\s*\{[^}]*\}'
new_tg = """/* Telegram Official Banner (Compact Slim Bar) */
.tg-banner-box {
  max-width: 1200px;
  margin: 10px auto 14px;
  padding: 0 12px;
}

.tg-banner-card {
  display: flex;
  flex-wrap: nowrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 9px 14px;
  background: linear-gradient(135deg, rgba(0, 136, 204, 0.16) 0%, rgba(15, 23, 42, 0.85) 100%);
  border: 1px solid rgba(0, 136, 204, 0.35);
  border-radius: 12px;
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.16);
}

.tg-qr-wrap {
  flex-shrink: 0;
  background: #FFFFFF;
  padding: 3px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.tg-qr-img {
  width: 48px;
  height: 48px;
  border-radius: 6px;
  display: block;
}

.tg-banner-content {
  flex: 1;
  min-width: 0;
}

.tg-badge {
  display: none;
}

.tg-banner-content h3 {
  font-size: 0.88rem;
  font-weight: 800;
  color: #FFFFFF;
  margin-bottom: 2px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.tg-banner-content p {
  font-size: 0.74rem;
  color: #CBD5E1;
  line-height: 1.35;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.tg-banner-action {
  flex-shrink: 0;
}

.btn-join-tg {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: #0088cc;
  color: #FFFFFF;
  padding: 7px 14px;
  border-radius: 9px;
  text-decoration: none;
  font-weight: 700;
  font-size: 0.78rem;
  white-space: nowrap;
  box-shadow: 0 3px 10px rgba(0, 136, 204, 0.35);
  transition: all 0.2s ease;
}"""

css, count1 = re.subn(old_tg_pattern, new_tg, css, count=1)
assert count1 == 1, "old_tg_pattern not matched"

# Also append crisp mobile override at the very end so it overrides any earlier @media rule
mobile_override = """
@media (max-width: 600px) {
  .tg-banner-box { margin: 8px auto 10px; padding: 0 10px; }
  .tg-banner-card { padding: 7px 10px; gap: 8px; border-radius: 10px; flex-wrap: nowrap; }
  .tg-qr-img { width: 38px; height: 38px; }
  .tg-banner-content h3 { font-size: 0.76rem; margin-bottom: 0; }
  .tg-banner-content p { display: none; }
  .btn-join-tg { padding: 6px 10px; font-size: 0.72rem; width: auto; }
}
"""
css = css + mobile_override

with open(p, 'w', encoding='utf-8') as f:
    f.write(css)

print("Successfully compacted Telegram banner in styles.css!")
