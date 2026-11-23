# -*- coding: utf-8 -*-
import os
import re
import json

base_dir = r"C:\Users\Admin\Desktop\PiranCenter"

# ==========================================
# 1. UPDATE index.html
# ==========================================
with open(os.path.join(base_dir, "index.html"), "r", encoding="utf-8") as f:
    html = f.read()

# Add PWA & Mobile Meta tags
pwa_meta = """  <meta name="theme-color" content="#A62626">
  <meta name="mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
  <meta name="apple-mobile-web-app-title" content="پیران‌سنتر">
  <link rel="manifest" href="/manifest.json">
"""
if '<link rel="manifest"' not in html:
    html = html.replace('</head>', f'{pwa_meta}</head>')

# Update Navigation bar
old_nav_actions = """      <div class="nav-actions">
        <button class="btn-pay-nav" onclick="openModal('payModal')">
          <i class="fas fa-credit-card"></i>
          <span>کارت به کارت / ارتقا</span>
        </button>
        <button id="btnSync" class="btn-sync" onclick="triggerChannelSync()">
          <i class="fab fa-telegram-plane"></i>
          <span>همگام‌سازی</span>
        </button>
        <button id="btnLang" class="btn-lang">کوردی / فارسی</button>
        <button class="btn-add-listing" onclick="openModal('addModal')">
          <i class="fas fa-plus-circle"></i>
          <span id="btnAddText">+ ثبت آگهی</span>
        </button>
      </div>"""

new_nav_actions = """      <div class="nav-actions">
        <a href="https://t.me/piran_cinter" target="_blank" class="btn-tg-nav" title="کانال تلگرام پیران سنتر">
          <i class="fab fa-telegram"></i>
          <span>کانال تلگرام (@piran_cinter)</span>
        </a>
        <a href="/admin" class="btn-admin-nav" title="ورود به پنل مدیریت">
          <i class="fas fa-user-shield"></i>
          <span>پنل مدیریت</span>
        </a>
        <button class="btn-pay-nav" onclick="openModal('payModal')">
          <i class="fas fa-credit-card"></i>
          <span>کارت به کارت</span>
        </button>
        <button class="btn-add-listing" onclick="openModal('addModal')">
          <i class="fas fa-plus-circle"></i>
          <span id="btnAddText">+ ثبت آگهی</span>
        </button>
      </div>"""

html = html.replace(old_nav_actions, new_nav_actions)

# Update Hero subtitle - remove AI
html = html.replace("با هوش مصنوعی و اتصال لحظه‌ای به فایل‌های شهر", "جامع‌ترین بازار خرید، فروش، خدمات، مرز تمرچین و نیازمندی‌های روزمره پیرانشهر")
html = html.replace("املاک و خودرو", "معاملات و نیازمندی‌های")

# Update 4th stat box - remove AI and put Telegram Channel
old_stat_ai = """      <div class="stat-item glass card-3d">
        <div class="stat-icon" style="color: #8B5CF6;">
          <i class="fas fa-brain"></i>
        </div>
        <div class="stat-info">
          <h4>۱۰۰٪ رایگان</h4>
          <p>کارشناسی قیمت با هوش مصنوعی</p>
        </div>
      </div>"""

new_stat_ai = """      <div class="stat-item glass card-3d" onclick="window.open('https://t.me/piran_cinter', '_blank')" style="cursor: pointer;">
        <div class="stat-icon" style="color: #0088cc;">
          <i class="fab fa-telegram"></i>
        </div>
        <div class="stat-info">
          <h4>@PIRAN_CINTER</h4>
          <p>عضویت در کانال رسمی تلگرام</p>
        </div>
      </div>"""

html = html.replace(old_stat_ai, new_stat_ai)

# 18 Categories Horizontal Carousel HTML
categories_carousel_html = """
  <!-- 18 Local Categories Carousel (Divar & Snapp Style) -->
  <section class="categories-section">
    <div class="cat-scroll-container">
      <button class="cat-pill-btn active" data-cat="all" onclick="filterByCategory('all', this)">
        <span class="cat-emoji">🌟</span>
        <span>همه آگهی‌ها</span>
      </button>
      <button class="cat-pill-btn" data-cat="استوک و معاوضه" onclick="filterByCategory('استوک و معاوضه', this)">
        <span class="cat-emoji">🔄</span>
        <span>استوک و معاوضه</span>
      </button>
      <button class="cat-pill-btn" data-cat="مرزنشینی و نوبت‌دهی" onclick="filterByCategory('مرزنشینی و نوبت‌دهی', this)">
        <span class="cat-emoji">🛂</span>
        <span>مرزنشینی و نوبت‌دهی</span>
      </button>
      <button class="cat-pill-btn" data-cat="پارچه و لباس کردی" onclick="filterByCategory('پارچه و لباس کردی', this)">
        <span class="cat-emoji">👗</span>
        <span>بازار پارچه و لباس کردی</span>
      </button>
      <button class="cat-pill-btn" data-cat="طلا، زرگری و صرافی" onclick="filterByCategory('طلا، زرگری و صرافی', this)">
        <span class="cat-emoji">💰</span>
        <span>طلا، زرگری و صرافی</span>
      </button>
      <button class="cat-pill-btn" data-cat="گمرک و ترخیص کالا" onclick="filterByCategory('گمرک و ترخیص کالا', this)">
        <span class="cat-emoji">🌐</span>
        <span>گمرک و ترخیص تمرچین</span>
      </button>
      <button class="cat-pill-btn" data-cat="تاکسی و باربری" onclick="filterByCategory('تاکسی و باربری', this)">
        <span class="cat-emoji">🚕</span>
        <span>تاکسی، دربستی و باربری</span>
      </button>
      <button class="cat-pill-btn" data-cat="پزشکان و سلامت" onclick="filterByCategory('پزشکان و سلامت', this)">
        <span class="cat-emoji">🩺</span>
        <span>مطب پزشکان و سلامت</span>
      </button>
      <button class="cat-pill-btn" data-cat="املاک و مستغلات" onclick="filterByCategory('املاک و مستغلات', this)">
        <span class="cat-emoji">🏡</span>
        <span>املاک و مسکن</span>
      </button>
      <button class="cat-pill-btn" data-cat="خودرو و ماشین‌آلات" onclick="filterByCategory('خودرو و ماشین‌آلات', this)">
        <span class="cat-emoji">🚗</span>
        <span>خودرو و تراکتور</span>
      </button>
      <button class="cat-pill-btn" data-cat="کشاورزی و دامداری" onclick="filterByCategory('کشاورزی و دامداری', this)">
        <span class="cat-emoji">🚜</span>
        <span>کشاورزی، دام و نهاده</span>
      </button>
      <button class="cat-pill-btn" data-cat="لوازم خانگی" onclick="filterByCategory('لوازم خانگی', this)">
        <span class="cat-emoji">📺</span>
        <span>لوازم خانگی و مرزی</span>
      </button>
      <button class="cat-pill-btn" data-cat="مواد غذایی و رستوران" onclick="filterByCategory('مواد غذایی و رستوران', this)">
        <span class="cat-emoji">🍞</span>
        <span>مواد غذایی و رستوران</span>
      </button>
      <button class="cat-pill-btn" data-cat="آرایشگاه و زیبایی" onclick="filterByCategory('آرایشگاه و زیبایی', this)">
        <span class="cat-emoji">✂️</span>
        <span>آرایشگاه و زیبایی</span>
      </button>
      <button class="cat-pill-btn" data-cat="ورزش و باشگاه‌ها" onclick="filterByCategory('ورزش و باشگاه‌ها', this)">
        <span class="cat-emoji">🏋️‍♂️</span>
        <span>ورزش و باشگاه‌ها</span>
      </button>
      <button class="cat-pill-btn" data-cat="نانوایی و قنادی" onclick="filterByCategory('نانوایی و قنادی', this)">
        <span class="cat-emoji">🥖</span>
        <span>نانوایی و قنادی‌ها</span>
      </button>
      <button class="cat-pill-btn" data-cat="موبایل و دیجیتال" onclick="filterByCategory('موبایل و دیجیتال', this)">
        <span class="cat-emoji">📱</span>
        <span>موبایل و لپ‌تاپ</span>
      </button>
      <button class="cat-pill-btn" data-cat="خدمات و کاریابی" onclick="filterByCategory('خدمات و کاریابی', this)">
        <span class="cat-emoji">💼</span>
        <span>خدمات و استخدام</span>
      </button>
      <button class="cat-pill-btn" data-cat="سایر نیازمندی‌ها" onclick="filterByCategory('سایر نیازمندی‌ها', this)">
        <span class="cat-emoji">📦</span>
        <span>سایر و متفرقه</span>
      </button>
    </div>
  </section>
"""

# Insert categories carousel before <section class="filter-container">
if 'class="categories-section"' not in html:
    html = html.replace('<section class="filter-container">', f'{categories_carousel_html}\n  <section class="filter-container">')

# Update category filter dropdown in search box
old_category_filter = """        <div class="input-field-wrap">
          <select id="categoryFilter" class="input-field select-field">
            <option value="all">همه املاک</option>
            <option value="آپارتمان">آپارتمان</option>
            <option value="ویلایی">خانه ویلایی</option>
            <option value="تجاری">تجاری و مغازه</option>
            <option value="انبار">سوله و انبار مرزی</option>
            <option value="زمین">زمین و کلنگی</option>
          </select>
        </div>"""

new_category_filter = """        <div class="input-field-wrap">
          <select id="categoryFilter" class="input-field select-field">
            <option value="all">همه دسته‌بندی‌ها (۱۸ دسته پیرانشهر)</option>
            <option value="استوک و معاوضه">🔄 استوک، دست‌دوم و معاوضه</option>
            <option value="مرزنشینی و نوبت‌دهی">🛂 مرزنشینی و نوبت‌دهی کارگران</option>
            <option value="پارچه و لباس کردی">👗 بازار پارچه و لباس کردی</option>
            <option value="طلا، زرگری و صرافی">💰 طلا، زرگری و صرافی (دلار و دینار)</option>
            <option value="گمرک و ترخیص کالا">🌐 گمرک، ترخیص کالا و تمرچین</option>
            <option value="تاکسی و باربری">🚕 تاکسی، دربستی و باربری</option>
            <option value="پزشکان و سلامت">🩺 مطب پزشکان، درمانگاه و سلامت</option>
            <option value="املاک و مستغلات">🏡 املاک و مستغلات</option>
            <option value="خودرو و ماشین‌آلات">🚗 خودرو، وانت و ادوات کشاورزی</option>
            <option value="کشاورزی و دامداری">🚜 کشاورزی، دام زنده و نهاده‌ها</option>
            <option value="لوازم خانگی">📺 لوازم خانگی و کالای مرزی</option>
            <option value="مواد غذایی و رستوران">🍞 مواد غذایی، رستورانی و سوپرمارکت</option>
            <option value="آرایشگاه و زیبایی">✂️ آرایشگاه، سالن زیبایی و نوبت‌دهی</option>
            <option value="ورزش و باشگاه‌ها">🏋️‍♂️ ورزش، باشگاه‌ها و استخر</option>
            <option value="نانوایی و قنادی">🥖 نانوایی سنتی، کلانه و قنادی</option>
            <option value="موبایل و دیجیتال">📱 موبایل، لپ‌تاپ و دیجیتال</option>
            <option value="خدمات و کاریابی">💼 خدمات، استادکار و استخدام</option>
            <option value="سایر نیازمندی‌ها">📦 سایر نیازمندی‌ها و متفرقه</option>
          </select>
        </div>"""

html = html.replace(old_category_filter, new_category_filter)

# Quick tags: add "معاوضه 🔄"
old_quick_tags = """      <div class="quick-tags">
        <span class="quick-tag-label"><i class="fas fa-fire" style="color: var(--danger);"></i> برچسب‌های پرطرفدار:</span>
        <span class="tag-chip active" onclick="document.getElementById('searchInput').value='فرهنگیان'; renderListings();">شهرک فرهنگیان</span>
        <span class="tag-chip" onclick="document.getElementById('searchInput').value='هایلوکس'; renderListings();">تویوتا هایلوکس</span>
        <span class="tag-chip" onclick="document.getElementById('searchInput').value='قدس'; renderListings();">خیابان قدس</span>
        <span class="tag-chip" onclick="document.getElementById('searchInput').value='تمرچین'; renderListings();">انبار مرز تمرچین</span>
        <span class="tag-chip" onclick="document.getElementById('searchInput').value='زمین'; renderListings();">زمین سنددار</span>
      </div>"""

new_quick_tags = """      <div class="quick-tags">
        <span class="quick-tag-label"><i class="fas fa-fire" style="color: var(--danger);"></i> برچسب‌های پرطرفدار:</span>
        <span class="tag-chip active" onclick="toggleTradeFilter(this);">🔄 فقط آگهی‌های معاوضه</span>
        <span class="tag-chip" onclick="document.getElementById('searchInput').value='پارچه'; renderListings();">👗 پارچه مجلسی</span>
        <span class="tag-chip" onclick="document.getElementById('searchInput').value='تراکتور'; renderListings();">🚜 تراکتور و ادوات</span>
        <span class="tag-chip" onclick="document.getElementById('searchInput').value='دربستی'; renderListings();">🚕 تاکسی دربستی تمرچین</span>
        <span class="tag-chip" onclick="document.getElementById('searchInput').value='فرهنگیان'; renderListings();">شهرک فرهنگیان</span>
        <span class="tag-chip" onclick="document.getElementById('searchInput').value='هایلوکس'; renderListings();">تویوتا هایلوکس</span>
      </div>"""

html = html.replace(old_quick_tags, new_quick_tags)

# Replace AI valuation banner with Telegram Channel banner
old_ai_box = """  <!-- AI Valuation Banner -->
  <section class="ai-val-box">
    <div class="ai-val-card glass card-3d">
      <div class="ai-val-content">
        <h3>🤖 کارشناسی و تخمین قیمت ملک یا خودرو با هوش مصنوعی</h3>
        <p>قیمت ملک یا ماشین خود را نمی‌دانید؟ هوش مصنوعی پیران‌سنتر بر اساس صدها معامله اخیر شهر، قیمت دقیق و عادلانه را به شما اعلام می‌کند.</p>
      </div>
      <div>
        <button class="btn-ai-val" onclick="runAiValuation()">
          <i class="fas fa-calculator"></i> استعلام فوری ارزش روز
        </button>
      </div>
    </div>
  </section>"""

new_tg_box = """  <!-- Telegram Official Channel & Community Banner -->
  <section class="tg-banner-box">
    <div class="tg-banner-card glass card-3d">
      <div class="tg-qr-wrap">
        <img src="/telegram_qr.jpg" alt="QR Code Telegram @PIRAN_CINTER" class="tg-qr-img" onerror="this.src='https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=https://t.me/piran_cinter';">
      </div>
      <div class="tg-banner-content">
        <div class="tg-badge"><i class="fab fa-telegram"></i> کانال رسمی پیران سنتر</div>
        <h3>📢 عضویت در کانال تلگرام پیران سنتر (@piran_cinter)</h3>
        <p>برای مشاهده فوری جدیدترین آگهی‌های املاک، خودرو، استوک، طلا، نوبت‌دهی مرز تمرچین و نیازمندی‌های روز پیرانشهر به کانال تلگرام ما بپیوندید.</p>
      </div>
      <div class="tg-banner-action">
        <a href="https://t.me/piran_cinter" target="_blank" class="btn-join-tg">
          <i class="fab fa-telegram-plane"></i> عضویت در کانال تلگرام
        </a>
      </div>
    </div>
  </section>"""

html = html.replace(old_ai_box, new_tg_box)

# Update addModal Category dropdown & Add Trade checkbox
old_add_cat = """          <div class="form-group">
            <label class="form-label">دسته‌بندی</label>
            <select id="newCategory" class="input-field select-field" required>
              <option value="آپارتمان">آپارتمان</option>
              <option value="ویلایی">خانه ویلایی</option>
              <option value="تجاری/مغازه">تجاری و مغازه</option>
              <option value="زمین مسکونی">زمین مسکونی</option>
              <option value="تجاری/انبار">سوله و انبار مرزی</option>
              <option value="سواری">خودرو سواری</option>
              <option value="شاسی‌بلند">شاسی‌بلند / آفرود</option>
              <option value="پیکاپ">پیکاپ و باربری</option>
            </select>
          </div>"""

new_add_cat = """          <div class="form-group">
            <label class="form-label">دسته‌بندی کالا یا خدمت</label>
            <select id="newCategory" class="input-field select-field" required>
              <option value="استوک و معاوضه">🔄 استوک، دست‌دوم و معاوضه</option>
              <option value="مرزنشینی و نوبت‌دهی">🛂 مرزنشینی و نوبت‌دهی کارگران</option>
              <option value="پارچه و لباس کردی">👗 بازار پارچه و لباس کردی</option>
              <option value="طلا، زرگری و صرافی">💰 طلا، زرگری و صرافی (دلار و دینار)</option>
              <option value="گمرک و ترخیص کالا">🌐 گمرک، ترخیص کالا و تمرچین</option>
              <option value="تاکسی و باربری">🚕 تاکسی، دربستی و باربری</option>
              <option value="پزشکان و سلامت">🩺 مطب پزشکان، درمانگاه و سلامت</option>
              <option value="املاک و مستغلات" selected>🏡 املاک و مسکن</option>
              <option value="خودرو و ماشین‌آلات">🚗 خودرو، وانت و ادوات کشاورزی</option>
              <option value="کشاورزی و دامداری">🚜 کشاورزی، دام زنده و نهاده‌ها</option>
              <option value="لوازم خانگی">📺 لوازم خانگی و کالای مرزی</option>
              <option value="مواد غذایی و رستوران">🍞 مواد غذایی، رستورانی و سوپرمارکت</option>
              <option value="آرایشگاه و زیبایی">✂️ آرایشگاه، سالن زیبایی و نوبت‌دهی</option>
              <option value="ورزش و باشگاه‌ها">🏋️‍♂️ ورزش، باشگاه‌ها و استخر</option>
              <option value="نانوایی و قنادی">🥖 نانوایی سنتی، کلانه و قنادی</option>
              <option value="موبایل و دیجیتال">📱 موبایل، لپ‌تاپ و دیجیتال</option>
              <option value="خدمات و کاریابی">💼 خدمات، استادکار و استخدام</option>
              <option value="سایر نیازمندی‌ها">📦 سایر نیازمندی‌ها و متفرقه</option>
            </select>
          </div>"""

html = html.replace(old_add_cat, new_add_cat)

# Add trade checkbox in addModal
trade_checkbox_html = """        <div class="form-group" style="display: flex; align-items: center; gap: 10px; margin-top: 6px;">
          <input type="checkbox" id="newTrade" style="width: 18px; height: 18px; accent-color: #2563EB;">
          <label for="newTrade" style="font-size: 0.9rem; font-weight: 600; cursor: pointer; color: #60A5FA;">
            🔄 مایل به معاوضه کالا با کالا هستم (با ملک، خودرو، طلا یا لوازم)
          </label>
        </div>"""

if 'id="newTrade"' not in html:
    html = html.replace('<div class="form-group" style="display: flex; align-items: center; gap: 10px; margin-top: 10px;">', f'{trade_checkbox_html}\n        <div class="form-group" style="display: flex; align-items: center; gap: 10px; margin-top: 10px;">')

# Update payModal option 3 - remove AI
old_pay_plan_ai = """          <div class="plan-card-option" onclick="selectPlan(this, 'کارشناسی اختصاصی AI', 35000)">
            <h5>کارشناسی هوش مصنوعی 🤖</h5>
            <p>تخمین عادلانه با گزارش کامل</p>
            <strong style="color: var(--brand-red); font-size: 0.85rem;">۳۵,۰۰۰ تومان</strong>
          </div>"""

new_pay_plan_ai = """          <div class="plan-card-option" onclick="selectPlan(this, 'آگهی ویژه تجاری و بازرگانان', 120000)">
            <h5>آگهی ویژه تجاری و اصناف 💎</h5>
            <p>سنجاق در صدر دسته‌بندی + کادر طلایی</p>
            <strong style="color: var(--brand-red); font-size: 0.85rem;">۱۲۰,۰۰۰ تومان</strong>
          </div>"""

html = html.replace(old_pay_plan_ai, new_pay_plan_ai)

# Update mobile bottom bar
old_mobile_bar = """  <!-- Mobile Bottom Navigation Bar (Divar & Torob Style) -->
  <nav class="mobile-bottom-bar">
    <a href="#" class="mobile-bar-item active" onclick="switchTab('properties'); return false;">
      <i class="fas fa-home"></i>
      <span>املاک</span>
    </a>
    <a href="#" class="mobile-bar-item" onclick="switchTab('cars'); return false;">
      <i class="fas fa-car"></i>
      <span>خودرو</span>
    </a>
    <div class="mobile-bar-item mobile-bar-add" onclick="openModal('addModal');">
      <i class="fas fa-plus"></i>
    </div>
    <a href="#" class="mobile-bar-item" onclick="openModal('payModal'); return false;">
      <i class="fas fa-credit-card"></i>
      <span>پرداخت</span>
    </a>
    <a href="tel:09141441234" class="mobile-bar-item">
      <i class="fas fa-headset"></i>
      <span>پشتیبانی</span>
    </a>
  </nav>"""

new_mobile_bar = """  <!-- Mobile Bottom Navigation Bar (Divar & Torob Style) -->
  <nav class="mobile-bottom-bar">
    <a href="#" class="mobile-bar-item active" onclick="filterByCategory('all'); return false;">
      <i class="fas fa-th-large"></i>
      <span>دسته‌ها</span>
    </a>
    <a href="https://t.me/piran_cinter" target="_blank" class="mobile-bar-item" style="color: #0088cc;">
      <i class="fab fa-telegram"></i>
      <span>تلگرام</span>
    </a>
    <div class="mobile-bar-item mobile-bar-add" onclick="openModal('addModal');">
      <i class="fas fa-plus"></i>
    </div>
    <a href="#" class="mobile-bar-item" onclick="openModal('payModal'); return false;">
      <i class="fas fa-credit-card"></i>
      <span>پرداخت</span>
    </a>
    <a href="/admin" class="mobile-bar-item">
      <i class="fas fa-user-shield"></i>
      <span>مدیریت</span>
    </a>
  </nav>"""

html = html.replace(old_mobile_bar, new_mobile_bar)

# Save updated index.html
with open(os.path.join(base_dir, "index.html"), "w", encoding="utf-8") as f:
    f.write(html)
print("index.html updated successfully!")


# ==========================================
# 2. UPDATE styles.css
# ==========================================
with open(os.path.join(base_dir, "styles.css"), "r", encoding="utf-8") as f:
    css = f.read()

extra_styles = """
/* --- 18 Categories Horizontal Scroll Bar --- */
.categories-section {
  max-width: 1200px;
  margin: -10px auto 20px auto;
  padding: 0 16px;
}

.cat-scroll-container {
  display: flex;
  gap: 10px;
  overflow-x: auto;
  padding: 10px 4px 14px 4px;
  scrollbar-width: thin;
  scrollbar-color: rgba(166, 38, 38, 0.4) transparent;
  -webkit-overflow-scrolling: touch;
}

.cat-scroll-container::-webkit-scrollbar {
  height: 6px;
}

.cat-scroll-container::-webkit-scrollbar-thumb {
  background: rgba(166, 38, 38, 0.5);
  border-radius: 10px;
}

.cat-pill-btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 18px;
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.12);
  color: var(--text-light);
  font-family: inherit;
  font-size: 0.88rem;
  font-weight: 500;
  cursor: pointer;
  white-space: nowrap;
  transition: all 0.25s ease;
  flex-shrink: 0;
  box-shadow: 0 2px 8px rgba(0,0,0,0.15);
}

.cat-pill-btn:hover {
  background: rgba(255, 255, 255, 0.12);
  border-color: rgba(255, 255, 255, 0.25);
  transform: translateY(-2px);
}

.cat-pill-btn.active {
  background: linear-gradient(135deg, #A62626 0%, #D32F2F 100%);
  border-color: #EF4444;
  color: #FFFFFF;
  font-weight: 700;
  box-shadow: 0 4px 15px rgba(166, 38, 38, 0.4);
}

.cat-emoji {
  font-size: 1.15rem;
}

/* Telegram Nav Button */
.btn-tg-nav {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: linear-gradient(135deg, #0088cc 0%, #00a8e8 100%);
  color: #fff;
  padding: 8px 14px;
  border-radius: 10px;
  text-decoration: none;
  font-size: 0.86rem;
  font-weight: 600;
  box-shadow: 0 3px 10px rgba(0, 136, 204, 0.35);
  transition: all 0.2s ease;
}

.btn-tg-nav:hover {
  transform: translateY(-1px);
  box-shadow: 0 5px 14px rgba(0, 136, 204, 0.5);
}

.btn-admin-nav {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: rgba(255, 255, 255, 0.07);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: #e2e8f0;
  padding: 8px 12px;
  border-radius: 10px;
  text-decoration: none;
  font-size: 0.86rem;
  transition: all 0.2s ease;
}

.btn-admin-nav:hover {
  background: rgba(255, 255, 255, 0.15);
  color: #fff;
}

/* Telegram Official Banner */
.tg-banner-box {
  max-width: 1200px;
  margin: 30px auto;
  padding: 0 16px;
}

.tg-banner-card {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 24px;
  padding: 24px 28px;
  background: linear-gradient(135deg, rgba(0, 136, 204, 0.15) 0%, rgba(15, 23, 42, 0.75) 100%);
  border: 1px solid rgba(0, 136, 204, 0.35);
  border-radius: 20px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
}

.tg-qr-wrap {
  flex-shrink: 0;
  background: #FFFFFF;
  padding: 6px;
  border-radius: 14px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
}

.tg-qr-img {
  width: 110px;
  height: 110px;
  border-radius: 10px;
  display: block;
}

.tg-banner-content {
  flex: 1;
  min-width: 250px;
}

.tg-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: rgba(0, 136, 204, 0.2);
  color: #38bdf8;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 0.8rem;
  font-weight: 700;
  margin-bottom: 8px;
}

.tg-banner-content h3 {
  font-size: 1.25rem;
  font-weight: 800;
  color: #FFFFFF;
  margin-bottom: 6px;
}

.tg-banner-content p {
  font-size: 0.92rem;
  color: #CBD5E1;
  line-height: 1.6;
}

.tg-banner-action {
  flex-shrink: 0;
}

.btn-join-tg {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: #0088cc;
  color: #FFFFFF;
  padding: 12px 24px;
  border-radius: 12px;
  text-decoration: none;
  font-weight: 700;
  font-size: 0.95rem;
  box-shadow: 0 4px 15px rgba(0, 136, 204, 0.4);
  transition: all 0.2s ease;
}

.btn-join-tg:hover {
  background: #0099e6;
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(0, 136, 204, 0.6);
}

.badge-trade {
  background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%);
  color: #fff;
  padding: 4px 10px;
  border-radius: 6px;
  font-size: 0.75rem;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  gap: 4px;
}
"""

if '.cat-scroll-container' not in css:
    css += extra_styles
    with open(os.path.join(base_dir, "styles.css"), "w", encoding="utf-8") as f:
        f.write(css)
    print("styles.css updated successfully!")


# ==========================================
# 3. UPDATE app.js
# ==========================================
with open(os.path.join(base_dir, "app.js"), "r", encoding="utf-8") as f:
    js = f.read()

# Add categories filter logic
cat_filter_js = """
// Active category state
let selectedCategory = 'all';
let onlyTradeFilter = false;

window.filterByCategory = function(cat, btnElement) {
  selectedCategory = cat;
  
  // Update button active states
  document.querySelectorAll('.cat-pill-btn').forEach(btn => {
    btn.classList.remove('active');
    if (btn.getAttribute('data-cat') === cat) {
      btn.classList.add('active');
    }
  });

  const catSelect = document.getElementById('categoryFilter');
  if (catSelect) {
    catSelect.value = cat;
  }
  
  renderListings();
};

window.toggleTradeFilter = function(tagEl) {
  onlyTradeFilter = !onlyTradeFilter;
  if (tagEl) {
    tagEl.classList.toggle('active', onlyTradeFilter);
  }
  renderListings();
};
"""

if 'window.filterByCategory' not in js:
    js = cat_filter_js + js

# Remove AI badges & AI analysis from card template
js = js.replace('${item.aiVerified ? `<span class="badge-ai"><i class="fas fa-robot"></i> کارشناسی AI</span>` : \'\'}', '')
js = js.replace('${item.aiVerified ? `<span class="badge-ai"><i class="fas fa-robot"></i> کارشناسی AI</span>` : ""}', '')

# Add Trade badge to card
old_card_badges = '${item.urgent ? `<span class="badge-urgent"><i class="fas fa-fire"></i> فروش فوری</span>` : \'\'}'
new_card_badges = '${item.urgent ? `<span class="badge-urgent"><i class="fas fa-fire"></i> فروش فوری</span>` : \'\'} ${item.trade ? `<span class="badge-trade"><i class="fas fa-sync-alt"></i> معاوضه</span>` : \'\'}'
js = js.replace(old_card_badges, new_card_badges)

# Remove AI Analysis block
old_ai_analysis = """          ${item.aiAnalysis ? `
            <div style="background: rgba(16, 185, 129, 0.08); border-right: 3px solid var(--accent-emerald); padding: 6px 10px; border-radius: 6px; font-size: 0.78rem; color: #A7F3D0; margin-bottom: 14px;">
              💡 <strong>تحلیل هوش مصنوعی:</strong> ${item.aiAnalysis}
            </div>
          ` : ''}"""
js = js.replace(old_ai_analysis, '')

# Update renderListings filter logic to check selectedCategory & onlyTradeFilter
old_filter_code = """  const filtered = items.filter(item => {
    const matchesSearch = item.title.includes(searchTerm) || 
                          item.neighborhood.includes(searchTerm) ||
                          item.category.includes(searchTerm);
    const matchesNeighborhood = neighborhood === "all" || item.neighborhood.includes(neighborhood);
    const matchesCategory = category === "all" || item.category.includes(category);
    return matchesSearch && matchesNeighborhood && matchesCategory;
  });"""

new_filter_code = """  const filtered = items.filter(item => {
    const matchesSearch = !searchTerm || 
                          (item.title && item.title.includes(searchTerm)) || 
                          (item.neighborhood && item.neighborhood.includes(searchTerm)) ||
                          (item.category && item.category.includes(searchTerm));
    const matchesNeighborhood = neighborhood === "all" || (item.neighborhood && item.neighborhood.includes(neighborhood));
    
    // Check both dropdown and top category pills
    const activeCat = (category !== "all") ? category : selectedCategory;
    const matchesCategory = (activeCat === "all") || (item.category && item.category.includes(activeCat));
    
    const matchesTrade = !onlyTradeFilter || item.trade === true || (item.title && item.title.includes("معاوضه"));
    return matchesSearch && matchesNeighborhood && matchesCategory && matchesTrade;
  });"""

js = js.replace(old_filter_code, new_filter_code)

# Update Telegram join alert on ad submit
js = js.replace('alert("✅ آگهی شما با موفقیت ثبت شد!");', 'alert("✅ آگهی شما با موفقیت ثبت شد!\\n\\n📢 برای پیگیری و آگاهی از تمام معاملات جدید، در کانال تلگرام ما عضو شوید:\\nhttps://t.me/piran_cinter");')

with open(os.path.join(base_dir, "app.js"), "w", encoding="utf-8") as f:
    f.write(js)
print("app.js updated successfully!")
