p = r'C:\Users\Admin\Desktop\PiranCenter\index.html'
with open(p, 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Replace آرایشگاه و زیبایی -> سیسمونی و لوازم کودک
old_pill = """      <button class="cat-pill-btn" data-cat="آرایشگاه و زیبایی" onclick="filterByCategory('آرایشگاه و زیبایی', this)">
        <span class="cat-emoji">✂️</span>
        <span>آرایشگاه و زیبایی</span>
      </button>"""

new_pill = """      <button class="cat-pill-btn" data-cat="سیسمونی و لوازم کودک" onclick="filterByCategory('سیسمونی و لوازم کودک', this)">
        <span class="cat-emoji">🍼</span>
        <span>سیسمونی و لوازم کودک</span>
      </button>"""

old_opt = '<option value="آرایشگاه و زیبایی">✂️ آرایشگاه، سالن زیبایی و نوبت‌دهی</option>'
new_opt = '<option value="سیسمونی و لوازم کودک">🍼 سیسمونی، پوشاک نوزاد و لوازم کودک</option>'

old_dl = '<option value="آرایشگاه و زیبایی">'
new_dl = '<option value="سیسمونی و لوازم کودک">'

# 2. Add 1-line disclaimer note in #addModal before submit buttons
old_submit_row = '<div style="margin-top: 24px; display: flex; gap: 12px;">'
new_submit_row = """<p style="font-size: 0.72rem; color: #6B7280; margin-top: 8px; line-height: 1.4;">
          ⚖️ مسئولیت صحت، کیفیت و اصالت آگهی بر عهده آگهی‌دهنده است و سایت پیران‌سنتر مسئولیتی ندارد.
        </p>
        <div style="margin-top: 12px; display: flex; gap: 12px;">"""

# 3. Update Footer with Telegram Support (@Ra63im) & full Disclaimer box
old_footer = """  <!-- Footer -->
  <footer>
    <div style="max-width: 1200px; margin: 0 auto; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 16px;">
      <div style="text-align: right;">
        <p><strong>پیران سنتر (PiranCenter)</strong> — سامانه نوین معاملات و نیازمندی‌های شهرستان پیرانشهر</p>
        <p style="font-size: 0.8rem; margin-top: 4px;">متصل به بزرگ‌ترین شبکه معاملاتی مرزی و اقلیم کردستان</p>
      </div>
      <div>
        <button class="btn-pay-nav" onclick="openModal('payModal')" style="display: inline-flex;">
          <i class="fas fa-credit-card"></i> پرداخت کارت به کارت و ارتقا آگهی
        </button>
      </div>
    </div>
  </footer>"""

new_footer = """  <!-- Footer -->
  <footer>
    <div style="max-width: 1200px; margin: 0 auto; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px;">
      <div style="text-align: right;">
        <p><strong>پیران‌سنتر (PiranCenter)</strong> — ویترین همیشه بازِ بازار پیرانشهر</p>
        <p style="font-size: 0.8rem; margin-top: 4px;">مرجع معاملات، نیازمندی‌ها، مشاغل و بازار مرزی شهرستان پیرانشهر و تمرچین</p>
      </div>
      <div style="display: flex; flex-wrap: wrap; gap: 8px; align-items: center;">
        <a href="https://t.me/Ra63im" target="_blank" class="btn-tg-nav" style="padding: 8px 14px; font-size: 0.82rem;">
          <i class="fab fa-telegram-plane"></i> پشتیبانی تلگرام
        </a>
        <button class="btn-pay-nav" onclick="openModal('payModal')" style="display: inline-flex;">
          <i class="fas fa-credit-card"></i> پرداخت کارت به کارت و ارتقا آگهی
        </button>
      </div>
    </div>
    <div style="max-width: 1200px; margin: 14px auto 0; padding: 10px 14px; background: #FFFBEB; border: 1px solid #FDE68A; border-radius: 10px; text-align: right; font-size: 0.78rem; color: #92400E; line-height: 1.6;">
      <strong>⚖️ سلب مسئولیت:</strong> مسئولیت صحت، کیفیت، قیمت و اصالت اطلاعات هر آگهی به عهده شخص آگهی‌دهنده است و وب‌اپلیکیشن پیران‌سنتر هیچ‌گونه مسئولیتی در قبال معاملات، توافقات و خسارات احتمالی میان کاربران ندارد. لطفاً پیش از دریافت کالا و اطمینان کامل، وجهی پرداخت نکنید.
    </div>
  </footer>"""

for old_s, new_s, label in [
    (old_pill, new_pill, 'old_pill'),
    (old_opt, new_opt, 'old_opt'),
    (old_dl, new_dl, 'old_dl'),
    (old_submit_row, new_submit_row, 'old_submit_row'),
    (old_footer, new_footer, 'old_footer')
]:
    old_crlf = old_s.replace('\n', '\r\n')
    if old_s in html:
        html = html.replace(old_s, new_s, 1)
    elif old_crlf in html:
        html = html.replace(old_crlf, new_s.replace('\n', '\r\n'), 1)
    else:
        raise RuntimeError(f"{label} not found in index.html!")

assert 'آرایشگاه' not in html, "آرایشگاه still present in index.html!"

with open(p, 'w', encoding='utf-8') as f:
    f.write(html)

print("Successfully patched index.html with Sismooni, Telegram Support, and Disclaimer!")
