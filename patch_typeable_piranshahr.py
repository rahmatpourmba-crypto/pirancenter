import os

base = r'C:\Users\Admin\Desktop\PiranCenter'

# 1. Patch index.html (#newCategory and #newNeighborhood -> typeable input + datalist)
index_path = os.path.join(base, 'index.html')
with open(index_path, 'r', encoding='utf-8') as f:
    html = f.read()

old_fields = """        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px;">
          <div class="form-group">
            <label class="form-label">دسته‌بندی</label>
            <select id="newCategory" class="input-field select-field">
              <option value="آپارتمان">آپارتمان</option>
              <option value="ویلایی">خانه ویلایی</option>
              <option value="تجاری">تجاری / مغازه</option>
              <option value="زمین">زمین</option>
              <option value="سواری">خودرو سواری</option>
              <option value="شاسی‌بلند">شاسی‌بلند</option>
            </select>
          </div>

          <div class="form-group">
            <label class="form-label">محله یا محدوده در پیرانشهر</label>
            <select id="newNeighborhood" class="input-field select-field">
              <option value="شهرک فرهنگیان">شهرک فرهنگیان</option>
              <option value="خیابان قدس">خیابان قدس</option>
              <option value="کهنه‌خانه">کهنه‌خانه</option>
              <option value="زرگتن">زرگتن</option>
              <option value="کمربندی">کمربندی</option>
              <option value="جاده مرز تمرچین">جاده مرز تمرچین</option>
            </select>
          </div>
        </div>"""

new_fields = """        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px;">
          <div class="form-group">
            <label class="form-label">دسته‌بندی (انتخاب یا تایپ)</label>
            <input type="text" id="newCategory" list="piranCategoryList" class="input-field" placeholder="مثال: املاک، طلا، پارچه، استوک..." required>
            <datalist id="piranCategoryList">
              <option value="املاک و مستغلات">
              <option value="خودرو و ماشین‌آلات">
              <option value="استوک و معاوضه">
              <option value="مرزنشینی و نوبت‌دهی">
              <option value="پارچه و لباس کردی">
              <option value="طلا، زرگری و صرافی">
              <option value="گمرک و ترخیص کالا">
              <option value="تاکسی و باربری">
              <option value="پزشکان و سلامت">
              <option value="کشاورزی و دامداری">
              <option value="لوازم خانگی">
              <option value="مواد غذایی و رستوران">
              <option value="آرایشگاه و زیبایی">
              <option value="ورزش و باشگاه‌ها">
              <option value="نانوایی و قنادی">
              <option value="موبایل و دیجیتال">
              <option value="خدمات و کاریابی">
              <option value="سایر نیازمندی‌ها">
            </datalist>
          </div>

          <div class="form-group">
            <label class="form-label">محله یا روستای پیرانشهر (قابل تایپ)</label>
            <input type="text" id="newNeighborhood" list="piranLocationList" class="input-field" placeholder="محله یا روستای پیرانشهر را بنویسید..." required>
            <datalist id="piranLocationList">
              <option value="پیرانشهر (مرکز شهر)">
              <option value="شهرک فرهنگیان">
              <option value="خیابان قدس">
              <option value="کهنه‌خانه">
              <option value="زرگتن">
              <option value="کمربندی">
              <option value="جاده مرز تمرچین">
              <option value="مرز تمرچین">
              <option value="شین‌آباد">
              <option value="کهنه‌لاهیجان">
              <option value="پسوه">
              <option value="گردکشانه">
              <option value="جلدیان">
              <option value="خورنج">
              <option value="چیانه">
              <option value="کاسه‌گران">
              <option value="کانی‌سپی">
              <option value="بادین‌آباد">
              <option value="اندیزه">
              <option value="کوپر">
              <option value="لاوین">
            </datalist>
          </div>
        </div>"""

if old_fields in html:
    html = html.replace(old_fields, new_fields, 1)
elif old_fields.replace('\n', '\r\n') in html:
    html = html.replace(old_fields.replace('\n', '\r\n'), new_fields.replace('\n', '\r\n'), 1)
else:
    raise RuntimeError("old_fields not found in index.html!")

with open(index_path, 'w', encoding='utf-8') as f:
    f.write(html)
print("Patched index.html with typeable category and Piranshahr location inputs!")

# 2. Patch worker_d1_full.js: add smart non-Piranshahr city blocker in POST /api/listings AND in injected handleAddListing
worker_path = os.path.join(base, 'worker_d1_full.js')
with open(worker_path, 'r', encoding='utf-8') as f:
    w = f.read()

blocked_fn = """const NON_PIRAN_CITIES = [
  'تهران', 'کرج', 'مشهد', 'اصفهان', 'شیراز', 'تبریز', 'اهواز', 'قم', 'رشت', 'کرمان',
  'ارومیه', 'مهاباد', 'بوکان', 'سردشت', 'اشنویه', 'نقده', 'میاندوآب', 'سلماس', 'خوی',
  'شاهین‌دژ', 'تکاب', 'ماکو', 'چالدران', 'شوط', 'پلدشت', 'سقز', 'بانه', 'سنندج',
  'مریوان', 'کامیاران', 'دیواندره', 'قروه', 'بیجار', 'کرمانشاه', 'ایلام', 'همدان',
  'زنجان', 'اردبیل', 'قزوین', 'ساری', 'گرگان', 'یزد', 'بندرعباس', 'بوشهر', 'اهواز',
  'تجریش', 'ونک', 'پاسداران', 'سعادت‌آباد', 'سعادت آباد', 'نیاوران', 'زعفرانیه',
  'صادقیه', 'تهرانپارس', 'انقلاب', 'ولیعصر', 'الهیه', 'جردن', 'قیطریه', 'پونک',
  'شهرک غرب', 'اکباتان', 'میرداماد', 'نارمک', 'ستارخان'
];

function isBlockedNonPiranshahr(locText) {
  const norm = (locText || '').trim().replace(/ي/g, 'ی').replace(/ك/g, 'ک');
  if (!norm) return false;
  return NON_PIRAN_CITIES.some(city => norm.includes(city));
}
"""

old_post_start = """        const body = await request.json();
        const type = body.type === 'car' ? 'car' : 'property';"""

new_post_start = """        const body = await request.json();
        if (isBlockedNonPiranshahr(body.neighborhood)) {
          return Response.json({
            success: false,
            error: '⚠️ این سامانه منحصراً ویژه شهرستان پیرانشهر، مرز تمرچین و روستاهای تابعه پیرانشهر است. ثبت آگهی برای شهرها یا محله‌های خارج از پیرانشهر مجاز نیست.'
          }, { status: 400, headers: corsHeaders });
        }
        const type = body.type === 'car' ? 'car' : 'property';"""

# Also update injected window.handleAddListing in worker_d1_full.js
old_add_handler = r"""  const title = document.getElementById(\"newTitle\").value;\n  const category = document.getElementById(\"newCategory\").value;\n  const neighborhood = document.getElementById(\"newNeighborhood\").value;"""

new_add_handler = r"""  const title = document.getElementById(\"newTitle\").value.trim();\n  const category = document.getElementById(\"newCategory\").value.trim();\n  const neighborhood = document.getElementById(\"newNeighborhood\").value.trim();\n  const nonPiran = ['تهران','کرج','مشهد','اصفهان','شیراز','تبریز','اهواز','قم','رشت','کرمان','ارومیه','مهاباد','بوکان','سردشت','اشنویه','نقده','میاندوآب','سلماس','خوی','شاهین‌دژ','تکاب','ماکو','سقز','بانه','سنندج','مریوان','کرمانشاه','همدان','زنجان','اردبیل','تجریش','ونک','پاسداران','سعادت‌آباد','سعادت آباد','نیاوران','زعفرانیه','صادقیه','تهرانپارس','شهرک غرب','اکباتان'];\n  const normNeigh = neighborhood.replace(/ي/g, 'ی').replace(/ك/g, 'ک');\n  if (nonPiran.some(c => normNeigh.includes(c))) {\n    if (submitBtn) { submitBtn.innerHTML = origBtnText; submitBtn.disabled = false; }\n    alert('⚠️ این سامانه منحصراً ویژه شهرستان پیرانشهر، مرز تمرچین و روستاهای تابعه پیرانشهر است.\\nلطفاً محله، خیابان یا روستای مربوط به پیرانشهر را وارد کنید.');\n    return;\n  }"""

old_err_check = r"""    const result = await res.json();\n    if (result.success && result.item) {\n      PIRAN_DATA[currentTab].unshift(result.item);\n    } else {\n      PIRAN_DATA[currentTab].unshift(newItem);\n    }"""

new_err_check = r"""    const result = await res.json();\n    if (!result.success && result.error) {\n      alert(result.error);\n      return;\n    }\n    if (result.success && result.item) {\n      PIRAN_DATA[currentTab].unshift(result.item);\n    } else {\n      PIRAN_DATA[currentTab].unshift(newItem);\n    }"""

if 'isBlockedNonPiranshahr' not in w:
    w = w.replace('const TELEGRAM_BOT_TOKEN', blocked_fn + '\nconst TELEGRAM_BOT_TOKEN', 1)

for old_s, new_s, label in [
    (old_post_start, new_post_start, 'old_post_start'),
    (old_add_handler, new_add_handler, 'old_add_handler'),
    (old_err_check, new_err_check, 'old_err_check')
]:
    old_crlf = old_s.replace('\n', '\r\n')
    if old_s in w:
        w = w.replace(old_s, new_s, 1)
    elif old_crlf in w:
        w = w.replace(old_crlf, new_s.replace('\n', '\r\n'), 1)
    else:
        raise RuntimeError(f"{label} not found in worker_d1_full.js!")

with open(worker_path, 'w', encoding='utf-8') as f:
    f.write(w)

print("Successfully patched worker_d1_full.js with smart Piranshahr location guard!")
