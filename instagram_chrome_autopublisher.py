# -*- coding: utf-8 -*-
"""
PiranCenter Live Chrome Instagram Auto-Publisher (@piran.center)
================================================================
Uses the live logged-in Chrome browser on port 9222 (CDP WebSocket)
to publish PiranCenter ads safely to Instagram without Facebook/Meta tokens.
"""

import argparse
import base64
import io
import json
import os
import sys
import time
import urllib.parse
import requests
import websocket
from PIL import Image, ImageOps

BASE_DIR = r"C:\Users\Admin\Desktop\PiranCenter"
LOG_FILE = os.path.join(BASE_DIR, "instagram_published_log.json")
TMP_DIR = os.path.join(BASE_DIR, "tmp_chrome")
API_LISTINGS = "https://pirancenter.shahramsade87.workers.dev/api/listings?page=1&limit=100"
CDP_HTTP = "http://127.0.0.1:9222"


class CDPClient:
    """Lightweight Chrome DevTools Protocol WebSocket client."""

    def __init__(self, ws_url):
        self.ws = websocket.create_connection(ws_url, timeout=30)
        self._msg_id = 0

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass

    def call(self, method, params=None):
        self._msg_id += 1
        req_id = self._msg_id
        payload = {"id": req_id, "method": method, "params": params or {}}
        self.ws.send(json.dumps(payload))
        while True:
            raw = self.ws.recv()
            data = json.loads(raw)
            if data.get("id") == req_id:
                if "error" in data:
                    raise RuntimeError(f"CDP error on {method}: {data['error']}")
                return data.get("result", {})

    def eval_js(self, expression):
        res = self.call("Runtime.evaluate", {
            "expression": expression,
            "returnByValue": True,
            "awaitPromise": True,
        })
        exc = res.get("exceptionDetails")
        if exc:
            raise RuntimeError(f"JS exception: {exc}")
        return res.get("result", {}).get("value")


def load_published_log():
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
        except Exception:
            pass
    return {"published_ids": [], "history": []}


def save_published_log(log_data):
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(log_data, f, ensure_ascii=False, indent=2)


def fetch_unpublished_listings(log_data):
    resp = requests.get(API_LISTINGS, headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
    resp.raise_for_status()
    payload = resp.json()
    items = payload.get("data", []) if isinstance(payload, dict) else []
    published_set = set(str(x) for x in log_data.get("published_ids", []))
    queued = []
    for item in items:
        item_id = str(item.get("id", ""))
        phone = str(item.get("phone", ""))
        source = str(item.get("source", ""))
        if not item_id or item_id in published_set:
            continue
        if "0914......." in phone or "نمونه" in source:
            continue
        if not item.get("image"):
            continue
        queued.append(item)
    return queued


def prepare_instagram_image(item):
    """Converts listing image into a clean 1080px Instagram-compliant JPEG file."""
    os.makedirs(TMP_DIR, exist_ok=True)
    raw_img = item.get("image", "")
    if raw_img.startswith("data:image/") and "," in raw_img:
        b64_part = raw_img.split(",", 1)[1]
        img_bytes = base64.b64decode(b64_part)
    elif raw_img.startswith("http"):
        r = requests.get(raw_img, headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
        r.raise_for_status()
        img_bytes = r.content
    else:
        raise ValueError("Unsupported image format")

    im = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    w, h = im.size
    ratio = w / float(h)

    # Keep ratio within Instagram feed safe bounds (0.85 to 1.90) by clean padding if needed
    if ratio < 0.85:
        target_w = int(h * 0.85)
        canvas = Image.new("RGB", (target_w, h), (255, 255, 255))
        canvas.paste(im, ((target_w - w) // 2, 0))
        im = canvas
    elif ratio > 1.90:
        target_h = int(w / 1.85)
        canvas = Image.new("RGB", (w, target_h), (255, 255, 255))
        canvas.paste(im, (0, (target_h - h) // 2))
        im = canvas

    im = ImageOps.contain(im, (1080, 1350), Image.Resampling.LANCZOS)
    out_path = os.path.join(TMP_DIR, f"ig_post_{item['id']}.jpg")
    im.save(out_path, "JPEG", quality=92)
    return out_path


def build_seo_caption(item):
    title = (item.get("title") or "آگهی جدید در پیران‌سنتر").strip()
    category = (item.get("category") or "کسب‌وکار و نیازمندی").strip()
    neighborhood = (item.get("neighborhood") or "پیرانشهر").strip()
    price = (item.get("price_formatted") or item.get("priceFormatted") or "توافقی").strip()
    specs = (item.get("specs") or "").strip()
    desc = (item.get("description") or "").strip()
    phone = (item.get("phone") or "").strip()

    lines = [
        f"📢 {title}",
        "",
        f"📂 دسته‌بندی: {category}",
        f"📍 موقعیت: {neighborhood}",
        f"💰 قیمت: {price}",
    ]
    if desc:
        short_desc = desc[:550] + ("..." if len(desc) > 550 else "")
        lines.extend(["", f"📝 توضیحات:\n{short_desc}"])
    elif specs:
        lines.extend(["", f"⚙️ ویژگی‌ها:\n{specs[:400]}"])

    lines.extend([
        "",
        f"📞 تماس مستقیم: {phone}",
        "🌐 مشاهده همه آگهی‌ها و ثبت آگهی رایگان در پیران‌سنتر:",
        "https://pirancenter.shahramsade87.workers.dev",
        "📢 کانال تلگرام: @piran_cinter",
        "",
        "#پیرانشهر #پیران_سنتر #تمرچین #آگهی_پیرانشهر #بازار_پیرانشهر #piranshahr"
    ])
    caption = "\n".join(lines)
    return caption[:2150]


CDP_PORTS = [9223, 9222]


def get_or_open_instagram_tab(cdp_http):
    tabs = requests.get(f"{cdp_http}/json", timeout=4).json()
    for t in tabs:
        if t.get("type") == "page" and "instagram.com" in t.get("url", ""):
            return t
    new_tab = requests.put(
        f"{cdp_http}/json/new?" + urllib.parse.quote("https://www.instagram.com/", safe=":/"),
        timeout=10,
    ).json()
    time.sleep(6)
    return new_tab


def find_best_chrome_session(preferred_port=None):
    ports = [preferred_port] if preferred_port else CDP_PORTS
    last_result = None
    for port in ports:
        cdp_http = f"http://127.0.0.1:{port}"
        try:
            requests.get(f"{cdp_http}/json/version", timeout=2).raise_for_status()
        except Exception:
            continue
        tab = get_or_open_instagram_tab(cdp_http)
        cdp = CDPClient(tab["webSocketDebuggerUrl"])
        ready, msg = check_instagram_session(cdp)
        if ready:
            return port, tab, cdp, ready, msg
        if last_result is None:
            last_result = (port, tab, cdp, ready, msg)
        else:
            cdp.close()
    return last_result


def check_instagram_session(cdp):
    url = cdp.eval_js("window.location.href") or ""
    if "codeentry" in url or "accounts/login" in url or "challenge" in url or "two_factor" in url:
        return False, f"صفحه تایید/ورود باز است ({url[:70]}...)"

    state = cdp.eval_js("""
    (() => {
      const hasLogin = !!document.querySelector('input[name="username"], input[name="password"]');
      const hasCreate = !!Array.from(document.querySelectorAll('svg[aria-label], span, a')).find(el => {
        const lbl = (el.getAttribute('aria-label') || el.textContent || '').trim();
        return ['New post', 'Create', 'پست جدید', 'ایجاد', 'ساخت'].includes(lbl);
      });
      return { hasLogin, hasCreate };
    })()
    """)
    if state.get("hasLogin"):
        return False, "نیاز به لاگین به پیج @piran.center در مرورگر کروم است."
    if not state.get("hasCreate"):
        return False, "دکمه ایجاد پست (Create) پیدا نشد؛ مطمئن شوید به @piran.center وارد شده‌اید."
    return True, "لاگین اینستاگرام فعال و آماده انتشار است."


def click_button_by_labels(cdp, labels):
    labels_json = json.dumps(labels, ensure_ascii=False)
    return cdp.eval_js(f"""
    (() => {{
      const targets = {labels_json};
      const nodes = Array.from(document.querySelectorAll('div[role="button"], button, a, span'));
      for (const node of nodes) {{
        const txt = (node.textContent || '').trim();
        const aria = (node.getAttribute('aria-label') || '').trim();
        if (targets.includes(txt) || targets.includes(aria)) {{
          const btn = node.closest('button, div[role="button"], a') || node;
          btn.click();
          return txt || aria;
        }}
      }}
      const svgs = Array.from(document.querySelectorAll('svg[aria-label]'));
      for (const svg of svgs) {{
        const aria = (svg.getAttribute('aria-label') || '').trim();
        if (targets.includes(aria)) {{
          const btn = svg.closest('a, div[role="button"], button') || svg.parentElement;
          btn.click();
          return aria;
        }}
      }}
      return null;
    }})()
    """)


def publish_single_post(cdp, image_path, caption):
    # Ensure home page of Instagram
    cdp.eval_js("""
    if (!window.location.href.startsWith('https://www.instagram.com/')) {
      window.location.href = 'https://www.instagram.com/';
    }
    """)
    time.sleep(3)

    # 1. Click Create / New post button
    clicked = click_button_by_labels(cdp, ["Create", "New post", "ایجاد", "پست جدید", "ساخت"])
    if not clicked:
        raise RuntimeError("Create/New post button not found in Instagram UI.")
    time.sleep(2)

    # Sometimes Create opens a submenu containing "Post" / "پست"
    click_button_by_labels(cdp, ["Post", "پست"])
    time.sleep(2)

    # 2. Attach image via CDP DOM.setFileInputFiles
    cdp.call("DOM.enable")
    doc = cdp.call("DOM.getDocument", {"depth": -1})
    root_id = doc["root"]["nodeId"]
    input_node = None
    for _ in range(10):
        q = cdp.call("DOM.querySelector", {
            "nodeId": root_id,
            "selector": 'div[role="dialog"] input[type="file"], form input[type="file"]'
        })
        if q.get("nodeId"):
            input_node = q["nodeId"]
            break
        time.sleep(1)
    if not input_node:
        raise RuntimeError("File upload input[type=file] did not appear in Create dialog.")

    cdp.call("DOM.setFileInputFiles", {"files": [image_path], "nodeId": input_node})
    time.sleep(4)

    # Dismiss possible informational popups ("OK" / "متوجه شدم")
    click_button_by_labels(cdp, ["OK", "متوجه شدم"])
    time.sleep(1)

    # 3. Step through Crop -> Next, Filters -> Next
    for step in range(2):
        res = click_button_by_labels(cdp, ["Next", "بعدی"])
        if not res:
            raise RuntimeError(f"Could not find Next/بعدی button at step {step + 1}.")
        time.sleep(2.5)

    # 4. Focus caption box and insert text via CDP Input.insertText
    focused = cdp.eval_js("""
    (() => {
      const box = document.querySelector('div[role="dialog"] div[role="textbox"][contenteditable="true"], div[role="dialog"] textarea');
      if (!box) return false;
      box.focus();
      box.click();
      return true;
    })()
    """)
    if not focused:
        raise RuntimeError("Caption textbox not found inside Share step.")
    time.sleep(0.8)
    cdp.call("Input.insertText", {"text": caption})
    time.sleep(1.5)

    # 5. Click Share / اشتراک‌گذاری
    shared = click_button_by_labels(cdp, ["Share", "اشتراک‌گذاری", "هم‌رسانی"])
    if not shared:
        raise RuntimeError("Share button not found.")

    # 6. Wait for upload completion confirmation
    for _ in range(35):
        done = cdp.eval_js("""
        (() => {
          const txt = document.body.innerText || '';
          return txt.includes('Your post has been shared') ||
                 txt.includes('پست شما به اشتراک گذاشته شد') ||
                 txt.includes('پست شما هم‌رسانی شد') ||
                 !document.querySelector('div[role="dialog"]');
        })()
        """)
        if done:
            time.sleep(2)
            click_button_by_labels(cdp, ["Close", "بستن"])
            return True
        time.sleep(1.5)

    raise RuntimeError("Timed out waiting for Instagram share confirmation.")


def main():
    parser = argparse.ArgumentParser(description="PiranCenter Live Chrome Instagram Auto-Publisher")
    parser.add_argument("--dry-run", action="store_true", help="Check status & queue without posting")
    parser.add_argument("--count", type=int, default=1, help="Max posts in this batch (default: 1)")
    parser.add_argument("--interval", type=int, default=15, help="Minutes to wait between posts (default: 15)")
    parser.add_argument("--port", type=int, default=None, help="Specific Chrome debug port (9223 or 9222)")
    args = parser.parse_args()

    log_data = load_published_log()
    queue = fetch_unpublished_listings(log_data)
    print(f"Found {len(queue)} unpublished ads in PiranCenter queue.")

    session = find_best_chrome_session(args.port)
    if not session:
        print("❌ هیچ مرورگر کروم با پورت دیباگ (9223 یا 9222) پیدا نشد.")
        sys.exit(1)

    port, tab, cdp, is_ready, status_msg = session
    print(f"Connected to Chrome port {port} | {tab.get('url', '')[:65]}")
    try:
        print(f"Instagram Session Status: ready={is_ready} -> {status_msg}")

        if args.dry_run:
            if queue:
                sample = queue[0]
                img_path = prepare_instagram_image(sample)
                cap = build_seo_caption(sample)
                print(f"\n[DRY-RUN Preview #1] ID={sample['id']} | Image={img_path}")
                print(f"Caption preview:\n{cap[:280]}...")
                if os.path.exists(img_path):
                    os.remove(img_path)
            return

        if not is_ready:
            print("\n⚠️ لطفاً ابتدا در پنجره کروم بازشده کد تایید / ورود به پیج @piran.center را تکمیل کنید و دوباره اجرا نمایید.")
            sys.exit(2)

        batch = queue[: max(1, args.count)]
        for idx, item in enumerate(batch):
            print(f"\n[{idx + 1}/{len(batch)}] Publishing listing {item['id']}: {item.get('title', '')[:45]}...")
            img_path = prepare_instagram_image(item)
            caption = build_seo_caption(item)
            try:
                publish_single_post(cdp, img_path, caption)
                log_data.setdefault("published_ids", []).append(str(item["id"]))
                log_data.setdefault("history", []).append({
                    "id": item["id"],
                    "title": item.get("title"),
                    "published_at": time.strftime("%Y-%m-%d %H:%M:%S")
                })
                save_published_log(log_data)
                print(f"✅ Successfully published {item['id']} to Instagram!")
            finally:
                if os.path.exists(img_path):
                    os.remove(img_path)

            if idx < len(batch) - 1 and args.interval > 0:
                print(f"⏳ Waiting {args.interval} minutes before next post to protect account...")
                time.sleep(args.interval * 60)
    finally:
        cdp.close()


if __name__ == "__main__":
    main()
