
async function ensureDbColumns(db) {
  try { await db.prepare("ALTER TABLE listings ADD COLUMN images TEXT").run(); } catch(e){}
  try { await db.prepare("ALTER TABLE listings ADD COLUMN description TEXT").run(); } catch(e){}
  try { await db.prepare("ALTER TABLE listings ADD COLUMN latitude REAL").run(); } catch(e){}
  try { await db.prepare("ALTER TABLE listings ADD COLUMN longitude REAL").run(); } catch(e){}
  try { await db.prepare("ALTER TABLE listings ADD COLUMN map_url TEXT").run(); } catch(e){}
}


const NON_PIRAN_CITIES = [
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

const TELEGRAM_BOT_TOKEN = "9290190703:AAHBPM0tBHVsLZvD_B9fcvQleIJWe5IdxYM";
const TELEGRAM_CHANNEL = "@piran_cinter";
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
}

async function sendToTelegramChannel(item, botToken = TELEGRAM_BOT_TOKEN, channel = TELEGRAM_CHANNEL) {
  try {
    const title = item.title || 'آگهی جدید در پیران‌سنتر';
    const category = item.category || 'املاک و نیازمندی‌ها';
    const neighborhood = item.neighborhood || 'پیرانشهر';
    const priceFormatted = item.priceFormatted || (item.price ? `${item.price} تومان` : 'توافقی');
    const phone = item.phone || '';
    const urgentBadge = item.urgent ? '🔥 #فروش_فوری\n' : '';
    const tradeBadge = item.trade ? '🔄 #معاوضه\n' : '';
    const specsInfo = item.specs ? `⚙️ مشخصات: ${item.specs}\n` : '';
    const descInfo = item.description ? `📝 توضیحات: ${item.description}\n` : '';
    const locInfo = (item.latitude && item.longitude) ? `📍 لوکیشن روی نقشه: https://maps.google.com/?q=${item.latitude},${item.longitude}\n` : '';
    const roomsPart = (item.rooms && Number(item.rooms) > 0) ? ` (${item.rooms} خواب)` : '';
    const meterageInfo = (item.meterage && Number(item.meterage) > 0) ? `📐 متراژ: ${item.meterage} متر${roomsPart}\n` : '';
    const cleanTag = (s) => '#' + String(s || '').replace(/[\s\،\-\/\(\)]+/g, '_').replace(/^_+|_+$/g, '');
    const catHashtag = cleanTag(category);
    const neighHashtag = cleanTag(neighborhood);

    const caption = `📢 آگهی جدید در سامانه پیران‌سنتر

🔹 عنوان: ${title}
📂 دسته‌بندی: ${category}
📍 محله / منطقه: ${neighborhood}
💰 قیمت: ${priceFormatted}
${urgentBadge}${tradeBadge}${specsInfo}${meterageInfo}${descInfo}${locInfo}
📞 تماس با مالک: ${phone}

🌐 مشاهده در وب‌اپلیکیشن پیران‌سنتر:
https://pirancenter.shahramsade87.workers.dev

🛟 پشتیبانی و ارتباط با مدیریت: @Ra63im

${catHashtag} ${neighHashtag} #پیرانشهر #تمرچین
🆔 تلگرام: ${channel} | 📸 اینستاگرام: @piran.center`;

    const cleanPhone = (phone || '').replace(/^0/, '');
    const waNumber = item.whatsapp || (cleanPhone ? `98${cleanPhone}` : '989141688217');

    const locButton = (item.latitude && item.longitude) ? [{ text: "📍 مشاهده موقعیت روی نقشه", url: `https://maps.google.com/?q=${item.latitude},${item.longitude}` }] : [];
    const replyMarkup = {
      inline_keyboard: [
        [
          { text: "💬 ارسال پیام در واتس‌اپ", url: `https://wa.me/${waNumber}` }
        ],
        ...(locButton.length ? [locButton] : []),
        [
          { text: "🌐 مشاهده در وب‌اپلیکیشن پیران‌سنتر", url: "https://pirancenter.shahramsade87.workers.dev" }
        ],
        [
          { text: "📢 کانال تلگرام (@piran_cinter)", url: "https://t.me/piran_cinter" },
          { text: "📸 اینستاگرام (piran.center)", url: "https://instagram.com/piran.center" }
        ]
      ]
    };

    let data = null;
    const photoCaption = caption.length > 1020 ? caption.slice(0, 1017) + '...' : caption;

    if (item.image && item.image.startsWith('http')) {
      try {
        const photoResp = await fetch(`https://api.telegram.org/bot${botToken}/sendPhoto`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            chat_id: channel,
            photo: item.image,
            caption: photoCaption,
            reply_markup: replyMarkup
          })
        });
        data = await photoResp.json();
      } catch (pErr) {
        console.warn('sendPhoto http failed:', pErr);
      }
    } else if (item.image && item.image.startsWith('data:image/')) {
      try {
        const matches = item.image.match(/^data:([^;]+);base64,(.+)$/);
        if (matches && matches.length === 3) {
          const mimeType = matches[1];
          const b64Data = matches[2];
          const binaryStr = atob(b64Data);
          const bytes = new Uint8Array(binaryStr.length);
          for (let i = 0; i < binaryStr.length; i++) {
            bytes[i] = binaryStr.charCodeAt(i);
          }
          const ext = mimeType.includes('png') ? 'png' : 'jpg';
          const blob = new Blob([bytes], { type: mimeType });
          const form = new FormData();
          form.append('chat_id', channel);
          form.append('photo', blob, `listing.${ext}`);
          form.append('caption', photoCaption);
          form.append('reply_markup', JSON.stringify(replyMarkup));

          const photoResp = await fetch(`https://api.telegram.org/bot${botToken}/sendPhoto`, {
            method: 'POST',
            body: form
          });
          data = await photoResp.json();
        }
      } catch (b64Err) {
        console.warn('sendPhoto base64 failed:', b64Err);
      }
    }

    if (!data || !data.ok) {
      const textResp = await fetch(`https://api.telegram.org/bot${botToken}/sendMessage`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          chat_id: channel,
          text: caption,
          reply_markup: replyMarkup
        })
      });
      data = await textResp.json();
    }
    return data;
  } catch (err) {
    console.error('Error in sendToTelegramChannel:', err);
    return { ok: false, error: err.message };
  }
}


async function sendToInstagramChannel(item, env, originUrl = "https://pirancenter.shahramsade87.workers.dev") {
  try {
    const igToken = await env.PIRANCENTER_KV.get('ig_access_token');
    const igBizId = await env.PIRANCENTER_KV.get('ig_business_id');
    if (!igToken || !igBizId) {
      return { ok: false, skipped: true, reason: 'Instagram Graph API token/id not configured in KV' };
    }

    let imageUrl = item.image || '';
    if (imageUrl.startsWith('data:image/')) {
      const matches = imageUrl.match(/^data:([^;]+);base64,(.+)$/);
      if (matches && matches.length === 3) {
        await env.PIRANCENTER_KV.put(`ig_tmp_${item.id}`, imageUrl, { expirationTtl: 3600 });
        imageUrl = `${originUrl}/api/ig-img/${item.id}`;
      }
    }
    if (!imageUrl.startsWith('http')) {
      return { ok: false, error: 'Invalid image URL for Instagram' };
    }

    const title = item.title || 'آگهی جدید در پیران‌سنتر';
    const category = item.category || 'املاک و نیازمندی‌ها';
    const neighborhood = item.neighborhood || 'پیرانشهر';
    const priceFormatted = item.priceFormatted || (item.price ? `${item.price} تومان` : 'توافقی');
    const phone = item.phone || '';
    const dateTimeStr = formatPersianDateTimeFull(item.created_at || new Date());

    const caption = `📢 آگهی جدید در پیران‌سنتر

🔹 ${title}
📂 دسته‌بندی: ${category}
📍 محله: ${neighborhood}
💰 قیمت: ${priceFormatted}
📅 ثبت: ${dateTimeStr}
📞 تماس با مالک: ${phone}

🌐 ثبت آگهی رایگان و مشاهده جزئیات در سایت:
${originUrl}
📢 کانال تلگرام: @piran_cinter

#پیرانشهر #تمرچین #پیران_سنتر #املاک_پیرانشهر #خودرو_پیرانشهر #piranshahr`;

    // Step 1: Create IG media container
    const createResp = await fetch(`https://graph.facebook.com/v21.0/${igBizId}/media`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        image_url: imageUrl,
        caption: caption,
        access_token: igToken
      })
    });
    const createData = await createResp.json();
    if (!createData.id) {
      return { ok: false, error: createData.error || createData };
    }

    // Step 2: Publish IG container
    const pubResp = await fetch(`https://graph.facebook.com/v21.0/${igBizId}/media_publish`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        creation_id: createData.id,
        access_token: igToken
      })
    });
    const pubData = await pubResp.json();
    return { ok: Boolean(pubData.id), media_id: pubData.id || null, raw: pubData };
  } catch (err) {
    console.error('Error in sendToInstagramChannel:', err);
    return { ok: false, error: err.message };
  }
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    const corsHeaders = {
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type, Authorization'
    };

    if (request.method === 'OPTIONS') {
      return new Response(null, { headers: corsHeaders });
    }

    const ADMIN_TOKEN = "admin_rahmatpour_secret_key";


    
    // ----------------- BALE PAY API (@piran_63_bot) -----------------
    const BALE_BOT_TOKEN = "1795615891:W_f9xi8LMLJp9_jwHNE9Erxp84YfGiDcd7w";
    const BALE_PROVIDER_TOKEN = "WALLET-5OFALHtoadYKwIdg";

    async function callBale(method, payload) {
      try {
        const res = await fetch(`https://tapi.bale.ai/bot${BALE_BOT_TOKEN}/${method}`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        return await res.json();
      } catch (e) {
        console.error(`Bale API [${method}] error:`, e);
        return { ok: false, error: e.message };
      }
    }

    // 1. Web API: POST /api/bale/create-payment
    if (url.pathname === '/api/bale/create-payment' && request.method === 'POST') {
      try {
        const body = await request.json();
        const orderId = 'bp_' + Date.now();
        const planName = body.plan_name || 'خدمت پیران‌سنتر';
        const amount = Number(body.amount) || 50000;
        const phone = body.phone || '';

        await env.DB.prepare(
          'INSERT INTO payments (id, plan_name, amount, ref_code, card_last4, phone, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)'
        ).bind(orderId, planName, amount, orderId, 'بله پی', phone, 'pending_bale').run();

        if (body.image) {
          await env.PIRANCENTER_KV.put(`pending_sponsor_order_${orderId}`, JSON.stringify({
            business_name: body.business_name || planName,
            phone: phone,
            link: body.link || '',
            image: body.image,
            plan_name: planName,
            amount: amount,
            created_at: Date.now()
          }), { expirationTtl: 172800 });
        }

        const payUrl = `https://ble.ir/piran_63_bot?start=pay_${orderId}`;

        return Response.json({
          success: true,
          order_id: orderId,
          pay_url: payUrl
        }, { headers: corsHeaders });
      } catch (err) {
        return Response.json({ success: false, error: err.message }, { status: 500, headers: corsHeaders });
      }
    }

    // 2. Webhook: POST /api/bale/webhook
    if (url.pathname === '/api/bale/webhook') {
      try {
        const update = await request.json();

        // A) Pre-checkout query
        if (update.pre_checkout_query) {
          const qId = update.pre_checkout_query.id;
          await callBale('answerPreCheckoutQuery', {
            pre_checkout_query_id: qId,
            ok: true
          });
          return Response.json({ ok: true }, { headers: corsHeaders });
        }

        const msg = update.message;
        if (!msg) {
          return Response.json({ ok: true }, { headers: corsHeaders });
        }

        // B) Successful Payment
        if (msg.successful_payment) {
          const sp = msg.successful_payment;
          const orderId = sp.invoice_payload;
          const totalRials = sp.total_amount;
          const totalToman = Math.round(Number(totalRials) / 10);

          await env.DB.prepare(
            "UPDATE payments SET status = 'confirmed', updated_at = CURRENT_TIMESTAMP WHERE id = ? OR ref_code = ?"
          ).bind(orderId, orderId).run();

          const payRow = await env.DB.prepare("SELECT * FROM payments WHERE id = ?").bind(orderId).first();

          if (payRow && payRow.phone) {
            await env.DB.prepare(
              "UPDATE listings SET urgent = 1, created_at = CURRENT_TIMESTAMP WHERE phone = ?"
            ).bind(payRow.phone).run();
          }

          const sponsorRaw = await env.PIRANCENTER_KV.get(`pending_sponsor_order_${orderId}`);
          if (sponsorRaw) {
            try {
              const sData = JSON.parse(sponsorRaw);
              await env.PIRANCENTER_KV.put('active_sponsor_banner', JSON.stringify({
                ...sData,
                approved_at: Date.now(),
                status: 'active'
              }));
            } catch (se) {}
          }

          await callBale('sendMessage', {
            chat_id: msg.chat.id,
            text: `🎉 تبریک! پرداخت آنلاین شما با موفقیت از طریق بله پی انجام شد.\n\n📦 سرویس: ${payRow?.plan_name || 'پیران‌سنتر'}\n💵 مبلغ: ${totalToman.toLocaleString()} تومان\n🔢 شناسه پیگیری: ${orderId}\n\nسرویس شما بلافاصله در وب‌اپلیکیشن پیران‌سنتر فعال گردید. با تشکر از همراهی شما!`,
            reply_markup: {
              inline_keyboard: [
                [
                  { text: "🌐 مشاهده پیران‌سنتر", url: "https://pirancenter.shahramsade87.workers.dev" }
                ]
              ]
            }
          });

          try {
            await sendAdminPaymentNotification({
              id: orderId,
              plan_name: `[🟢 بله پی آنلاین] ${payRow?.plan_name || 'سرویس'}`,
              amount: totalToman,
              ref_code: `BALE-${orderId}`,
              card_last4: 'کیف‌پول بله',
              phone: payRow?.phone || 'کاربر بله'
            });
          } catch (te) {}

          return Response.json({ ok: true }, { headers: corsHeaders });
        }

        // C) Message text with /start pay_<orderId>
        const text = (msg.text || '').trim();
        if (text.startsWith('/start')) {
          const parts = text.split(' ');
          const param = parts[1] || '';

          if (param.startsWith('pay_')) {
            const orderId = param.replace('pay_', '');
            const payRow = await env.DB.prepare("SELECT * FROM payments WHERE id = ?").bind(orderId).first();
            const planName = payRow?.plan_name || 'سرویس پیران‌سنتر';
            const amountToman = payRow?.amount || 50000;
            const amountRials = Number(amountToman) * 10;

            const invRes = await callBale('sendInvoice', {
              chat_id: msg.chat.id,
              title: "پیران‌سنتر: " + planName,
              description: `فاکتور رسمی پرداخت آنلاین بله پی برای «${planName}»\nکد پیگیری سفارش: ${orderId}`,
              payload: orderId,
              provider_token: BALE_PROVIDER_TOKEN,
              currency: "IRR",
              prices: [
                {
                  label: planName,
                  amount: amountRials
                }
              ]
            });

            return Response.json({ ok: true, invoice: invRes }, { headers: corsHeaders });
          }

          // General /start
          await callBale('sendMessage', {
            chat_id: msg.chat.id,
            text: `سلام به بازوی رسمی بازار و نیازمندی‌های پیران‌سنتر (@piran_63_bot) خوش آمدید! 🌟\n\nویترین همیشه بازِ بازار پیرانشهر و مرز تمرچین.\nاز این بازو برای دریافت فاکتورها، پرداخت آنی با «بله پی» و ورود به سایت استفاده نمایید:`,
            reply_markup: {
              inline_keyboard: [
                [
                  { text: "🚀 پرداخت نردبان آگهی (۵۰ هزار تومان)", callback_data: "inv_ladder" },
                  { text: "👑 رزرو بنر طلایی بالای سایت (۲۹۰ هزار تومان)", callback_data: "inv_banner" }
                ],
                [
                  { text: "🌐 ورود به وب‌اپلیکیشن پیران‌سنتر", url: "https://pirancenter.shahramsade87.workers.dev" }
                ],
                [
                  { text: "📢 کانال تلگرام پیران‌سنتر", url: "https://t.me/piran_cinter" },
                  { text: "📞 ارتباط با مدیریت", url: "https://ble.ir/Ra63im" }
                ]
              ]
            }
          });

          return Response.json({ ok: true }, { headers: corsHeaders });
        }

        // D) Callback Query
        if (update.callback_query) {
          const cb = update.callback_query;
          const cbChatId = cb.message?.chat?.id;
          const cbData = cb.data || '';
          const nowSec = Math.floor(Date.now() / 1000);

          if (cbData === 'inv_ladder') {
            await callBale('sendInvoice', {
              chat_id: cbChatId,
              title: "نردبان آگهی پیران‌سنتر",
              description: "ارتقا به صدر صفحه اول پیران‌سنتر",
              payload: `ladder_${nowSec}`,
              provider_token: BALE_PROVIDER_TOKEN,
              currency: "IRR",
              prices: [{ label: "نردبان آگهی پیران‌سنتر", amount: 500000 }]
            });
          } else if (cbData === 'inv_banner') {
            await callBale('sendInvoice', {
              chat_id: cbChatId,
              title: "بنر طلایی بالای سایت",
              description: "رزرو جایگاه بنر طلایی بالای صفحه اول",
              payload: `banner_${nowSec}`,
              provider_token: BALE_PROVIDER_TOKEN,
              currency: "IRR",
              prices: [{ label: "بنر طلایی بالای سایت", amount: 2900000 }]
            });
          }
          return Response.json({ ok: true }, { headers: corsHeaders });
        }

        return Response.json({ ok: true }, { headers: corsHeaders });
      } catch (err) {
        console.error('Bale Webhook error:', err);
        return Response.json({ ok: false, error: err.message }, { headers: corsHeaders });
      }
    }


    // =========================================================================
    // 3. INSTAGRAM COMMENT-TO-DM AUTOPILOT WEBHOOK & MANAGEMENT
    // =========================================================================

    // A) Meta Webhook Verification (GET /api/instagram/webhook)
    if (url.pathname === '/api/instagram/webhook' && request.method === 'GET') {
      const mode = url.searchParams.get('hub.mode');
      const token = url.searchParams.get('hub.verify_token');
      const challenge = url.searchParams.get('hub.challenge');
      const expectedToken = (await env.PIRANCENTER_KV.get('ig_verify_token')) || 'piran_instagram_secret_token_1403';

      if (mode === 'subscribe' && token === expectedToken) {
        console.log('Instagram Webhook verified successfully by Meta!');
        return new Response(challenge, {
          status: 200,
          headers: { 'Content-Type': 'text/plain; charset=utf-8' }
        });
      }
      return new Response('Forbidden: Invalid Verify Token', { status: 403 });
    }

    // B) Instagram Status & Diagnostics (GET /api/instagram/status)
    if (url.pathname === '/api/instagram/status' && request.method === 'GET') {
      const verifyToken = (await env.PIRANCENTER_KV.get('ig_verify_token')) || 'piran_instagram_secret_token_1403';
      const hasAccessToken = !!(await env.PIRANCENTER_KV.get('ig_access_token'));
      const keywordsRaw = await env.PIRANCENTER_KV.get('ig_keywords');
      const keywords = keywordsRaw ? JSON.parse(keywordsRaw) : ['پیران', 'سایت', 'لینک', 'خرید', 'قیمت', 'هیتر', 'هواوی', 'کد', '1', 'ادرس', 'آدرس'];
      const lastTrigger = await env.PIRANCENTER_KV.get('ig_last_trigger');

      return Response.json({
        success: true,
        service: 'Instagram Comment-to-DM Autopilot (PiranCenter Cloudflare Edge)',
        webhook_url: 'https://pirancenter.shahramsade87.workers.dev/api/instagram/webhook',
        verify_token: verifyToken,
        access_token_configured: hasAccessToken,
        active_keywords: keywords,
        last_trigger: lastTrigger ? JSON.parse(lastTrigger) : null,
        instructions: {
          step1: 'در developers.facebook.com یک اپ ایجاد کنید و محصول Instagram Graph API را اضافه نمایید.',
          step2: `آدرس Callback URL را برابر https://pirancenter.shahramsade87.workers.dev/api/instagram/webhook قرار دهید.`,
          step3: `مقدار Verify Token را برابر ${verifyToken} بگذارید.`,
          step4: 'فیلد comments را سابسکرایب (Subscribe) کنید.',
          step5: 'توکن پیج را از طریق فرم ادمین یا POST /api/instagram/config ذخیره نمایید.'
        }
      }, { headers: corsHeaders });
    }

    // C) Instagram Configuration (POST /api/instagram/config)
    if (url.pathname === '/api/instagram/config' && request.method === 'POST') {
      try {
        const body = await request.json();
        if (body.authCode !== 'piran1403') {
          return Response.json({ success: false, error: 'Unauthorized' }, { status: 401, headers: corsHeaders });
        }

        if (body.access_token) {
          await env.PIRANCENTER_KV.put('ig_access_token', body.access_token.trim());
        }
        if (body.verify_token) {
          await env.PIRANCENTER_KV.put('ig_verify_token', body.verify_token.trim());
        }
        if (body.keywords && Array.isArray(body.keywords)) {
          await env.PIRANCENTER_KV.put('ig_keywords', JSON.stringify(body.keywords));
        }
        if (body.custom_dm_text) {
          await env.PIRANCENTER_KV.put('ig_custom_dm_text', body.custom_dm_text);
        }

        return Response.json({
          success: true,
          message: 'تنظیمات اینستاگرام با موفقیت در فضای ابری ذخیره شد.'
        }, { headers: corsHeaders });
      } catch (err) {
        return Response.json({ success: false, error: err.message }, { status: 400, headers: corsHeaders });
      }
    }

    // D) Meta Webhook Event Handler (POST /api/instagram/webhook)
    if (url.pathname === '/api/instagram/webhook' && request.method === 'POST') {
      try {
        const payload = await request.json();
        console.log('Received Instagram Webhook Payload:', JSON.stringify(payload));

        const accessToken = await env.PIRANCENTER_KV.get('ig_access_token');
        const keywordsRaw = await env.PIRANCENTER_KV.get('ig_keywords');
        const triggerKeywords = keywordsRaw ? JSON.parse(keywordsRaw) : ['پیران', 'سایت', 'لینک', 'خرید', 'قیمت', 'هیتر', 'هواوی', 'کد', '1', 'ادرس', 'آدرس'];
        const customDm = await env.PIRANCENTER_KV.get('ig_custom_dm_text');

        // Randomized public replies to comment (avoids spam detection)
        const publicReplies = [
          'سلام {user} عزیز! 🌸 لینک مستقیم ورود به سایت رو برات تو دایرکت فرستادم، چک کن ✅',
          'درود {user} گرامی 🌟 برات پیام دایرکت با تمام جزئیات ارسال شد، بررسی بفرمایید.',
          'سلام {user}! 🚀 لینک دسترسی سریع و اطلاعات کامل در دایرکت خدمتت ارسال گردید.',
          'ارادت {user} عزیز! لینک صفحه و راهنمای کامل تو دایرکت برات ارسال شد 🌺'
        ];

        // Process entries
        if (payload.entry && Array.isArray(payload.entry)) {
          for (const entry of payload.entry) {
            // 1. Comment changes
            if (entry.changes && Array.isArray(entry.changes)) {
              for (const change of entry.changes) {
                if (change.field === 'comments') {
                  const val = change.value || {};
                  const commentId = val.id;
                  const commentText = (val.text || '').toLowerCase().trim();
                  const username = val.from?.username || 'دوست عزیز';
                  const fromId = val.from?.id;

                  // Check if comment matches trigger keywords (or matches all if wildcard)
                  const matches = triggerKeywords.some(kw => {
                    if (kw === '*') return true;
                    return commentText.includes(kw.toLowerCase());
                  });

                  if (matches && commentId) {
                    console.log(`Matched comment "${commentText}" from @${username}`);

                    // Record last trigger info in KV
                    await env.PIRANCENTER_KV.put('ig_last_trigger', JSON.stringify({
                      time: new Date().toISOString(),
                      username: username,
                      comment_id: commentId,
                      text: commentText
                    }));

                    if (accessToken) {
                      // 1. Reply publicly to comment
                      const randReply = publicReplies[Math.floor(Math.random() * publicReplies.length)].replace('{user}', `@${username}`);
                      try {
                        await fetch(`https://graph.facebook.com/v21.0/${commentId}/replies`, {
                          method: 'POST',
                          headers: { 'Content-Type': 'application/json' },
                          body: JSON.stringify({
                            message: randReply,
                            access_token: accessToken
                          })
                        });
                      } catch (re) {
                        console.error('Failed to reply to comment:', re);
                      }

                      // 2. Send Private Reply (Direct Message via comment_id)
                      const dmText = customDm || `سلام @${username} عزیز! 🌟\n\nاین هم لینک مستقیم ورود به بازار و نیازمندی‌های پیران‌سنتر:\n👉 https://pirancenter.shahramsade87.workers.dev\n\nویترین همیشه باز بازارچه و مرز پیرانشهر 🛍\n(امکان مشاهده جدیدترین آگهی‌ها، استوک مرزی، خودرو، املاک و خدمات)`;

                      try {
                        await fetch(`https://graph.facebook.com/v21.0/me/messages`, {
                          method: 'POST',
                          headers: { 'Content-Type': 'application/json' },
                          body: JSON.stringify({
                            recipient: { comment_id: commentId },
                            message: {
                              attachment: {
                                type: 'template',
                                payload: {
                                  template_type: 'generic',
                                  elements: [
                                    {
                                      title: 'ورود به بازار و نیازمندی‌های پیران‌سنتر',
                                      subtitle: 'ویترین همیشه باز بازار و مرز پیرانشهر 🌟',
                                      buttons: [
                                        {
                                          type: 'web_url',
                                          url: 'https://pirancenter.shahramsade87.workers.dev',
                                          title: '🌐 ورود به سایت'
                                        },
                                        {
                                          type: 'web_url',
                                          url: 'https://t.me/piran_cinter',
                                          title: '📢 کانال تلگرام'
                                        }
                                      ]
                                    }
                                  ]
                                }
                              },
                              access_token: accessToken
                            }
                          })
                        });
                      } catch (dme) {
                        // Fallback to text message
                        try {
                          await fetch(`https://graph.facebook.com/v21.0/me/messages`, {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({
                              recipient: { comment_id: commentId },
                              message: { text: dmText },
                              access_token: accessToken
                            })
                          });
                        } catch (fbe) {}
                      }
                    }
                  }
                }
              }
            }

            // 2. Direct Messaging events (auto-reply in DM)
            if (entry.messaging && Array.isArray(entry.messaging)) {
              for (const msgItem of entry.messaging) {
                const senderId = msgItem.sender?.id;
                const msgText = (msgItem.message?.text || '').trim();

                if (senderId && msgText && accessToken) {
                  try {
                    await fetch(`https://graph.facebook.com/v21.0/me/messages`, {
                      method: 'POST',
                      headers: { 'Content-Type': 'application/json' },
                      body: JSON.stringify({
                        recipient: { id: senderId },
                        message: {
                          text: `سلام دوست عزیز! 🌸\nلینک وب‌اپلیکیشن بازار و نیازمندی‌های پیران‌سنتر:\n👉 https://pirancenter.shahramsade87.workers.dev`
                        },
                        access_token: accessToken
                      })
                    });
                  } catch (me) {}
                }
              }
            }
          }
        }

        return Response.json({ success: true, received: true }, { headers: corsHeaders });
      } catch (err) {
        console.error('Instagram Webhook error:', err);
        return Response.json({ success: false, error: err.message }, { headers: corsHeaders });
      }
    }

    // ----------------- TELEGRAM API -----------------
    if (url.pathname === '/api/telegram/set-channel-photo') {
      try {
        const b64 = await env.PIRANCENTER_KV.get('channel_logo_b64');
        if (!b64) {
          return Response.json({ ok: false, error: 'Logo not found in KV' }, { status: 404, headers: corsHeaders });
        }
        const bin = atob(b64);
        const bytes = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
        const form = new FormData();
        form.append('chat_id', TELEGRAM_CHANNEL);
        form.append('photo', new Blob([bytes], { type: 'image/png' }), 'pirancenter_logo.png');
        const tgResp = await fetch(`https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/setChatPhoto`, {
          method: 'POST',
          body: form
        });
        const data = await tgResp.json();
        return Response.json(data, { headers: corsHeaders });
      } catch (err) {
        return Response.json({ ok: false, error: err.message }, { status: 500, headers: corsHeaders });
      }
    }

    if (url.pathname === '/api/telegram/test-admin') {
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

        // Also test posting sample to channel
        const testPost = await sendToTelegramChannel({
          title: "🎉 اتصال رسمی وب‌اپلیکیشن پیران‌سنتر به کانال تلگرام برقرار شد",
          category: "اطلاعیه رسمی",
          neighborhood: "پیرانشهر و مرز تمرچین",
          priceFormatted: "رایگان",
          phone: "09141688217",
          urgent: true,
          trade: false,
          image: "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=800&q=80"
        }, TELEGRAM_BOT_TOKEN, TELEGRAM_CHANNEL);

        return Response.json({ success: true, bot, testPost }, { headers: corsHeaders });
      } catch (err) {
        return Response.json({ success: false, error: err.message }, { status: 500, headers: corsHeaders });
      }
    }

    if (url.pathname === '/api/telegram/broadcast' && request.method === 'POST') {
      try {
        const item = await request.json();
        const res = await sendToTelegramChannel(item, TELEGRAM_BOT_TOKEN, TELEGRAM_CHANNEL);
        return Response.json({ success: res.ok, result: res }, { headers: corsHeaders });
      } catch (err) {
        return Response.json({ success: false, error: err.message }, { status: 500, headers: corsHeaders });
      }
    }

    // ----------------- ADMIN API -----------------
    if (url.pathname === '/api/admin/login' && request.method === 'POST') {
      try {
        const { password } = await request.json();
        if (password === 'piran1403' || password === '09141688217') {
          return Response.json({ success: true, token: ADMIN_TOKEN }, { headers: corsHeaders });
        }
        return Response.json({ success: false, message: 'Invalid password' }, { status: 401, headers: corsHeaders });
      } catch (err) {
        return Response.json({ success: false, error: err.message }, { status: 400, headers: corsHeaders });
      }
    }

    const authHeader = request.headers.get('Authorization') || '';
    const isAdmin = authHeader === `Bearer ${ADMIN_TOKEN}`;

    if (url.pathname.startsWith('/api/admin/')) {
      if (!isAdmin) {
        return Response.json({ success: false, message: 'Unauthorized' }, { status: 401, headers: corsHeaders });
      }

      // GET /api/admin/data
      if (url.pathname === '/api/admin/data' && request.method === 'GET') {
        const [payRes, listRes] = await Promise.all([
          env.DB.prepare('SELECT * FROM payments ORDER BY created_at DESC').all(),
          env.DB.prepare('SELECT id, type, title, neighborhood, price_formatted, phone, urgent, created_at FROM listings ORDER BY created_at DESC').all()
        ]);
        return Response.json({
          success: true,
          payments: payRes.results || [],
          listings: listRes.results || []
        }, { headers: corsHeaders });
      }

      // POST /api/admin/payments/:id/approve
      if (url.pathname.includes('/payments/') && url.pathname.endsWith('/approve') && request.method === 'POST') {
        const id = url.pathname.split('/')[4];
        await env.DB.prepare("UPDATE payments SET status = 'confirmed' WHERE id = ?").bind(id).run();
        
        // Find matching listing by phone and ladder it
        const payRow = await env.DB.prepare("SELECT phone FROM payments WHERE id = ?").bind(id).first();
        if (payRow && payRow.phone) {
          await env.DB.prepare("UPDATE listings SET urgent = 1, created_at = CURRENT_TIMESTAMP WHERE phone = ?").bind(payRow.phone).run();
        }
        return Response.json({ success: true }, { headers: corsHeaders });
      }

      // POST /api/admin/payments/:id/reject
      if (url.pathname.includes('/payments/') && url.pathname.endsWith('/reject') && request.method === 'POST') {
        const id = url.pathname.split('/')[4];
        await env.DB.prepare("UPDATE payments SET status = 'rejected' WHERE id = ?").bind(id).run();
        return Response.json({ success: true }, { headers: corsHeaders });
      }

      
      // POST /api/admin/listings/:id/broadcast-telegram
      if (url.pathname.includes('/listings/') && url.pathname.endsWith('/broadcast-telegram') && request.method === 'POST') {
        const id = url.pathname.split('/')[4];
        const row = await env.DB.prepare("SELECT * FROM listings WHERE id = ?").bind(id).first();
        if (!row) {
          return Response.json({ success: false, message: 'Listing not found' }, { status: 404, headers: corsHeaders });
        }
        const formattedItem = {
          ...row,
          urgent: Boolean(row.urgent),
          trade: row.title && row.title.includes('معاوضه'),
          priceFormatted: row.price_formatted
        };
        const tgRes = await sendToTelegramChannel(formattedItem, TELEGRAM_BOT_TOKEN, TELEGRAM_CHANNEL);
        return Response.json({ success: true, telegram: tgRes }, { headers: corsHeaders });
      }

      // POST /api/admin/listings/:id/toggle-urgent
      if (url.pathname.includes('/listings/') && url.pathname.endsWith('/toggle-urgent') && request.method === 'POST') {
        const id = url.pathname.split('/')[4];
        const { urgent } = await request.json();
        await env.DB.prepare("UPDATE listings SET urgent = ? WHERE id = ?").bind(urgent ? 1 : 0, id).run();
        return Response.json({ success: true }, { headers: corsHeaders });
      }

      // DELETE /api/admin/listings/:id
      if (url.pathname.startsWith('/api/admin/listings/') && request.method === 'DELETE') {
        const id = url.pathname.split('/')[4];
        await env.DB.prepare("DELETE FROM listings WHERE id = ?").bind(id).run();
        return Response.json({ success: true }, { headers: corsHeaders });
      }

      // POST /api/admin/kv/:key
      if (url.pathname.startsWith('/api/admin/kv/') && request.method === 'POST') {
        const key = url.pathname.split('/')[4];
        const val = await request.text();
        await env.PIRANCENTER_KV.put(key, val);
        return Response.json({ success: true, key: key, size: val.length }, { headers: corsHeaders });
      }
    }

    // ----------------- ADMIN DASHBOARD ROUTE -----------------
    if (url.pathname === '/admin' || url.pathname === '/admin/') {
      const [a0, a1] = await Promise.all([
        env.PIRANCENTER_KV.get('a0'),
        env.PIRANCENTER_KV.get('a1')
      ]);
      return new Response((a0 || '') + (a1 || ''), {
        headers: {
          'Content-Type': 'text/html; charset=utf-8',
          'Cache-Control': 'no-cache'
        }
      });
    }

    // ----------------- PWA SERVICE WORKER -----------------
    if (url.pathname === '/sw.js') {
      const swCode = `const CACHE_NAME = 'pirancenter-pwa-v1';
self.addEventListener('install', () => { self.skipWaiting(); });
self.addEventListener('activate', (e) => { e.waitUntil(clients.claim()); });
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET') return;
  e.respondWith(fetch(e.request).catch(() => caches.match(e.request)));
});`;
      return new Response(swCode, {
        headers: {
          'Content-Type': 'application/javascript; charset=utf-8',
          'Cache-Control': 'no-cache'
        }
      });
    }

    // ----------------- PWA MANIFEST -----------------
    if (url.pathname === '/manifest.json') {
      const manifest = {
        id: "/",
        name: "پیران‌سنتر | ویترین همیشه بازِ بازار پیرانشهر",
        short_name: "پیران‌سنتر",
        start_url: "/",
        scope: "/",
        display: "standalone",
        background_color: "#0F172A",
        theme_color: "#A62626",
        orientation: "portrait",
        description: "بازار هوشمند نیازمندی‌ها، املاک، خودرو، استوک و خدمات پیرانشهر",
        icons: [
          {
            src: "https://pirancenter.shahramsade87.workers.dev/app_icon_512.png",
            sizes: "512x512",
            type: "image/png",
            purpose: "any maskable"
          },
          {
            src: "https://pirancenter.shahramsade87.workers.dev/logo.svg",
            sizes: "192x192",
            type: "image/svg+xml"
          }
        ]
      };
      return Response.json(manifest, {
        headers: {
          'Content-Type': 'application/manifest+json; charset=utf-8',
          'Cache-Control': 'public, max-age=86400'
        }
      });
    }

    // ----------------- KV MEDIA ASSETS (QR, BANNER, ICON) -----------------
    async function serveKvImage(kvKey, contentType) {
      const b64 = await env.PIRANCENTER_KV.get(kvKey);
      if (!b64) return null;
      const binaryStr = atob(b64);
      const len = binaryStr.length;
      const bytes = new Uint8Array(len);
      for (let i = 0; i < len; i++) {
        bytes[i] = binaryStr.charCodeAt(i);
      }
      return new Response(bytes.buffer, {
        headers: {
          'Content-Type': contentType,
          'Cache-Control': 'public, max-age=86400'
        }
      });
    }

    if (url.pathname === '/telegram_qr.jpg') {
      const resp = await serveKvImage('telegram_qr_b64', 'image/jpeg');
      if (resp) return resp;
      return Response.redirect('https://api.qrserver.com/v1/create-qr-code/?size=300x300&data=https://t.me/piran_cinter', 302);
    }

    if (url.pathname.startsWith('/api/ig-img/')) {
      const imgId = url.pathname.split('/')[3];
      if (imgId) {
        const dataUrl = await env.PIRANCENTER_KV.get(`ig_tmp_${imgId}`);
        if (dataUrl && dataUrl.startsWith('data:')) {
          const m = dataUrl.match(/^data:([^;]+);base64,(.+)$/);
          if (m && m.length === 3) {
            const bin = atob(m[2]);
            const bytes = new Uint8Array(bin.length);
            for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
            return new Response(bytes, { headers: { 'Content-Type': m[1], 'Cache-Control': 'public, max-age=3600' } });
          }
        }
      }
      return new Response('Image not found', { status: 404 });
    }

    if (url.pathname === '/header_banner.jpg') {
      const resp = await serveKvImage('header_banner_b64', 'image/jpeg');
      if (resp) return resp;
      return new Response('Banner not found', { status: 404 });
    }

    if (url.pathname === '/app_icon_512.png') {
      const resp = await serveKvImage('app_icon_b64', 'image/png');
      if (resp) return resp;
      return new Response('Icon not found', { status: 404 });
    }

    // ----------------- PUBLIC API -----------------
    // API: GET /api/sponsor-banner
    if (url.pathname === '/api/sponsor-banner' && request.method === 'GET') {
      try {
        const raw = await env.PIRANCENTER_KV.get('active_sponsor_banner');
        if (!raw) return Response.json({ active: false }, { headers: corsHeaders });
        const banner = JSON.parse(raw);
        if (banner.expires_at && banner.expires_at < Date.now()) {
          return Response.json({ active: false, expired: true }, { headers: corsHeaders });
        }
        return Response.json({ active: true, banner }, { headers: corsHeaders });
      } catch (e) {
        return Response.json({ active: false, error: e.message }, { headers: corsHeaders });
      }
    }

    // API: POST /api/sponsor-banner/submit
    if (url.pathname === '/api/sponsor-banner/submit' && request.method === 'POST') {
      try {
        const body = await request.json();
        const id = 'spon_' + Date.now();
        const business_name = (body.business_name || '').trim() || 'کسب‌وکار بدون نام';
        const phone = (body.phone || '').trim();
        const link = (body.link || '').trim();
        const plan_name = body.plan_name || 'رزرو بنر طلایی ۱ ماهه';
        const amount = Number(body.amount) || 290000;
        const ref_code = body.ref_code || '';
        const card_last4 = body.card_last4 || '';
        const image = body.image || '';

        const reqData = {
          id, business_name, phone, link, plan_name, amount,
          ref_code, card_last4, image, created_at: new Date().toISOString()
        };
        await env.PIRANCENTER_KV.put('sponsor_req_' + id, JSON.stringify(reqData));

        try {
          await env.DB.prepare(
            'INSERT INTO payments (id, plan_name, amount, ref_code, card_last4, phone, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)'
          ).bind(id, `[بنر طلایی] ${business_name} - ${plan_name}`, amount, ref_code, card_last4, phone, 'pending_verification').run();
        } catch (dbErr) {
          console.warn('DB payment insert error:', dbErr);
        }

        try {
          const tgText = `👑 درخواست جدید رزرو بنر طلایی پیران‌سنتر!\n\n🏢 کسب‌وکار: ${business_name}\n📞 تماس/واتساپ: ${phone}\n🔗 لینک: ${link || 'ندارد'}\n💰 پلن: ${plan_name} (${amount.toLocaleString()} تومان)\n🔢 کد رهگیری: ${ref_code}\n💳 ۴ رقم کارت: ${card_last4}\n🆔 شناسه: ${id}\n\nجهت فعال‌سازی، به پنل مدیریت (/admin) مراجعه فرمایید.`;
          await fetch(`https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              chat_id: ADMIN_TELEGRAM_CHAT_ID,
              text: tgText
            })
          });
        } catch (tgErr) {
          console.warn('Telegram notify error:', tgErr);
        }

        return Response.json({
          success: true,
          message: 'درخواست و بنر شما با موفقیت ثبت شد.',
          id
        }, { headers: corsHeaders });
      } catch (err) {
        return Response.json({ success: false, error: err.message }, { status: 500, headers: corsHeaders });
      }
    }

    // API: POST /api/admin/sponsor-banner/approve/:id
    if (url.pathname.startsWith('/api/admin/sponsor-banner/approve/') && request.method === 'POST') {
      try {
        const id = url.pathname.split('/')[5];
        const reqRaw = await env.PIRANCENTER_KV.get('sponsor_req_' + id);
        if (!reqRaw) return Response.json({ success: false, message: 'Request not found' }, { status: 404, headers: corsHeaders });
        const reqData = JSON.parse(reqRaw);

        let days = 30;
        if (reqData.plan_name && reqData.plan_name.includes('3')) days = 90;
        if (reqData.plan_name && reqData.plan_name.includes('6')) days = 180;

        const banner = {
          business_name: reqData.business_name,
          phone: reqData.phone,
          link: reqData.link,
          image: reqData.image,
          plan_name: reqData.plan_name,
          activated_at: Date.now(),
          expires_at: Date.now() + days * 86400000
        };
        await env.PIRANCENTER_KV.put('active_sponsor_banner', JSON.stringify(banner));
        await env.DB.prepare("UPDATE payments SET status = 'confirmed' WHERE id = ?").bind(id).run();
        return Response.json({ success: true, message: 'بنر اسپانسر با موفقیت در بالای سایت فعال شد.', banner }, { headers: corsHeaders });
      } catch (err) {
        return Response.json({ success: false, error: err.message }, { status: 500, headers: corsHeaders });
      }
    }

    // API: POST /api/admin/sponsor-banner/clear
    if (url.pathname === '/api/admin/sponsor-banner/clear' && request.method === 'POST') {
      await env.PIRANCENTER_KV.delete('active_sponsor_banner');
      return Response.json({ success: true, message: 'جایگاه بنر اسپانسر خالی شد.' }, { headers: corsHeaders });
    }

    // API: GET/POST /api/stats/visit (Real site visit counter)
    if (url.pathname === '/api/stats/visit') {
      try {
        const currentRaw = await env.PIRANCENTER_KV.get('site_visits');
        let visits = parseInt(currentRaw || '0', 10) || 0;
        const shouldInc = request.method === 'POST' || url.searchParams.get('inc') === '1';
        if (shouldInc) {
          visits += 1;
          await env.PIRANCENTER_KV.put('site_visits', String(visits));
        }
        return Response.json({ success: true, visits }, { headers: { ...corsHeaders, 'Cache-Control': 'no-store' } });
      } catch (err) {
        return Response.json({ success: false, visits: 0, error: err.message }, { headers: corsHeaders });
      }
    }

    // API: GET /api/listings (50 per page + automatic 30-day expiry filter)
    if (url.pathname === '/api/listings' && request.method === 'GET') {
      try {
        const type = url.searchParams.get('type');
        const page = Math.max(1, parseInt(url.searchParams.get('page') || '1', 10) || 1);
        const limit = Math.min(100, Math.max(1, parseInt(url.searchParams.get('limit') || '50', 10) || 50));
        const offset = (page - 1) * limit;

        let whereSql = 'WHERE status = "active" AND ((category LIKE "%سفره همسایه%" AND title NOT LIKE "%فروش%" AND category NOT LIKE "%فروش%" AND category NOT LIKE "%ترشی%" AND category NOT LIKE "%کیک%" AND created_at >= datetime("now", "-1 day")) OR ((category NOT LIKE "%سفره همسایه%" OR title LIKE "%فروش%" OR category LIKE "%فروش%" OR category LIKE "%ترشی%" OR category LIKE "%کیک%") AND (phone = "0914......." OR created_at >= datetime("now", "-30 days"))))';
        const params = [];

        if (type && type !== 'all') {
          whereSql += ' AND type = ?';
          params.push(type);
        }

        const countQuery = `SELECT COUNT(*) AS total FROM listings ${whereSql}`;
        const dataQuery = `SELECT * FROM listings ${whereSql} ORDER BY (CASE WHEN phone = '0914.......' THEN 1 ELSE 0 END) ASC, created_at DESC, id DESC LIMIT ? OFFSET ?`;

        const countStmt = env.DB.prepare(countQuery);
        const dataStmt = env.DB.prepare(dataQuery);

        const [countRes, dataRes] = await Promise.all([
          params.length > 0 ? countStmt.bind(...params).first() : countStmt.first(),
          dataStmt.bind(...params, limit, offset).all()
        ]);

        const total = Number(countRes?.total || 0);
        const results = dataRes.results || [];

        const formatted = results.map(row => {
          const { edit_code, ...safeRow } = row;
          let imagesArr = [];
          if (row.images) {
            try {
              imagesArr = JSON.parse(row.images);
              if (!Array.isArray(imagesArr)) imagesArr = [row.images];
            } catch(e) {
              imagesArr = [row.images];
            }
          } else if (row.image) {
            imagesArr = [row.image];
          }
          return {
            ...safeRow,
            images: imagesArr,
            image: imagesArr[0] || row.image || '',
            description: row.description || '',
            latitude: row.latitude || null,
            longitude: row.longitude || null,
            map_url: row.map_url || (row.latitude && row.longitude ? `https://maps.google.com/?q=${row.latitude},${row.longitude}` : ''),
            urgent: Boolean(row.urgent),
            trade: row.title && row.title.includes('معاوضه') ? true : false,
            priceFormatted: row.price_formatted,
            pricePerMeter: row.price_per_meter
          };
        });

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
    }

    // API: POST /api/listings
    if (url.pathname === '/api/listings' && request.method === 'POST') {
      try {
        const body = await request.json();
        if (isBlockedNonPiranshahr(body.neighborhood)) {
          return Response.json({
            success: false,
            error: '⚠️ این سامانه منحصراً ویژه شهرستان پیرانشهر، مرز تمرچین و روستاهای تابعه پیرانشهر است. ثبت آگهی برای شهرها یا محله‌های خارج از پیرانشهر مجاز نیست.'
          }, { status: 400, headers: corsHeaders });
        }
        const type = body.type === 'car' ? 'car' : 'property';
        const id = body.id || (type === 'car' ? 'c_' : 'p_') + Date.now();
        const title = (body.trade ? '[معاوضه] ' : '') + (body.title || 'آگهی جدید پیران‌سنتر');
        const category = body.category || 'املاک و مستغلات';
        const neighborhood = body.neighborhood || 'پیرانشهر';
        const price = Number(body.price) || 0;
        const price_formatted = body.priceFormatted || (price > 0 ? (price / 1000000).toFixed(0) + ' میلیون' : 'توافقی');
        const price_per_meter = body.pricePerMeter || 'توافقی';
        const meterage = Number(body.meterage) || 0;
        const rooms = Number(body.rooms) || 0;
        const year = body.year !== undefined ? String(body.year) : '';
        const specs = body.specs || '';
        const urgent = body.urgent ? 1 : 0;
        const source = body.source || 'ثبت مستقیم در پیران‌سنتر';
        const image = body.image || (type === 'car' 
          ? 'https://images.unsplash.com/photo-1542282088-72c9c27ed0cd?auto=format&fit=crop&w=800&q=80'
          : 'https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?auto=format&fit=crop&w=800&q=80');
        const phone = body.phone || '09140000000';
        const whatsapp = body.whatsapp || '98' + phone.replace(/^0/, '');
        const status = 'active';
        const edit_code = (body.edit_code && String(body.edit_code).trim()) || String(Math.floor(1000 + Math.random() * 9000));

        const createdAtNow = new Date().toISOString().replace('T', ' ').slice(0, 19);

        
        await ensureDbColumns(env.DB);

        const description = body.description || '';
        const latitude = body.latitude ? Number(body.latitude) : null;
        const longitude = body.longitude ? Number(body.longitude) : null;
        const map_url = body.map_url || (latitude && longitude ? `https://maps.google.com/?q=${latitude},${longitude}` : '');
        
        let imagesJson = '';
        if (body.images && Array.isArray(body.images)) {
          imagesJson = JSON.stringify(body.images);
        } else if (body.image) {
          imagesJson = JSON.stringify([body.image]);
        }

        const insertSql = `INSERT INTO listings 
          (id, type, title, category, neighborhood, price, price_formatted, price_per_meter, meterage, rooms, year, specs, urgent, source, ai_verified, ai_analysis, image, phone, whatsapp, status, edit_code, created_at, images, description, latitude, longitude, map_url)
          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`;

        await env.DB.prepare("UPDATE listings SET status = 'expired' WHERE status = 'active' AND phone != '0914.......' AND created_at < datetime('now', '-30 days')").run();
        await env.DB.prepare("UPDATE listings SET status = 'expired' WHERE status = 'active' AND category LIKE '%سفره همسایه%' AND title NOT LIKE '%فروش%' AND category NOT LIKE '%فروش%' AND category NOT LIKE '%ترشی%' AND category NOT LIKE '%کیک%' AND created_at < datetime('now', '-1 day')").run();

        try {
          await env.DB.prepare(insertSql).bind(
            id, type, title, category, neighborhood, price, price_formatted, price_per_meter,
            meterage, rooms, year, specs, urgent, source, 0, '',
            image, phone, whatsapp, status, edit_code, createdAtNow,
            imagesJson, description, latitude, longitude, map_url
          ).run();
        } catch (dbErr) {
          // Fallback if extra columns not ready yet
          const fallbackSql = `INSERT INTO listings 
            (id, type, title, category, neighborhood, price, price_formatted, price_per_meter, meterage, rooms, year, specs, urgent, source, ai_verified, ai_analysis, image, phone, whatsapp, status, edit_code, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`;
          await env.DB.prepare(fallbackSql).bind(
            id, type, title, category, neighborhood, price, price_formatted, price_per_meter,
            meterage, rooms, year, specs, urgent, source, 0, '',
            image, phone, whatsapp, status, edit_code, createdAtNow
          ).run();
        }

        const newItem = {
          id, type, title, category, neighborhood, price,
          priceFormatted: price_formatted,
          pricePerMeter: price_per_meter,
          meterage, rooms, year, specs,
          description, latitude, longitude, map_url,
          images: body.images || [image],
          urgent: Boolean(urgent),
          trade: body.trade ? true : false,
          source,
          image, phone, whatsapp,
          created_at: createdAtNow
        };



        // Auto publish directly to Telegram Channel @piran_cinter
        let tgPublish = null;
        try {
          tgPublish = await sendToTelegramChannel(newItem, TELEGRAM_BOT_TOKEN, TELEGRAM_CHANNEL);
        } catch (tgErr) {
          console.warn('Auto Telegram publish error:', tgErr);
        }

        // Auto publish to Instagram @piran.center via Meta Graph API (when token is configured)
        let igPublish = null;
        try {
          igPublish = await sendToInstagramChannel(newItem, env, url.origin);
        } catch (igErr) {
          console.warn('Auto Instagram publish error:', igErr);
        }

        return Response.json({
          success: true,
          message: 'آگهی با موفقیت در پایگاه داده و کانال تلگرام پیران‌سنتر ثبت شد.',
          item: newItem,
          edit_code: edit_code,
          telegram_published: tgPublish ? tgPublish.ok : false,
          instagram_published: igPublish ? igPublish.ok : false
        }, { headers: corsHeaders });

      } catch (err) {
        return Response.json({ success: false, error: err.message }, { status: 500, headers: corsHeaders });
      }
    }

        // API: POST /api/listings/update OR PUT /api/listings/:id
    if ((url.pathname === '/api/listings/update' && request.method === 'POST') ||
        (url.pathname.startsWith('/api/listings/') && request.method === 'PUT')) {
      try {
        const body = await request.json();
        const id = body.id || url.pathname.split('/')[3];
        if (!id) {
          return Response.json({ success: false, error: 'شناسه آگهی الزامی است.' }, { status: 400, headers: corsHeaders });
        }

        if (isBlockedNonPiranshahr(body.neighborhood)) {
          return Response.json({
            success: false,
            error: 'ویرایش آگهی فقط مختص شهرستان پیرانشهر، مرز تمرچین و حومه آن است.'
          }, { status: 400, headers: corsHeaders });
        }

        const existing = await env.DB.prepare("SELECT * FROM listings WHERE id = ?").bind(id).first();
        if (!existing) {
          return Response.json({ success: false, error: 'آگهی مورد نظر یافت نشد.' }, { status: 404, headers: corsHeaders });
        }

        const authHeader = request.headers.get('Authorization') || '';
        const authCode = (body.authCode || '').trim();
        const isAdmin = (authHeader === `Bearer ${ADMIN_TOKEN}`) ||
                        (authCode === 'piran1403') ||
                        (authCode === '09141688217') ||
                        (authCode === ADMIN_TOKEN);

        if (!isAdmin) {
          const storedCode = (existing.edit_code || '').trim();
          if (!storedCode || authCode !== storedCode) {
            return Response.json({
              success: false,
              error: '⛔ کد ویرایش نامعتبر است! هر فرد فقط با کد اختصاصی آگهی خود مجاز به ویرایش است و امکان تغییر آگهی دیگران وجود ندارد (مدیریت سایت با رمز مدیریت دسترسی دارد).'
            }, { status: 403, headers: corsHeaders });
          }
        }

        const title = body.title ? body.title.trim() : existing.title;
        const category = body.category ? body.category.trim() : existing.category;
        const neighborhood = body.neighborhood ? body.neighborhood.trim() : existing.neighborhood;
        const price = body.price !== undefined ? Number(body.price) : existing.price;
        const price_formatted = body.priceFormatted || (price > 0 ? (price >= 1000000000 ? (price / 1000000000).toFixed(1) + ' میلیارد' : (price / 1000000).toFixed(0) + ' میلیون') + ' تومان' : 'توافقی');
        const meterage = body.meterage !== undefined ? Number(body.meterage) : existing.meterage;
        const rooms = body.rooms !== undefined ? Number(body.rooms) : existing.rooms;
        const year = body.year !== undefined ? String(body.year) : existing.year;
        const specs = body.specs !== undefined ? String(body.specs) : existing.specs;
        const urgent = body.urgent !== undefined ? (body.urgent ? 1 : 0) : existing.urgent;
        const phone = body.phone ? body.phone.trim() : existing.phone;
        const whatsapp = body.whatsapp || ('98' + phone.replace(/^0/, ''));
        const image = body.image || existing.image;
        const images = body.images 
          ? (Array.isArray(body.images) ? JSON.stringify(body.images) : String(body.images))
          : (body.image ? JSON.stringify([body.image]) : existing.images);

        await env.DB.prepare(`
          UPDATE listings SET
            title = ?, category = ?, neighborhood = ?,
            price = ?, price_formatted = ?,
            meterage = ?, rooms = ?, year = ?, specs = ?,
            urgent = ?, phone = ?, whatsapp = ?, image = ?, images = ?
          WHERE id = ?
        `).bind(
          title, category, neighborhood,
          price, price_formatted,
          meterage, rooms, year, specs,
          urgent, phone, whatsapp, image, images,
          id
        ).run();

        const updatedItem = {
          id,
          type: existing.type,
          title,
          category,
          neighborhood,
          price,
          priceFormatted: price_formatted,
          pricePerMeter: existing.price_per_meter,
          meterage,
          rooms,
          year,
          specs,
          urgent: Boolean(urgent),
          phone,
          whatsapp,
          image,
          source: existing.source
        };

        return Response.json({
          success: true,
          message: 'آگهی با موفقیت ویرایش و بروزرسانی شد.',
          item: updatedItem
        }, { headers: corsHeaders });
      } catch (err) {
        return Response.json({ success: false, error: err.message }, { status: 500, headers: corsHeaders });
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
        }, { headers: corsHeaders });
      } catch (err) {
        return Response.json({ success: false, error: err.message }, { status: 500, headers: corsHeaders });
      }
    }

    // ----------------- FRONTEND MAIN SITE -----------------
    let html = await env.PIRANCENTER_KV.get('site_html');
    if (!html) {
      const keys = ['c0', 'c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7'];
      const parts = await Promise.all(keys.map(k => env.PIRANCENTER_KV.get(k)));
      html = parts.join('');
    }

    // Bank Melli is native
    html = html.replace('۶۰۳۷ ۹۹۱۲ ۵۱۹۴ ۴۱۲۴', '۶۰۳۷ ۹۹۱۲ ۵۱۹۴ ۴۱۲۴');
    html = html.replace('مدیریت سامانه پیران‌سنتر', 'عبدالباسط رحمت‌پور');
    html = html.replace('6037991251944124', '6037991251944124');
    html = html.replace('989141441234', '989141688217');

    const scriptTag = "<script>\n\nif (typeof formatPersianDateTime === 'undefined') {\n  window.formatPersianDateTime = function(dateInput) {\n    try {\n      if (!dateInput) return '';\n      let d;\n      if (typeof dateInput === 'string') {\n        const s = dateInput.trim();\n        if (!s.endsWith('Z') && !s.includes('+')) {\n          d = new Date(s.replace(' ', 'T') + 'Z');\n        } else {\n          d = new Date(s);\n        }\n      } else {\n        d = new Date(dateInput);\n      }\n      if (isNaN(d.getTime())) return '';\n\n      const now = new Date();\n      const iranTz = { timeZone: 'Asia/Tehran' };\n      const dateYMD = new Intl.DateTimeFormat('en-CA', iranTz).format(d);\n      const nowYMD = new Intl.DateTimeFormat('en-CA', iranTz).format(now);\n      \n      const timeStr = new Intl.DateTimeFormat('fa-IR', {\n        timeZone: 'Asia/Tehran',\n        hour: '2-digit',\n        minute: '2-digit'\n      }).format(d);\n\n      const dNow = new Date(nowYMD + 'T00:00:00Z');\n      const dTarget = new Date(dateYMD + 'T00:00:00Z');\n      const diffDays = Math.round((dNow - dTarget) / (1000 * 60 * 60 * 24));\n\n      if (diffDays === 0) {\n        return `\u0627\u0645\u0631\u0648\u0632 \u0633\u0627\u0639\u062a ${timeStr}`;\n      } else if (diffDays === 1) {\n        return `\u062f\u06cc\u0631\u0648\u0632 \u0633\u0627\u0639\u062a ${timeStr}`;\n      } else {\n        const dayMonth = new Intl.DateTimeFormat('fa-IR', {\n          timeZone: 'Asia/Tehran',\n          day: 'numeric',\n          month: 'long'\n        }).format(d);\n        return `${dayMonth}\u060c ${timeStr}`;\n      }\n    } catch (e) {\n      return '';\n    }\n  };\n}\n\n\n// Cloudflare D1 Real-time Sync & Database persistence\nwindow._piranPage = 1;\nwindow._piranHasMore = false;\nwindow._piranTotal = 0;\n\nfunction updateLoadMoreButton() {\n  const grid = document.getElementById('cardsGrid');\n  if (!grid) return;\n  let wrap = document.getElementById('piranLoadMoreWrap');\n  if (!wrap) {\n    wrap = document.createElement('div');\n    wrap.id = 'piranLoadMoreWrap';\n    wrap.style.cssText = 'text-align:center; margin: 22px auto 8px;';\n    grid.parentNode.insertBefore(wrap, grid.nextSibling);\n  }\n  if (window._piranHasMore) {\n    wrap.innerHTML = `<button type=\"button\" onclick=\"loadMoreListings()\" style=\"background:#A62626;color:#fff;border:none;padding:10px 24px;border-radius:10px;font-weight:700;font-size:0.9rem;cursor:pointer;box-shadow:0 4px 12px rgba(166,38,38,0.28);\"><i class=\"fas fa-chevron-down\"></i> \u0646\u0645\u0627\u06cc\u0634 \u0622\u06af\u0647\u06cc\u200c\u0647\u0627\u06cc \u0628\u06cc\u0634\u062a\u0631 (\u06f5\u06f0 \u0645\u0648\u0631\u062f \u0628\u0639\u062f\u06cc)</button>`;\n  } else {\n    wrap.innerHTML = '';\n  }\n}\n\nwindow.loadMoreListings = async function() {\n  await loadListingsFromApi((window._piranPage || 1) + 1, true);\n};\n\nasync function loadListingsFromApi(page = 1, append = false) {\n  try {\n    const res = await fetch(`/api/listings?page=${page}&limit=50`);\n    if (!res.ok) return;\n    const json = await res.json();\n    if (json.success && Array.isArray(json.data)) {\n      window._piranPage = json.page || page;\n      window._piranHasMore = Boolean(json.hasMore);\n      window._piranTotal = json.total || json.count;\n      if (json.data.length > 0) {\n        const props = json.data.filter(i => i.type === 'property');\n        const cars = json.data.filter(i => i.type === 'car');\n        if (!append) {\n          PIRAN_DATA.properties = props;\n          PIRAN_DATA.cars = cars;\n          PIRAN_DATA._all = json.data;\n        } else {\n          PIRAN_DATA.properties = PIRAN_DATA.properties.concat(props);\n          PIRAN_DATA.cars = PIRAN_DATA.cars.concat(cars);\n          PIRAN_DATA._all = (PIRAN_DATA._all || []).concat(json.data);\n        }\n        renderListings();\n      }\n      updateLoadMoreButton();\n      console.log('\\u2705 ' + json.data.length + ' \\u0641\\u0627\\u06cc\\u0644 \\u0627\\u0632 \\u067e\\u0627\\u06cc\\u06af\\u0627\\u0647 \\u062f\\u0627\\u062f\\u0647 \\u0627\\u0628\\u0631\\u06cc D1 \\u0628\\u0627\\u0631\\u06af\\u0630\\u0627\\u0631\\u06cc \\u0634\\u062f.');\n    }\n  } catch (err) {\n    console.warn('\\u0627\\u0633\\u062a\\u0641\\u0627\\u062f\\u0647 \\u0627\\u0632 \\u062f\\u06cc\\u062a\\u0627\\u06cc \\u0645\\u062d\\u0644\\u06cc:', err);\n  }\n}\n\n\n// ----------------- NUMBER TO PERSIAN WORDS HELPER -----------------\nfunction numberToPersianWords(num) {\n  if (num === 0) return '\u0635\u0641\u0631 \u062a\u0648\u0645\u0627\u0646';\n  const units = ['', '\u06cc\u06a9', '\u062f\u0648', '\u0633\u0647', '\u0686\u0647\u0627\u0631', '\u067e\u0646\u062c', '\u0634\u0634', '\u0647\u0641\u062a', '\u0647\u0634\u062a', '\u0646\u0647'];\n  const teens = ['\u062f\u0647', '\u06cc\u0627\u0632\u062f\u0647', '\u062f\u0648\u0627\u0632\u062f\u0647', '\u0633\u06cc\u0632\u062f\u0647', '\u0686\u0647\u0627\u0631\u062f\u0647', '\u067e\u0627\u0646\u0632\u062f\u0647', '\u0634\u0627\u0646\u0632\u062f\u0647', '\u0647\u0641\u062f\u0647', '\u0647\u062c\u062f\u0647', '\u0646\u0648\u0632\u062f\u0647'];\n  const tens = ['', '', '\u0628\u06cc\u0633\u062a', '\u0633\u06cc', '\u0686\u0647\u0644', '\u067e\u0646\u062c\u0627\u0647', '\u0634\u0635\u062a', '\u0647\u0641\u062a\u0627\u062f', '\u0647\u0634\u062a\u0627\u062f', '\u0646\u0648\u062f'];\n  const hundreds = ['', '\u06cc\u06a9\u0635\u062f', '\u062f\u0648\u06cc\u0633\u062a', '\u0633\u06cc\u0635\u062f', '\u0686\u0647\u0627\u0631\u0635\u062f', '\u067e\u0627\u0646\u0635\u062f', '\u0634\u0634\u0635\u062f', '\u0647\u0641\u062a\u0635\u062f', '\u0647\u0634\u062a\u0635\u062f', '\u0646\u0647\u0635\u062f'];\n  function convertGroup(n) {\n    let parts = [];\n    const h = Math.floor(n / 100);\n    const r = n % 100;\n    if (h > 0) parts.push(hundreds[h]);\n    if (r >= 10 && r < 20) { parts.push(teens[r - 10]); }\n    else {\n      const t = Math.floor(r / 10);\n      const u = r % 10;\n      if (t > 0) parts.push(tens[t]);\n      if (u > 0) parts.push(units[u]);\n    }\n    return parts.join(' \u0648 ');\n  }\n  const scales = ['', ' \u0647\u0632\u0627\u0631', ' \u0645\u06cc\u0644\u06cc\u0648\u0646', ' \u0645\u06cc\u0644\u06cc\u0627\u0631\u062f', ' \u062a\u0631\u06cc\u0644\u06cc\u0648\u0646'];\n  let parts = [];\n  let scaleIdx = 0;\n  let remaining = num;\n  while (remaining > 0) {\n    const chunk = remaining % 1000;\n    if (chunk > 0) {\n      parts.unshift(convertGroup(chunk) + scales[scaleIdx]);\n    }\n    remaining = Math.floor(remaining / 1000);\n    scaleIdx++;\n  }\n  return parts.join(' \u0648 ') + ' \u062a\u0648\u0645\u0627\u0646';\n}\n\nwindow.handlePriceInputChange = function(val) {\n  const preview = document.getElementById('priceLivePreview');\n  if (!preview) return;\n  if (!val || !val.trim()) {\n    preview.innerHTML = '';\n    return;\n  }\n  const raw = val.trim();\n  if (/\u0631\u0627\u06cc\u06af\u0627\u0646|\u0627\u0647\u062f\u0627\u06cc\u06cc|\u0645\u0639\u0627\u0648\u0636\u0647|\u062a\u0648\u0627\u0641\u0642\u06cc|\u0635\u0644\u0648\u0627\u062a\u06cc/.test(raw)) {\n    preview.innerHTML = `<i class=\"fas fa-check-circle\"></i> \u0648\u0636\u0639\u06cc\u062a \u0642\u06cc\u0645\u062a: <strong>${raw}</strong> \u062b\u0628\u062a \u0645\u06cc\u200c\u0634\u0648\u062f.`;\n    return;\n  }\n  // Convert Persian/Arabic digits to English\n  const normalized = raw.replace(/[\u06f0-\u06f9]/g, d => '\u06f0\u06f1\u06f2\u06f3\u06f4\u06f5\u06f6\u06f7\u06f8\u06f9'.indexOf(d)).replace(/[\u0660-\u0669]/g, d => '\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669'.indexOf(d));\n  const cleanDigits = normalized.replace(/[^0-9]/g, '');\n  if (!cleanDigits) {\n    preview.innerHTML = '';\n    return;\n  }\n  const num = parseInt(cleanDigits, 10);\n  if (num > 0) {\n    const formatted = num.toLocaleString('fa-IR');\n    const words = numberToPersianWords(num);\n    preview.innerHTML = `<i class=\"fas fa-coins\"></i> \u0645\u0639\u0627\u062f\u0644: <strong>${formatted} \u062a\u0648\u0645\u0627\u0646</strong> (${words})`;\n  } else {\n    preview.innerHTML = '';\n  }\n};\n\n// ----------------- MULTI-IMAGE UPLOAD (4-5 IMAGES) -----------------\nwindow._piranSelectedImages = [];\n\nwindow.handleAdPhotoSelect = function(event) {\n  const files = Array.from(event.target.files || []);\n  if (!files.length) return;\n\n  const currentCount = window._piranSelectedImages.length;\n  const remainingSlots = 5 - currentCount;\n  if (remainingSlots <= 0) {\n    alert('\u26a0\ufe0f \u062d\u062f\u0627\u06a9\u062b\u0631 \u0645\u06cc\u200c\u062a\u0648\u0627\u0646\u06cc\u062f \u06f5 \u0639\u06a9\u0633 \u0628\u0631\u0627\u06cc \u0647\u0631 \u0645\u062d\u0635\u0648\u0644 \u06cc\u0627 \u062e\u062f\u0645\u0627\u062a \u0628\u0627\u0631\u06af\u0630\u0627\u0631\u06cc \u06a9\u0646\u06cc\u062f.');\n    event.target.value = '';\n    return;\n  }\n\n  const filesToProcess = files.slice(0, remainingSlots);\n  let processed = 0;\n\n  filesToProcess.forEach(file => {\n    const reader = new FileReader();\n    reader.onload = function(e) {\n      const img = new Image();\n      img.onload = function() {\n        const maxDim = 800;\n        let w = img.width, h = img.height;\n        if (w > maxDim || h > maxDim) {\n          if (w > h) { h = Math.round(h * maxDim / w); w = maxDim; }\n          else { w = Math.round(w * maxDim / h); h = maxDim; }\n        }\n        const canvas = document.createElement('canvas');\n        canvas.width = w;\n        canvas.height = h;\n        const ctx = canvas.getContext('2d');\n        ctx.drawImage(img, 0, 0, w, h);\n        const compressed = canvas.toDataURL('image/jpeg', 0.75);\n\n        if (window._piranSelectedImages.length < 5) {\n          window._piranSelectedImages.push(compressed);\n        }\n        processed++;\n        if (processed === filesToProcess.length) {\n          updateMultiPhotoGridUI();\n        }\n      };\n      img.src = e.target.result;\n    };\n    reader.readAsDataURL(file);\n  });\n  event.target.value = '';\n};\n\nwindow.removeAdPhotoByIndex = function(idx) {\n  window._piranSelectedImages.splice(idx, 1);\n  updateMultiPhotoGridUI();\n};\n\nwindow.clearAllAdPhotos = function() {\n  window._piranSelectedImages = [];\n  updateMultiPhotoGridUI();\n};\n\nfunction updateMultiPhotoGridUI() {\n  const grid = document.getElementById('multiPhotoGrid');\n  const badge = document.getElementById('photoCountBadge');\n  if (!grid) return;\n  const count = window._piranSelectedImages.length;\n  if (badge) badge.innerText = `(${count} \u0627\u0632 \u06f5 \u0639\u06a9\u0633)`;\n\n  let html = '';\n  window._piranSelectedImages.forEach((imgUrl, idx) => {\n    html += `\n      <div class=\"photo-thumb-item\">\n        <img src=\"${imgUrl}\" alt=\"\u0639\u06a9\u0633 ${idx + 1}\">\n        <span class=\"photo-thumb-badge\">${idx === 0 ? '\u06a9\u0627\u0648\u0631 \u0627\u0635\u0644\u06cc' : (idx + 1)}</span>\n        <button type=\"button\" class=\"photo-thumb-del\" onclick=\"removeAdPhotoByIndex(${idx})\" title=\"\u062d\u0630\u0641 \u0627\u06cc\u0646 \u0639\u06a9\u0633\">&times;</button>\n      </div>\n    `;\n  });\n\n  if (count < 5) {\n    html += `\n      <button type=\"button\" id=\"btnUploadMorePhotos\" class=\"btn-add-photo-slot\" onclick=\"document.getElementById('newImageFile').click()\">\n        <i class=\"fas fa-plus\"></i>\n        <span>${count === 0 ? '\u0627\u0641\u0632\u0648\u062f\u0646 \u0639\u06a9\u0633' : '\u0639\u06a9\u0633 \u0628\u0639\u062f\u06cc'}</span>\n      </button>\n    `;\n  }\n  grid.innerHTML = html;\n}\n\n// ----------------- LOCATION MAP & GPS PICKER -----------------\nwindow.getCurrentGpsLocation = function() {\n  const btn = document.getElementById('btnGetGpsLoc');\n  const origText = btn.innerHTML;\n  if (!navigator.geolocation) {\n    alert('\u26a0\ufe0f \u0645\u0631\u0648\u0631\u06af\u0631 \u0634\u0645\u0627 \u0627\u0632 \u0642\u0627\u0628\u0644\u06cc\u062a \u062f\u0631\u06cc\u0627\u0641\u062a \u0644\u0648\u06a9\u06cc\u0634\u0646 (GPS) \u067e\u0634\u062a\u06cc\u0628\u0627\u0646\u06cc \u0646\u0645\u06cc\u200c\u06a9\u0646\u062f.');\n    return;\n  }\n  btn.innerHTML = '<i class=\"fas fa-spinner fa-spin\"></i> \u062f\u0631 \u062d\u0627\u0644 \u062f\u0631\u06cc\u0627\u0641\u062a \u0644\u0648\u06a9\u06cc\u0634\u0646...';\n  btn.disabled = true;\n\n  navigator.geolocation.getCurrentPosition(\n    (pos) => {\n      const lat = pos.coords.latitude.toFixed(6);\n      const lng = pos.coords.longitude.toFixed(6);\n      document.getElementById('newLatitude').value = lat;\n      document.getElementById('newLongitude').value = lng;\n\n      btn.innerHTML = '<i class=\"fas fa-check\"></i> \u0644\u0648\u06a9\u06cc\u0634\u0646 \u062b\u0628\u062a \u0634\u062f';\n      btn.disabled = false;\n\n      const badge = document.getElementById('locStatusBadge');\n      if (badge) {\n        badge.innerText = '\u2705 \u062b\u0628\u062a \u0634\u062f';\n        badge.style.color = '#10B981';\n      }\n      const note = document.getElementById('locSuccessNote');\n      const text = document.getElementById('locSuccessText');\n      if (note && text) {\n        note.style.display = 'block';\n        text.innerText = `\u0645\u0648\u0642\u0639\u06cc\u062a \u0645\u06a9\u0627\u0646\u06cc \u0631\u0648\u06cc \u0646\u0642\u0634\u0647 \u062b\u0628\u062a \u0634\u062f (\u0639\u0631\u0636: ${lat} \u060c \u0637\u0648\u0644: ${lng})`;\n      }\n      const clearBtn = document.getElementById('btnClearLoc');\n      if (clearBtn) clearBtn.style.display = 'inline-flex';\n    },\n    (err) => {\n      btn.innerHTML = origText;\n      btn.disabled = false;\n      let errMsg = '\u062f\u0631\u06cc\u0627\u0641\u062a \u0645\u0648\u0642\u0639\u06cc\u062a \u0645\u06a9\u0627\u0646\u06cc \u0646\u0627\u0645\u0648\u0641\u0642 \u0628\u0648\u062f.';\n      if (err.code === 1) errMsg = '\u062f\u0633\u062a\u0631\u0633\u06cc \u0628\u0647 \u0644\u0648\u06a9\u06cc\u0634\u0646 \u062a\u0648\u0633\u0637 \u06a9\u0627\u0631\u0628\u0631 \u062a\u0627\u06cc\u06cc\u062f \u0646\u0634\u062f. \u0644\u0637\u0641\u0627\u064b \u062f\u0631 \u062a\u0646\u0638\u06cc\u0645\u0627\u062a \u0645\u0631\u0648\u0631\u06af\u0631 \u0627\u062c\u0627\u0632\u0647 \u062f\u0647\u06cc\u062f.';\n      else if (err.code === 2) errMsg = '\u0645\u0648\u0642\u0639\u06cc\u062a \u0645\u06a9\u0627\u0646\u06cc \u062f\u0631 \u062f\u0633\u062a\u0631\u0633 \u0646\u06cc\u0633\u062a.';\n      else if (err.code === 3) errMsg = '\u0632\u0645\u0627\u0646 \u062f\u0631\u062e\u0648\u0627\u0633\u062a \u0644\u0648\u06a9\u06cc\u0634\u0646 \u0628\u0647 \u067e\u0627\u06cc\u0627\u0646 \u0631\u0633\u06cc\u062f.';\n      alert('\u26a0\ufe0f ' + errMsg);\n    },\n    { timeout: 12000, enableHighAccuracy: true }\n  );\n};\n\nwindow.clearListingLocation = function() {\n  document.getElementById('newLatitude').value = '';\n  document.getElementById('newLongitude').value = '';\n  const btn = document.getElementById('btnGetGpsLoc');\n  if (btn) btn.innerHTML = '<i class=\"fas fa-crosshairs\"></i> \u062b\u0628\u062a \u0644\u0648\u06a9\u06cc\u0634\u0646 \u0641\u0639\u0644\u06cc \u0628\u0627 GPS \u06af\u0648\u0634\u06cc/\u0633\u06cc\u0633\u062a\u0645';\n  const badge = document.getElementById('locStatusBadge');\n  if (badge) {\n    badge.innerText = '(\u062b\u0628\u062a \u0646\u0634\u062f\u0647)';\n    badge.style.color = '#6B7280';\n  }\n  const note = document.getElementById('locSuccessNote');\n  if (note) note.style.display = 'none';\n  const clearBtn = document.getElementById('btnClearLoc');\n  if (clearBtn) clearBtn.style.display = 'none';\n};\n\n// ----------------- OVERRIDE window.handleAddListing -----------------\nwindow.handleAddListing = async function(e) {\n  e.preventDefault();\n  const submitBtn = e.target.querySelector('button[type=\"submit\"]') || document.querySelector(\"#addModal button[type='submit']\");\n  const origBtnText = submitBtn ? submitBtn.innerHTML : \"\";\n  if (submitBtn) {\n    submitBtn.innerHTML = '<i class=\"fas fa-spinner fa-spin\"></i> \u062f\u0631 \u062d\u0627\u0644 \u0630\u062e\u06cc\u0631\u0647 \u062f\u0631 \u062f\u06cc\u062a\u0627\u0628\u06cc\u0633...';\n    submitBtn.disabled = true;\n  }\n\n  const title = document.getElementById(\"newTitle\").value.trim();\n  const category = document.getElementById(\"newCategory\").value.trim();\n  const neighborhood = document.getElementById(\"newNeighborhood\").value.trim();\n  const nonPiran = ['\u062a\u0647\u0631\u0627\u0646','\u06a9\u0631\u062c','\u0645\u0634\u0647\u062f','\u0627\u0635\u0641\u0647\u0627\u0646','\u0634\u06cc\u0631\u0627\u0632','\u062a\u0628\u0631\u06cc\u0632','\u0627\u0647\u0648\u0627\u0632','\u0642\u0645','\u0631\u0634\u062a','\u06a9\u0631\u0645\u0627\u0646','\u0627\u0631\u0648\u0645\u06cc\u0647','\u0645\u0647\u0627\u0628\u0627\u062f','\u0628\u0648\u06a9\u0627\u0646','\u0633\u0631\u062f\u0634\u062a','\u0627\u0634\u0646\u0648\u06cc\u0647','\u0646\u0642\u062f\u0647','\u0645\u06cc\u0627\u0646\u062f\u0648\u0622\u0628','\u0633\u0644\u0645\u0627\u0633','\u062e\u0648\u06cc','\u0634\u0627\u0647\u06cc\u0646\u200c\u062f\u0698','\u062a\u06a9\u0627\u0628','\u0645\u0627\u06a9\u0648','\u0633\u0642\u0632','\u0628\u0627\u0646\u0647','\u0633\u0646\u0646\u062f\u062c','\u0645\u0631\u06cc\u0648\u0627\u0646','\u06a9\u0631\u0645\u0627\u0646\u0634\u0627\u0647','\u0647\u0645\u062f\u0627\u0646','\u0632\u0646\u062c\u0627\u0646','\u0627\u0631\u062f\u0628\u06cc\u0644','\u062a\u062c\u0631\u06cc\u0634','\u0648\u0646\u06a9','\u067e\u0627\u0633\u062f\u0627\u0631\u0627\u0646','\u0633\u0639\u0627\u062f\u062a\u200c\u0622\u0628\u0627\u062f','\u0633\u0639\u0627\u062f\u062a \u0622\u0628\u0627\u062f','\u0646\u06cc\u0627\u0648\u0631\u0627\u0646','\u0632\u0639\u0641\u0631\u0627\u0646\u06cc\u0647','\u0635\u0627\u062f\u0642\u06cc\u0647','\u062a\u0647\u0631\u0627\u0646\u067e\u0627\u0631\u0633','\u0634\u0647\u0631\u06a9 \u063a\u0631\u0628','\u0627\u06a9\u0628\u0627\u062a\u0627\u0646'];\n  const normNeigh = neighborhood.replace(/\u064a/g, '\u06cc').replace(/\u0643/g, '\u06a9');\n  if (nonPiran.some(c => normNeigh.includes(c))) {\n    if (submitBtn) { submitBtn.innerHTML = origBtnText; submitBtn.disabled = false; }\n    alert('\u26a0\ufe0f \u0627\u06cc\u0646 \u0633\u0627\u0645\u0627\u0646\u0647 \u0645\u0646\u062d\u0635\u0631\u0627\u064b \u0648\u06cc\u0698\u0647 \u0634\u0647\u0631\u0633\u062a\u0627\u0646 \u067e\u06cc\u0631\u0627\u0646\u0634\u0647\u0631\u060c \u0645\u0631\u0632 \u062a\u0645\u0631\u0686\u06cc\u0646 \u0648 \u0631\u0648\u0633\u062a\u0627\u0647\u0627\u06cc \u062a\u0627\u0628\u0639\u0647 \u067e\u06cc\u0631\u0627\u0646\u0634\u0647\u0631 \u0627\u0633\u062a.\\n\u0644\u0637\u0641\u0627\u064b \u0645\u062d\u0644\u0647\u060c \u062e\u06cc\u0627\u0628\u0627\u0646 \u06cc\u0627 \u0631\u0648\u0633\u062a\u0627\u06cc \u0645\u0631\u0628\u0648\u0637 \u0628\u0647 \u067e\u06cc\u0631\u0627\u0646\u0634\u0647\u0631 \u0631\u0627 \u0648\u0627\u0631\u062f \u06a9\u0646\u06cc\u062f.');\n    return;\n  }\n\n  const phone = document.getElementById(\"newPhone\").value.trim();\n  const isUrgent = document.getElementById(\"newUrgent\").checked;\n  const isTrade = document.getElementById(\"newTrade\") ? document.getElementById(\"newTrade\").checked : false;\n  const description = (document.getElementById(\"newDescription\")?.value || \"\").trim();\n  const latitude = (document.getElementById(\"newLatitude\")?.value || \"\").trim();\n  const longitude = (document.getElementById(\"newLongitude\")?.value || \"\").trim();\n  const map_url = latitude && longitude ? `https://maps.google.com/?q=${latitude},${longitude}` : \"\";\n\n  const isRealEstateCat = /\u0627\u0645\u0644\u0627\u06a9|\u0622\u067e\u0627\u0631\u062a\u0645\u0627\u0646|\u0648\u06cc\u0644\u0627|\u062e\u0627\u0646\u0647|\u0645\u063a\u0627\u0632\u0647|\u062a\u062c\u0627\u0631\u06cc|\u0632\u0645\u06cc\u0646|\u0627\u0646\u0628\u0627\u0631|\u0633\u0648\u0644\u0647|\u0628\u0627\u063a|\u06a9\u0644\u0646\u06af\u06cc/.test(category);\n  const isCarCat = /\u062e\u0648\u062f\u0631\u0648|\u0645\u0627\u0634\u06cc\u0646|\u0633\u0648\u0627\u0631\u06cc|\u0634\u0627\u0633\u06cc|\u0648\u0627\u0646\u062a|\u0645\u0648\u062a\u0648\u0631|\u062a\u0631\u0627\u06a9\u062a\u0648\u0631/.test(category);\n  const listingType = isCarCat ? 'car' : (isRealEstateCat ? 'property' : (currentTab === 'cars' ? 'car' : 'property'));\n\n  // Parse Custom Free-form Price\n  const priceRaw = (document.getElementById(\"newPrice\") ? document.getElementById(\"newPrice\").value : \"\").trim();\n  let priceFormatted = \"\u062a\u0648\u0627\u0641\u0642\u06cc\";\n  let numPrice = 0;\n\n  if (/\u0631\u0627\u06cc\u06af\u0627\u0646|\u0627\u0647\u062f\u0627\u06cc\u06cc|\u0645\u062c\u0627\u0646\u06cc|\u0635\u0644\u0648\u0627\u062a\u06cc/.test(priceRaw)) {\n    priceFormatted = priceRaw;\n    numPrice = 0;\n  } else if (/\u0645\u0639\u0627\u0648\u0636\u0647/.test(priceRaw)) {\n    priceFormatted = priceRaw;\n    numPrice = 0;\n  } else if (/\u062a\u0648\u0627\u0641\u0642\u06cc/.test(priceRaw)) {\n    priceFormatted = \"\u062a\u0648\u0627\u0641\u0642\u06cc\";\n    numPrice = 0;\n  } else {\n    const normPrice = priceRaw.replace(/[\u06f0-\u06f9]/g, d => '\u06f0\u06f1\u06f2\u06f3\u06f4\u06f5\u06f6\u06f7\u06f8\u06f9'.indexOf(d)).replace(/[\u0660-\u0669]/g, d => '\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669'.indexOf(d));\n    const cleanDigits = normPrice.replace(/[^0-9]/g, \"\");\n    if (cleanDigits) {\n      numPrice = parseInt(cleanDigits, 10);\n      priceFormatted = numPrice.toLocaleString('fa-IR') + \" \u062a\u0648\u0645\u0627\u0646\";\n    } else if (priceRaw) {\n      priceFormatted = priceRaw;\n      numPrice = 0;\n    }\n  }\n\n  let finalTitle = title;\n  let finalSpecs = \"\";\n  const exchangeTarget = (document.getElementById(\"foodExchangeTarget\") ? document.getElementById(\"foodExchangeTarget\").value : \"\").trim();\n  if (window._currentFoodIntent === \"exchange\" && exchangeTarget) {\n    if (!finalTitle.includes(\"\u0645\u0639\u0627\u0648\u0636\u0647 \u0628\u0627\")) {\n      finalTitle += ` (\u0645\u0639\u0627\u0648\u0636\u0647 \u0628\u0627: ${exchangeTarget})`;\n    }\n    finalSpecs = `\u062e\u0648\u0627\u0647\u0627\u0646 \u0645\u0639\u0627\u0648\u0636\u0647 \u0628\u0627: ${exchangeTarget}`;\n  }\n\n  const selectedImages = window._piranSelectedImages && window._piranSelectedImages.length > 0\n    ? window._piranSelectedImages\n    : [];\n\n  const defaultImage = listingType === 'property'\n    ? \"https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?auto=format&fit=crop&w=800&q=80\"\n    : \"https://images.unsplash.com/photo-1542282088-72c9c27ed0cd?auto=format&fit=crop&w=800&q=80\";\n\n  const primaryImage = selectedImages.length > 0 ? selectedImages[0] : defaultImage;\n\n  const newItem = {\n    type: listingType,\n    title: finalTitle,\n    category: category,\n    neighborhood: neighborhood,\n    price: numPrice,\n    priceFormatted: priceFormatted,\n    description: description,\n    latitude: latitude ? parseFloat(latitude) : null,\n    longitude: longitude ? parseFloat(longitude) : null,\n    map_url: map_url,\n    images: selectedImages.length > 0 ? selectedImages : [primaryImage],\n    image: primaryImage,\n    specs: finalSpecs,\n    trade: isTrade || Boolean(window._currentFoodIntent === \"exchange\"),\n    pricePerMeter: isRealEstateCat ? \"\u062a\u0648\u0627\u0641\u0642\u06cc\" : \"\",\n    meterage: 0,\n    rooms: 0,\n    year: \"\",\n    urgent: isUrgent,\n    source: \"\u062b\u0628\u062a \u0645\u0633\u062a\u0642\u06cc\u0645 \u062f\u0631 \u067e\u06cc\u0631\u0627\u0646\u200c\u0633\u0646\u062a\u0631\",\n    phone: phone,\n    whatsapp: \"98\" + phone.replace(/^0/, \"\"),\n    edit_code: (document.getElementById(\"newEditCode\")?.value || \"\").trim(),\n    created_at: new Date().toISOString().replace('T', ' ').slice(0, 19)\n  };\n\n  try {\n    const res = await fetch('/api/listings', {\n      method: 'POST',\n      headers: { 'Content-Type': 'application/json' },\n      body: JSON.stringify(newItem)\n    });\n    const result = await res.json();\n    if (!result.success && result.error) {\n      alert(result.error);\n      return;\n    }\n    const createdItem = result.item || newItem;\n    if (!PIRAN_DATA[currentTab]) PIRAN_DATA[currentTab] = [];\n    PIRAN_DATA[currentTab].unshift(createdItem);\n    if (PIRAN_DATA._all) PIRAN_DATA._all.unshift(createdItem);\n\n    // Reset Form Fields\n    document.getElementById(\"newTitle\").value = \"\";\n    document.getElementById(\"newPrice\").value = \"\";\n    if (document.getElementById(\"priceLivePreview\")) document.getElementById(\"priceLivePreview\").innerHTML = \"\";\n    if (document.getElementById(\"newDescription\")) document.getElementById(\"newDescription\").value = \"\";\n    clearListingLocation();\n    clearAllAdPhotos();\n\n    closeModal('addModal');\n    renderListings();\n\n    const codeMsg = result.edit_code ? `\\n\\n\ud83d\udd11 \u06a9\u062f \u0645\u062d\u0631\u0645\u0627\u0646\u0647 \u0648\u06cc\u0631\u0627\u06cc\u0634 \u0622\u06af\u0647\u06cc \u0634\u0645\u0627: ${result.edit_code}\\n(\u0627\u06cc\u0646 \u06a9\u062f \u0631\u0627 \u0628\u0631\u0627\u06cc \u0648\u06cc\u0631\u0627\u06cc\u0634\u200c\u0647\u0627\u06cc \u0628\u0639\u062f\u06cc \u0630\u062e\u06cc\u0631\u0647 \u06a9\u0646\u06cc\u062f)` : '';\n    const tgMsg = result.telegram_published ? '\\n\ud83d\udce2 \u0622\u06af\u0647\u06cc \u0634\u0645\u0627 \u0647\u0645\u0632\u0645\u0627\u0646 \u062f\u0631 \u06a9\u0627\u0646\u0627\u0644 \u062a\u0644\u06af\u0631\u0627\u0645 \u067e\u06cc\u0631\u0627\u0646\u200c\u0633\u0646\u062a\u0631 (@piran_cinter) \u0646\u06cc\u0632 \u0645\u0646\u062a\u0634\u0631 \u0634\u062f!' : '';\n    alert('\u2705 \u0622\u06af\u0647\u06cc \u0648 \u062a\u0635\u0627\u0648\u06cc\u0631 \u0645\u062d\u0635\u0648\u0644 \u0634\u0645\u0627 \u0628\u0627 \u0645\u0648\u0641\u0642\u06cc\u062a \u062f\u0631 \u067e\u0627\u06cc\u06af\u0627\u0647 \u062f\u0627\u062f\u0647 \u067e\u06cc\u0631\u0627\u0646\u200c\u0633\u0646\u062a\u0631 \u062b\u0628\u062a \u0648 \u0645\u0646\u062a\u0634\u0631 \u0634\u062f!' + codeMsg + tgMsg);\n\n  } catch (err) {\n    console.error(\"\u062e\u0637\u0627 \u062f\u0631 \u062b\u0628\u062a \u0622\u06af\u0647\u06cc:\", err);\n    alert(\"\u26a0\ufe0f \u062b\u0628\u062a \u062f\u0631 \u067e\u0627\u06cc\u06af\u0627\u0647 \u062f\u0627\u062f\u0647 \u0628\u0627 \u062e\u0637\u0627 \u0645\u0648\u0627\u062c\u0647 \u0634\u062f. \u0644\u0637\u0641\u0627\u064b \u0627\u062a\u0635\u0627\u0644 \u0627\u06cc\u0646\u062a\u0631\u0646\u062a \u062e\u0648\u062f \u0631\u0627 \u0628\u0631\u0631\u0633\u06cc \u0646\u0645\u0627\u06cc\u06cc\u062f.\");\n  } finally {\n    if (submitBtn) {\n      submitBtn.innerHTML = origBtnText;\n      submitBtn.disabled = false;\n    }\n  }\n};\n\n// Override Payment Submit with live D1 POST and WhatsApp to 09141688217\nwindow.handlePaymentSubmit = async function(e) {\n  e.preventDefault();\n  const refCode = document.getElementById(\"payRefCode\").value;\n  const last4 = document.getElementById(\"payCardLast4\").value;\n  const phone = document.getElementById(\"payPhone\").value;\n\n  try {\n    await fetch('/api/payments', {\n      method: 'POST',\n      headers: { 'Content-Type': 'application/json' },\n      body: JSON.stringify({\n        plan_name: currentPlan.name,\n        amount: currentPlan.price,\n        ref_code: refCode,\n        card_last4: last4,\n        phone: phone\n      })\n    });\n  } catch (err) {\n    console.warn(\"\\u062e\\u0637\\u0627 \\u062f\\u0631 \\u062b\\u0628\\u062a \\u067e\\u0631\\u062f\\u0627\\u062e\\u062a \\u062f\\u0631 \\u062f\\u06cc\\u062a\\u0627\\u0628\\u06cc\\u0633:\", err);\n  }\n\n  closeModal('payModal');\n\n  const msg = `\\u0633\\u0644\\u0627\\u0645 \\u0622\\u0642\\u0627\\u06cc \\u0631\\u062d\\u0645\\u062a\\u200c\\u067e\\u0648\\u0631 (\\u0645\\u062f\\u06cc\\u0631\\u06cc\\u062a \\u067e\\u06cc\\u0631\\u0627\\u0646\\u200c\\u0633\\u0646\\u062a\\u0631)\\u060c \\u0645\\u0646 \\u0645\\u0628\\u0644\\u063a ${currentPlan.price.toLocaleString()} \\u062a\\u0648\\u0645\\u0627\\u0646 \\u0628\\u0627\\u0628\\u062a \\u00ab${currentPlan.name}\\u00bb \\u06a9\\u0627\\u0631\\u062a \\u0628\\u0647 \\u06a9\\u0627\\u0631\\u062a \\u06a9\\u0631\\u062f\\u0645.\\\n\\u06a9\\u062f \\u0631\\u0647\\u06af\\u06cc\\u0631\\u06cc: ${refCode}\\\n\\u06f4 \\u0631\\u0642\\u0645 \\u0622\\u062e\\u0631 \\u06a9\\u0627\\u0631\\u062a: ${last4}\\\n\\u0634\\u0645\\u0627\\u0631\\u0647 \\u0647\\u0645\\u0631\\u0627\\u0647: ${phone}`;\n  const whatsappUrl = `https://wa.me/989141688217?text=${encodeURIComponent(msg)}`;\n\n  alert(`\\ud83c\\udf89 \\u0641\\u06cc\\u0634 \\u0648\\u0627\\u0631\\u06cc\\u0632 \\u0634\\u0645\\u0627 \\u0628\\u0631\\u0627\\u06cc \\u0633\\u0631\\u0648\\u06cc\\u0633 \\u00ab${currentPlan.name}\\u00bb \\u0628\\u0627 \\u0645\\u0648\\u0641\\u0642\\u06cc\\u062a \\u062b\\u0628\\u062a \\u0634\\u062f!\\\n\\\n\\u06a9\\u062f \\u0631\\u0647\\u06af\\u06cc\\u0631\\u06cc: ${refCode}\\\n\\\n\\u0627\\u0637\\u0644\\u0627\\u0639\\u0627\\u062a \\u062c\\u0647\\u062a \\u0641\\u0639\\u0627\\u0644\\u200c\\u0633\\u0627\\u0632\\u06cc \\u0641\\u0648\\u0631\\u06cc \\u0628\\u0647 \\u0648\\u0627\\u062a\\u0633\\u0627\\u067e \\u0645\\u062f\\u06cc\\u0631\\u06cc\\u062a \\u0627\\u0631\\u0633\\u0627\\u0644 \\u0645\\u06cc\\u200c\\u0634\\u0648\\u062f.`);\n  window.open(whatsappUrl, '_blank');\n};\n\nwindow.addEventListener('load', loadListingsFromApi);\n\n</script>";
    html = html.replace('</body>', scriptTag + '</body>');

    return new Response(html, {
      headers: {
        'Content-Type': 'text/html; charset=utf-8',
        'Cache-Control': 'public, max-age=60'
      }
    });
  }
};
