# -*- coding: utf-8 -*-
import sys
import os

base_dir = r"C:\Users\Admin\Desktop\PiranCenter"

with open(os.path.join(base_dir, "admin.html"), "r", encoding="utf-8") as f:
    admin_html = f.read()

# Add Telegram button in listings actions
old_actions = """            <div class="pay-actions">
              <button onclick="toggleUrgentListing('${item.id}', ${item.urgent ? 0 : 1})" class="btn-action ${item.urgent ? 'btn-reject' : 'btn-approve'}">
                <i class="fas fa-bolt"></i> ${item.urgent ? 'حذف حالت فوری' : 'نردبان و فوری کردن'}
              </button>
              <button onclick="deleteListing('${item.id}')" class="btn-action btn-reject" style="background: #991B1B;">
                <i class="fas fa-trash"></i> حذف آگهی
              </button>
            </div>"""

new_actions = """            <div class="pay-actions">
              <button onclick="broadcastToTelegram('${item.id}')" class="btn-action" style="background: #0088cc; color: white;">
                <i class="fab fa-telegram-plane"></i> انتشار در تلگرام
              </button>
              <button onclick="toggleUrgentListing('${item.id}', ${item.urgent ? 0 : 1})" class="btn-action ${item.urgent ? 'btn-reject' : 'btn-approve'}">
                <i class="fas fa-bolt"></i> ${item.urgent ? 'حذف حالت فوری' : 'نردبان و فوری کردن'}
              </button>
              <button onclick="deleteListing('${item.id}')" class="btn-action btn-reject" style="background: #991B1B;">
                <i class="fas fa-trash"></i> حذف آگهی
              </button>
            </div>"""

admin_html = admin_html.replace(old_actions, new_actions)

# Add broadcastToTelegram JS function
js_func = """
    async function broadcastToTelegram(id) {
      if (!confirm('آیا مایلید این آگهی مستقیماً در کانال رسمی تلگرام @piran_cinter منتشر شود؟')) return;
      try {
        const res = await fetch(`/api/admin/listings/${id}/broadcast-telegram`, {
          method: 'POST',
          headers: { 'Authorization': `Bearer ${token}` }
        });
        const result = await res.json();
        if (result.success && result.telegram && result.telegram.ok) {
          alert('🎉 آگهی با موفقیت در کانال رسمی تلگرام پیران سنتر (@piran_cinter) منتشر شد!');
        } else {
          alert('خطا در ارسال به تلگرام:\\n' + (result.telegram?.description || result.error || 'ربات هنوز دسترسی ارسال در کانال را ندارد.'));
        }
      } catch (err) {
        alert('خطای ارتباط با سرور: ' + err.message);
      }
    }
"""

if 'broadcastToTelegram' not in admin_html:
    admin_html = admin_html.replace('async function approvePayment(id)', js_func + '\n    async function approvePayment(id)')

with open(os.path.join(base_dir, "admin.html"), "w", encoding="utf-8") as f:
    f.write(admin_html)

print("Updated admin.html successfully!")

# Split admin.html into a0 and a1
half = len(admin_html) // 2
a0 = admin_html[:half]
a1 = admin_html[half:]

with open(os.path.join(base_dir, "a0.txt"), "w", encoding="utf-8") as f:
    f.write(a0)

with open(os.path.join(base_dir, "a1.txt"), "w", encoding="utf-8") as f:
    f.write(a1)

print("a0.txt and a1.txt created! Lengths:", len(a0), len(a1))
