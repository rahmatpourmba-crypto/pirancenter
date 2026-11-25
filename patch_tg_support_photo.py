p = r'C:\Users\Admin\Desktop\PiranCenter\worker_d1_full.js'
with open(p, 'r', encoding='utf-8') as f:
    w = f.read()

# 1. Add @Ra63im support line above hashtags in sendToTelegramChannel
old_caption_end = """${catHashtag} ${neighHashtag} #پیرانشهر #تمرچین
🆔 کانال رسمی: ${channel}`;"""

new_caption_end = """🛟 پشتیبانی و ارتباط با مدیریت: @Ra63im

${catHashtag} ${neighHashtag} #پیرانشهر #تمرچین
🆔 کانال رسمی: ${channel}`;"""

# 2. Add /api/telegram/set-channel-photo route
old_route = "    if (url.pathname === '/api/telegram/test-admin') {"
new_route = """    if (url.pathname === '/api/telegram/set-channel-photo') {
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

    if (url.pathname === '/api/telegram/test-admin') {"""

for old_s, new_s, label in [(old_caption_end, new_caption_end, 'old_caption_end'), (old_route, new_route, 'old_route')]:
    old_crlf = old_s.replace('\n', '\r\n')
    if old_s in w:
        w = w.replace(old_s, new_s, 1)
    elif old_crlf in w:
        w = w.replace(old_crlf, new_s.replace('\n', '\r\n'), 1)
    else:
        raise RuntimeError(f"{label} not found in worker_d1_full.js!")

with open(p, 'w', encoding='utf-8') as f:
    f.write(w)

print("Patched worker_d1_full.js with @Ra63im support and /api/telegram/set-channel-photo!")
