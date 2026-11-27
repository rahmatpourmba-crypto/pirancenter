import time
import json
import urllib.request
import urllib.error

BOT_TOKEN = "1795615891:W_f9xi8LMLJp9_jwHNE9Erxp84YfGiDcd7w"
PROVIDER_TOKEN = "WALLET-5OFALHtoadYKwIdg"
BASE_URL = f"https://tapi.bale.ai/bot{BOT_TOKEN}"

def call_bale(method, payload=None):
    url = f"{BASE_URL}/{method}"
    data = json.dumps(payload).encode('utf-8') if payload else None
    headers = {"Content-Type": "application/json"} if payload else {}
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode('utf-8'))
    except Exception as e:
        print(f"Error calling {method}:", e)
        return {"ok": False, "error": str(e)}

def send_invoice(chat_id, title, desc, payload_str, amount_rials):
    invoice_payload = {
        "chat_id": chat_id,
        "title": title,
        "description": desc,
        "payload": payload_str,
        "provider_token": PROVIDER_TOKEN,
        "currency": "IRR",
        "prices": [
            {"label": title, "amount": int(amount_rials)}
        ]
    }
    res = call_bale("sendInvoice", invoice_payload)
    print(f"Invoice sent to {chat_id}: ok={res.get('ok')}")
    return res

def handle_update(update):
    # 1. Pre checkout query
    if "pre_checkout_query" in update:
        q_id = update["pre_checkout_query"]["id"]
        res = call_bale("answerPreCheckoutQuery", {"pre_checkout_query_id": q_id, "ok": True})
        print(f"Answered pre_checkout_query {q_id}: {res}")
        return

    msg = update.get("message")
    if not msg:
        return

    chat_id = msg.get("chat", {}).get("id")
    if not chat_id:
        return

    # 2. Successful payment
    if "successful_payment" in msg:
        sp = msg["successful_payment"]
        order_id = sp.get("invoice_payload", "")
        amount_rials = sp.get("total_amount", 0)
        amount_toman = amount_rials // 10

        print(f"🎉 SUCCESSFUL PAYMENT from {chat_id}! Order: {order_id}, Amount: {amount_toman} Toman")

        call_bale("sendMessage", {
            "chat_id": chat_id,
            "text": f"🎉 پرداخت شما با موفقیت از طریق درگاه بله پی انجام شد!\n\n💵 مبلغ پرداختی: {amount_toman:,} تومان\n🔢 شناسه پیگیری: {order_id}\n\nسرویس شما در وب‌اپلیکیشن پیران‌سنتر با موفقیت فعال گردید. با تشکر از همراهی شما!",
            "reply_markup": {
                "inline_keyboard": [
                    [{"text": "🌐 مشاهده سایت پیران‌سنتر", "url": "https://pirancenter.shahramsade87.workers.dev"}]
                ]
            }
        })
        return

    # 3. Text command
    text = (msg.get("text") or "").strip()
    if text.startswith("/start"):
        parts = text.split()
        param = parts[1] if len(parts) > 1 else ""

        if param.startswith("pay_"):
            order_id = param.replace("pay_", "")
            if "sp_" in order_id:
                # Sponsor banner
                title = "بنر طلایی VIP پیران‌سنتر"
                desc = f"فاکتور پرداخت آنلاین بله پی برای رزرو بنر طلایی بالای سایت پیران‌سنتر\nکد سفارش: {order_id}"
                amount_rials = 2900000 # 290,000 Toman default
            else:
                # Listing upgrade
                title = "نردبان و ارتقای آگهی"
                desc = f"فاکتور پرداخت آنلاین بله پی برای نردبان آگهی در صدر صفحه اول پیران‌سنتر\nکد سفارش: {order_id}"
                amount_rials = 500000 # 50,000 Toman

            send_invoice(chat_id, title, desc, order_id, amount_rials)
            return

        # Regular /start
        welcome_text = (
            "سلام به بازوی رسمی بازار و نیازمندی‌های پیران‌سنتر خوش آمدید! 🌟\n\n"
            "برای پرداخت آنلاین خدمات با بله پی یا ورود به سایت، یکی از گزینه‌های زیر را انتخاب نمایید:"
        )
        call_bale("sendMessage", {
            "chat_id": chat_id,
            "text": welcome_text,
            "reply_markup": {
                "inline_keyboard": [
                    [
                        {"text": "🚀 پرداخت نردبان آگهی (۵۰ هزار تومان)", "callback_data": "inv_ladder"},
                        {"text": "👑 پرداخت بنر طلایی بالای سایت (۲۹۰ هزار تومان)", "callback_data": "inv_banner"}
                    ],
                    [
                        {"text": "🌐 ورود به وب‌اپلیکیشن پیران‌سنتر", "url": "https://pirancenter.shahramsade87.workers.dev"}
                    ]
                ]
            }
        })
        return

    # Callback queries
    cb = update.get("callback_query")
    if cb:
        cb_chat_id = cb.get("message", {}).get("chat", {}).get("id")
        data = cb.get("data", "")
        if data == "inv_ladder":
            send_invoice(cb_chat_id, "نردبان آگهی پیران‌سنتر", "ارتقا به صدر صفحه اول پیران‌سنتر", f"ladder_{int(time.time())}", 500000)
        elif data == "inv_banner":
            send_invoice(cb_chat_id, "بنر طلایی بالای سایت", "رزرو جایگاه بنر طلایی بالای صفحه اول", f"banner_{int(time.time())}", 2900000)

def main():
    print("Starting Bale Bot Poller for @piran_63_bot...")
    # Ensure webhook is deleted so getUpdates works
    call_bale("deleteWebhook")
    offset = 0

    while True:
        try:
            res = call_bale(f"getUpdates?offset={offset}&timeout=15")
            if res.get("ok"):
                updates = res.get("result", [])
                for u in updates:
                    offset = max(offset, u["update_id"] + 1)
                    try:
                        handle_update(u)
                    except Exception as he:
                        print("Error handling update:", he)
            time.sleep(1)
        except Exception as e:
            print("Loop error:", e)
            time.sleep(3)

if __name__ == "__main__":
    main()
