# -*- coding: utf-8 -*-
import os
import json
import base64

base_dir = r"C:\Users\Admin\Desktop\PiranCenter"

# 1. First run build_singlefile.py logic
with open(os.path.join(base_dir, "index.html"), "r", encoding="utf-8") as f:
    html = f.read()

with open(os.path.join(base_dir, "styles.css"), "r", encoding="utf-8") as f:
    css = f.read()

with open(os.path.join(base_dir, "app.js"), "r", encoding="utf-8") as f:
    js = f.read()

with open(os.path.join(base_dir, "logo.svg"), "r", encoding="utf-8") as f:
    svg = f.read()

import urllib.parse
svg_encoded = urllib.parse.quote(svg)
html = html.replace('<link rel="stylesheet" href="styles.css">', f'<style>\n{css}\n</style>')
html = html.replace('<script src="app.js"></script>', f'<script>\n{js}\n</script>')
html = html.replace('src="logo.svg"', f'src="data:image/svg+xml;utf8,{svg_encoded}"')
html = html.replace('href="logo.svg"', f'href="data:image/svg+xml;utf8,{svg_encoded}"')

with open(os.path.join(base_dir, "index_bundled.html"), "w", encoding="utf-8") as f:
    f.write(html)
print("index_bundled.html created! Size:", len(html), "bytes")

# 2. Split into 8 chunks for KV
num_chunks = 8
chunk_size = (len(html) + num_chunks - 1) // num_chunks
chunks = [html[i:i+chunk_size] for i in range(0, len(html), chunk_size)]
ns = "47dc6d8ac6b149afaa29a466781f219f"

for i, c in enumerate(chunks):
    body_json = json.dumps(c, ensure_ascii=False)
    code = f"""async () => {{
  return await cloudflare.request({{
    method: "PUT",
    path: `/accounts/${{accountId}}/storage/kv/namespaces/{ns}/values/c{i}`,
    body: {body_json},
    headers: {{ "Content-Type": "text/html; charset=utf-8" }}
  }});
}}"""
    with open(os.path.join(base_dir, f"put_c{i}.js"), "w", encoding="utf-8") as out:
        out.write(code)

print("Generated put_c0.js to put_c7.js")

# 3. Read telegram_qr.jpg as base64 to store in KV or serve
with open(os.path.join(base_dir, "telegram_qr.jpg"), "rb") as f:
    qr_bytes = f.read()
qr_b64 = base64.b64encode(qr_bytes).decode("utf-8")

qr_put_code = f"""async () => {{
  return await cloudflare.request({{
    method: "PUT",
    path: `/accounts/${{accountId}}/storage/kv/namespaces/{ns}/values/telegram_qr_b64`,
    body: "{qr_b64}",
    headers: {{ "Content-Type": "text/plain; charset=utf-8" }}
  }});
}}"""
with open(os.path.join(base_dir, "put_qr.js"), "w", encoding="utf-8") as out:
    out.write(qr_put_code)

print("Generated put_qr.js for Telegram QR code storage in KV")

# 4. Generate worker_d1_full.js with D1 + KV + Manifest + Telegram QR + 18 Categories Support
script_override = """<script>
// Cloudflare D1 Real-time Sync & Database persistence
async function loadListingsFromApi() {
  try {
    const res = await fetch('/api/listings');
    if (!res.ok) return;
    const json = await res.json();
    if (json.success && Array.isArray(json.data) && json.data.length > 0) {
      const props = json.data.filter(i => i.type === 'property');
      const cars = json.data.filter(i => i.type === 'car');
      if (props.length > 0) PIRAN_DATA.properties = props;
      if (cars.length > 0) PIRAN_DATA.cars = cars;
      
      // Store all items in PIRAN_DATA._all for multi-category filtering
      PIRAN_DATA._all = json.data;
      renderListings();
      console.log('✅ ' + json.data.length + ' فایل از پایگاه داده ابری D1 بارگذاری شد.');
    }
  } catch (err) {
    console.warn('استفاده از دیتای محلی:', err);
  }
}

// Override Add Listing with live D1 POST
window.handleAddListing = async function(e) {
  e.preventDefault();
  const submitBtn = e.target.querySelector('button[type="submit"]') || document.querySelector("#addModal button[type='submit']");
  const origBtnText = submitBtn ? submitBtn.innerHTML : "";
  if (submitBtn) {
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> در حال ذخیره در دیتابیس...';
    submitBtn.disabled = true;
  }

  const title = document.getElementById("newTitle").value;
  const category = document.getElementById("newCategory").value;
  const neighborhood = document.getElementById("newNeighborhood").value;
  const price = document.getElementById("newPrice").value;
  const phone = document.getElementById("newPhone").value;
  const isUrgent = document.getElementById("newUrgent").checked;
  const isTrade = document.getElementById("newTrade") ? document.getElementById("newTrade").checked : false;
  const listingType = currentTab === 'cars' ? 'car' : 'property';

  const newItem = {
    type: listingType,
    title: title,
    category: category,
    neighborhood: neighborhood,
    price: parseInt(price) ? parseInt(price) * 1000000 : 1000000000,
    priceFormatted: price + " میلیون",
    pricePerMeter: listingType === 'property' ? "توافقی" : "",
    meterage: listingType === 'property' ? 120 : 0,
    rooms: listingType === 'property' ? 2 : 0,
    year: "۱۴۰۳",
    urgent: isUrgent,
    trade: isTrade,
    source: "ثبت مستقیم در پیران‌سنتر",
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
    console.error("خطا در ارتباط با سرور:", err);
    PIRAN_DATA[currentTab].unshift(newItem);
  } finally {
    if (submitBtn) {
      submitBtn.innerHTML = origBtnText;
      submitBtn.disabled = false;
    }
  }

  closeModal('addModal');
  renderListings();
  alert("🎉 آگهی شما با موفقیت در پیران‌سنتر ثبت شد!\\n\\n📢 برای مشاهده تمام آگهی‌های جدید پیرانشهر و مرز تمرچین، در کانال تلگرام ما عضو شوید:\\nhttps://t.me/piran_cinter");
};

// Override Copy Card Number with Abdulbaset Rahmatpour details
window.copyCardNumber = function() {
  const cardNum = "6037701616939556";
  if (navigator.clipboard) {
    navigator.clipboard.writeText(cardNum).then(() => {
      alert("✅ شماره کارت پیران‌سنتر با موفقیت کپی شد:\\n\\n۶۰۳۷-۷۰۱۶-۱۶۹۳-۹۵۵۶\\nبانک کشاورزی به نام عبدالباسط رحمت‌پور");
    });
  } else {
    alert("شماره کارت: ۶۰۳۷-۷۰۱۶-۱۶۹۳-۹۵۵۶\\nبانک کشاورزی به نام عبدالباسط رحمت‌پور");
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
    console.warn("خطا در ثبت پرداخت در دیتابیس:", err);
  }

  closeModal('payModal');

  const msg = `سلام آقای رحمت‌پور (مدیریت پیران‌سنتر)، من مبلغ ${currentPlan.price.toLocaleString()} تومان بابت «${currentPlan.name}» کارت به کارت کردم.\\nکد رهگیری: ${refCode}\\n۴ رقم آخر کارت: ${last4}\\nشماره همراه: ${phone}`;
  const whatsappUrl = `https://wa.me/989141688217?text=${encodeURIComponent(msg)}`;

  alert(`🎉 فیش واریز شما برای سرویس «${currentPlan.name}» با موفقیت ثبت شد!\\n\\nکد رهگیری: ${refCode}\\n\\nاطلاعات جهت فعال‌سازی فوری به واتساپ مدیریت ارسال می‌شود.`);
  window.open(whatsappUrl, '_blank');
};

window.addEventListener('load', loadListingsFromApi);
</script>"""

worker_code = f"""export default {{
  async fetch(request, env) {{
    const url = new URL(request.url);

    const corsHeaders = {{
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type, Authorization'
    }};

    if (request.method === 'OPTIONS') {{
      return new Response(null, {{ headers: corsHeaders }});
    }}

    const ADMIN_TOKEN = "admin_rahmatpour_secret_key";

    // ----------------- ADMIN API -----------------
    if (url.pathname === '/api/admin/login' && request.method === 'POST') {{
      try {{
        const {{ password }} = await request.json();
        if (password === 'piran1403' || password === '09141688217') {{
          return Response.json({{ success: true, token: ADMIN_TOKEN }}, {{ headers: corsHeaders }});
        }}
        return Response.json({{ success: false, message: 'Invalid password' }}, {{ status: 401, headers: corsHeaders }});
      }} catch (err) {{
        return Response.json({{ success: false, error: err.message }}, {{ status: 400, headers: corsHeaders }});
      }}
    }}

    const authHeader = request.headers.get('Authorization') || '';
    const isAdmin = authHeader === `Bearer ${{ADMIN_TOKEN}}`;

    if (url.pathname.startsWith('/api/admin/')) {{
      if (!isAdmin) {{
        return Response.json({{ success: false, message: 'Unauthorized' }}, {{ status: 401, headers: corsHeaders }});
      }}

      // GET /api/admin/data
      if (url.pathname === '/api/admin/data' && request.method === 'GET') {{
        const [payRes, listRes] = await Promise.all([
          env.DB.prepare('SELECT * FROM payments ORDER BY created_at DESC').all(),
          env.DB.prepare('SELECT id, type, title, neighborhood, price_formatted, phone, urgent, created_at FROM listings ORDER BY created_at DESC').all()
        ]);
        return Response.json({{
          success: true,
          payments: payRes.results || [],
          listings: listRes.results || []
        }}, {{ headers: corsHeaders }});
      }}

      // POST /api/admin/payments/:id/approve
      if (url.pathname.includes('/payments/') && url.pathname.endsWith('/approve') && request.method === 'POST') {{
        const id = url.pathname.split('/')[4];
        await env.DB.prepare("UPDATE payments SET status = 'confirmed' WHERE id = ?").bind(id).run();
        
        // Find matching listing by phone and ladder it
        const payRow = await env.DB.prepare("SELECT phone FROM payments WHERE id = ?").bind(id).first();
        if (payRow && payRow.phone) {{
          await env.DB.prepare("UPDATE listings SET urgent = 1, created_at = CURRENT_TIMESTAMP WHERE phone = ?").bind(payRow.phone).run();
        }}
        return Response.json({{ success: true }}, {{ headers: corsHeaders }});
      }}

      // POST /api/admin/payments/:id/reject
      if (url.pathname.includes('/payments/') && url.pathname.endsWith('/reject') && request.method === 'POST') {{
        const id = url.pathname.split('/')[4];
        await env.DB.prepare("UPDATE payments SET status = 'rejected' WHERE id = ?").bind(id).run();
        return Response.json({{ success: true }}, {{ headers: corsHeaders }});
      }}

      // POST /api/admin/listings/:id/toggle-urgent
      if (url.pathname.includes('/listings/') && url.pathname.endsWith('/toggle-urgent') && request.method === 'POST') {{
        const id = url.pathname.split('/')[4];
        const {{ urgent }} = await request.json();
        await env.DB.prepare("UPDATE listings SET urgent = ? WHERE id = ?").bind(urgent ? 1 : 0, id).run();
        return Response.json({{ success: true }}, {{ headers: corsHeaders }});
      }}

      // DELETE /api/admin/listings/:id
      if (url.pathname.startsWith('/api/admin/listings/') && request.method === 'DELETE') {{
        const id = url.pathname.split('/')[4];
        await env.DB.prepare("DELETE FROM listings WHERE id = ?").bind(id).run();
        return Response.json({{ success: true }}, {{ headers: corsHeaders }});
      }}

      // POST /api/admin/kv/:key
      if (url.pathname.startsWith('/api/admin/kv/') && request.method === 'POST') {{
        const key = url.pathname.split('/')[4];
        const val = await request.text();
        await env.PIRANCENTER_KV.put(key, val);
        return Response.json({{ success: true, key: key, size: val.length }}, {{ headers: corsHeaders }});
      }}
    }}

    // ----------------- ADMIN DASHBOARD ROUTE -----------------
    if (url.pathname === '/admin' || url.pathname === '/admin/') {{
      const [a0, a1] = await Promise.all([
        env.PIRANCENTER_KV.get('a0'),
        env.PIRANCENTER_KV.get('a1')
      ]);
      return new Response((a0 || '') + (a1 || ''), {{
        headers: {{
          'Content-Type': 'text/html; charset=utf-8',
          'Cache-Control': 'no-cache'
        }}
      }});
    }}

    // ----------------- PWA MANIFEST -----------------
    if (url.pathname === '/manifest.json') {{
      const manifest = {{
        name: "پیران سنتر | بازار هوشمند نیازمندی‌ها و مرز تمرچین",
        short_name: "پیران سنتر",
        start_url: "/",
        display: "standalone",
        background_color: "#0F172A",
        theme_color: "#A62626",
        orientation: "portrait",
        description: "بازار هوشمند نیازمندی‌ها، املاک، خودرو، استوک و خدمات پیرانشهر",
        icons: [
          {{
            src: "https://pirancenter.shahramsade87.workers.dev/logo.svg",
            sizes: "192x192",
            type: "image/svg+xml"
          }},
          {{
            src: "https://pirancenter.shahramsade87.workers.dev/logo.svg",
            sizes: "512x512",
            type: "image/svg+xml"
          }}
        ]
      }};
      return Response.json(manifest, {{
        headers: {{
          'Content-Type': 'application/manifest+json; charset=utf-8',
          'Cache-Control': 'public, max-age=86400'
        }}
      }});
    }}

    // ----------------- TELEGRAM QR CODE IMAGE -----------------
    if (url.pathname === '/telegram_qr.jpg') {{
      const qrB64 = await env.PIRANCENTER_KV.get('telegram_qr_b64');
      if (qrB64) {{
        const binaryStr = atob(qrB64);
        const len = binaryStr.length;
        const bytes = new Uint8Array(len);
        for (let i = 0; i < len; i++) {{
          bytes[i] = binaryStr.charCodeAt(i);
        }}
        return new Response(bytes.buffer, {{
          headers: {{
            'Content-Type': 'image/jpeg',
            'Cache-Control': 'public, max-age=86400'
          }}
        }});
      }}
      return Response.redirect('https://api.qrserver.com/v1/create-qr-code/?size=300x300&data=https://t.me/piran_cinter', 302);
    }}

    // ----------------- PUBLIC API -----------------
    // API: GET /api/listings
    if (url.pathname === '/api/listings' && request.method === 'GET') {{
      try {{
        const type = url.searchParams.get('type');
        let query = 'SELECT * FROM listings WHERE status = "active"';
        const params = [];

        if (type && type !== 'all') {{
          query += ' AND type = ?';
          params.push(type);
        }}
        query += ' ORDER BY urgent DESC, created_at DESC';

        const stmt = env.DB.prepare(query);
        const {{ results }} = params.length > 0 ? await stmt.bind(...params).all() : await stmt.all();

        const formatted = results.map(row => ({{
          ...row,
          urgent: Boolean(row.urgent),
          trade: row.title && row.title.includes('معاوضه') ? true : false,
          priceFormatted: row.price_formatted,
          pricePerMeter: row.price_per_meter
        }}));

        return Response.json({{ success: true, count: formatted.length, data: formatted }}, {{ headers: corsHeaders }});
      }} catch (err) {{
        return Response.json({{ success: false, error: err.message }}, {{ status: 500, headers: corsHeaders }});
      }}
    }}

    // API: POST /api/listings
    if (url.pathname === '/api/listings' && request.method === 'POST') {{
      try {{
        const body = await request.json();
        const type = body.type === 'car' ? 'car' : 'property';
        const id = body.id || (type === 'car' ? 'c_' : 'p_') + Date.now();
        const title = (body.trade ? '[معاوضه] ' : '') + (body.title || 'آگهی جدید پیران‌سنتر');
        const category = body.category || 'املاک و مستغلات';
        const neighborhood = body.neighborhood || 'پیرانشهر';
        const price = Number(body.price) || 0;
        const price_formatted = body.priceFormatted || (price > 0 ? (price >= 1000000000 ? (price / 1000000000).toFixed(1) + ' میلیارد' : (price / 1000000).toFixed(0) + ' میلیون') + ' تومان' : 'توافقی');
        const price_per_meter = body.pricePerMeter || 'توافقی';
        const meterage = Number(body.meterage) || 0;
        const rooms = Number(body.rooms) || 0;
        const year = String(body.year || '۱۴۰۳');
        const specs = body.specs || '';
        const urgent = body.urgent ? 1 : 0;
        const source = body.source || 'ثبت مستقیم در پیران‌سنتر';
        const image = body.image || (type === 'car' 
          ? 'https://images.unsplash.com/photo-1542282088-72c9c27ed0cd?auto=format&fit=crop&w=800&q=80'
          : 'https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?auto=format&fit=crop&w=800&q=80');
        const phone = body.phone || '09140000000';
        const whatsapp = body.whatsapp || '98' + phone.replace(/^0/, '');
        const status = 'active';

        const insertSql = `INSERT INTO listings 
          (id, type, title, category, neighborhood, price, price_formatted, price_per_meter, meterage, rooms, year, specs, urgent, source, ai_verified, ai_analysis, image, phone, whatsapp, status, created_at)
          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)`;

        await env.DB.prepare(insertSql).bind(
          id, type, title, category, neighborhood, price, price_formatted, price_per_meter,
          meterage, rooms, year, specs, urgent, source, 0, '',
          image, phone, whatsapp, status
        ).run();

        const newItem = {{
          id, type, title, category, neighborhood, price,
          priceFormatted: price_formatted,
          pricePerMeter: price_per_meter,
          meterage, rooms, year, specs,
          urgent: Boolean(urgent),
          trade: body.trade ? true : false,
          source,
          image, phone, whatsapp
        }};

        return Response.json({{
          success: true,
          message: 'آگهی با موفقیت در پایگاه داده ابری پیران‌سنتر ثبت شد.',
          item: newItem
        }}, {{ headers: corsHeaders }});
      }} catch (err) {{
        return Response.json({{ success: false, error: err.message }}, {{ status: 500, headers: corsHeaders }});
      }}
    }}

    // API: POST /api/payments
    if (url.pathname === '/api/payments' && request.method === 'POST') {{
      try {{
        const body = await request.json();
        const id = 'pay_' + Date.now();
        const plan_name = body.plan_name || 'سرویس پیران‌سنتر';
        const amount = Number(body.amount) || 0;
        const ref_code = body.ref_code || '';
        const card_last4 = body.card_last4 || '';
        const phone = body.phone || '';
        const status = 'pending_verification';

        await env.DB.prepare(
          'INSERT INTO payments (id, plan_name, amount, ref_code, card_last4, phone, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)'
        ).bind(id, plan_name, amount, ref_code, card_last4, phone, status).run();

        return Response.json({{
          success: true,
          message: 'رسید کارت‌به‌کارت با موفقیت در پایگاه داده ثبت شد.',
          paymentId: id
        }}, {{ headers: corsHeaders }});
      }} catch (err) {{
        return Response.json({{ success: false, error: err.message }}, {{ status: 500, headers: corsHeaders }});
      }}
    }}

    // ----------------- FRONTEND MAIN SITE -----------------
    let html = await env.PIRANCENTER_KV.get('site_html');
    if (!html) {{
      const keys = ['c0', 'c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7'];
      const parts = await Promise.all(keys.map(k => env.PIRANCENTER_KV.get(k)));
      html = parts.join('');
    }}

    html = html.replace('بانک ملی ایران / شتاب', 'بانک کشاورزی ایران / شتاب');
    html = html.replace('۶۰۳۷ ۹۹۷۵ ۱۲۳۴ ۵۶۷۸', '۶۰۳۷ ۷۰۱۶ ۱۶۹۳ ۹۵۵۶');
    html = html.replace('مدیریت سامانه پیران‌سنتر', 'عبدالباسط رحمت‌پور');
    html = html.replace('6037997512345678', '6037701616939556');
    html = html.replace('989141441234', '989141688217');

    const scriptTag = {json.dumps(script_override)};
    html = html.replace('</body>', scriptTag + '</body>');

    return new Response(html, {{
      headers: {{
        'Content-Type': 'text/html; charset=utf-8',
        'Cache-Control': 'public, max-age=60'
      }}
    }});
  }}
}};
"""

with open(os.path.join(base_dir, "worker_d1_full.js"), "w", encoding="utf-8") as f:
    f.write(worker_code)

metadata = {
    "main_module": "worker.js",
    "bindings": [
        {
            "type": "kv_namespace",
            "name": "PIRANCENTER_KV",
            "namespace_id": "47dc6d8ac6b149afaa29a466781f219f"
        },
        {
            "type": "d1",
            "name": "DB",
            "id": "66e6bd30-1c50-4419-9da9-cd4681261f3c"
        }
    ]
}

deploy_js = f"""async () => {{
  const metadata = {json.dumps(metadata)};
  const workerCode = {json.dumps(worker_code)};

  const boundary = "----CloudflareWorkerBoundary" + Date.now();
  let body = "";
  body += `--${{boundary}}\\r\\n`;
  body += `Content-Disposition: form-data; name="metadata"\\r\\n`;
  body += `Content-Type: application/json\\r\\n\\r\\n`;
  body += JSON.stringify(metadata) + "\\r\\n";
  body += `--${{boundary}}\\r\\n`;
  body += `Content-Disposition: form-data; name="worker.js"; filename="worker.js"\\r\\n`;
  body += `Content-Type: application/javascript+module\\r\\n\\r\\n`;
  body += workerCode + "\\r\\n";
  body += `--${{boundary}}--\\r\\n`;

  return await cloudflare.request({{
    method: "PUT",
    path: `/accounts/${{accountId}}/workers/scripts/pirancenter`,
    headers: {{
      "Content-Type": `multipart/form-data; boundary=${{boundary}}`
    }},
    body: body
  }});
}}"""

with open(os.path.join(base_dir, "deploy_d1_full.js"), "w", encoding="utf-8") as f:
    f.write(deploy_js)

print("update_all_and_deploy.py finished preparing files successfully!")
