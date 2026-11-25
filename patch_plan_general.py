p = r'C:\Users\Admin\Desktop\PiranCenter\index.html'
with open(p, 'r', encoding='utf-8') as f:
    html = f.read()

old_plan = """          <div class="plan-card-option" onclick="selectPlan(this, 'اشتراک مشاوران املاک', 490000)">
            <h5>اشتراک املاکی/نمایشگاه 🏢</h5>
            <p>ثبت نامحدود + پنل اختصاصی</p>
            <strong style="color: var(--brand-red); font-size: 0.85rem;">۴۹۰,۰۰۰ تومان</strong>
          </div>"""

new_plan = """          <div class="plan-card-option" onclick="selectPlan(this, 'اشتراک تمامی مشاغل + پنل اختصاصی', 490000)">
            <h5>اشتراک تمامی مشاغل 🏢</h5>
            <p>ثبت نامحدود + پنل اختصاصی</p>
            <strong style="color: var(--brand-red); font-size: 0.85rem;">۴۹۰,۰۰۰ تومان</strong>
          </div>"""

if old_plan in html:
    html = html.replace(old_plan, new_plan, 1)
elif old_plan.replace('\n', '\r\n') in html:
    html = html.replace(old_plan.replace('\n', '\r\n'), new_plan.replace('\n', '\r\n'), 1)
else:
    raise RuntimeError("old_plan not found in index.html!")

with open(p, 'w', encoding='utf-8') as f:
    f.write(html)

print("Updated 490,000 plan in index.html successfully!")
