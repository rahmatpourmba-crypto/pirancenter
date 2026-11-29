
if (typeof formatPersianDateTime === 'undefined') {
  window.formatPersianDateTime = function(dateInput) {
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
  };
}


// Cloudflare D1 Real-time Sync & Database persistence
window._piranPage = 1;
window._piranHasMore = false;
window._piranTotal = 0;

function updateLoadMoreButton() {
  const grid = document.getElementById('cardsGrid');
  if (!grid) return;
  let wrap = document.getElementById('piranLoadMoreWrap');
  if (!wrap) {
    wrap = document.createElement('div');
    wrap.id = 'piranLoadMoreWrap';
    wrap.style.cssText = 'text-align:center; margin: 22px auto 8px;';
    grid.parentNode.insertBefore(wrap, grid.nextSibling);
  }
  if (window._piranHasMore) {
    wrap.innerHTML = `<button type="button" onclick="loadMoreListings()" style="background:#A62626;color:#fff;border:none;padding:10px 24px;border-radius:10px;font-weight:700;font-size:0.9rem;cursor:pointer;box-shadow:0 4px 12px rgba(166,38,38,0.28);"><i class="fas fa-chevron-down"></i> نمایش آگهی‌های بیشتر (۵۰ مورد بعدی)</button>`;
  } else {
    wrap.innerHTML = '';
  }
}

window.loadMoreListings = async function() {
  await loadListingsFromApi((window._piranPage || 1) + 1, true);
};

async function loadListingsFromApi(page = 1, append = false) {
  try {
    const res = await fetch(`/api/listings?page=${page}&limit=50`);
    if (!res.ok) return;
    const json = await res.json();
    if (json.success && Array.isArray(json.data)) {
      window._piranPage = json.page || page;
      window._piranHasMore = Boolean(json.hasMore);
      window._piranTotal = json.total || json.count;
      if (json.data.length > 0) {
        const props = json.data.filter(i => i.type === 'property');
        const cars = json.data.filter(i => i.type === 'car');
        if (!append) {
          PIRAN_DATA.properties = props;
          PIRAN_DATA.cars = cars;
          PIRAN_DATA._all = json.data;
        } else {
          PIRAN_DATA.properties = PIRAN_DATA.properties.concat(props);
          PIRAN_DATA.cars = PIRAN_DATA.cars.concat(cars);
          PIRAN_DATA._all = (PIRAN_DATA._all || []).concat(json.data);
        }
        renderListings();
      }
      updateLoadMoreButton();
      console.log('\u2705 ' + json.data.length + ' \u0641\u0627\u06cc\u0644 \u0627\u0632 \u067e\u0627\u06cc\u06af\u0627\u0647 \u062f\u0627\u062f\u0647 \u0627\u0628\u0631\u06cc D1 \u0628\u0627\u0631\u06af\u0630\u0627\u0631\u06cc \u0634\u062f.');
    }
  } catch (err) {
    console.warn('\u0627\u0633\u062a\u0641\u0627\u062f\u0647 \u0627\u0632 \u062f\u06cc\u062a\u0627\u06cc \u0645\u062d\u0644\u06cc:', err);
  }
}


// ----------------- NUMBER TO PERSIAN WORDS HELPER -----------------
function numberToPersianWords(num) {
  if (num === 0) return 'صفر تومان';
  const units = ['', 'یک', 'دو', 'سه', 'چهار', 'پنج', 'شش', 'هفت', 'هشت', 'نه'];
  const teens = ['ده', 'یازده', 'دوازده', 'سیزده', 'چهارده', 'پانزده', 'شانزده', 'هفده', 'هجده', 'نوزده'];
  const tens = ['', '', 'بیست', 'سی', 'چهل', 'پنجاه', 'شصت', 'هفتاد', 'هشتاد', 'نود'];
  const hundreds = ['', 'یکصد', 'دویست', 'سیصد', 'چهارصد', 'پانصد', 'ششصد', 'هفتصد', 'هشتصد', 'نهصد'];
  function convertGroup(n) {
    let parts = [];
    const h = Math.floor(n / 100);
    const r = n % 100;
    if (h > 0) parts.push(hundreds[h]);
    if (r >= 10 && r < 20) { parts.push(teens[r - 10]); }
    else {
      const t = Math.floor(r / 10);
      const u = r % 10;
      if (t > 0) parts.push(tens[t]);
      if (u > 0) parts.push(units[u]);
    }
    return parts.join(' و ');
  }
  const scales = ['', ' هزار', ' میلیون', ' میلیارد', ' تریلیون'];
  let parts = [];
  let scaleIdx = 0;
  let remaining = num;
  while (remaining > 0) {
    const chunk = remaining % 1000;
    if (chunk > 0) {
      parts.unshift(convertGroup(chunk) + scales[scaleIdx]);
    }
    remaining = Math.floor(remaining / 1000);
    scaleIdx++;
  }
  return parts.join(' و ') + ' تومان';
}

window.handlePriceInputChange = function(val) {
  const preview = document.getElementById('priceLivePreview');
  if (!preview) return;
  if (!val || !val.trim()) {
    preview.innerHTML = '';
    return;
  }
  const raw = val.trim();
  if (/رایگان|اهدایی|معاوضه|توافقی|صلواتی/.test(raw)) {
    preview.innerHTML = `<i class="fas fa-check-circle"></i> وضعیت قیمت: <strong>${raw}</strong> ثبت می‌شود.`;
    return;
  }
  // Convert Persian/Arabic digits to English
  const normalized = raw.replace(/[۰-۹]/g, d => '۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g, d => '٠١٢٣٤٥٦٧٨٩'.indexOf(d));
  const cleanDigits = normalized.replace(/[^0-9]/g, '');
  if (!cleanDigits) {
    preview.innerHTML = '';
    return;
  }
  const num = parseInt(cleanDigits, 10);
  if (num > 0) {
    const formatted = num.toLocaleString('fa-IR');
    const words = numberToPersianWords(num);
    preview.innerHTML = `<i class="fas fa-coins"></i> معادل: <strong>${formatted} تومان</strong> (${words})`;
  } else {
    preview.innerHTML = '';
  }
};

// ----------------- MULTI-IMAGE UPLOAD (4-5 IMAGES) -----------------
window._piranSelectedImages = [];

window.handleAdPhotoSelect = function(event) {
  const files = Array.from(event.target.files || []);
  if (!files.length) return;

  const currentCount = window._piranSelectedImages.length;
  const remainingSlots = 5 - currentCount;
  if (remainingSlots <= 0) {
    alert('⚠️ حداکثر می‌توانید ۵ عکس برای هر محصول یا خدمات بارگذاری کنید.');
    event.target.value = '';
    return;
  }

  const filesToProcess = files.slice(0, remainingSlots);
  let processed = 0;

  filesToProcess.forEach(file => {
    const reader = new FileReader();
    reader.onload = function(e) {
      const img = new Image();
      img.onload = function() {
        const maxDim = 800;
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
        const compressed = canvas.toDataURL('image/jpeg', 0.75);

        if (window._piranSelectedImages.length < 5) {
          window._piranSelectedImages.push(compressed);
        }
        processed++;
        if (processed === filesToProcess.length) {
          updateMultiPhotoGridUI();
        }
      };
      img.src = e.target.result;
    };
    reader.readAsDataURL(file);
  });
  event.target.value = '';
};

window.removeAdPhotoByIndex = function(idx) {
  window._piranSelectedImages.splice(idx, 1);
  updateMultiPhotoGridUI();
};

window.clearAllAdPhotos = function() {
  window._piranSelectedImages = [];
  updateMultiPhotoGridUI();
};

function updateMultiPhotoGridUI() {
  const grid = document.getElementById('multiPhotoGrid');
  const badge = document.getElementById('photoCountBadge');
  if (!grid) return;
  const count = window._piranSelectedImages.length;
  if (badge) badge.innerText = `(${count} از ۵ عکس)`;

  let html = '';
  window._piranSelectedImages.forEach((imgUrl, idx) => {
    html += `
      <div class="photo-thumb-item">
        <img src="${imgUrl}" alt="عکس ${idx + 1}">
        <span class="photo-thumb-badge">${idx === 0 ? 'کاور اصلی' : (idx + 1)}</span>
        <button type="button" class="photo-thumb-del" onclick="removeAdPhotoByIndex(${idx})" title="حذف این عکس">&times;</button>
      </div>
    `;
  });

  if (count < 5) {
    html += `
      <button type="button" id="btnUploadMorePhotos" class="btn-add-photo-slot" onclick="document.getElementById('newImageFile').click()">
        <i class="fas fa-plus"></i>
        <span>${count === 0 ? 'افزودن عکس' : 'عکس بعدی'}</span>
      </button>
    `;
  }
  grid.innerHTML = html;
}

// ----------------- LOCATION MAP & GPS PICKER -----------------
window.getCurrentGpsLocation = function() {
  const btn = document.getElementById('btnGetGpsLoc');
  const origText = btn.innerHTML;
  if (!navigator.geolocation) {
    alert('⚠️ مرورگر شما از قابلیت دریافت لوکیشن (GPS) پشتیبانی نمی‌کند.');
    return;
  }
  btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> در حال دریافت لوکیشن...';
  btn.disabled = true;

  navigator.geolocation.getCurrentPosition(
    (pos) => {
      const lat = pos.coords.latitude.toFixed(6);
      const lng = pos.coords.longitude.toFixed(6);
      document.getElementById('newLatitude').value = lat;
      document.getElementById('newLongitude').value = lng;

      btn.innerHTML = '<i class="fas fa-check"></i> لوکیشن ثبت شد';
      btn.disabled = false;

      const badge = document.getElementById('locStatusBadge');
      if (badge) {
        badge.innerText = '✅ ثبت شد';
        badge.style.color = '#10B981';
      }
      const note = document.getElementById('locSuccessNote');
      const text = document.getElementById('locSuccessText');
      if (note && text) {
        note.style.display = 'block';
        text.innerText = `موقعیت مکانی روی نقشه ثبت شد (عرض: ${lat} ، طول: ${lng})`;
      }
      const clearBtn = document.getElementById('btnClearLoc');
      if (clearBtn) clearBtn.style.display = 'inline-flex';
    },
    (err) => {
      btn.innerHTML = origText;
      btn.disabled = false;
      let errMsg = 'دریافت موقعیت مکانی ناموفق بود.';
      if (err.code === 1) errMsg = 'دسترسی به لوکیشن توسط کاربر تایید نشد. لطفاً در تنظیمات مرورگر اجازه دهید.';
      else if (err.code === 2) errMsg = 'موقعیت مکانی در دسترس نیست.';
      else if (err.code === 3) errMsg = 'زمان درخواست لوکیشن به پایان رسید.';
      alert('⚠️ ' + errMsg);
    },
    { timeout: 12000, enableHighAccuracy: true }
  );
};

window.clearListingLocation = function() {
  document.getElementById('newLatitude').value = '';
  document.getElementById('newLongitude').value = '';
  const btn = document.getElementById('btnGetGpsLoc');
  if (btn) btn.innerHTML = '<i class="fas fa-crosshairs"></i> ثبت لوکیشن فعلی با GPS گوشی/سیستم';
  const badge = document.getElementById('locStatusBadge');
  if (badge) {
    badge.innerText = '(ثبت نشده)';
    badge.style.color = '#6B7280';
  }
  const note = document.getElementById('locSuccessNote');
  if (note) note.style.display = 'none';
  const clearBtn = document.getElementById('btnClearLoc');
  if (clearBtn) clearBtn.style.display = 'none';
};

// ----------------- OVERRIDE window.handleAddListing -----------------
window.handleAddListing = async function(e) {
  e.preventDefault();
  const submitBtn = e.target.querySelector('button[type="submit"]') || document.querySelector("#addModal button[type='submit']");
  const origBtnText = submitBtn ? submitBtn.innerHTML : "";
  if (submitBtn) {
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> در حال ذخیره در دیتابیس...';
    submitBtn.disabled = true;
  }

  const title = document.getElementById("newTitle").value.trim();
  const category = document.getElementById("newCategory").value.trim();
  const neighborhood = document.getElementById("newNeighborhood").value.trim();
  const nonPiran = ['تهران','کرج','مشهد','اصفهان','شیراز','تبریز','اهواز','قم','رشت','کرمان','ارومیه','مهاباد','بوکان','سردشت','اشنویه','نقده','میاندوآب','سلماس','خوی','شاهین‌دژ','تکاب','ماکو','سقز','بانه','سنندج','مریوان','کرمانشاه','همدان','زنجان','اردبیل','تجریش','ونک','پاسداران','سعادت‌آباد','سعادت آباد','نیاوران','زعفرانیه','صادقیه','تهرانپارس','شهرک غرب','اکباتان'];
  const normNeigh = neighborhood.replace(/ي/g, 'ی').replace(/ك/g, 'ک');
  if (nonPiran.some(c => normNeigh.includes(c))) {
    if (submitBtn) { submitBtn.innerHTML = origBtnText; submitBtn.disabled = false; }
    alert('⚠️ این سامانه منحصراً ویژه شهرستان پیرانشهر، مرز تمرچین و روستاهای تابعه پیرانشهر است.\nلطفاً محله، خیابان یا روستای مربوط به پیرانشهر را وارد کنید.');
    return;
  }

  const phone = document.getElementById("newPhone").value.trim();
  const isUrgent = document.getElementById("newUrgent").checked;
  const isTrade = document.getElementById("newTrade") ? document.getElementById("newTrade").checked : false;
  const description = (document.getElementById("newDescription")?.value || "").trim();
  const latitude = (document.getElementById("newLatitude")?.value || "").trim();
  const longitude = (document.getElementById("newLongitude")?.value || "").trim();
  const map_url = latitude && longitude ? `https://maps.google.com/?q=${latitude},${longitude}` : "";

  const isRealEstateCat = /املاک|آپارتمان|ویلا|خانه|مغازه|تجاری|زمین|انبار|سوله|باغ|کلنگی/.test(category);
  const isCarCat = /خودرو|ماشین|سواری|شاسی|وانت|موتور|تراکتور/.test(category);
  const listingType = isCarCat ? 'car' : (isRealEstateCat ? 'property' : (currentTab === 'cars' ? 'car' : 'property'));

  // Parse Custom Free-form Price
  const priceRaw = (document.getElementById("newPrice") ? document.getElementById("newPrice").value : "").trim();
  let priceFormatted = "توافقی";
  let numPrice = 0;

  if (/رایگان|اهدایی|مجانی|صلواتی/.test(priceRaw)) {
    priceFormatted = priceRaw;
    numPrice = 0;
  } else if (/معاوضه/.test(priceRaw)) {
    priceFormatted = priceRaw;
    numPrice = 0;
  } else if (/توافقی/.test(priceRaw)) {
    priceFormatted = "توافقی";
    numPrice = 0;
  } else {
    const normPrice = priceRaw.replace(/[۰-۹]/g, d => '۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g, d => '٠١٢٣٤٥٦٧٨٩'.indexOf(d));
    const cleanDigits = normPrice.replace(/[^0-9]/g, "");
    if (cleanDigits) {
      numPrice = parseInt(cleanDigits, 10);
      priceFormatted = numPrice.toLocaleString('fa-IR') + " تومان";
    } else if (priceRaw) {
      priceFormatted = priceRaw;
      numPrice = 0;
    }
  }

  let finalTitle = title;
  let finalSpecs = "";
  const exchangeTarget = (document.getElementById("foodExchangeTarget") ? document.getElementById("foodExchangeTarget").value : "").trim();
  if (window._currentFoodIntent === "exchange" && exchangeTarget) {
    if (!finalTitle.includes("معاوضه با")) {
      finalTitle += ` (معاوضه با: ${exchangeTarget})`;
    }
    finalSpecs = `خواهان معاوضه با: ${exchangeTarget}`;
  }

  const selectedImages = window._piranSelectedImages && window._piranSelectedImages.length > 0
    ? window._piranSelectedImages
    : [];

  const defaultImage = listingType === 'property'
    ? "https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?auto=format&fit=crop&w=800&q=80"
    : "https://images.unsplash.com/photo-1542282088-72c9c27ed0cd?auto=format&fit=crop&w=800&q=80";

  const primaryImage = selectedImages.length > 0 ? selectedImages[0] : defaultImage;

  const newItem = {
    type: listingType,
    title: finalTitle,
    category: category,
    neighborhood: neighborhood,
    price: numPrice,
    priceFormatted: priceFormatted,
    description: description,
    latitude: latitude ? parseFloat(latitude) : null,
    longitude: longitude ? parseFloat(longitude) : null,
    map_url: map_url,
    images: selectedImages.length > 0 ? selectedImages : [primaryImage],
    image: primaryImage,
    specs: finalSpecs,
    trade: isTrade || Boolean(window._currentFoodIntent === "exchange"),
    pricePerMeter: isRealEstateCat ? "توافقی" : "",
    meterage: 0,
    rooms: 0,
    year: "",
    urgent: isUrgent,
    source: "ثبت مستقیم در پیران‌سنتر",
    phone: phone,
    whatsapp: "98" + phone.replace(/^0/, ""),
    edit_code: (document.getElementById("newEditCode")?.value || "").trim(),
    created_at: new Date().toISOString().replace('T', ' ').slice(0, 19)
  };

  try {
    const res = await fetch('/api/listings', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(newItem)
    });
    const result = await res.json();
    if (!result.success && result.error) {
      alert(result.error);
      return;
    }
    const createdItem = result.item || newItem;
    if (!PIRAN_DATA[currentTab]) PIRAN_DATA[currentTab] = [];
    PIRAN_DATA[currentTab].unshift(createdItem);
    if (PIRAN_DATA._all) PIRAN_DATA._all.unshift(createdItem);

    // Reset Form Fields
    document.getElementById("newTitle").value = "";
    document.getElementById("newPrice").value = "";
    if (document.getElementById("priceLivePreview")) document.getElementById("priceLivePreview").innerHTML = "";
    if (document.getElementById("newDescription")) document.getElementById("newDescription").value = "";
    clearListingLocation();
    clearAllAdPhotos();

    closeModal('addModal');
    renderListings();

    const codeMsg = result.edit_code ? `\n\n🔑 کد محرمانه ویرایش آگهی شما: ${result.edit_code}\n(این کد را برای ویرایش‌های بعدی ذخیره کنید)` : '';
    const tgMsg = result.telegram_published ? '\n📢 آگهی شما همزمان در کانال تلگرام پیران‌سنتر (@piran_cinter) نیز منتشر شد!' : '';
    alert('✅ آگهی و تصاویر محصول شما با موفقیت در پایگاه داده پیران‌سنتر ثبت و منتشر شد!' + codeMsg + tgMsg);

  } catch (err) {
    console.error("خطا در ثبت آگهی:", err);
    alert("⚠️ ثبت در پایگاه داده با خطا مواجه شد. لطفاً اتصال اینترنت خود را بررسی نمایید.");
  } finally {
    if (submitBtn) {
      submitBtn.innerHTML = origBtnText;
      submitBtn.disabled = false;
    }
  }
};

// Override Payment Submit with live D1 POST and WhatsApp to 09141688217
window.handlePaymentSubmit = async function(e) {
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
    console.warn("\u062e\u0637\u0627 \u062f\u0631 \u062b\u0628\u062a \u067e\u0631\u062f\u0627\u062e\u062a \u062f\u0631 \u062f\u06cc\u062a\u0627\u0628\u06cc\u0633:", err);
  }

  closeModal('payModal');

  const msg = `\u0633\u0644\u0627\u0645 \u0622\u0642\u0627\u06cc \u0631\u062d\u0645\u062a\u200c\u067e\u0648\u0631 (\u0645\u062f\u06cc\u0631\u06cc\u062a \u067e\u06cc\u0631\u0627\u0646\u200c\u0633\u0646\u062a\u0631)\u060c \u0645\u0646 \u0645\u0628\u0644\u063a ${currentPlan.price.toLocaleString()} \u062a\u0648\u0645\u0627\u0646 \u0628\u0627\u0628\u062a \u00ab${currentPlan.name}\u00bb \u06a9\u0627\u0631\u062a \u0628\u0647 \u06a9\u0627\u0631\u062a \u06a9\u0631\u062f\u0645.\
\u06a9\u062f \u0631\u0647\u06af\u06cc\u0631\u06cc: ${refCode}\
\u06f4 \u0631\u0642\u0645 \u0622\u062e\u0631 \u06a9\u0627\u0631\u062a: ${last4}\
\u0634\u0645\u0627\u0631\u0647 \u0647\u0645\u0631\u0627\u0647: ${phone}`;
  const whatsappUrl = `https://wa.me/989141688217?text=${encodeURIComponent(msg)}`;

  alert(`\ud83c\udf89 \u0641\u06cc\u0634 \u0648\u0627\u0631\u06cc\u0632 \u0634\u0645\u0627 \u0628\u0631\u0627\u06cc \u0633\u0631\u0648\u06cc\u0633 \u00ab${currentPlan.name}\u00bb \u0628\u0627 \u0645\u0648\u0641\u0642\u06cc\u062a \u062b\u0628\u062a \u0634\u062f!\
\
\u06a9\u062f \u0631\u0647\u06af\u06cc\u0631\u06cc: ${refCode}\
\
\u0627\u0637\u0644\u0627\u0639\u0627\u062a \u062c\u0647\u062a \u0641\u0639\u0627\u0644\u200c\u0633\u0627\u0632\u06cc \u0641\u0648\u0631\u06cc \u0628\u0647 \u0648\u0627\u062a\u0633\u0627\u067e \u0645\u062f\u06cc\u0631\u06cc\u062a \u0627\u0631\u0633\u0627\u0644 \u0645\u06cc\u200c\u0634\u0648\u062f.`);
  window.open(whatsappUrl, '_blank');
};

window.addEventListener('load', loadListingsFromApi);
