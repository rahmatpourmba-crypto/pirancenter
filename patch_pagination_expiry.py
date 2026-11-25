import json

path = r'C:\Users\Admin\Desktop\PiranCenter\worker_d1_full.js'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update GET /api/listings with 30-day auto-expiry filter & 50-per-page pagination
old_get = """    // API: GET /api/listings
    if (url.pathname === '/api/listings' && request.method === 'GET') {
      try {
        const type = url.searchParams.get('type');
        let query = 'SELECT * FROM listings WHERE status = "active"';
        const params = [];

        if (type && type !== 'all') {
          query += ' AND type = ?';
          params.push(type);
        }
        query += ' ORDER BY urgent DESC, created_at DESC';

        const stmt = env.DB.prepare(query);
        const { results } = params.length > 0 ? await stmt.bind(...params).all() : await stmt.all();

        const formatted = results.map(row => ({
          ...row,
          urgent: Boolean(row.urgent),
          trade: row.title && row.title.includes('معاوضه') ? true : false,
          priceFormatted: row.price_formatted,
          pricePerMeter: row.price_per_meter
        }));

        return Response.json({ success: true, count: formatted.length, data: formatted }, { headers: corsHeaders });
      } catch (err) {
        return Response.json({ success: false, error: err.message }, { status: 500, headers: corsHeaders });
      }
    }"""

new_get = """    // API: GET /api/listings (50 per page + automatic 30-day expiry filter)
    if (url.pathname === '/api/listings' && request.method === 'GET') {
      try {
        const type = url.searchParams.get('type');
        const page = Math.max(1, parseInt(url.searchParams.get('page') || '1', 10) || 1);
        const limit = Math.min(100, Math.max(1, parseInt(url.searchParams.get('limit') || '50', 10) || 50));
        const offset = (page - 1) * limit;

        let whereSql = 'WHERE status = "active" AND (phone = "0914......." OR created_at >= datetime("now", "-30 days"))';
        const params = [];

        if (type && type !== 'all') {
          whereSql += ' AND type = ?';
          params.push(type);
        }

        const countQuery = `SELECT COUNT(*) AS total FROM listings ${whereSql}`;
        const dataQuery = `SELECT * FROM listings ${whereSql} ORDER BY urgent DESC, created_at DESC LIMIT ? OFFSET ?`;

        const countStmt = env.DB.prepare(countQuery);
        const dataStmt = env.DB.prepare(dataQuery);

        const [countRes, dataRes] = await Promise.all([
          params.length > 0 ? countStmt.bind(...params).first() : countStmt.first(),
          dataStmt.bind(...params, limit, offset).all()
        ]);

        const total = Number(countRes?.total || 0);
        const results = dataRes.results || [];

        const formatted = results.map(row => ({
          ...row,
          urgent: Boolean(row.urgent),
          trade: row.title && row.title.includes('معاوضه') ? true : false,
          priceFormatted: row.price_formatted,
          pricePerMeter: row.price_per_meter
        }));

        return Response.json({
          success: true,
          count: formatted.length,
          total,
          page,
          limit,
          hasMore: (offset + formatted.length) < total,
          data: formatted
        }, { headers: corsHeaders });
      } catch (err) {
        return Response.json({ success: false, error: err.message }, { status: 500, headers: corsHeaders });
      }
    }"""

# 2. Add 30-day DB expiry cleanup inside POST /api/listings
old_post_insert = """        await env.DB.prepare(insertSql).bind("""
new_post_insert = """        await env.DB.prepare("UPDATE listings SET status = 'expired' WHERE status = 'active' AND phone != '0914.......' AND created_at < datetime('now', '-30 days')").run();

        await env.DB.prepare(insertSql).bind("""

# 3. Update injected loadListingsFromApi to support 50-per-page pagination & Load More button
old_loader = r"""async function loadListingsFromApi() {\n  try {\n    const res = await fetch('/api/listings');\n    if (!res.ok) return;\n    const json = await res.json();\n    if (json.success && Array.isArray(json.data) && json.data.length > 0) {\n      const props = json.data.filter(i => i.type === 'property');\n      const cars = json.data.filter(i => i.type === 'car');\n      if (props.length > 0) PIRAN_DATA.properties = props;\n      if (cars.length > 0) PIRAN_DATA.cars = cars;\n      \n      // Store all items in PIRAN_DATA._all for multi-category filtering\n      PIRAN_DATA._all = json.data;\n      renderListings();\n      console.log('\u2705 ' + json.data.length + ' \u0641\u0627\u06cc\u0644 \u0627\u0632 \u067e\u0627\u06cc\u06af\u0627\u0647 \u062f\u0627\u062f\u0647 \u0627\u0628\u0631\u06cc D1 \u0628\u0627\u0631\u06af\u0630\u0627\u0631\u06cc \u0634\u062f.');\n    }\n  } catch (err) {\n    console.warn('\u0627\u0633\u062a\u0641\u0627\u062f\u0647 \u0627\u0632 \u062f\u06cc\u062a\u0627\u06cc \u0645\u062d\u0644\u06cc:', err);\n  }\n}"""

new_loader = r"""window._piranPage = 1;\nwindow._piranHasMore = false;\nwindow._piranTotal = 0;\n\nfunction updateLoadMoreButton() {\n  const grid = document.getElementById('cardsGrid');\n  if (!grid) return;\n  let wrap = document.getElementById('piranLoadMoreWrap');\n  if (!wrap) {\n    wrap = document.createElement('div');\n    wrap.id = 'piranLoadMoreWrap';\n    wrap.style.cssText = 'text-align:center; margin: 22px auto 8px;';\n    grid.parentNode.insertBefore(wrap, grid.nextSibling);\n  }\n  if (window._piranHasMore) {\n    wrap.innerHTML = `<button type=\"button\" onclick=\"loadMoreListings()\" style=\"background:#A62626;color:#fff;border:none;padding:10px 24px;border-radius:10px;font-weight:700;font-size:0.9rem;cursor:pointer;box-shadow:0 4px 12px rgba(166,38,38,0.28);\"><i class=\"fas fa-chevron-down\"></i> نمایش آگهی‌های بیشتر (۵۰ مورد بعدی)</button>`;\n  } else {\n    wrap.innerHTML = '';\n  }\n}\n\nwindow.loadMoreListings = async function() {\n  await loadListingsFromApi((window._piranPage || 1) + 1, true);\n};\n\nasync function loadListingsFromApi(page = 1, append = false) {\n  try {\n    const res = await fetch(`/api/listings?page=${page}&limit=50`);\n    if (!res.ok) return;\n    const json = await res.json();\n    if (json.success && Array.isArray(json.data)) {\n      window._piranPage = json.page || page;\n      window._piranHasMore = Boolean(json.hasMore);\n      window._piranTotal = json.total || json.count;\n      if (json.data.length > 0) {\n        const props = json.data.filter(i => i.type === 'property');\n        const cars = json.data.filter(i => i.type === 'car');\n        if (!append) {\n          if (props.length > 0) PIRAN_DATA.properties = props;\n          if (cars.length > 0) PIRAN_DATA.cars = cars;\n          PIRAN_DATA._all = json.data;\n        } else {\n          PIRAN_DATA.properties = PIRAN_DATA.properties.concat(props);\n          PIRAN_DATA.cars = PIRAN_DATA.cars.concat(cars);\n          PIRAN_DATA._all = (PIRAN_DATA._all || []).concat(json.data);\n        }\n        renderListings();\n      }\n      updateLoadMoreButton();\n      console.log('\u2705 ' + json.data.length + ' \u0641\u0627\u06cc\u0644 \u0627\u0632 \u067e\u0627\u06cc\u06af\u0627\u0647 \u062f\u0627\u062f\u0647 \u0627\u0628\u0631\u06cc D1 \u0628\u0627\u0631\u06af\u0630\u0627\u0631\u06cc \u0634\u062f.');\n    }\n  } catch (err) {\n    console.warn('\u0627\u0633\u062a\u0641\u0627\u062f\u0647 \u0627\u0632 \u062f\u06cc\u062a\u0627\u06cc \u0645\u062d\u0644\u06cc:', err);\n  }\n}"""

for old_s, new_s, label in [
    (old_get, new_get, 'old_get'),
    (old_post_insert, new_post_insert, 'old_post_insert'),
    (old_loader, new_loader, 'old_loader')
]:
    old_crlf = old_s.replace('\n', '\r\n')
    if old_s in content:
        content = content.replace(old_s, new_s, 1)
    elif old_crlf in content:
        content = content.replace(old_crlf, new_s.replace('\n', '\r\n'), 1)
    else:
        raise RuntimeError(f"{label} not found in worker_d1_full.js!")

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Successfully patched worker_d1_full.js with pagination and 30-day auto-expiry!")
