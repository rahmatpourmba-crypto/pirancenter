import os

base = r'C:\Users\Admin\Desktop\PiranCenter'

# 1. Patch worker_d1_full.js
w_path = os.path.join(base, 'worker_d1_full.js')
with open(w_path, 'r', encoding='utf-8') as f:
    w = f.read()

old_tg_specs = """    const specsInfo = item.specs ? `⚙️ مشخصات: ${item.specs}\\n` : '';
    const meterageInfo = item.meterage ? `📐 متراژ: ${item.meterage} متر (${item.rooms || 0} خواب)\\n` : '';
    const catHashtag = '#' + category.replace(/[\\s\\،\\-\\/]+/g, '_');
    const neighHashtag = '#' + neighborhood.replace(/[\\s\\،\\-\\/]+/g, '_');"""

new_tg_specs = """    const specsInfo = item.specs ? `⚙️ مشخصات: ${item.specs}\\n` : '';
    const roomsPart = (item.rooms && Number(item.rooms) > 0) ? ` (${item.rooms} خواب)` : '';
    const meterageInfo = (item.meterage && Number(item.meterage) > 0) ? `📐 متراژ: ${item.meterage} متر${roomsPart}\\n` : '';
    const cleanTag = (s) => '#' + String(s || '').replace(/[\\s\\،\\-\\/\\(\\)]+/g, '_').replace(/^_+|_+$/g, '');
    const catHashtag = cleanTag(category);
    const neighHashtag = cleanTag(neighborhood);"""

old_post_year = "const year = String(body.year || '۱۴۰۳');"
new_post_year = "const year = body.year !== undefined ? String(body.year) : '';"

old_client_item = r"""  const newItem = {\n    type: listingType,\n    title: title,\n    category: category,\n    neighborhood: neighborhood,\n    price: parseInt(price) ? parseInt(price) * 1000000 : 1000000000,\n    priceFormatted: price + \" \u0645\u06cc\u0644\u06cc\u0648\u0646\",\n    pricePerMeter: listingType === 'property' ? \"\u062a\u0648\u0627\u0641\u0642\u06cc\" : \"\",\n    meterage: listingType === 'property' ? 120 : 0,\n    rooms: listingType === 'property' ? 2 : 0,\n    year: \"\u06f1\u06f4\u06f0\u06f3\",\n    urgent: isUrgent,"""

new_client_item = r"""  const isRealEstateCat = /املاک|آپارتمان|ویلا|خانه|مغازه|تجاری|زمین|انبار|سوله|باغ|کلنگی/.test(category);\n  const isCarCat = /خودرو|ماشین|سواری|شاسی|وانت|موتور|تراکتور/.test(category);\n  const numPrice = parseInt(price, 10) || 0;\n  const newItem = {\n    type: isCarCat ? 'car' : listingType,\n    title: title,\n    category: category,\n    neighborhood: neighborhood,\n    price: numPrice > 0 ? numPrice * 1000000 : 0,\n    priceFormatted: numPrice > 0 ? (numPrice + \" \u0645\u06cc\u0644\u06cc\u0648\u0646\") : \"\u062a\u0648\u0627\u0641\u0642\u06cc\",\n    pricePerMeter: isRealEstateCat ? \"\u062a\u0648\u0627\u0641\u0642\u06cc\" : \"\",\n    meterage: 0,\n    rooms: 0,\n    year: (isRealEstateCat || isCarCat) ? \"\u06f1\u06f4\u06f0\u06f3\" : \"\",\n    urgent: isUrgent,"""

for old_s, new_s, label in [
    (old_tg_specs, new_tg_specs, 'old_tg_specs'),
    (old_post_year, new_post_year, 'old_post_year'),
    (old_client_item, new_client_item, 'old_client_item')
]:
    old_crlf = old_s.replace('\n', '\r\n')
    if old_s in w:
        w = w.replace(old_s, new_s, 1)
    elif old_crlf in w:
        w = w.replace(old_crlf, new_s.replace('\n', '\r\n'), 1)
    else:
        raise RuntimeError(f"{label} not found in worker_d1_full.js!")

with open(w_path, 'w', encoding='utf-8') as f:
    f.write(w)
print("Patched worker_d1_full.js successfully!")

# 2. Patch app.js renderListings() specs-grid so 0 meterage / 0 rooms / empty year never show!
app_path = os.path.join(base, 'app.js')
with open(app_path, 'r', encoding='utf-8') as f:
    js = f.read()

old_specs_grid = """          <div class="specs-grid">
            ${currentTab === 'properties' ? `
              <span class="spec-chip"><i class="fas fa-ruler-combined"></i> ${item.meterage} متر</span>
              <span class="spec-chip"><i class="fas fa-bed"></i> ${item.rooms} خواب</span>
              <span class="spec-chip"><i class="fas fa-calendar-alt"></i> سال ساخت: ${item.year}</span>
            ` : `
              <span class="spec-chip"><i class="fas fa-car"></i> ${item.category}</span>
              <span class="spec-chip"><i class="fas fa-tachometer-alt"></i> ${item.specs}</span>
            `}
          </div>"""

new_specs_grid = """          <div class="specs-grid">
            ${item.category ? `<span class="spec-chip"><i class="fas fa-tag"></i> ${item.category}</span>` : ''}
            ${(item.meterage && Number(item.meterage) > 0) ? `<span class="spec-chip"><i class="fas fa-ruler-combined"></i> ${item.meterage} متر</span>` : ''}
            ${(item.rooms && Number(item.rooms) > 0) ? `<span class="spec-chip"><i class="fas fa-bed"></i> ${item.rooms} خواب</span>` : ''}
            ${(item.specs) ? `<span class="spec-chip"><i class="fas fa-info-circle"></i> ${item.specs}</span>` : ''}
            ${(item.year && ((item.meterage && Number(item.meterage) > 0) || item.type === 'car')) ? `<span class="spec-chip"><i class="fas fa-calendar-alt"></i> ${item.year}</span>` : ''}
          </div>"""

old_crlf = old_specs_grid.replace('\n', '\r\n')
if old_specs_grid in js:
    js = js.replace(old_specs_grid, new_specs_grid, 1)
elif old_crlf in js:
    js = js.replace(old_crlf, new_specs_grid.replace('\n', '\r\n'), 1)
else:
    raise RuntimeError("old_specs_grid not found in app.js!")

with open(app_path, 'w', encoding='utf-8') as f:
    f.write(js)
print("Patched app.js specs-grid successfully!")
