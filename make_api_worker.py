import json

worker_code = """export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    const corsHeaders = {
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type'
    };

    if (request.method === 'OPTIONS') {
      return new Response(null, { headers: corsHeaders });
    }

    // API: GET /api/listings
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
          aiVerified: Boolean(row.ai_verified),
          priceFormatted: row.price_formatted,
          pricePerMeter: row.price_per_meter,
          aiAnalysis: row.ai_analysis
        }));

        return new Response(JSON.stringify({ success: true, count: formatted.length, data: formatted }), {
          headers: { ...corsHeaders, 'Content-Type': 'application/json; charset=utf-8' }
        });
      } catch (err) {
        return new Response(JSON.stringify({ success: false, error: err.message }), {
          status: 500,
          headers: { ...corsHeaders, 'Content-Type': 'application/json; charset=utf-8' }
        });
      }
    }

    // API: POST /api/listings
    if (url.pathname === '/api/listings' && request.method === 'POST') {
      try {
        const body = await request.json();
        const type = body.type === 'car' ? 'car' : 'property';
        const id = body.id || (type === 'car' ? 'c_' : 'p_') + Date.now();
        const title = body.title || 'آگهی جدید پیران‌سنتر';
        const category = body.category || (type === 'car' ? 'سواری' : 'مسکونی');
        const neighborhood = body.neighborhood || 'پیرانشهر';
        const price = Number(body.price) || 0;
        const price_formatted = body.priceFormatted || (price > 0 ? (price >= 1000000000 ? (price / 1000000000).toFixed(1) + ' میلیارد' : (price / 1000000).toFixed(0) + ' میلیون') + ' تومان' : 'توافقی');
        const price_per_meter = body.pricePerMeter || 'توافقی';
        const meterage = Number(body.meterage) || 0;
        const rooms = Number(body.rooms) || 0;
        const year = String(body.year || '۱۴۰۳');
        const specs = body.specs || '';
        const urgent = body.urgent ? 1 : 0;
        const source = body.source || 'ثبت مستقیم در وب‌اپ پیران‌سنتر';
        const ai_verified = 1;
        const ai_analysis = body.aiAnalysis || 'تأیید هوش مصنوعی پیران‌سنتر و ثبت دائمی در پایگاه داده D1 SQLite';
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
          meterage, rooms, year, specs, urgent, source, ai_verified, ai_analysis,
          image, phone, whatsapp, status
        ).run();

        const newItem = {
          id, type, title, category, neighborhood, price,
          priceFormatted: price_formatted,
          pricePerMeter: price_per_meter,
          meterage, rooms, year, specs,
          urgent: Boolean(urgent),
          source,
          aiVerified: true,
          aiAnalysis: ai_analysis,
          image, phone, whatsapp
        };

        return new Response(JSON.stringify({
          success: true,
          message: 'آگهی با موفقیت در پایگاه داده ابری پیران‌سنتر ثبت شد.',
          item: newItem
        }), {
          headers: { ...corsHeaders, 'Content-Type': 'application/json; charset=utf-8' }
        });
      } catch (err) {
        return new Response(JSON.stringify({ success: false, error: err.message }), {
          status: 500,
          headers: { ...corsHeaders, 'Content-Type': 'application/json; charset=utf-8' }
        });
      }
    }

    // API: POST /api/payments
    if (url.pathname === '/api/payments' && request.method === 'POST') {
      try {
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

        return new Response(JSON.stringify({
          success: true,
          message: 'رسید کارت‌به‌کارت با موفقیت در پایگاه داده ثبت شد.',
          paymentId: id
        }), {
          headers: { ...corsHeaders, 'Content-Type': 'application/json; charset=utf-8' }
        });
      } catch (err) {
        return new Response(JSON.stringify({ success: false, error: err.message }), {
          status: 500,
          headers: { ...corsHeaders, 'Content-Type': 'application/json; charset=utf-8' }
        });
      }
    }

    // Frontend fallback
    const keys = ['c0', 'c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7'];
    const parts = await Promise.all(keys.map(k => env.PIRANCENTER_KV.get(k)));
    return new Response(parts.join(''), {
      headers: {
        'Content-Type': 'text/html; charset=utf-8',
        'Cache-Control': 'public, max-age=60'
      }
    });
  }
};
"""

with open(r"C:\Users\Admin\Desktop\PiranCenter\worker_api.js", "w", encoding="utf-8") as f:
    f.write(worker_code)

# Generate deploy script for cloudflare execute
js_script = f"""async () => {{
  const metadata = {{
    main_module: "worker.js",
    bindings: [
      {{
        type: "kv_namespace",
        name: "PIRANCENTER_KV",
        namespace_id: "47dc6d8ac6b149afaa29a466781f219f"
      }},
      {{
        type: "d1",
        name: "DB",
        id: "66e6bd30-1c50-4419-9da9-cd4681261f3c"
      }}
    ]
  }};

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

with open(r"C:\Users\Admin\Desktop\PiranCenter\deploy_api_worker.js", "w", encoding="utf-8") as f:
    f.write(js_script)

print("Deploy API Worker scripts created successfully.")
