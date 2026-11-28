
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

<script>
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

window._piranSelectedImageDataUrl = "";

window.handleAdPhotoSelect = function(event) {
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
      window._piranSelectedImageDataUrl = compressed;
      const prev = document.getElementById('newImagePreview');
      const wrap = document.getElementById('newImagePreviewWrap');
      if (prev && wrap) {
        prev.src = compressed;
        wrap.style.display = 'block';
      }
    };
    img.src = e.target.result;
  };
  reader.readAsDataURL(file);
};

window.clearAdPhoto = function() {
  window._piranSelectedImageDataUrl = "";
  const inp = document.getElementById('newImageFile');
  if (inp) inp.value = "";
  const wrap = document.getElementById('newImagePreviewWrap');
  if (wrap) wrap.style.display = 'none';
};

// Override Add Listing with live D1 POST
window.handleAddListing = async function(e) {
  e.preventDefault();
  const submitBtn = e.target.querySelector('button[type="submit"]') || document.querySelector("#addModal button[type='submit']");
  const origBtnText = submitBtn ? submitBtn.innerHTML : "";
  if (submitBtn) {
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> \u062f\u0631 \u062d\u0627\u0644 \u0630\u062e\u06cc\u0631\u0647 \u062f\u0631 \u062f\u06cc\u062a\u0627\u0628\u06cc\u0633...';
    submitBtn.disabled = true;
  }

  const title = document.getElementById("newTitle").value.trim();
  const category = document.getElementById("newCategory").value.trim();
  const neighborhood = document.getElementById("newNeighborhood").value.trim();
  const nonPiran = ['تهران','کرج','مشهد','اصفهان','شیراز','تبریز','اهواز','قم','رشت','کرمان','ارومیه','مهاباد','بوکان','سردشت','اشنویه','نقده','میاندوآب','سلماس','خوی','شاهین‌دژ','تکاب','ماکو','سقز','بانه','سنندج','مریوان','کرمانشاه','همدان','زنجان','اردبیل','تجریش','ونک','پاسداران','سعادت‌آباد','سعادت آباد','نیاوران','زعفرانیه','صادقیه','تهرانپارس','شهرک غرب','اکباتان'];
  const normNeigh = neighborhood.replace(/ي/g, 'ی').replace(/ك/g, 'ک');
  if (nonPiran.some(c => normNeigh.includes(c))) {
    if (submitBtn) { submitBtn.innerHTML = origBtnText; submitBtn.disabled = false; }
    alert('⚠️ این سامانه منحصراً ویژه شهرستان پیرانشهر، مرز تمرچین و روستاهای تابعه پیرانشهر است.\
لطفاً محله، خیابان یا روستای مربوط به پیرانشهر را وارد کنید.');
    return;
  }
  const price = document.getElementById("newPrice").value;
  const phone = document.getElementById("newPhone").value;
  const isUrgent = document.getElementById("newUrgent").checked;
  const isTrade = document.getElementById("newTrade") ? document.getElementById("newTrade").checked : false;
  const listingType = currentTab === 'cars' ? 'car' : 'property';

  const isRealEstateCat = /املاک|آپارتمان|ویلا|خانه|مغازه|تجاری|زمین|انبار|سوله|باغ|کلنگی/.test(category);
  const isCarCat = /خودرو|ماشین|سواری|شاسی|وانت|موتور|تراکتور/.test(category);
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
    const cleanNum = priceRaw.replace(/,/g, "").replace(/[^\\d.]/g, "");
    const parsedNum = parseFloat(cleanNum);
    if (!isNaN(parsedNum) && parsedNum > 0) {
      numPrice = parsedNum;
      priceFormatted = parsedNum + " میلیون";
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

  const newItem = {
    type: isCarCat ? "car" : listingType,
    title: finalTitle,
    category: category,
    neighborhood: neighborhood,
    price: numPrice > 0 ? numPrice * 1000000 : 0,
    priceFormatted: priceFormatted,
    specs: finalSpecs,
    trade: isTrade || Boolean(window._currentFoodIntent === "exchange"),
    pricePerMeter: isRealEstateCat ? "\u062a\u0648\u0627\u0641\u0642\u06cc" : "",
    meterage: 0,
    rooms: 0,
    year: (isRealEstateCat || isCarCat) ? "\u06f1\u06f4\u06f0\u06f3" : "",
    urgent: isUrgent,
    trade: isTrade,
    source: "\u062b\u0628\u062a \u0645\u0633\u062a\u0642\u06cc\u0645 \u062f\u0631 \u067e\u06cc\u0631\u0627\u0646\u200c\u0633\u0646\u062a\u0631",
    image: window._piranSelectedImageDataUrl || (listingType === 'property' 
      ? "https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?auto=format&fit=crop&w=800&q=80"
      : "https://images.unsplash.com/photo-1542282088-72c9c27ed0cd?auto=format&fit=crop&w=800&q=80"),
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
    window._lastSavedEditCode = result.edit_code || "";
    const addedItem = (result.success && result.item) ? result.item : newItem;
    if (!addedItem.created_at) addedItem.created_at = newItem.created_at;
    if (!PIRAN_DATA[currentTab]) PIRAN_DATA[currentTab] = [];
    PIRAN_DATA[currentTab].unshift(addedItem);
    if (PIRAN_DATA._all) PIRAN_DATA._all.unshift(addedItem);
    try {
      const myAds = JSON.parse(localStorage.getItem("piran_my_ads") || "{}");
      if (result.edit_code) { myAds[String(addedItem.id)] = result.edit_code; localStorage.setItem("piran_my_ads", JSON.stringify(myAds)); }
    } catch (le) {}
  } catch (err) {
    console.error("\u062e\u0637\u0627 \u062f\u0631 \u0627\u0631\u062a\u0628\u0627\u0637 \u0628\u0627 \u0633\u0631\u0648\u0631:", err);
    PIRAN_DATA[currentTab].unshift(newItem);
  } finally {
    if (submitBtn) {
      submitBtn.innerHTML = origBtnText;
      submitBtn.disabled = false;
    }
  }

  if (window.clearAdPhoto) window.clearAdPhoto();
  closeModal('addModal');
  renderListings();
  const codeMsg = window._lastSavedEditCode ? (`\
\
\ud83d\udd11 \u06a9\u062f \u0648\u06cc\u0631\u0627\u06cc\u0634 \u0622\u06af\u0647\u06cc \u0634\u0645\u0627: ` + window._lastSavedEditCode + `\
(\u062f\u0631 \u062f\u0633\u062a\u06af\u0627\u0647 \u0634\u0645\u0627 \u0630\u062e\u06cc\u0631\u0647 \u0634\u062f\u061b \u0628\u0631\u0627\u06cc \u0648\u06cc\u0631\u0627\u06cc\u0634 \u062f\u0631 \u062f\u0633\u062a\u06af\u0627\u0647\u200c\u0647\u0627\u06cc \u062f\u06cc\u06af\u0631 \u06cc\u0627\u062f\u062f\u0627\u0634\u062a \u06a9\u0646\u06cc\u062f)`) : "";
  alert("\ud83c\udf89 \u0622\u06af\u0647\u06cc \u0634\u0645\u0627 \u0628\u0627 \u0645\u0648\u0641\u0642\u06cc\u062a \u062f\u0631 \u067e\u06cc\u0631\u0627\u0646\u200c\u0633\u0646\u062a\u0631 \u062b\u0628\u062a \u0634\u062f!" + codeMsg + "\
\
\ud83d\udce2 \u0628\u0631\u0627\u06cc \u0645\u0634\u0627\u0647\u062f\u0647 \u062a\u0645\u0627\u0645 \u0622\u06af\u0647\u06cc\u200c\u0647\u0627\u06cc \u062c\u062f\u06cc\u062f \u067e\u06cc\u0631\u0627\u0646\u0634\u0647\u0631 \u0648 \u0645\u0631\u0632 \u062a\u0645\u0631\u0686\u06cc\u0646\u060c \u062f\u0631 \u06a9\u0627\u0646\u0627\u0644 \u062a\u0644\u06af\u0631\u0627\u0645 \u0645\u0627 \u0639\u0636\u0648 \u0634\u0648\u06cc\u062f:\
https://t.me/piran_cinter");
};

// Override Copy Card Number with Abdulbaset Rahmatpour details
window.copyCardNumber = function() {
  const cardNum = "6037991251944124";
  if (navigator.clipboard) {
    navigator.clipboard.writeText(cardNum).then(() => {
      alert("\u2705 \u0634\u0645\u0627\u0631\u0647 \u06a9\u0627\u0631\u062a \u067e\u06cc\u0631\u0627\u0646\u200c\u0633\u0646\u062a\u0631 \u0628\u0627 \u0645\u0648\u0641\u0642\u06cc\u062a \u06a9\u067e\u06cc \u0634\u062f:\
\
\u06f6\u06f0\u06f3\u06f7-\u06f9\u06f9\u06f1\u06f2-\u06f5\u06f1\u06f9\u06f4-\u06f4\u06f1\u06f2\u06f4\
\u0628\u0627\u0646\u06a9 \u0645\u0644\u06cc \u0627\u06cc\u0631\u0627\u0646 \u0628\u0647 \u0646\u0627\u0645 \u0639\u0628\u062f\u0627\u0644\u0628\u0627\u0633\u0637 \u0631\u062d\u0645\u062a\u200c\u067e\u0648\u0631");
    });
  } else {
    alert("\u0634\u0645\u0627\u0631\u0647 \u06a9\u0627\u0631\u062a: \u06f6\u06f0\u06f3\u06f7-\u06f9\u06f9\u06f1\u06f2-\u06f5\u06f1\u06f9\u06f4-\u06f4\u06f1\u06f2\u06f4\
\u0628\u0627\u0646\u06a9 \u0645\u0644\u06cc \u0627\u06cc\u0631\u0627\u0646 \u0628\u0647 \u0646\u0627\u0645 \u0639\u0628\u062f\u0627\u0644\u0628\u0627\u0633\u0637 \u0631\u062d\u0645\u062a\u200c\u067e\u0648\u0631");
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
</script>