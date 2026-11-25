path = r'C:\Users\Admin\Desktop\PiranCenter\worker_d1_full.js'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add ADMIN_TELEGRAM_CHAT_ID and helper
old_const = 'const TELEGRAM_CHANNEL = "@piran_cinter";'
new_const = '''const TELEGRAM_CHANNEL = "@piran_cinter";
const ADMIN_TELEGRAM_CHAT_ID = "1465662511";

async function sendAdminPaymentNotification(payment, botToken = TELEGRAM_BOT_TOKEN, chatId = ADMIN_TELEGRAM_CHAT_ID) {
  try {
    const cleanPhone = (payment.phone || '').replace(/^0/, '');
    const waNumber = cleanPhone ? `98${cleanPhone}` : '989141688217';
    const text = `💰 فیش واریزی جدید در پیران‌سنتر ثبت شد!

📦 سرویس: ${payment.plan_name}
💵 مبلغ: ${Number(payment.amount || 0).toLocaleString()} تومان
🔢 کد رهگیری: ${payment.ref_code}
💳 ۴ رقم آخر کارت: ${payment.card_last4}
📞 موبایل کاربر: ${payment.phone}
🆔 شناسه فیش: ${payment.id}

جهت بررسی و تایید فوری وارد پنل مدیریت شوید:`;

    const resp = await fetch(`https://api.telegram.org/bot${botToken}/sendMessage`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        chat_id: chatId,
        text: text,
        reply_markup: {
          inline_keyboard: [
            [
              { text: "🛡️ ورود به پنل مدیریت (/admin)", url: "https://pirancenter.shahramsade87.workers.dev/admin" }
            ],
            [
              { text: "💬 پیام به کاربر در واتس‌اپ", url: `https://wa.me/${waNumber}` }
            ]
          ]
        }
      })
    });
    return await resp.json();
  } catch (err) {
    console.error('Admin Telegram notify error:', err);
    return { ok: false, error: err.message };
  }
}'''

# 2. Add /api/telegram/test-admin route
old_me = "    if (url.pathname === '/api/telegram/me') {"
new_me = """    if (url.pathname === '/api/telegram/test-admin') {
      const testRes = await sendAdminPaymentNotification({
        id: 'test_' + Date.now(),
        plan_name: 'تست اتصال اطلاع‌رسانی فوری پنل مدیریت',
        amount: 50000,
        ref_code: 'TEST-1465662511',
        card_last4: '9556',
        phone: '09141688217'
      });
      return Response.json({ success: Boolean(testRes && testRes.ok), telegram: testRes }, { headers: corsHeaders });
    }

    if (url.pathname === '/api/telegram/me') {"""

# 3. Call sendAdminPaymentNotification in POST /api/payments
old_pay = """        await env.DB.prepare(
          'INSERT INTO payments (id, plan_name, amount, ref_code, card_last4, phone, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)'
        ).bind(id, plan_name, amount, ref_code, card_last4, phone, status).run();

        return Response.json({
          success: true,
          message: 'رسید کارت‌به‌کارت با موفقیت در پایگاه داده ثبت شد.',
          paymentId: id
        }, { headers: corsHeaders });"""

new_pay = """        await env.DB.prepare(
          'INSERT INTO payments (id, plan_name, amount, ref_code, card_last4, phone, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)'
        ).bind(id, plan_name, amount, ref_code, card_last4, phone, status).run();

        let adminNotified = false;
        try {
          const tgRes = await sendAdminPaymentNotification({ id, plan_name, amount, ref_code, card_last4, phone });
          adminNotified = Boolean(tgRes && tgRes.ok);
        } catch (tgErr) {
          console.warn('Payment TG notify failed:', tgErr);
        }

        return Response.json({
          success: true,
          message: 'رسید کارت‌به‌کارت با موفقیت در پایگاه داده ثبت شد.',
          paymentId: id,
          adminNotified: adminNotified
        }, { headers: corsHeaders });"""

for old_s, new_s, label in [
    (old_const, new_const, 'old_const'),
    (old_me, new_me, 'old_me'),
    (old_pay, new_pay, 'old_pay')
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

print("Successfully patched worker_d1_full.js with instant admin Telegram payment notifications!")
