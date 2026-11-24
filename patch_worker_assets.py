path = r'C:\Users\Admin\Desktop\PiranCenter\worker_d1_full.js'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

old_icons = """        icons: [
          {
            src: "https://pirancenter.shahramsade87.workers.dev/logo.svg",
            sizes: "192x192",
            type: "image/svg+xml"
          },
          {
            src: "https://pirancenter.shahramsade87.workers.dev/logo.svg",
            sizes: "512x512",
            type: "image/svg+xml"
          }
        ]"""

new_icons = """        icons: [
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
        ]"""

old_qr = """    // ----------------- TELEGRAM QR CODE IMAGE -----------------
    if (url.pathname === '/telegram_qr.jpg') {
      const qrB64 = await env.PIRANCENTER_KV.get('telegram_qr_b64');
      if (qrB64) {
        const binaryStr = atob(qrB64);
        const len = binaryStr.length;
        const bytes = new Uint8Array(len);
        for (let i = 0; i < len; i++) {
          bytes[i] = binaryStr.charCodeAt(i);
        }
        return new Response(bytes.buffer, {
          headers: {
            'Content-Type': 'image/jpeg',
            'Cache-Control': 'public, max-age=86400'
          }
        });
      }
      return Response.redirect('https://api.qrserver.com/v1/create-qr-code/?size=300x300&data=https://t.me/piran_cinter', 302);
    }"""

new_qr = """    // ----------------- KV MEDIA ASSETS (QR, BANNER, ICON) -----------------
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

    if (url.pathname === '/header_banner.jpg') {
      const resp = await serveKvImage('header_banner_b64', 'image/jpeg');
      if (resp) return resp;
      return new Response('Banner not found', { status: 404 });
    }

    if (url.pathname === '/app_icon_512.png') {
      const resp = await serveKvImage('app_icon_b64', 'image/png');
      if (resp) return resp;
      return new Response('Icon not found', { status: 404 });
    }"""

assert old_icons in content, "old_icons not found"
assert old_qr in content, "old_qr not found"

content = content.replace(old_icons, new_icons).replace(old_qr, new_qr)
with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Successfully patched worker_d1_full.js!")
