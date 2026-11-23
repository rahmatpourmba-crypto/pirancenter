# -*- coding: utf-8 -*-
import sys
import os
import json

base_dir = r"C:\Users\Admin\Desktop\PiranCenter"

# 1. Read existing worker_d1_full.js
with open(os.path.join(base_dir, "worker_d1_full.js"), "r", encoding="utf-8") as f:
    worker_js = f.read()

# Telegram constants & helper using reliable sendMessage with rich formatting & inline buttons
telegram_block = """
const TELEGRAM_BOT_TOKEN = "9290190703:AAHBPM0tBHVsLZvD_B9fcvQleIJWe5IdxYM";
const TELEGRAM_CHANNEL = "@piran_cinter";

async function sendToTelegramChannel(item, botToken = TELEGRAM_BOT_TOKEN, channel = TELEGRAM_CHANNEL) {
  try {
    const title = item.title || 'آگهی جدید در پیران‌سنتر';
    const category = item.category || 'املاک و نیازمندی‌ها';
    const neighborhood = item.neighborhood || 'پیرانشهر';
    const priceFormatted = item.priceFormatted || (item.price ? `${item.price} تومان` : 'توافقی');
    const phone = item.phone || '';
    const urgentBadge = item.urgent ? '🔥 #فروش_فوری\\n' : '';
    const tradeBadge = item.trade ? '🔄 #معاوضه\\n' : '';
    const specsInfo = item.specs ? `⚙️ مشخصات: ${item.specs}\\n` : '';
    const meterageInfo = item.meterage ? `📐 متراژ: ${item.meterage} متر (${item.rooms || 0} خواب)\\n` : '';
    const catHashtag = '#' + category.replace(/[\\s\\،\\-\\/]+/g, '_');
    const neighHashtag = '#' + neighborhood.replace(/[\\s\\،\\-\\/]+/g, '_');

    const caption = `📢 آگهی جدید در سامانه پیران‌سنتر

🔹 عنوان: ${title}
📂 دسته‌بندی: ${category}
📍 محدوده: ${neighborhood}
💰 قیمت: ${priceFormatted}
${urgentBadge}${tradeBadge}${specsInfo}${meterageInfo}
📞 تماس با مالک: ${phone}

🌐 مشاهده مستقیم در وب‌اپلیکیشن پیران‌سنتر:
https://pirancenter.shahramsade87.workers.dev

${catHashtag} ${neighHashtag} #پیرانشهر #تمرچین
🆔 کانال رسمی: ${channel}`;

    const replyMarkup = {
      inline_keyboard: [
        [
          { text: "📞 تماس با مالک", url: `tel:${phone}` },
          { text: "💬 واتس‌اپ", url: `https://wa.me/${item.whatsapp || ('98' + phone.replace(/^0/, ''))}` }
        ],
        [
          { text: "🌐 مشاهده در وب‌سایت پیران‌سنتر", url: "https://pirancenter.shahramsade87.workers.dev" }
        ],
        [
          { text: "📢 عضویت در کانال پیران‌سنتر", url: "https://t.me/piran_cinter" }
        ]
      ]
    };

    const textResp = await fetch(`https://api.telegram.org/bot${botToken}/sendMessage`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        chat_id: channel,
        text: caption,
        reply_markup: replyMarkup
      })
    });
    return await textResp.json();
  } catch (err) {
    console.error('Error in sendToTelegramChannel:', err);
    return { ok: false, error: err.message };
  }
}
"""

# Replace previous sendToTelegramChannel block
import re
worker_js = re.sub(r'const TELEGRAM_BOT_TOKEN =[\s\S]*?async function sendToTelegramChannel[\s\S]*?\n\}\n\}', telegram_block.strip(), worker_js)

# Update GET /api/telegram/test to be fast and informative
test_route = """    // ----------------- TELEGRAM API -----------------
    if (url.pathname === '/api/telegram/me') {
      try {
        const res = await fetch(`https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/getMe`);
        const data = await res.json();
        return Response.json(data, { headers: corsHeaders });
      } catch (err) {
        return Response.json({ ok: false, error: err.message }, { status: 500, headers: corsHeaders });
      }
    }

    if (url.pathname === '/api/telegram/test') {
      try {
        const meRes = await fetch(`https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/getMe`);
        const bot = await meRes.json();

        // Test sending post to channel @piran_cinter
        const testPost = await sendToTelegramChannel({
          title: "🎉 سامانه هوشمند پیران‌سنتر رسماً به کانال تلگرام متصل شد",
          category: "اطلاعیه رسمی",
          neighborhood: "پیرانشهر و مرز تمرچین",
          priceFormatted: "رایگان",
          phone: "09141688217",
          urgent: true,
          trade: false
        }, TELEGRAM_BOT_TOKEN, TELEGRAM_CHANNEL);

        return Response.json({ success: true, bot, testPost }, { headers: corsHeaders });
      } catch (err) {
        return Response.json({ success: false, error: err.message }, { status: 500, headers: corsHeaders });
      }
    }"""

worker_js = re.sub(r'// ----------------- TELEGRAM API -----------------[\s\S]*?if \(url\.pathname === \'/api/telegram/broadcast\'', test_route + "\n\n    if (url.pathname === '/api/telegram/broadcast'", worker_js)

with open(os.path.join(base_dir, "worker_d1_full.js"), "w", encoding="utf-8") as f:
    f.write(worker_js)

print("Updated worker_d1_full.js with fast sendMessage Telegram integration!")

# Regenerate deploy_d1_full.js
metadata = {
    "main_module": "worker.js",
    "bindings": [
        {"type": "kv_namespace", "name": "PIRANCENTER_KV", "namespace_id": "47dc6d8ac6b149afaa29a466781f219f"},
        {"type": "d1", "name": "DB", "id": "66e6bd30-1c50-4419-9da9-cd4681261f3c"}
    ]
}

deploy_js = f"""async () => {{
  const metadata = {json.dumps(metadata)};
  const workerCode = {json.dumps(worker_js)};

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

print("deploy_d1_full.js regenerated successfully!")
