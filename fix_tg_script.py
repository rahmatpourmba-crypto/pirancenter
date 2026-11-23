import re

path = r'C:\Users\Admin\Desktop\PiranCenter\worker_d1_full.js'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# Replace tel:${phone}
old_block = """    const replyMarkup = {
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
    };"""

new_block = """    const cleanPhone = (phone || '').replace(/^0/, '');
    const waNumber = item.whatsapp || (cleanPhone ? `98${cleanPhone}` : '989141688217');

    const replyMarkup = {
      inline_keyboard: [
        [
          { text: "💬 ارسال پیام در واتس‌اپ", url: `https://wa.me/${waNumber}` }
        ],
        [
          { text: "🌐 مشاهده در وب‌اپلیکیشن پیران‌سنتر", url: "https://pirancenter.shahramsade87.workers.dev" }
        ],
        [
          { text: "📢 عضویت در کانال پیران‌سنتر", url: "https://t.me/piran_cinter" }
        ]
      ]
    };"""

content = content.replace(old_block.replace('\r\n', '\n'), new_block.replace('\r\n', '\n'))
content = content.replace(old_block, new_block)

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Replacement done. Contains tel:${phone}?", "tel:${phone}" in content)
