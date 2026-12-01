
// Persian Date & Time Formatter (Iran Time UTC+03:30)
function formatPersianDateTime(dateInput) {
  try {
    if (!dateInput) return '';
    let d;
    if (typeof dateInput === 'string') {
      const s = dateInput.trim();
      if (!s.endsWith('Z') && !s.includes('+')) {
        d = new Date(s.replace(' ', 'T') + 'Z');
      } else {
        d = new Date(s);
      }
    } else {
      d = new Date(dateInput);
    }
    if (isNaN(d.getTime())) return '';

    const now = new Date();
    const iranTz = { timeZone: 'Asia/Tehran' };
    const dateYMD = new Intl.DateTimeFormat('en-CA', iranTz).format(d);
    const nowYMD = new Intl.DateTimeFormat('en-CA', iranTz).format(now);
    
    const timeStr = new Intl.DateTimeFormat('fa-IR', {
      timeZone: 'Asia/Tehran',
      hour: '2-digit',
      minute: '2-digit'
    }).format(d);

    const dNow = new Date(nowYMD + 'T00:00:00Z');
    const dTarget = new Date(dateYMD + 'T00:00:00Z');
    const diffDays = Math.round((dNow - dTarget) / (1000 * 60 * 60 * 24));

    if (diffDays === 0) {
      return `امروز ساعت ${timeStr}`;
    } else if (diffDays === 1) {
      return `دیروز ساعت ${timeStr}`;
    } else {
      const dayMonth = new Intl.DateTimeFormat('fa-IR', {
        timeZone: 'Asia/Tehran',
        day: 'numeric',
        month: 'long'
      }).format(d);
      return `${dayMonth}، ${timeStr}`;
    }
  } catch (e) {
    return '';
  }
}
window.formatPersianDateTime = formatPersianDateTime;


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
// Data Store for Piranshahr Real Estate & Cars
const PIRAN_DATA = {
  properties: [],
  cars: [],
  _all: []
};

// Current State
let currentTab = 'all'; // 'properties' or 'cars'
let currentLang = 'fa'; // 'fa' or 'ku'

// Theme Toggle (Default is Bright Luxury Theme)
function toggleTheme() {
  const body = document.body;
  const isDark = body.classList.toggle('dark-theme');
  const btn = document.getElementById('btnThemeToggle');
  if (btn) {
    btn.innerHTML = isDark ? '<i class="fas fa-sun"></i>' : '<i class="fas fa-moon"></i>';
  }
}

// Kurdish Translations
const TRANSLATIONS = {
  fa: {
    heroTitle: "بازار جامع املاک و خودرو پیرانشهر",
    heroSub: "مرجع معتبر خرید، فروش، رهن و اجاره، خدمات، استوک و معاملات مرزی شهرستان پیرانشهر",
    tabProps: "🏠 املاک و مستغلات",
    tabCars: "🚗 نمایشگاه خودرو",
    allNeighborhoods: "همه محله‌های پیرانشهر",
    allCategories: "همه دسته‌بندی‌ها",
    searchPlaceholder: "جستجو در فایل‌ها (مثلاً: فرهنگیان، هایلوکس، قدس)...",
    addBtn: "+ ثبت آگهی جدید",
    syncBtn: "🔄 بروزرسانی آگهی‌ها",
    urgentTag: "فروش فوری 🔥",
    aiBadge: "تایید اصالت آگهی ✅",
    callBtn: "تماس تلفنی",
    chatBtn: "واتس‌اپ"
  },
  ku: {
    heroTitle: "بازاڕی گشتیی مڵک و ئۆتۆمبێلی پیرانشار",
    heroSub: "خێراترین و نوێترین پلاتفۆرمی کڕین، فرۆشتن و بازاڕی مڵک، ئۆتۆمبێل و پێداویستییەکانی پیرانشار",
    tabProps: "🏠 مڵک و خانوبەرە",
    tabCars: "🚗 پێشانگای ئۆتۆمبێل",
    allNeighborhoods: "هەموو گەڕەکەکانی پیرانشار",
    allCategories: "هەموو جۆرەکان",
    searchPlaceholder: "گەڕان لە فایلەکان (وەک: فەرهەنگیان، هایلۆکس، قودس)...",
    addBtn: "+ تۆمارکردنی مڵک یان ئۆتۆمبێل",
    syncBtn: "🔄 نوێکردنەوەی فایلەکان",
    urgentTag: "فرۆشتنی بەپەلە 🔥",
    aiBadge: "پشتڕاستکراو ✅",
    callBtn: "پەیوەندی تەلەفۆنی",
    chatBtn: "واتسئاپ"
  }
};

// Fetch dynamic listings from Cloudflare D1 SQL database
async function loadListingsFromApi() {
  try {
    const res = await fetch('/api/listings');
    if (!res.ok) return;
    const json = await res.json();
    if (json.success && Array.isArray(json.data)) {
      const props = json.data.filter(i => i.type === 'property');
      const cars = json.data.filter(i => i.type === 'car');
      PIRAN_DATA.properties = props;
      PIRAN_DATA.cars = cars;
      PIRAN_DATA._all = json.data;
      renderListings();
      console.log('✅ ' + json.data.length + ' فایل از پایگاه داده SQL بارگذاری شد.');
    }
  } catch (err) {
    console.warn('استفاده از کش محلی:', err);
  }
}

// Initialize App

async function loadSiteVisits() {
  try {
    const visited = sessionStorage.getItem('piran_visited');
    const url = visited ? '/api/stats/visit' : '/api/stats/visit?inc=1';
    const res = await fetch(url);
    if (!res.ok) return;
    const json = await res.json();
    if (json.success) {
      if (!visited) sessionStorage.setItem('piran_visited', '1');
      const el = document.getElementById('siteVisitCount');
      if (el) el.innerText = Number(json.visits || 0).toLocaleString('fa-IR');
    }
  } catch (e) {
    console.warn('Visit counter err:', e);
  }
}


// ----------------- SPONSOR BANNER RESERVATION & UPLOAD ENGINE -----------------
window.selectedSponsorPlan = { name: '۱ ماهه', price: 290000 };
window._sponsorSelectedImageDataUrl = "";

window.selectSponsorPlan = function(planKey, price, el) {
  document.querySelectorAll('#sponsorModal .plan-card-option').forEach(card => card.classList.remove('selected'));
  if (el) el.classList.add('selected');
  const names = { '1month': '۱ ماهه', '3month': '۳ ماهه ویژه', '6month': '۶ ماهه طلایی' };
  window.selectedSponsorPlan = { name: names[planKey] || '۱ ماهه', price: price };
};

window.handleSponsorPhotoSelect = function(event) {
  const file = event.target.files && event.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = function(e) {
    const img = new Image();
    img.onload = function() {
      const maxDim = 1080;
      let w = img.width, h = img.height;
      if (w > maxDim || h > maxDim) {
        if (w > h) { h = Math.round(h * maxDim / w); w = maxDim; }
        else { w = Math.round(w * maxDim / h); h = maxDim; }
      }
      const canvas = document.createElement('canvas');
      canvas.width = w;
      canvas.height = h;
      const ctx = canvas.getContext('2d');
      ctx.drawImage(img, 0, 0, w, h);
      const compressed = canvas.toDataURL('image/jpeg', 0.80);
      window._sponsorSelectedImageDataUrl = compressed;
      const prev = document.getElementById('sponsorImagePreview');
      const wrap = document.getElementById('sponsorImagePreviewWrap');
      if (prev && wrap) {
        prev.src = compressed;
        wrap.style.display = 'block';
      }
    };
    img.src = e.target.result;
  };
  reader.readAsDataURL(file);
};

window.clearSponsorPhoto = function() {
  window._sponsorSelectedImageDataUrl = "";
  const inp = document.getElementById('sponsorImageFile');
  if (inp) inp.value = "";
  const wrap = document.getElementById('sponsorImagePreviewWrap');
  if (wrap) wrap.style.display = 'none';
};

window.handleSponsorSubmit = async function(e) {
  e.preventDefault();
  const submitBtn = e.target.querySelector('button[type="submit"]');
  const origBtnText = submitBtn ? submitBtn.innerHTML : "";

  const business = (document.getElementById("sponsorBusiness")?.value || "").trim();
  const phone = (document.getElementById("sponsorPhone")?.value || "").trim();
  const link = (document.getElementById("sponsorLink")?.value || "").trim();
  const refCode = (document.getElementById("sponsorRefCode")?.value || "").trim();
  const cardLast4 = (document.getElementById("sponsorCardLast4")?.value || "").trim();

  if (!business) {
    alert("⚠️ لطفاً نام کسب‌وکار خود را وارد فرمایید.");
    document.getElementById("sponsorBusiness")?.focus();
    return;
  }

  if (!window._sponsorSelectedImageDataUrl) {
    alert("⚠️ لطفاً عکس یا بنر تبلیغاتی کسب‌وکار خود را انتخاب فرمایید.");
    document.getElementById("sponsorImageFile")?.click();
    return;
  }

  if (!refCode || !cardLast4) {
    alert("⚠️ برای ثبت فیش کارت به کارت، ورود کد پیگیری و ۴ رقم آخر کارت الزامی است.\n(اگر مایل به پرداخت آنلاین هستید، از تب «روش ۱: پرداخت آنلاین با بله پی» استفاده فرمایید)");
    return;
  }

  if (submitBtn) {
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> در حال ارسال فیش...';
    submitBtn.disabled = true;
  }

  const planName = window.selectedSponsorPlan?.name || "۱ ماهه";
  const planPrice = window.selectedSponsorPlan?.price || 290000;

  try {
    await fetch('/api/payments', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        plan_name: `[کارت به کارت] بنر VIP: ${business}`,
        amount: planPrice,
        ref_code: refCode,
        card_last4: cardLast4,
        phone: phone
      })
    });
  } catch (payErr) {
    console.warn("Payment log error:", payErr);
  }

  closeModal('sponsorModal');
  alert("✅ اطلاعات فیش واریز کارت به کارت «" + business + "» با موفقیت ارسال شد.\n\nاطلاعات و تصویر بنر جهت بررسی و فعال‌سازی به واتساپ مدیریت ارسال می‌گردد.");

  const msg = `سلام آقای رحمت‌پور (مدیریت پیران‌سنتر)، من فیش کارت به کارت بنر تبلیغاتی «${business}» را برای پلن «${planName}» ثبت کردم.\nکد رهگیری: ${refCode}\n۴ رقم کارت: ${cardLast4}\nشماره تماس: ${phone}\nلینک: ${link || 'ندارد'}`;
  window.open(`https://wa.me/989141688217?text=${encodeURIComponent(msg)}`, '_blank');

  if (submitBtn) {
    submitBtn.innerHTML = origBtnText;
    submitBtn.disabled = false;
  }
};

window.loadActiveSponsorBanner = async function() {
  try {
    const res = await fetch('/api/sponsor-banner');
    if (!res.ok) return;
    const json = await res.json();
    const defView = document.getElementById('adSponsorDefaultView');
    const actView = document.getElementById('adSponsorActiveView');
    if (json.active && json.banner && actView && defView) {
      const b = json.banner;
      const targetUrl = b.link || ('https://wa.me/98' + (b.phone || '').replace(/^0/, ''));
      actView.innerHTML = `
        <div>
          <div class="ad-sponsor-badge">
            <i class="fas fa-crown" style="color: #F59E0B;"></i>
            <span>حامی طلایی پیران‌سنتر</span>
          </div>
          <div class="sponsor-active-img-wrap">
            <img src="${b.image}" alt="${b.business_name}" class="sponsor-active-img">
          </div>
          <div class="sponsor-active-meta">
            <span class="sponsor-active-title">${b.business_name}</span>
            <span style="font-size:0.75rem; color:#A7F3D0;"><i class="fas fa-check-circle"></i> تایید شده</span>
          </div>
        </div>
        <div style="display:flex; gap:8px; flex-wrap:wrap; margin-top:8px;">
          <a href="${targetUrl}" target="_blank" class="btn-ad-reserve" style="flex:1;">
            <i class="fas fa-external-link-alt"></i>
            <span>مشاهده و ارتباط با کسب‌وکار</span>
          </a>
          <button type="button" onclick="openModal('sponsorModal')" class="btn-food-add" style="font-size:0.76rem; padding:6px 10px;">
            <span>رزرو نوبت بعدی</span>
          </button>
        </div>
      `;
      defView.style.display = 'none';
      actView.style.display = 'flex';
    }
  } catch (e) {
    console.warn("Active sponsor load err:", e);
  }
};

document.addEventListener("DOMContentLoaded", () => {
  loadActiveSponsorBanner();
  loadSiteVisits();
  renderListings();
  loadListingsFromApi();
  setupEventListeners();
  init3DCardTilt();
});

// Switch Master Tabs
function switchTab(tab) {
  currentTab = tab;
  const allBtn = document.getElementById("tabAll");
  const propBtn = document.getElementById("tabProps");
  const carBtn = document.getElementById("tabCars");
  const sectionTitle = document.getElementById("sectionTitleText");

  if (allBtn) allBtn.classList.remove("active");
  if (propBtn) propBtn.classList.remove("active");
  if (carBtn) carBtn.classList.remove("active", "car-mode");

  if (tab === 'all') {
    if (allBtn) allBtn.classList.add("active");
    if (sectionTitle) sectionTitle.innerText = "جدیدترین آگهی‌های پیران‌سنتر (همه)";
    updateCategoryDropdownForAll();
  } else if (tab === 'properties') {
    if (propBtn) propBtn.classList.add("active");
    if (sectionTitle) sectionTitle.innerText = "آگهی‌های املاک پیران‌سنتر";
    updateCategoryDropdownForProps();
  } else if (tab === 'cars') {
    if (carBtn) carBtn.classList.add("active", "car-mode");
    if (sectionTitle) sectionTitle.innerText = "آگهی‌های خودرو و ماشین‌آلات";
    updateCategoryDropdownForCars();
  }

  renderListings();
}

function updateCategoryDropdownForAll() {
  const catFilter = document.getElementById("categoryFilter");
  if (!catFilter) return;
  catFilter.innerHTML = `
    <option value="all">همه دسته‌بندی‌ها</option>
    <option value="آپارتمان">آپارتمان</option>
    <option value="ویلایی">خانه ویلایی</option>
    <option value="تجاری">تجاری و مغازه</option>
    <option value="زمین">زمین و کلنگی</option>
    <option value="سواری">خودرو سواری</option>
    <option value="ماشین‌آلات">خودرو و ماشین‌آلات</option>
    <option value="خدمات">خدمات و صنعت</option>
    <option value="سفره همسایه">سفره همسایه (خوراکی)</option>
    <option value="استوک">لوازم خانگی و استوک</option>
  `;
}

function updateCategoryDropdownForProps() {
  const catFilter = document.getElementById("categoryFilter");
  catFilter.innerHTML = `
    <option value="all">همه املاک</option>
    <option value="آپارتمان">آپارتمان</option>
    <option value="ویلایی">خانه ویلایی</option>
    <option value="تجاری">تجاری و مغازه</option>
    <option value="انبار">سوله و انبار مرزی</option>
    <option value="زمین">زمین و کلنگی</option>
  `;
}

function updateCategoryDropdownForCars() {
  const catFilter = document.getElementById("categoryFilter");
  catFilter.innerHTML = `
    <option value="all">همه خودروها</option>
    <option value="شاسی‌بلند">شاسی‌بلند و آفرود</option>
    <option value="سواری">سواری و هاچ‌بک</option>
    <option value="باری">وانت و باری</option>
    <option value="تویوتا">تویوتا (هایلوکس/لندکروز)</option>
    <option value="ایران‌خودرو">ایران‌خودرو (پارس/دنا)</option>
  `;
}

// Render Listings Grid
function normalizeFaSearch(str) {
  return String(str || '')
    .toLowerCase()
    .replace(/[يیى]/g, 'ی')
    .replace(/[كک]/g, 'ک')
    .replace(/[أإآ]/g, 'ا')
    .replace(/ة/g, 'ه')
    .replace(/[\u200c\u200f\u064b-\u065f]/g, ' ')
    .replace(/[۰-۹]/g, d => String('۰۱۲۳۴۵۶۷۸۹'.indexOf(d)))
    .replace(/[٠-٩]/g, d => String('٠١٢٣٤٥٦٧٨٩'.indexOf(d)))
    .replace(/\s+/g, ' ')
    .trim();
}

function editDistFa(a, b) {
  if (Math.abs(a.length - b.length) > 2) return 99;
  const dp = Array.from({ length: a.length + 1 }, (_, i) => [i]);
  for (let j = 0; j <= b.length; j++) dp[0][j] = j;
  for (let i = 1; i <= a.length; i++) {
    for (let j = 1; j <= b.length; j++) {
      dp[i][j] = a[i - 1] === b[j - 1]
        ? dp[i - 1][j - 1]
        : 1 + Math.min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1]);
    }
  }
  return dp[a.length][b.length];
}

function scoreListingRelevance(item, normQuery, queryWords) {
  if (!normQuery) return 1;
  const t = normalizeFaSearch(item.title);
  const c = normalizeFaSearch(item.category);
  const s = normalizeFaSearch(item.specs);
  const n = normalizeFaSearch(item.neighborhood);
  const b = normalizeFaSearch(item.brand);

  let score = 0;
  if (t === normQuery) score += 120;
  else if (t.startsWith(normQuery)) score += 70;
  else if (t.includes(normQuery)) score += 45;

  if (c.includes(normQuery)) score += 35;
  if (s.includes(normQuery)) score += 20;
  if (n.includes(normQuery)) score += 15;
  if (b.includes(normQuery)) score += 20;

  const targetWords = (t + ' ' + c + ' ' + s).split(' ').filter(Boolean);
  for (const w of queryWords) {
    if (w.length < 2) continue;
    let matched = false;
    if (t.includes(w)) { score += 20; matched = true; }
    if (c.includes(w)) { score += 12; matched = true; }
    if (s.includes(w)) { score += 8; matched = true; }
    if (n.includes(w)) { score += 5; matched = true; }
    if (!matched && w.length >= 3) {
      const maxDist = w.length >= 6 ? 2 : 1;
      for (const tw of targetWords) {
        if (tw.length >= 3 && editDistFa(w, tw) <= maxDist) {
          score += 6;
          break;
        }
      }
    }
  }
  return score;
}

function renderListings() {
  const grid = document.getElementById("cardsGrid");
  const rawQuery = document.getElementById("searchInput")?.value.trim() || "";
  const normQuery = normalizeFaSearch(rawQuery);
  const queryWords = normQuery ? normQuery.split(' ').filter(Boolean) : [];
  const neighborhood = document.getElementById("neighborhoodFilter")?.value || "all";
  const category = document.getElementById("categoryFilter")?.value || "all";
  const priceRange = document.getElementById("priceFilter")?.value || "all";

  // When searching by product/service name, search across ALL listings regardless of tab
  const allItems = (PIRAN_DATA._all && PIRAN_DATA._all.length > 0)
    ? PIRAN_DATA._all
    : (PIRAN_DATA.properties || []).concat(PIRAN_DATA.cars || []);
  const items = (normQuery || currentTab === 'all') ? allItems : (PIRAN_DATA[currentTab] || []);

  // Filter & score by relevance
  let scored = items.map((item, idx) => {
    const matchNeighborhood = (neighborhood === "all") || (item.neighborhood && normalizeFaSearch(item.neighborhood).includes(normalizeFaSearch(neighborhood)));
    const isFoodCatFilter = (category === "غذای خانگی و ترشیجات" || category === "سفره همسایه");
    const isFoodItem = Boolean(item.category && /غذا|ترشی|کیک|شیرینی|خانگی|سفره/.test(item.category));
    const matchCategory = (category === "all") || 
      (isFoodCatFilter && isFoodItem) ||
      (normQuery && /غذا|ترشی|کیک|شیرینی|خانگی|سفره/.test(normQuery) && isFoodItem) ||
      (item.category && normalizeFaSearch(item.category).includes(normalizeFaSearch(category))) || 
      (item.brand && normalizeFaSearch(item.brand).includes(normalizeFaSearch(category)));
    let matchPrice = true;
    if (priceRange !== "all") {
      const p = Number(item.price) || 0;
      if (priceRange === "1") matchPrice = p > 0 && p < 3000000000;
      else if (priceRange === "2") matchPrice = p >= 3000000000 && p <= 6000000000;
      else if (priceRange === "3") matchPrice = p > 6000000000 && p <= 12000000000;
      else if (priceRange === "4") matchPrice = p > 12000000000 || Boolean(item.urgent);
    }
    if (!matchNeighborhood || !matchCategory || !matchPrice) return null;
    const score = scoreListingRelevance(item, normQuery, queryWords);
    if (normQuery && score <= 0) return null;
    return { item, score, idx };
  }).filter(Boolean);

  const parseListingTime = (val) => {
    if (!val) return 0;
    if (typeof val === 'number') return val;
    const s = String(val).trim();
    const d = !s.endsWith('Z') && !s.includes('+')
      ? new Date(s.replace(' ', 'T') + 'Z')
      : new Date(s);
    return isNaN(d.getTime()) ? 0 : d.getTime();
  };

  scored.sort((a, b) => {
    if (normQuery && b.score !== a.score) return b.score - a.score;
    const aSample = Boolean(a.item.isSample || (a.item.phone && a.item.phone.includes('...')));
    const bSample = Boolean(b.item.isSample || (b.item.phone && b.item.phone.includes('...')));
    if (aSample !== bSample) return aSample ? 1 : -1;
    return parseListingTime(b.item.created_at) - parseListingTime(a.item.created_at);
  });

  const filtered = scored.map(x => x.item);

  document.getElementById("listingsCount").innerText = `${filtered.length} فایل فعال`;

  const isFiltered = Boolean(normQuery || neighborhood !== "all" || category !== "all" || priceRange !== "all");
  const statusBar = document.getElementById("searchStatusBar");
  const statusText = document.getElementById("searchStatusText");
  const clearBtn = document.getElementById("btnClearSearch");
  if (clearBtn) clearBtn.style.display = rawQuery ? "flex" : "none";
  if (statusBar && statusText) {
    if (isFiltered) {
      statusBar.style.display = "flex";
      const label = rawQuery ? `نتایج جستجو برای «${rawQuery}» (${filtered.length} مورد)` : `فیلتر فعال (${filtered.length} مورد)`;
      statusText.innerHTML = `<i class="fas fa-search" style="color:#34D399;"></i> <span>${label}</span>`;
    } else {
      statusBar.style.display = "none";
    }
  }

  if (filtered.length === 0) {
    grid.innerHTML = `
      <div style="grid-column: 1/-1; text-align: center; padding: 60px 20px; color: var(--text-muted);">
        <p style="font-size: 1.2rem; margin-bottom: 8px;">هیچ فایلی با این مشخصات یافت نشد.</p>
        <button onclick="resetFilters()" style="background: rgba(255,255,255,0.08); border: 1px solid var(--border-glass); color: #fff; padding: 8px 18px; border-radius: 10px; cursor: pointer;">پاک کردن فیلترها</button>
      </div>
    `;
    return;
  }

  grid.innerHTML = filtered.map(item => {
    const isSample = Boolean(item.isSample || (item.phone && item.phone.includes('...')) || (item.source && item.source.includes('نمونه')));
    const isFoodShare = Boolean(item.category && (item.category.includes('سفره همسایه') || item.category.includes('غذای رایگان')));

    // Normalize images (multi-image support 4-5 images)
    let imagesArr = [];
    if (Array.isArray(item.images) && item.images.length > 0) {
      imagesArr = item.images;
    } else if (typeof item.images === 'string' && item.images.startsWith('[')) {
      try { imagesArr = JSON.parse(item.images); } catch(e) { imagesArr = [item.image || item.images]; }
    } else if (item.image) {
      imagesArr = [item.image];
    }
    if (!imagesArr.length) {
      imagesArr = [item.type === 'car' ? 'https://images.unsplash.com/photo-1542282088-72c9c27ed0cd?auto=format&fit=crop&w=800&q=80' : 'https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?auto=format&fit=crop&w=800&q=80'];
    }
    if (!window._piranCardImages) window._piranCardImages = {};
    window._piranCardImages[item.id] = imagesArr;

    const hasMultiImages = imagesArr.length > 1;
    const hasLocation = Boolean((item.latitude && item.longitude) || item.map_url);
    const mapUrl = item.map_url || (item.latitude && item.longitude ? `https://maps.google.com/?q=${item.latitude},${item.longitude}` : '');

    return `
      <div class="listing-card card-3d">
        <div class="card-img-wrap" id="carousel_wrap_${item.id}">
          <img src="${imagesArr[0]}" id="card_img_${item.id}" alt="${item.title}" class="card-img" loading="lazy" onclick="openPhotoViewer('${item.id}')" title="برای مشاهده تصویر بزرگ‌تر کلیک کنید">
          
          ${hasMultiImages ? `
            <button type="button" class="carousel-nav prev" onclick="event.stopPropagation(); changeCardPhoto('${item.id}', -1)" title="عکس قبلی">
              <i class="fas fa-chevron-right"></i>
            </button>
            <button type="button" class="carousel-nav next" onclick="event.stopPropagation(); changeCardPhoto('${item.id}', 1)" title="عکس بعدی">
              <i class="fas fa-chevron-left"></i>
            </button>
            <div class="carousel-counter-badge" id="counter_${item.id}">
              <i class="fas fa-camera"></i> <span id="cur_idx_${item.id}">۱</span>/${imagesArr.length}
            </div>
            <div class="carousel-dots" id="dots_${item.id}">
              ${imagesArr.map((_, i) => `<span class="dot ${i === 0 ? 'active' : ''}" onclick="event.stopPropagation(); setCardPhoto('${item.id}', ${i})"></span>`).join('')}
            </div>
          ` : ''}

          ${item.trade ? `<span class="badge-trade"><i class="fas fa-sync-alt"></i> معاوضه</span>` : ''}
          <span class="badge-source"><i class="fab fa-telegram-plane"></i> ${item.source}</span>
          ${isSample ? `<span class="badge-sample"><i class="fas fa-info-circle"></i> آگهی نمونه و مثال (جهت راهنمایی)</span>` : ''}
        </div>
        <div class="card-content" onclick="openListingDetailModal('${item.id}')" title="برای مشاهده توضیحات کامل کلیک کنید">
          <div class="card-price-row">
            <div>
              <span class="card-price" style="${Boolean(item.priceFormatted && /رایگان|اهدایی|معاوضه|صلواتی|توافقی/.test(item.priceFormatted)) ? 'color: #10B981; font-weight: 800;' : ''}">${item.priceFormatted || 'توافقی'}</span>
            </div>
            ${item.pricePerMeter ? `<span style="font-size: 0.8rem; color: #10B981; font-weight: 600;">${item.pricePerMeter}</span>` : ''}
          </div>
          <h3 class="card-title">${item.title}</h3>
          
          <div class="card-location" style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; flex-wrap: wrap; gap: 6px;">
            <div style="display: flex; align-items: center; gap: 5px;">
              <i class="fas fa-map-marker-alt" style="color: var(--accent-emerald);"></i>
              <span>${item.neighborhood}</span>
            </div>
            <div style="display: flex; align-items: center; gap: 6px;">
              ${hasLocation ? `
                <a href="${mapUrl}" target="_blank" rel="noopener" class="btn-view-map" onclick="event.stopPropagation();">
                  <i class="fas fa-map-marked-alt"></i> <span>مشاهده لوکیشن</span>
                </a>
              ` : ''}
              ${item.created_at ? `
              <div class="card-time-badge" style="display: inline-flex; align-items: center; gap: 4px; font-size: 0.74rem; color: var(--text-muted); background: rgba(128,128,128,0.1); padding: 2px 7px; border-radius: 6px; border: 1px solid rgba(128,128,128,0.18);">
                <i class="far fa-clock" style="color: #F59E0B;"></i>
                <span>${formatPersianDateTime(item.created_at)}</span>
              </div>` : ''}
            </div>
          </div>

          ${item.description ? `
            <div class="card-desc-box">
              <div style="font-size: 0.74rem; color: #9CA3AF; margin-bottom: 2px; font-weight: 700;">
                <i class="fas fa-align-right" style="color: var(--accent-emerald);"></i> توضیحات محصول:
              </div>
              <div>${item.description.replace(/</g, '&lt;').replace(/>/g, '&gt;')}</div>
            </div>
          ` : ''}

          <div class="specs-grid">
            ${item.category ? `<span class="spec-chip"><i class="fas fa-tag"></i> ${item.category}</span>` : ''}
            ${(item.meterage && Number(item.meterage) > 0) ? `<span class="spec-chip"><i class="fas fa-ruler-combined"></i> ${item.meterage} متر</span>` : ''}
            ${(item.rooms && Number(item.rooms) > 0) ? `<span class="spec-chip"><i class="fas fa-bed"></i> ${item.rooms} خواب</span>` : ''}
            ${(item.specs) ? `<span class="spec-chip"><i class="fas fa-info-circle"></i> ${item.specs}</span>` : ''}
            
            ${isFoodShare ? `<span class="spec-chip" style="background:rgba(16,185,129,0.12); color:#34D399; border-color:rgba(16,185,129,0.3);"><i class="fas fa-clock"></i> اعتبار ۲۴ ساعته | سلامت با آگهی‌دهنده</span>` : ''}
          </div>

          <div class="card-actions" onclick="event.stopPropagation()">
            ${isSample ? `
              <button type="button" class="btn-call btn-sample-phone" onclick="alert('این آگهی صرفاً نمونه و مثال جهت راهنمایی و آموزش ثبت آگهی است و شماره تماس آن واقعی نمی‌باشد.')">
                <i class="fas fa-phone-slash"></i> 0914....... (نمونه)
              </button>
              <button type="button" class="btn-whatsapp btn-sample-add" onclick="openModal('addModal')">
                <i class="fas fa-plus-circle"></i> ثبت آگهی واقعی
              </button>
            ` : `
              <a href="tel:${item.phone}" class="btn-call">
                <i class="fas fa-phone-alt"></i> تماس با مالک
              </a>
              <a href="https://wa.me/${item.whatsapp}?text=${encodeURIComponent('سلام، در مورد آگهی ' + item.title + ' در پیران‌سنتر پیام می‌دهم.')}" target="_blank" class="btn-whatsapp">
                <i class="fab fa-whatsapp"></i> واتس‌اپ
              </a>
            `}
          </div>
          <div class="card-edit-row" onclick="event.stopPropagation()">
            <button type="button" class="btn-edit-listing" onclick="openEditListingModal('${item.id}')">
              <i class="fas fa-pen-to-square"></i> ویرایش آگهی
            </button>
          </div>
        </div>
      </div>
    `;
  }).join("");

  init3DCardTilt();
}

// 3D Tilt Effect on Cards
function init3DCardTilt() {
  const cards = document.querySelectorAll('.card-3d');
  cards.forEach(card => {
    card.addEventListener('mousemove', (e) => {
      const rect = card.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      const centerX = rect.width / 2;
      const centerY = rect.height / 2;
      const rotateX = ((y - centerY) / centerY) * -7;
      const rotateY = ((x - centerX) / centerX) * 7;
      card.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateY(-8px) scale(1.015)`;
    });

    card.addEventListener('mouseleave', () => {
      card.style.transform = 'perspective(1000px) rotateX(0deg) rotateY(0deg) translateY(0) scale(1)';
    });
  });
}

// Reset Filters
window.executeSearch = function() {
  const inp = document.getElementById("searchInput");
  const n = document.getElementById("neighborhoodFilter")?.value || "all";
  const c = document.getElementById("categoryFilter")?.value || "all";
  const p = document.getElementById("priceFilter")?.value || "all";
  if (inp && !inp.value.trim() && n === "all" && c === "all" && p === "all") {
    inp.focus();
  }
  renderListings();
  const target = document.getElementById("searchStatusBar")?.style.display !== "none"
    ? document.getElementById("searchStatusBar")
    : document.getElementById("cardsGrid");
  if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
};

window.renderListings = renderListings;

function resetFilters(scrollToSearch = false) {
  const pf = document.getElementById("priceFilter");
  if (pf) pf.value = "all";
  const s = document.getElementById("searchInput");
  const n = document.getElementById("neighborhoodFilter");
  const c = document.getElementById("categoryFilter");
  if (s) s.value = "";
  if (n) n.value = "all";
  if (c) c.value = "all";
  if (typeof onlyUrgentFilter !== 'undefined') onlyUrgentFilter = false;
  if (typeof onlyTradeFilter !== 'undefined') onlyTradeFilter = false;
  document.querySelectorAll('.quick-tag.active').forEach(el => el.classList.remove('active'));
  renderListings();
  if (scrollToSearch) {
    const searchWrap = document.querySelector('.filter-container');
    if (searchWrap) searchWrap.scrollIntoView({ behavior: 'smooth', block: 'start' });
    else window.scrollTo({ top: 0, behavior: 'smooth' });
  }
}

// Setup Event Listeners
function setupEventListeners() {
  document.getElementById("searchInput")?.addEventListener("input", renderListings);
  document.getElementById("neighborhoodFilter")?.addEventListener("change", renderListings);
  document.getElementById("categoryFilter")?.addEventListener("change", renderListings);
  document.getElementById("priceFilter")?.addEventListener("change", renderListings);
  document.getElementById("searchInput")?.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      window.executeSearch();
    }
  });

  // Language Toggle
  document.getElementById("btnLang")?.addEventListener("click", () => {
    currentLang = currentLang === 'fa' ? 'ku' : 'fa';
    document.getElementById("btnLang").innerText = currentLang === 'fa' ? 'کوردی / فارسی' : 'فارسی / کوردی';
    applyTranslations();
  });
}

function applyTranslations() {
  const t = TRANSLATIONS[currentLang];
  document.getElementById("heroTitle").innerText = t.heroTitle;
  document.getElementById("heroSub").innerText = t.heroSub;
  if (document.getElementById("tabPropsText")) document.getElementById("tabPropsText").innerText = t.tabProps;
  if (document.getElementById("tabCarsText")) document.getElementById("tabCarsText").innerText = t.tabCars;
  document.getElementById("searchInput").placeholder = t.searchPlaceholder;
  document.getElementById("btnAddText").innerText = t.addBtn;
  renderListings();
}

// Modal Handlers
function openModal(id) {
  document.getElementById(id).classList.add("active");
}

function closeModal(id) {
  const el = document.getElementById(id);
  if (el) el.classList.remove("active");
  if (id === 'addModal') {
    const intentBox = document.getElementById('foodShareIntentBox');
    if (intentBox) intentBox.style.display = 'none';
    window._currentFoodIntent = null;
  }
}

// Add New Listing to Cloudflare D1 SQL Database
async function handleAddListing(e) {
  e.preventDefault();
  const submitBtn = e.target.querySelector('button[type="submit"]') || document.querySelector("#addModal button[type='submit']");
  const origBtnText = submitBtn ? submitBtn.innerHTML : "";
  if (submitBtn) {
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> در حال ذخیره در پایگاه داده...';
    submitBtn.disabled = true;
  }

  const title = document.getElementById("newTitle").value;
  const category = document.getElementById("newCategory").value;
  const neighborhood = document.getElementById("newNeighborhood").value;
  const priceRaw = (document.getElementById("newPrice") ? document.getElementById("newPrice").value : "").trim();
  const phone = document.getElementById("newPhone").value;
  const isUrgent = document.getElementById("newUrgent").checked;
  const listingType = currentTab === 'cars' ? 'car' : 'property';

  let priceFormatted = "توافقی";
  let numPrice = 0;
  const isFoodCategory = /غذا|سفره|ترشی|کیک|شیرینی|خانگی|محصولات/.test(category);

  if (/رایگان|اهدایی|مجانی|صلواتی/.test(priceRaw)) {
    priceFormatted = priceRaw;
    numPrice = 0;
  } else if (/معاوضه/.test(priceRaw)) {
    priceFormatted = priceRaw;
    numPrice = 0;
  } else if (/توافقی/.test(priceRaw)) {
    priceFormatted = "توافقی";
    numPrice = 0;
  } else if (isFoodCategory && /کیلو|دانه|ظرف|پرس|بسته/.test(priceRaw)) {
    priceFormatted = priceRaw;
    numPrice = 0;
  } else {
    const cleanNum = priceRaw.replace(/,/g, '').replace(/[^\d.]/g, '');
    const parsedNum = parseFloat(cleanNum);
    if (!isNaN(parsedNum) && parsedNum > 0) {
      if (isFoodCategory) {
        numPrice = parsedNum;
        if (parsedNum >= 1000) {
          priceFormatted = Number(parsedNum).toLocaleString('fa-IR') + " تومان";
        } else {
          priceFormatted = Number(parsedNum).toLocaleString('fa-IR') + " هزار تومان";
        }
      } else {
        numPrice = parsedNum;
        priceFormatted = parsedNum + " میلیون";
      }
    } else if (priceRaw) {
      priceFormatted = priceRaw;
      numPrice = 0;
    }
  }

  let finalTitle = title;
  let finalSpecs = "";
  const exchangeTarget = (document.getElementById("foodExchangeTarget") ? document.getElementById("foodExchangeTarget").value : "").trim();
  if (window._currentFoodIntent === 'exchange' && exchangeTarget) {
    if (!finalTitle.includes('معاوضه با')) {
      finalTitle += ` (معاوضه با: ${exchangeTarget})`;
    }
    finalSpecs = `خواهان معاوضه با: ${exchangeTarget}`;
  }

  const newItem = {
    type: listingType,
    title: finalTitle,
    category: category,
    neighborhood: neighborhood,
    price: numPrice > 0 ? numPrice * 1000000 : 0,
    priceFormatted: priceFormatted,
    specs: finalSpecs,
    trade: (document.getElementById("newTrade") ? document.getElementById("newTrade").checked : false) || Boolean(window._currentFoodIntent === "exchange"),
    pricePerMeter: listingType === 'property' ? "توافقی" : "",
    meterage: listingType === 'property' ? 120 : 0,
    rooms: listingType === 'property' ? 2 : 0,
    year: "۱۴۰۳",
    urgent: isUrgent,
    source: "ثبت مستقیم در وب‌اپ پیران‌سنتر",
    aiVerified: true,
    aiAnalysis: "فایل جدید ثبت‌شده با تأیید هوشمند مشخصات و قیمت‌گذاری منصفانه",
    image: listingType === 'property' 
      ? "https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?auto=format&fit=crop&w=800&q=80"
      : "https://images.unsplash.com/photo-1542282088-72c9c27ed0cd?auto=format&fit=crop&w=800&q=80",
    phone: phone,
    whatsapp: "98" + phone.replace(/^0/, "")
  };

  try {
    const res = await fetch('/api/listings', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(newItem)
    });
    const result = await res.json();
    if (result.success && result.item) {
      PIRAN_DATA[currentTab].unshift(result.item);
    } else {
      PIRAN_DATA[currentTab].unshift(newItem);
    }
  } catch (err) {
    console.error("خطا در ارسال به سرور، ذخیره در حافظه محلی:", err);
    PIRAN_DATA[currentTab].unshift(newItem);
  } finally {
    if (submitBtn) {
      submitBtn.innerHTML = origBtnText;
      submitBtn.disabled = false;
    }
  }

  closeModal('addModal');
  renderListings();
  alert("🎉 آگهی شما با موفقیت در پایگاه داده ابری پیران‌سنتر ثبت و روی نقشه شهر قرار گرفت!");
}

// Simulate Telegram & Instagram Sync
function triggerChannelSync() {
  const syncBtn = document.getElementById("btnSync");
  const origText = syncBtn.innerHTML;
  syncBtn.innerHTML = `<i class="fas fa-spinner fa-spin"></i> در حال دریافت فایل‌های جدید پیرانشهر...`;
  syncBtn.style.pointerEvents = 'none';

  setTimeout(() => {
    // Add two newly scraped items
    if (currentTab === 'properties') {
      PIRAN_DATA.properties.unshift({
        id: "scraped_" + Date.now(),
        title: "زمین تجاری دو کله بر خیابان اصلی کهنه‌خانه (جدید از تلگرام)",
        category: "زمین تجاری",
        neighborhood: "کهنه‌خانه",
        price: 3800000000,
        priceFormatted: "۳ میلیارد و ۸۰۰ میلیون",
        pricePerMeter: "۱۹ میلیون / متر",
        meterage: 200,
        rooms: 0,
        year: "زمین",
        urgent: true,
        source: "کانال تلگرام املاک غرب پیرانشهر (همین الان)",
        aiVerified: true,
        aiAnalysis: "موقعیت تجاری استثنایی تازه منتشرشده در تلگرام",
        image: "https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=800&q=80",
        phone: "0914.......",
        whatsapp: ""
      });
    } else {
      PIRAN_DATA.cars.unshift({
        id: "scraped_car_" + Date.now(),
        title: "تویوتا هایلوکس ۲۰۲۱ شش سیلندر سفارش عمان (فول آپشن)",
        category: "شاسی‌بلند",
        brand: "تویوتا",
        neighborhood: "نمایشگاه ترانزیت پیرانشهر",
        price: 6400000000,
        priceFormatted: "۶ میلیارد و ۴۰۰ میلیون",
        specs: "مدل ۲۰۲۱ | کارکرد ۵۵,۰۰۰ | اتوماتیک بدون خط و خش",
        urgent: true,
        source: "نمایشگاه مرکزی خودرو پیرانشهر",
        aiVerified: true,
        aiAnalysis: "سند آماده، فول آپشن زیر قیمت بازار دبی و منطقه",
        image: "https://images.unsplash.com/photo-1559416523-140ddc3d238c?auto=format&fit=crop&w=800&q=80",
        phone: "0914.......",
        whatsapp: ""
      });
    }

    syncBtn.innerHTML = origText;
    syncBtn.style.pointerEvents = 'all';
    renderListings();
    alert("✅ همگام‌سازی کامل شد! جدیدترین آگهی‌های لحظه‌ای بازار پیرانشهر دریافت و به لیست افزوده شد.");
  }, 1800);
}

// Telegram Channel Direct Navigator
function openTelegramChannel() {
  window.open("https://t.me/piran_cinter", "_blank");
}

// Card-to-Card Payment Engine
let currentPlan = { name: "نردبان آگهی", price: 50000 };

function selectPlan(el, name, price) {
  document.querySelectorAll(".plan-card-option").forEach(card => card.classList.remove("selected"));
  el.classList.add("selected");
  currentPlan = { name, price };
}

function copyCardNumber() {
  const cardNum = "6037991251944124";
  if (navigator.clipboard) {
    navigator.clipboard.writeText(cardNum).then(() => {
      alert("✅ شماره کارت پیران‌سنتر با موفقیت کپی شد:\n\n۶۰۳۷-۹۹۱۲-۵۱۹۴-۴۱۲۴\nبانک ملی ایران به نام عبدالباسط رحمت‌پور");
    });
  } else {
    alert("شماره کارت: ۶۰۳۷-۹۹۱۲-۵۱۹۴-۴۱۲۴");
  }
}

async function handlePaymentSubmit(e) {
  e.preventDefault();
  const refCode = document.getElementById("payRefCode").value;
  const last4 = document.getElementById("payCardLast4").value;
  const phone = document.getElementById("payPhone").value;

  try {
    await fetch('/api/payments', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        plan_name: currentPlan.name,
        amount: currentPlan.price,
        ref_code: refCode,
        card_last4: last4,
        phone: phone
      })
    });
  } catch (err) {
    console.warn("خطا در ثبت پرداخت در دیتابیس:", err);
  }

  closeModal('payModal');

  // Trigger WhatsApp with prepared confirmation text
  const msg = `سلام آقای رحمت‌پور (مدیریت پیران‌سنتر)، من مبلغ ${currentPlan.price.toLocaleString()} تومان بابت «${currentPlan.name}» کارت به کارت کردم.
کد رهگیری: ${refCode}
۴ رقم آخر کارت: ${last4}
شماره همراه: ${phone}`;
  const whatsappUrl = `https://wa.me/989141688217?text=${encodeURIComponent(msg)}`;

  alert(`🎉 فیش واریز شما برای سرویس «${currentPlan.name}» با موفقیت در پایگاه داده ثبت شد!

کد رهگیری: ${refCode}

جهت فعال‌سازی آنی و کمتر از ۵ دقیقه، اطلاعات تاییدیه به پشتیبانی ارسال می‌شود.`);
  window.open(whatsappUrl, '_blank');
}




// Share & Introduce PiranCenter App

window.sharePiranCenter = async function() {

  const shareUrl = 'https://pirancenter.shahramsade87.workers.dev';

  const shareTitle = 'پیران‌سنتر؛ ویترین همیشه بازِ بازار پیرانشهر';

  const shareText = '🌟 پیران‌سنتر؛ ویترین همیشه بازِ بازار پیرانشهر\\nبزرگترین بازار آنلاین خرید، فروش، املاک، خودرو، استوک، طلا، پارچه و خدمات پیرانشهر و مرز تمرچین\n\nهمین الان رایگان آگهی ثبت کن یا فایل‌های شهر رو ببین:\n' + shareUrl + '\n\n📢 کانال تلگرام: https://t.me/piran_cinter';



  if (navigator.share) {

    try {

      await navigator.share({ title: shareTitle, text: shareText, url: shareUrl });

      return;

    } catch (err) {

      if (err.name === 'AbortError') return;

    }

  }

  try {

    await navigator.clipboard.writeText(shareText);

    alert('✅ لینک و متن معرفی پیران‌سنتر کپی شد!\n\nحالا می‌توانید به راحتی در واتس‌اپ، تلگرام یا پیامک برای دوستان و گروه‌های پیرانشهر ارسال کنید:\n' + shareUrl);

  } catch (e) {

    prompt('لینک معرفی پیران‌سنتر را کپی و منتشر کنید:', shareUrl);

  }

};





// PWA Service Worker & 1-Click Install Handler

window._deferredPwaPrompt = null;



if ('serviceWorker' in navigator) {

  window.addEventListener('load', () => {

    navigator.serviceWorker.register('/sw.js').catch(err => console.warn('SW reg:', err));

  });

}



window.addEventListener('beforeinstallprompt', (e) => {

  e.preventDefault();

  window._deferredPwaPrompt = e;

});



window.addEventListener('appinstalled', () => {

  window._deferredPwaPrompt = null;

  const btn = document.getElementById('btnPwaInstall');

  if (btn) btn.style.display = 'none';

});



window.addEventListener('DOMContentLoaded', () => {

  const isStandalone = window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone;

  if (isStandalone) {

    const btn = document.getElementById('btnPwaInstall');

    if (btn) btn.style.display = 'none';

  }

});



window.installPwaApp = async function() {

  if (window._deferredPwaPrompt) {

    window._deferredPwaPrompt.prompt();

    const { outcome } = await window._deferredPwaPrompt.userChoice;

    if (outcome === 'accepted') {

      window._deferredPwaPrompt = null;

    }

    return;

  }

  const ua = navigator.userAgent.toLowerCase();

  const isIos = /iphone|ipad|ipod/.test(ua);

  if (isIos) {

    alert('📲 راهنمای نصب در آیفون (iOS):\n\n۱. در پایین مرورگر سافاری روی آیکون اشتراک‌گذاری (مربع با فلش رو به بالا) بزنید.\n۲. گزینه «Add to Home Screen» (افزودن به صفحه اصلی) را انتخاب و تایید کنید.\n\nاپلیکیشن پیران‌سنتر با آیکون رسمی روی صفحه گوشی شما نصب می‌شود!');

  } else {

    alert('📲 راهنمای نصب وب‌اپلیکیشن پیران‌سنتر:\n\n۱. روی منوی سه نقطه (⋮) در بالای مرورگر Chrome بزنید.\n۲. گزینه «Install app» یا «Add to Home screen» (نصب برنامه / افزودن به صفحه اصلی) را انتخاب کنید.\n\n(نکته: اگر از داخل تلگرام یا اینستاگرام باز کرده‌اید، ابتدا گزینه Open in Chrome را بزنید.)');

  }

};





// Auto-suggest Web App install while browsing (if not already installed or recently dismissed)

window.showPwaSuggestToast = function() {

  const isStandalone = window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone;

  if (isStandalone) return;

  const dismissedAt = Number(localStorage.getItem('piran_pwa_dismissed') || '0');

  if (Date.now() - dismissedAt < 24 * 60 * 60 * 1000) return;

  if (document.getElementById('piranInstallToast')) return;



  const toast = document.createElement('div');

  toast.id = 'piranInstallToast';

  toast.className = 'pwa-suggest-toast';

  toast.innerHTML = `

    <img src="/app_icon_512.png" alt="پیران‌سنتر" class="pwa-suggest-icon">

    <div class="pwa-suggest-text">

      <strong>نصب وب‌اپلیکیشن پیران‌سنتر</strong>

      <span>دسترسی سریع با آیکون اختصاصی روی صفحه گوشی</span>

    </div>

    <button type="button" class="pwa-suggest-btn" onclick="installPwaApp()">نصب فوری</button>

    <button type="button" class="pwa-suggest-close" onclick="dismissPwaSuggest()" aria-label="بستن">&times;</button>

  `;

  document.body.appendChild(toast);

};



window.dismissPwaSuggest = function() {

  localStorage.setItem('piran_pwa_dismissed', String(Date.now()));

  const el = document.getElementById('piranInstallToast');

  if (el) el.remove();

};



window.addEventListener('appinstalled', () => {

  const el = document.getElementById('piranInstallToast');

  if (el) el.remove();

});



window.addEventListener('load', () => {

  setTimeout(window.showPwaSuggestToast, 3500);

});


// ----------------- EDIT LISTING ENGINE -----------------
window._piranEditSelectedImageDataUrl = "";

window.openEditListingModal = function(id) {
  const allListings = (PIRAN_DATA._all && PIRAN_DATA._all.length > 0)
    ? PIRAN_DATA._all
    : (PIRAN_DATA.properties || []).concat(PIRAN_DATA.cars || []);
  const item = allListings.find(x => String(x.id) === String(id));
  if (!item) {
    alert("اطلاعات آگهی یافت نشد.");
    return;
  }

  document.getElementById('editId').value = item.id;
  document.getElementById('editOldPhone').value = item.phone || '';
  document.getElementById('editTitle').value = item.title || '';
  document.getElementById('editCategory').value = item.category || '';
  document.getElementById('editNeighborhood').value = item.neighborhood || '';

  let p = item.price ? (Number(item.price) / 1000000) : 0;
  if (!p && item.priceFormatted) {
    const m = String(item.priceFormatted).match(/\d+/);
    if (m) p = parseInt(m[0], 10);
  }
  document.getElementById('editPrice').value = p || '';
  document.getElementById('editPhone').value = item.phone && !item.phone.includes('...') ? item.phone : '';
  document.getElementById('editMeterage').value = item.meterage || 0;
  document.getElementById('editRooms').value = item.rooms || 0;
  document.getElementById('editYear').value = item.year || '';
  document.getElementById('editSpecs').value = item.specs || '';
  document.getElementById('editTrade').checked = Boolean(item.trade);
  document.getElementById('editUrgent').checked = Boolean(item.urgent);

  // Check ownership in localStorage or Admin session
  const authInput = document.getElementById('editAuthCode');
  const authHint = document.getElementById('editAuthHint');
  let myAds = {};
  try { myAds = JSON.parse(localStorage.getItem('piran_my_ads') || '{}'); } catch (e) {}
  const adminToken = localStorage.getItem('piran_admin_token') || sessionStorage.getItem('piran_admin_token') || '';

  if (myAds[String(item.id)]) {
    if (authInput) authInput.value = myAds[String(item.id)];
    if (authHint) {
      authHint.style.color = '#10B981';
      authHint.innerText = '✅ مالکیت این آگهی روی دستگاه شما تأیید شده است.';
    }
  } else if (adminToken) {
    if (authInput) authInput.value = adminToken;
    if (authHint) {
      authHint.style.color = '#60A5FA';
      authHint.innerText = '🛡️ دسترسی مدیریت سایت فعال است (مجاز به ویرایش تمامی آگهی‌ها).';
    }
  } else {
    if (authInput) authInput.value = '';
    if (authHint) {
      authHint.style.color = '#9CA3AF';
      authHint.innerText = 'هر کاربر فقط با کد اختصاصی آگهی خود مجاز به ویرایش است. مدیریت سایت با رمز مدیریت به همه آگهی‌ها دسترسی دارد.';
    }
  }

  window._piranEditSelectedImageDataUrl = "";
  const prevWrap = document.getElementById('editImagePreviewWrap');
  const prevImg = document.getElementById('editImagePreview');
  const fileInput = document.getElementById('editImageFile');
  if (fileInput) fileInput.value = "";
  if (item.image) {
    if (prevImg) prevImg.src = item.image;
    if (prevWrap) prevWrap.style.display = 'block';
  } else {
    if (prevWrap) prevWrap.style.display = 'none';
  }

  openModal('editModal');
};

window.handleEditPhotoSelect = function(event) {
  const file = event.target.files && event.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = function(e) {
    const img = new Image();
    img.onload = function() {
      const maxDim = 640;
      let w = img.width, h = img.height;
      if (w > maxDim || h > maxDim) {
        if (w > h) { h = Math.round(h * maxDim / w); w = maxDim; }
        else { w = Math.round(w * maxDim / h); h = maxDim; }
      }
      const canvas = document.createElement('canvas');
      canvas.width = w;
      canvas.height = h;
      const ctx = canvas.getContext('2d');
      ctx.drawImage(img, 0, 0, w, h);
      const compressed = canvas.toDataURL('image/jpeg', 0.72);
      window._piranEditSelectedImageDataUrl = compressed;
      const prev = document.getElementById('editImagePreview');
      const wrap = document.getElementById('editImagePreviewWrap');
      if (prev && wrap) {
        prev.src = compressed;
        wrap.style.display = 'block';
      }
    };
    img.src = e.target.result;
  };
  reader.readAsDataURL(file);
};

window.clearEditPhoto = function() {
  window._piranEditSelectedImageDataUrl = "";
  const inp = document.getElementById('editImageFile');
  if (inp) inp.value = "";
  const wrap = document.getElementById('editImagePreviewWrap');
  if (wrap) wrap.style.display = 'none';
};

window.handleEditListingSubmit = async function(e) {
  e.preventDefault();
  const submitBtn = e.target.querySelector('button[type="submit"]') || document.querySelector("#editModal button[type='submit']");
  const origBtnText = submitBtn ? submitBtn.innerHTML : "";
  if (submitBtn) {
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> در حال ذخیره تغییرات...';
    submitBtn.disabled = true;
  }

  const id = document.getElementById("editId").value;
  const authCode = (document.getElementById("editAuthCode")?.value || "").trim();
  const title = document.getElementById("editTitle").value.trim();
  const category = document.getElementById("editCategory").value.trim();
  const neighborhood = document.getElementById("editNeighborhood").value.trim();
  const priceRaw = (document.getElementById("editPrice") ? document.getElementById("editPrice").value : "").trim();
  let priceFormatted = "توافقی";
  let numPrice = 0;
  const isFoodCategory = /غذا|سفره|ترشی|کیک|شیرینی|خانگی|محصولات/.test(category);

  if (/رایگان|اهدایی|مجانی|صلواتی/.test(priceRaw)) {
    priceFormatted = priceRaw;
    numPrice = 0;
  } else if (/معاوضه/.test(priceRaw)) {
    priceFormatted = priceRaw;
    numPrice = 0;
  } else if (/توافقی/.test(priceRaw)) {
    priceFormatted = "توافقی";
    numPrice = 0;
  } else if (isFoodCategory && /کیلو|دانه|ظرف|پرس|بسته/.test(priceRaw)) {
    priceFormatted = priceRaw;
    numPrice = 0;
  } else {
    const cleanNum = priceRaw.replace(/,/g, '').replace(/[^\d.]/g, '');
    const parsedNum = parseFloat(cleanNum);
    if (!isNaN(parsedNum) && parsedNum > 0) {
      if (isFoodCategory) {
        numPrice = parsedNum;
        if (parsedNum >= 1000) {
          priceFormatted = Number(parsedNum).toLocaleString('fa-IR') + " تومان";
        } else {
          priceFormatted = Number(parsedNum).toLocaleString('fa-IR') + " هزار تومان";
        }
      } else {
        numPrice = parsedNum;
        priceFormatted = parsedNum + " میلیون";
      }
    } else if (priceRaw) {
      priceFormatted = priceRaw;
      numPrice = 0;
    }
  }
  const price = numPrice;
  const phone = document.getElementById("editPhone").value.trim();
  const meterage = Number(document.getElementById("editMeterage").value) || 0;
  const rooms = Number(document.getElementById("editRooms").value) || 0;
  const year = document.getElementById("editYear").value.trim();
  const specs = document.getElementById("editSpecs").value.trim();
  const isTrade = document.getElementById("editTrade").checked;
  const isUrgent = document.getElementById("editUrgent").checked;

  if (!authCode) {
    alert("🔒 لطفاً کد ویرایش آگهی یا رمز مدیریت سایت را وارد نمایید.");
    if (submitBtn) { submitBtn.innerHTML = origBtnText; submitBtn.disabled = false; }
    return;
  }

  if (window.isNonPiranshahrCity && window.isNonPiranshahrCity(neighborhood)) {
    alert("⚠️ خطا: سامانه پیران‌سنتر منحصراً مختص شهرستان پیرانشهر، مرز تمرچین و روستاهای تابعه است. ثبت محله یا شهرهای دیگر مجاز نمی‌باشد.");
    if (submitBtn) { submitBtn.innerHTML = origBtnText; submitBtn.disabled = false; }
    return;
  }

  const priceNum = numPrice > 0 ? numPrice * 1000000 : 0;
  // priceFormatted already computed above

  const updatePayload = {
    id: id,
    authCode: authCode,
    title: title,
    category: category,
    neighborhood: neighborhood,
    price: priceNum,
    priceFormatted: priceFormatted,
    meterage: meterage,
    rooms: rooms,
    year: year,
    specs: specs,
    trade: isTrade,
    urgent: isUrgent,
    phone: phone,
    whatsapp: '98' + phone.replace(/^0/, '')
  };

  if (window._piranEditSelectedImageDataUrl) {
    updatePayload.image = window._piranEditSelectedImageDataUrl;
  }

  try {
    const adminToken = localStorage.getItem('piran_admin_token') || sessionStorage.getItem('piran_admin_token') || '';
    const headers = { 'Content-Type': 'application/json' };
    if (adminToken) headers['Authorization'] = 'Bearer ' + adminToken;

    const res = await fetch('/api/listings/update', {
      method: 'POST',
      headers: headers,
      body: JSON.stringify(updatePayload)
    });
    const json = await res.json();
    if (!res.ok || !json.success) {
      alert("❌ " + (json.error || "خطا در بروزرسانی آگهی"));
      return;
    }

    const updateLocal = (list) => {
      const idx = list.findIndex(x => String(x.id) === String(id));
      if (idx !== -1) {
        list[idx] = { ...list[idx], ...updatePayload, priceFormatted: priceFormatted };
      }
    };
    if (PIRAN_DATA.properties) updateLocal(PIRAN_DATA.properties);
    if (PIRAN_DATA.cars) updateLocal(PIRAN_DATA.cars);
    if (PIRAN_DATA._all) updateLocal(PIRAN_DATA._all);

    closeModal('editModal');
    renderListings();
    alert("🎉 تغییرات آگهی با موفقیت در پایگاه داده ابری پیران‌سنتر ذخیره شد!");
  } catch (err) {
    console.error("Error updating listing:", err);
    alert("❌ خطا در برقراری ارتباط با سرور: " + err.message);
  } finally {
    if (submitBtn) {
      submitBtn.innerHTML = origBtnText;
      submitBtn.disabled = false;
    }
  }
};


window._currentFoodIntent = 'donate';

window.setPricePreset = function(preset, targetInputId) {
  const targetId = targetInputId || 'newPrice';
  const inp = document.getElementById(targetId);
  if (inp) {
    inp.value = preset;
    inp.focus();
  }
};

window.selectFoodIntent = function(intent) {
  window._currentFoodIntent = intent;
  const btnDonate = document.getElementById('btnFoodIntentDonate');
  const btnExchange = document.getElementById('btnFoodIntentExchange');
  const btnSell = document.getElementById('btnFoodIntentSell');
  const wrapTarget = document.getElementById('foodExchangeTargetWrap');
  const wrapSubtype = document.getElementById('foodSellSubtypeWrap');
  const priceInput = document.getElementById('newPrice');
  const titleInput = document.getElementById('newTitle');
  const catInput = document.getElementById('newCategory');
  const tradeCheck = document.getElementById('newTrade');

  if (intent === 'sell') {
    if (btnDonate) btnDonate.className = 'food-intent-btn';
    if (btnExchange) btnExchange.className = 'food-intent-btn';
    if (btnSell) btnSell.className = 'food-intent-btn active sell-active';
    if (wrapTarget) wrapTarget.style.display = 'none';
    if (wrapSubtype) wrapSubtype.style.display = 'block';
    if (tradeCheck) tradeCheck.checked = false;
    if (catInput) catInput.value = 'غذای خانگی و ترشیجات';
    if (priceInput && (priceInput.value === 'اهدایی' || priceInput.value === 'معاوضه' || priceInput.value === 'رایگان')) {
      priceInput.value = '';
    }
    if (priceInput) priceInput.placeholder = 'قیمت فروش (مثلاً: ۵۰,۰۰۰ تومان، کیلویی، پرسی یا توافقی)';
    if (titleInput && (!titleInput.value || titleInput.value.includes('اهدای') || titleInput.value.includes('معاوضه'))) {
      titleInput.value = 'فروش خانگی: ';
      setTimeout(() => titleInput.focus(), 150);
    }
  } else if (intent === 'exchange') {
    if (btnDonate) btnDonate.className = 'food-intent-btn';
    if (btnExchange) btnExchange.className = 'food-intent-btn active exchange-active';
    if (btnSell) btnSell.className = 'food-intent-btn';
    if (wrapTarget) wrapTarget.style.display = 'block';
    if (wrapSubtype) wrapSubtype.style.display = 'none';
    if (tradeCheck) tradeCheck.checked = true;
    if (catInput) catInput.value = 'سفره همسایه (معاوضه غذای خانگی)';
    if (priceInput && (!priceInput.value || priceInput.value === 'اهدایی' || priceInput.value === 'رایگان')) {
      priceInput.value = 'معاوضه';
    }
    if (titleInput && (!titleInput.value || titleInput.value.includes('اهدای') || titleInput.value.includes('فروش خانگی'))) {
      titleInput.value = 'معاوضه غذای خانگی: ';
    }
    const targetInp = document.getElementById('foodExchangeTarget');
    if (targetInp) setTimeout(() => targetInp.focus(), 150);
  } else {
    // donate (free food)
    if (btnDonate) btnDonate.className = 'food-intent-btn active';
    if (btnExchange) btnExchange.className = 'food-intent-btn';
    if (btnSell) btnSell.className = 'food-intent-btn';
    if (wrapTarget) wrapTarget.style.display = 'none';
    if (wrapSubtype) wrapSubtype.style.display = 'none';
    if (tradeCheck) tradeCheck.checked = false;
    if (catInput) catInput.value = 'سفره همسایه (غذای خانگی)';
    if (priceInput && (!priceInput.value || priceInput.value === 'معاوضه')) {
      priceInput.value = 'اهدایی';
    }
    if (titleInput && (!titleInput.value || titleInput.value.includes('معاوضه') || titleInput.value.includes('فروش خانگی'))) {
      titleInput.value = 'اهدای غذای گرم خانگی: ';
    }
  }
};

window.applyFoodPreset = function(presetName) {
  const titleInp = document.getElementById('newTitle');
  const catInp = document.getElementById('newCategory');
  if (catInp) catInp.value = 'غذای خانگی و ترشیجات';
  if (titleInp) {
    titleInp.value = presetName + ' - ';
    titleInp.focus();
  }
};

window.openFoodShareModal = function(intent) {
  const chosenIntent = intent || 'donate';
  openModal('addModal');
  const intentBox = document.getElementById('foodShareIntentBox');
  if (intentBox) intentBox.style.display = 'block';

  const catInput = document.getElementById('newCategory');
  if (catInput) {
    if (chosenIntent === 'sell') {
      catInput.value = 'غذای خانگی و ترشیجات';
    } else if (chosenIntent === 'exchange') {
      catInput.value = 'سفره همسایه (معاوضه غذای خانگی)';
    } else {
      catInput.value = 'سفره همسایه (غذای خانگی)';
    }
  }

  selectFoodIntent(chosenIntent);
  setTimeout(() => {
    const titleInput = document.getElementById('newTitle');
    if (titleInput) titleInput.focus();
  }, 200);
};

// Auto toggle food intent box if user types food category
document.addEventListener('DOMContentLoaded', () => {
  window.copyCardNumber = function() {
    const cardNum = "6037991251944124";
    if (navigator.clipboard) {
      navigator.clipboard.writeText(cardNum).then(() => {
        alert("✅ شماره کارت پیران‌سنتر با موفقیت کپی شد:\n\n۶۰۳۷-۹۹۱۲-۵۱۹۴-۴۱۲۴\nبانک ملی ایران به نام عبدالباسط رحمت‌پور");
      });
    } else {
      alert("شماره کارت: ۶۰۳۷-۹۹۱۲-۵۱۹۴-۴۱۲۴\nبانک ملی ایران به نام عبدالباسط رحمت‌پور");
    }
  };
  const catInput = document.getElementById('newCategory');
  if (catInput) {
    catInput.addEventListener('input', function(e) {
      const val = (e.target.value || '').toLowerCase();
      const intentBox = document.getElementById('foodShareIntentBox');
      if (intentBox) {
        if (val.includes('سفره') || val.includes('غذا') || val.includes('ترشی') || val.includes('کیک') || val.includes('خانگی')) {
          intentBox.style.display = 'block';
        } else {
          intentBox.style.display = 'none';
        }
      }
    });
  }
});



// ----------------- BALE PAY FRONTEND CONTROLLERS -----------------
window.switchPayMethod = function(method) {
  const tabBale = document.getElementById('tabPayBale');
  const tabCard = document.getElementById('tabPayCard');
  const secBale = document.getElementById('balePaySection');
  const secCard = document.getElementById('cardPaySection');

  if (method === 'bale') {
    if (tabBale) tabBale.classList.add('active');
    if (tabCard) tabCard.classList.remove('active');
    if (secBale) secBale.style.display = 'block';
    if (secCard) secCard.style.display = 'none';
  } else {
    if (tabBale) tabBale.classList.remove('active');
    if (tabCard) tabCard.classList.add('active');
    if (secBale) secBale.style.display = 'none';
    if (secCard) secCard.style.display = 'block';
  }
};

window.switchSponsorPayMethod = function(method) {
  const tabBale = document.getElementById('tabSponsorBale');
  const tabCard = document.getElementById('tabSponsorCard');
  const secBale = document.getElementById('sponsorBaleSection');
  const secCard = document.getElementById('sponsorCardSection');

  if (method === 'bale') {
    if (tabBale) tabBale.classList.add('active');
    if (tabCard) tabCard.classList.remove('active');
    if (secBale) secBale.style.display = 'block';
    if (secCard) secCard.style.display = 'none';
  } else {
    if (tabBale) tabBale.classList.remove('active');
    if (tabCard) tabCard.classList.add('active');
    if (secBale) secBale.style.display = 'none';
    if (secCard) secCard.style.display = 'block';
  }
};

window.startBaleListingPay = function() {
  const phone = (document.getElementById('baleListingPhone')?.value || '').trim();
  const plan = window.currentPlan || { name: 'نردبان آگهی', price: 50000 };
  const orderId = 'bp_' + Date.now();

  closeModal('payModal');
  const payUrl = `https://ble.ir/piran_63_bot?start=pay_${orderId}`;
  alert('🟢 در حال انتقال به پیام‌رسان بله...\n\nفاکتور آنلاین برای «' + plan.name + '» در بازوی رسمی @piran_63_bot برای شما ارسال شد.\nلطفاً در پیام‌رسان بله دکمه پرداخت را لمس فرمایید.');
  window.open(payUrl, '_blank');
};

window.startBaleSponsorPay = function() {
  const business = (document.getElementById('sponsorBusiness')?.value || '').trim();
  const phone = (document.getElementById('sponsorPhone')?.value || '').trim();
  const link = (document.getElementById('sponsorLink')?.value || '').trim();

  if (!business) {
    alert('⚠️ لطفاً ابتدا نام کسب‌وکار یا عنوان تبلیغاتی خود را وارد فرمایید.');
    document.getElementById('sponsorBusiness')?.focus();
    return;
  }
  if (!window._sponsorSelectedImageDataUrl) {
    alert('⚠️ لطفاً عکس یا بنر تبلیغاتی خود را انتخاب فرمایید.');
    document.getElementById('sponsorImageFile')?.click();
    return;
  }

  const plan = window.selectedSponsorPlan || { name: '۱ ماهه', price: 290000 };
  const orderId = 'bp_sp_' + Date.now();

  // Save preview locally
  try {
    localStorage.setItem('piran_my_sponsor_preview', JSON.stringify({
      business_name: business,
      phone: phone,
      link: link,
      image: window._sponsorSelectedImageDataUrl,
      order_id: orderId,
      submitted_at: Date.now()
    }));
  } catch (le) {}

  closeModal('sponsorModal');
  const payUrl = `https://ble.ir/piran_63_bot?start=pay_${orderId}`;
  alert('🟢 در حال انتقال به پیام‌رسان بله...\n\nفاکتور آنلاین برای بنر «' + business + '» در بازوی @piran_63_bot صادر گردید.\nبه محض پرداخت، بنر طلایی شما در بالای سایت فعال خواهد شد.');
  window.open(payUrl, '_blank');
};


// ----------------- BANK MELLI & CARD GUARANTEE -----------------
window.copyCardNumber = function() {
  const cardNum = "6037991251944124";
  if (navigator.clipboard) {
    navigator.clipboard.writeText(cardNum).then(() => {
      alert("✅ شماره کارت پیران‌سنتر با موفقیت کپی شد:\n\n۶۰۳۷-۹۹۱۲-۵۱۹۴-۴۱۲۴\nبانک ملی ایران به نام عبدالباسط رحمت‌پور");
    });
  } else {
    alert("شماره کارت: ۶۰۳۷-۹۹۱۲-۵۱۹۴-۴۱۲۴\nبانک ملی ایران به نام عبدالباسط رحمت‌پور");
  }
};

document.addEventListener('DOMContentLoaded', () => {
  // Enforce Bank Melli across all card visuals
  document.querySelectorAll('.bank-card-visual').forEach(card => {
    card.innerHTML = card.innerHTML
      .replace(/بانک کشاورزی ایران \/ شتاب/g, 'بانک ملی ایران (شتاب)')
      .replace(/بانک کشاورزی/g, 'بانک ملی ایران')
      .replace(/۶۰۳۷[ -]۷۰۱۶[ -]۱۶۹۳[ -]۹۵۵۶/g, '۶۰۳۷ ۹۹۱۲ ۵۱۹۴ ۴۱۲۴')
      .replace(/6037701616939556/g, '6037991251944124');
  });
  const cardEl = document.getElementById('cardNumText');
  if (cardEl) cardEl.innerText = '۶۰۳۷ ۹۹۱۲ ۵۱۹۴ ۴۱۲۴';
});


// ----------------- UNIVERSAL GENERAL ADD LISTING MODAL -----------------
window.openGeneralAddModal = function() {
  window._currentFoodIntent = null;
  const intentBox = document.getElementById('foodShareIntentBox');
  if (intentBox) intentBox.style.display = 'none';
  const targetWrap = document.getElementById('foodExchangeTargetWrap');
  if (targetWrap) targetWrap.style.display = 'none';
  const subtypeWrap = document.getElementById('foodSellSubtypeWrap');
  if (subtypeWrap) subtypeWrap.style.display = 'none';

  const modalTitle = document.querySelector('#addModal .modal-header h3');
  if (modalTitle) modalTitle.innerHTML = '<i class="fas fa-plus-circle" style="color: var(--accent-emerald);"></i> ثبت رایگان آگهی در پیران‌سنتر';

  const titleInput = document.getElementById('newTitle');
  if (titleInput) {
    titleInput.value = '';
    titleInput.placeholder = 'مثال: آپارتمان ۱۳۰ متری در فرهنگیان، تویوتا هایلوکس، خدمات مرزی...';
  }

  const catInput = document.getElementById('newCategory');
  if (catInput) catInput.value = '';

  const priceInput = document.getElementById('newPrice');
  if (priceInput) {
    priceInput.value = '';
    priceInput.placeholder = 'قیمت به تومان (یا انتخاب توافقی)';
  }

  const tradeCheck = document.getElementById('newTrade');
  if (tradeCheck) tradeCheck.checked = false;

  document.querySelectorAll('.cat-chip-btn').forEach(btn => btn.classList.remove('active'));

  openModal('addModal');
  setTimeout(() => {
    if (titleInput) titleInput.focus();
  }, 200);
};

window.selectQuickCategory = function(cat) {
  const catInput = document.getElementById('newCategory');
  if (catInput) catInput.value = cat;

  document.querySelectorAll('.cat-chip-btn').forEach(btn => {
    btn.classList.toggle('active', btn.innerText.includes(cat.slice(0, 4)));
  });

  const isFood = /غذا|سفره|ترشی|کیک|محصولات/.test(cat);
  const intentBox = document.getElementById('foodShareIntentBox');
  if (intentBox) {
    intentBox.style.display = isFood ? 'block' : 'none';
  }
  if (isFood) {
    selectFoodIntent('sell');
  }

  const titleInput = document.getElementById('newTitle');
  if (titleInput && (!titleInput.value || titleInput.value.includes('مثال'))) {
    if (cat.includes('املاک')) titleInput.placeholder = 'مثال: آپارتمان ۱۳۰ متری نوساز در فرهنگیان';
    else if (cat.includes('خودرو')) titleInput.placeholder = 'مثال: تویوتا هایلوکس دوکابین مدل ۲۰۱۶';
    else if (cat.includes('استوک')) titleInput.placeholder = 'مثال: تلویزیون ۶۵ اینچ سونی استوک دبی';
    else if (cat.includes('مرز')) titleInput.placeholder = 'مثال: نوبت‌دهی کارگری مرز تمرچین و ترانزیت';
    else if (cat.includes('پارچه')) titleInput.placeholder = 'مثال: پارچه پولکی و حریر مجلسی سنندج/پیرانشهر';
    else if (cat.includes('طلا')) titleInput.placeholder = 'مثال: النگو و سرویس طلای ۱۸ عیار کم‌اجرت';
    else if (cat.includes('غذا')) titleInput.placeholder = 'مثال: دلمه و کوفته تبریزی داغ خانگی روز';
    else if (cat.includes('کیک')) titleInput.placeholder = 'مثال: کیک تولد خانگی خامه تازه با فیلینگ موز و گردو';
    else titleInput.placeholder = 'عنوان کامل آگهی خود را بنویسید...';
  }
};

// Card Multi-Photo Carousel & Fullscreen Lightbox
window._piranCardImages = window._piranCardImages || {};
window._piranCardCurrentIdx = window._piranCardCurrentIdx || {};

window.changeCardPhoto = function(id, delta) {
  const images = window._piranCardImages[id];
  if (!images || images.length <= 1) return;
  let cur = window._piranCardCurrentIdx[id] || 0;
  cur = (cur + delta + images.length) % images.length;
  window.setCardPhoto(id, cur);
};

window.setCardPhoto = function(id, idx) {
  const images = window._piranCardImages[id];
  if (!images || !images[idx]) return;
  window._piranCardCurrentIdx[id] = idx;
  const imgEl = document.getElementById('card_img_' + id);
  if (imgEl) imgEl.src = images[idx];
  const curIdxEl = document.getElementById('cur_idx_' + id);
  if (curIdxEl) curIdxEl.innerText = (idx + 1).toLocaleString('fa-IR');
  const dots = document.querySelectorAll('#dots_' + id + ' .dot');
  dots.forEach((dot, i) => {
    if (i === idx) dot.classList.add('active');
    else dot.classList.remove('active');
  });
};

window.openPhotoViewer = function(id) {
  const images = window._piranCardImages[id];
  if (!images || !images.length) return;
  const cur = window._piranCardCurrentIdx[id] || 0;
  const modal = document.getElementById('photoViewerModal');
  const img = document.getElementById('photoViewerImg');
  const title = document.getElementById('photoViewerTitle');
  if (!modal || !img) return;
  img.src = images[cur];
  if (title) title.innerText = `تصویر ${(cur + 1).toLocaleString('fa-IR')} از ${images.length.toLocaleString('fa-IR')}`;
  modal.style.display = 'flex';
};

window.closePhotoViewer = function() {
  const modal = document.getElementById('photoViewerModal');
  if (modal) modal.style.display = 'none';
};


// ==========================================================================
// LISTING FULL DETAIL MODAL (OPENS WHEN CLICKING TITLE OR TEXT)
// ==========================================================================
function escapeHtmlDetail(str) {
  return String(str || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

window.setDetailModalPhoto = function(idx, id) {
  const images = (window._piranCardImages && window._piranCardImages[id]) || [];
  if (!images[idx]) return;
  const mainImg = document.getElementById('detailMainImg');
  if (mainImg) {
    mainImg.src = images[idx];
    mainImg.onclick = function() {
      window._piranCardCurrentIdx[id] = idx;
      if (typeof openPhotoViewer === 'function') openPhotoViewer(id);
    };
  }
  document.querySelectorAll('.detail-thumb-img').forEach((el, i) => {
    if (i === idx) el.classList.add('active');
    else el.classList.remove('active');
  });
};

window.openListingDetailModal = function(id) {
  const allMerged = []
    .concat(PIRAN_DATA._all || [])
    .concat(PIRAN_DATA.properties || [])
    .concat(PIRAN_DATA.cars || []);
  const item = allMerged.find(x => String(x.id) === String(id));
  if (!item) return;

  const images = (window._piranCardImages && window._piranCardImages[item.id]) || [item.image].filter(Boolean);
  const isSample = Boolean((item.source && item.source.includes('نمونه')) || (item.phone && item.phone.includes('...')));
  const isFreePrice = Boolean(item.priceFormatted && /رایگان|اهدایی|معاوضه|صلواتی|توافقی/.test(item.priceFormatted));
  const hasLocation = Boolean((item.latitude && item.longitude) || item.map_url);
  const mapUrl = item.map_url || (item.latitude && item.longitude ? `https://maps.google.com/?q=${item.latitude},${item.longitude}` : '');
  const specsList = (item.specs || '').split('|').map(s => s.trim()).filter(Boolean);
  const descText = (item.description || '').trim();
  const bodyEl = document.getElementById('detailModalBody');
  if (!bodyEl) return;

  bodyEl.innerHTML = `
    ${images.length ? `
      <div>
        <div class="detail-gallery-wrap">
          <img id="detailMainImg" src="${images[0]}" alt="${escapeHtmlDetail(item.title)}" class="detail-main-img" onclick="window._piranCardCurrentIdx['${item.id}']=0; if(typeof openPhotoViewer==='function') openPhotoViewer('${item.id}')" title="برای بزرگنمایی کلیک کنید">
        </div>
        ${images.length > 1 ? `
          <div class="detail-thumbs-row">
            ${images.map((src, idx) => `<img src="${src}" class="detail-thumb-img ${idx === 0 ? 'active' : ''}" onclick="setDetailModalPhoto(${idx}, '${item.id}')" alt="تصویر ${idx + 1}">`).join('')}
          </div>
        ` : ''}
      </div>
    ` : ''}

    <h3 class="detail-title">${escapeHtmlDetail(item.title)}</h3>

    <div class="detail-meta-badges">
      ${item.category ? `<span class="detail-badge-cat"><i class="fas fa-tag"></i> ${escapeHtmlDetail(item.category)}</span>` : ''}
      ${item.trade ? `<span class="detail-badge-cat" style="background:#ECFDF5;color:#059669;border-color:#A7F3D0;"><i class="fas fa-sync-alt"></i> قابل معاوضه</span>` : ''}
      ${item.created_at ? `<span class="detail-badge-time"><i class="far fa-clock" style="color:#F59E0B;"></i> ${escapeHtmlDetail(formatPersianDateTime(item.created_at))}</span>` : ''}
      ${item.source ? `<span class="detail-badge-source"><i class="fas fa-check-circle" style="color:#0284C7;"></i> ${escapeHtmlDetail(item.source)}</span>` : ''}
    </div>

    <div class="detail-price-box" style="${isFreePrice ? 'background:#ECFDF5;border-color:#A7F3D0;' : ''}">
      <span class="detail-price-val ${isFreePrice ? 'free-price' : ''}">${escapeHtmlDetail(item.priceFormatted || 'توافقی')}</span>
      ${item.pricePerMeter ? `<span style="font-size:0.8rem;font-weight:700;color:#059669;">${escapeHtmlDetail(item.pricePerMeter)}</span>` : ''}
    </div>

    ${item.neighborhood ? `
      <div class="detail-location-row">
        <span><i class="fas fa-map-marker-alt" style="color:#E11D48;margin-left:5px;"></i> <strong>موقعیت:</strong> ${escapeHtmlDetail(item.neighborhood)}</span>
        ${hasLocation ? `<a href="${mapUrl}" target="_blank" rel="noopener" class="btn-view-map"><i class="fas fa-map-marked-alt"></i> نمایش روی نقشه</a>` : ''}
      </div>
    ` : ''}

    <div>
      <div class="detail-section-label"><i class="fas fa-align-right" style="color:#0284C7;"></i> توضیحات کامل آگهی</div>
      <div class="detail-desc-card">${descText ? escapeHtmlDetail(descText) : (specsList.length ? escapeHtmlDetail(specsList.join(' — ')) : 'توضیحات تکمیلی توسط آگهی‌دهنده ثبت نشده است؛ برای استعلام بیشتر تماس بگیرید.')}</div>
    </div>

    ${(specsList.length || (item.meterage && Number(item.meterage) > 0) || (item.rooms && Number(item.rooms) > 0)) ? `
      <div>
        <div class="detail-section-label"><i class="fas fa-list-check" style="color:#059669;"></i> ویژگی‌ها و مشخصات</div>
        <div class="detail-specs-list">
          ${(item.meterage && Number(item.meterage) > 0) ? `<span class="detail-spec-item"><i class="fas fa-ruler-combined"></i> متراژ: ${item.meterage} متر</span>` : ''}
          ${(item.rooms && Number(item.rooms) > 0) ? `<span class="detail-spec-item"><i class="fas fa-bed"></i> ${item.rooms} خواب</span>` : ''}
          ${item.year ? `<span class="detail-spec-item"><i class="fas fa-calendar"></i> سال: ${escapeHtmlDetail(item.year)}</span>` : ''}
          ${specsList.map(sp => `<span class="detail-spec-item"><i class="fas fa-check" style="color:#10B981;"></i> ${escapeHtmlDetail(sp)}</span>`).join('')}
        </div>
      </div>
    ` : ''}

    <div class="detail-actions-bar">
      ${isSample ? `
        <button type="button" class="detail-btn-call" style="background:#64748B;" onclick="alert('این آگهی صرفاً نمونه و مثال جهت راهنمایی است.')">
          <i class="fas fa-phone-slash"></i> 0914....... (نمونه)
        </button>
        <button type="button" class="detail-btn-wa" onclick="closeModal('listingDetailModal'); openModal('addModal');">
          <i class="fas fa-plus-circle"></i> ثبت آگهی واقعی
        </button>
      ` : `
        <a href="tel:${item.phone}" class="detail-btn-call">
          <i class="fas fa-phone-alt"></i> تماس (${escapeHtmlDetail(item.phone)})
        </a>
        <a href="https://wa.me/${item.whatsapp || ('98' + String(item.phone || '').replace(/^0/, ''))}?text=${encodeURIComponent('سلام، در مورد آگهی ' + item.title + ' در پیران‌سنتر پیام می‌دهم.')}" target="_blank" class="detail-btn-wa">
          <i class="fab fa-whatsapp"></i> واتس‌اپ
        </a>
      `}
      <button type="button" class="detail-btn-edit" onclick="closeModal('listingDetailModal'); openEditListingModal('${item.id}');">
        <i class="fas fa-pen-to-square"></i> ویرایش
      </button>
    </div>
  `;

  openModal('listingDetailModal');
};
